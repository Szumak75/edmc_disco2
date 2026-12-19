# -*- coding: utf-8 -*-
"""
screenshot.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-02-07

Purpose: Module for handling screenshot processing and conversion.

Provides two main components for the screenshot workflow:
- PicConverter: Configuration and conversion engine. Reads source/destination
  directories from EDMC config, converts BMP screenshots to JPEG/PNG/TIFF
  using Pillow, and optionally moves the originals.
- ScreenshotProcessor: Background worker thread. Consumes ScreenshotProcessingMessage
  events from the queue, delegates conversion to PicConverter, and provides
  a Tkinter panel widget for displaying conversion history.
"""

# #[MODULES]###########################################################################
from datetime import datetime
from inspect import currentframe
import os
from pathlib import Path
from PIL import Image
from queue import Queue
import queue
import shutil
import subprocess
import sys
import threading
import time
import tkinter as tk
from typing import TYPE_CHECKING, Any, Dict, Optional
from tkinter import ttk

from disco2.comm import MessageConsumerMixin, DiscoMessage, ScreenshotProcessingMessage
from disco2.comm.queuetool_adapter import (
    DiscoMessageQueue,
    DiscoMessageQueueBridge,
    DiscoMessageWorker,
)
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool.data import BData
from disco2.jsktoolbox.basetool.threads import ThBaseObject
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.queuetool import MessageQueue
from disco2.jsktoolbox.tktool import TkBase, VerticalScrolledTkFrame, CreateToolTip
from disco2.modules.frame_mixin import ModuleFrameMixin
from disco2.modules import StatusClientMixin

if TYPE_CHECKING:
    from disco2.core import App


class _PCKeys(object, metaclass=ReadOnlyClass):
    """Keys for screenshot data dictionary."""

    TIMESTAMP: str = "timestamp"
    FILENAME: str = "Filename"
    WIDTH: str = "Width"
    HEIGHT: str = "Height"
    SYSTEM: str = "System"
    BODY: str = "Body"


class _IntKeys(object, metaclass=ReadOnlyClass):
    """Keys for internal storage."""

    EVENT_QUEUE: str = "__event_queue__"
    DIALOG_QUEUE: str = "__dialog_queue__"
    BRIDGE: str = "__screenshot_queue_bridge__"
    TRANSPORT_QUEUE: str = "__screenshot_transport_queue__"

    # PicConverter keys
    SRC_DIR: str = "__src_dir__"
    DST_DIR: str = "__dst_dir__"
    MOVE: str = "__move__"
    CONVERT: str = "__convert__"
    TYPE: str = "__type__"
    WORKER_THREAD: str = "__worker_thread__"
    WORKER_RUNNING: str = "__worker_running__"
    FRAME_REF: str = "__frame_ref__"

    # PicConverterFrame keys
    PIC_CONVERTER_REF: str = "__pic_converter_ref__"
    SRC_BUTTON: str = "__src_button__"
    DST_BUTTON: str = "__dst_button__"
    SCROLLED_FRAME: str = "__scrolled_frame__"
    FIRST_ENTRY: str = "__first_entry__"


class ScreenshotProcessor(ThBaseObject, LoggingComponentMixin, MessageConsumerMixin):
    """Processor for handling Screenshot journal events."""

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, app: "App", queue: Optional[Queue] = None) -> None:
        """Initialize the ScreenshotProcessor.

        ### Arguments:
        * app: App - Reference to the main App object for accessing
          configuration, logging, and other components.
        * queue: Queue - Queue for handling screenshot events.
        """
        # Attach logger
        self.attach_logger(server=app.logging_server, name=self._c_name)

        self._stop_event = threading.Event()
        self._thread: Optional[DiscoMessageWorker] = None
        self._debug = False
        if app.debug:
            self._debug = True

        # init message consumer mixin (creates self._input_queue)
        self._init_consumer(queue)
        self._set_data(
            key=_IntKeys.BRIDGE,
            value=None,
            set_default_type=None,
        )
        self._set_data(
            key=_IntKeys.TRANSPORT_QUEUE,
            value=DiscoMessageQueue(),
            set_default_type=DiscoMessageQueue,
        )

        # Note: The actual processing logic will be implemented in the worker thread
        # method, which will be started separately after initialization.
        self._set_data(
            key=_IntKeys.DIALOG_QUEUE,
            value=DiscoMessageQueue(),
            set_default_type=DiscoMessageQueue,
        )

    # #[PUBLIC METHODS]####################################################################
    def process_message(self, msg: DiscoMessage) -> None:
        """Process V2 message by converting to format expected by legacy logic."""
        if isinstance(msg, ScreenshotProcessingMessage):
            # Original expects tuple (cmdr, journal_entry)
            self.logger.message_info = f"Processing message: {msg}"
            # create data dict for PicConverter
            entry: Dict[str, Any] = {
                _PCKeys.TIMESTAMP: self.__str_time(msg.event_timestamp),
                _PCKeys.FILENAME: self.__filename(msg.filename),
                _PCKeys.WIDTH: msg.width,
                _PCKeys.HEIGHT: msg.height,
                _PCKeys.SYSTEM: msg.system,
                _PCKeys.BODY: msg.body,
            }
            # send data to PicConverter via dialog queue
            self.dialog_queue.put(entry)

    def start(self) -> None:
        """Start the screenshot processor thread."""
        if self._thread and self._thread.is_alive():
            return

        self.logger.message_info = "Starting Screenshot Processor"
        transport_queue: Optional[MessageQueue] = self._get_data(
            key=_IntKeys.TRANSPORT_QUEUE
        )
        if transport_queue is None:
            raise Raise.error(
                "Transport queue is not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        self._thread = DiscoMessageWorker(
            queue=transport_queue,
            processor=self,
            message_type=ScreenshotProcessingMessage,
        )
        self._thread.start()
        bridge = DiscoMessageQueueBridge(
            source_queue=self.input_queue,
            target_queue=transport_queue,
        )
        self._set_data(key=_IntKeys.BRIDGE, value=bridge)
        bridge.start()

    def stop(self) -> None:
        """Stop the screenshot processor thread."""
        if self._thread and self._thread.is_alive():
            self.logger.message_info = "Stopping Screenshot Processor"
            if self._stop_event:
                self._stop_event.set()
            bridge: Optional[DiscoMessageQueueBridge] = self._get_data(
                key=_IntKeys.BRIDGE
            )
            if bridge is not None:
                bridge.request_stop()
                bridge.join()
            self._thread.request_stop()
            self._thread.join()
            time.sleep(0.2)  # Allow thread to stop

    # #[PROTECTED METHODS]#################################################################
    def _run(self) -> None:
        """Run loop for background worker thread.

        Continuously processes queued journal events until the thread
        is stopped via the stopped flag (inherited from ThBaseObject).
        """
        while not self.stopped:
            try:
                msg = self.input_queue.get(timeout=0.2)
            except queue.Empty:
                continue

            if isinstance(msg, DiscoMessage):
                # Placeholder for actual message processing logic
                self.process_message(msg)

    # #[PRIVATE METHODS]###################################################################
    def __filename(self, file_path: str) -> str:
        """Extract filename from file path.

        ### Arguments:
        * file_path: str - Full file path (e.g. "\\ED_Pictures\\Screenshot_0000.bmp").

        ### Returns:
        str - Extracted filename (e.g. "Screenshot_0000.bmp").
        """
        return file_path.split("\\")[-1]

    def __str_time(self, timestamp: str) -> str:
        """Convert ED timestamp string to game time string format.

        ### Arguments:
        * timestamp: str - Timestamp string from ED journal (e.g. "2023-01-01T03:01:43Z").

        ### Returns:
        str - Formatted timestamp string (e.g. "33090101-010143").
        Game time is offset by 1286 years from real-world timestamps and preserves the date and time.
        """
        # create struct_time from timestamp string
        struct_time: time.struct_time = time.strptime(timestamp, "%Y-%m-%dT%H:%M:%SZ")

        # create datetime object from struct_time
        dt_obj: datetime = datetime(*struct_time[:6])
        year_offset: int = 1286
        try:
            dt_obj2: datetime = dt_obj.replace(year=dt_obj.year + year_offset)
        except ValueError as exc:
            raise Raise.error(
                f"Invalid timestamp after year shift: {timestamp}",
                ValueError,
                self._c_name,
                currentframe(),
            ) from exc

        return dt_obj2.strftime("%Y%m%d-%H%M%S")

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def dialog_queue(self) -> Queue:
        """Get the dialog communication queue.

        This queue is used for sending messages from ScreenshotProcessor
        to PicConverter (loose coupling).

        ### Returns:
        Queue - The dialog communication queue.

        ### Raises:
        * RuntimeError: If dialog queue is not initialized.
        """
        queue: Optional[Queue] = self._get_data(
            key=_IntKeys.DIALOG_QUEUE, default_value=None
        )
        if queue is None:
            raise Raise.error(
                f"Dialog queue not properly initialized: {type(queue)}",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue


class PicConverter(LoggingComponentMixin, StatusClientMixin):
    """Runtime processor for converting screenshots.

    Handles configuration loading and screenshot conversion. This class is
    intended to be used as a component of Disco2MainDialog, not standalone.

    Configuration is loaded from EDMC config API. The actual conversion
    processing will be done in a separate worker thread (Phase 4).

    Communication with ScreenshotProcessor happens via Queue for loose coupling.
    """

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, app: "App", dialog_queue: Queue | DiscoMessageQueue) -> None:
        """Initialize the PicConverter.

        ### Arguments:
        * app: App - Reference to the main App object for logging.
        * dialog_queue: Queue - Communication queue from ScreenshotProcessor.
        """
        # Attach logger
        self.attach_logger(server=app.logging_server, name=self._c_name)

        # Attach status client to Dispatcher output input queue.
        # Fallback to local queue for isolated unit-test contexts without Dispatcher.
        try:
            self.attach_status_queue(queue=app.dispatcher.output_dispatcher.input_queue)
        except RuntimeError:
            self.attach_status_queue(queue=DiscoMessageQueue())

        # Store dialog queue for communication (loose coupling - no direct ScreenshotProcessor dependency)
        self._set_data(
            key=_IntKeys.DIALOG_QUEUE,
            value=dialog_queue,
            set_default_type=(
                Queue if isinstance(dialog_queue, Queue) else DiscoMessageQueue
            ),
        )

        # Initialize configuration with defaults (will be loaded via load_config)
        self._set_data(key=_IntKeys.SRC_DIR, value="", set_default_type=str)
        self._set_data(key=_IntKeys.DST_DIR, value="", set_default_type=str)
        self._set_data(key=_IntKeys.MOVE, value=False, set_default_type=bool)
        self._set_data(key=_IntKeys.CONVERT, value=False, set_default_type=bool)
        self._set_data(key=_IntKeys.TYPE, value="jpg", set_default_type=str)

        # Initialize worker thread control
        self._set_data(key=_IntKeys.WORKER_RUNNING, value=False, set_default_type=bool)
        self._set_data(
            key=_IntKeys.WORKER_THREAD,
            value=None,
            set_default_type=Optional[threading.Thread],
        )

        # Frame reference (will be set when create_frame is called)
        # Note: Type will be set when frame is created (forward reference issue)
        self._set_data(
            key=_IntKeys.FRAME_REF,
            value=None,
        )

        self.logger.message_info = "PicConverter initialized"

    # #[PUBLIC METHODS]####################################################################
    def create_frame(self, parent: tk.Widget) -> "PicConverterFrame":
        """Create GUI frame for runtime display.

        ### Arguments:
        * parent: tk.Widget - Parent widget for the frame.

        ### Returns:
        PicConverterFrame - The created frame instance.
        """
        frame = PicConverterFrame(parent=parent, pic_converter=self)
        # Store reference for future updates (now we can use real type)
        self._set_data(
            key=_IntKeys.FRAME_REF, value=frame, set_default_type=PicConverterFrame
        )
        return frame

    def load_config(self) -> None:
        """Load configuration from EDMC config API.

        Should be called after __init__ to populate settings from saved config.
        """
        from config import config

        self.src_dir = config.get_str("disco2.screenshot.src_dir") or ""
        self.dst_dir = config.get_str("disco2.screenshot.dst_dir") or ""
        self.move = config.get_bool("disco2.screenshot.move", default=False)
        self.convert = config.get_bool("disco2.screenshot.convert", default=False)
        self.type = config.get_str("disco2.screenshot.type") or "jpg"

        self.logger.message_debug = (
            f"Config loaded: src={self.src_dir}, dst={self.dst_dir}, "
            f"move={self.move}, convert={self.convert}, type={self.type}"
        )

        # Start worker thread
        self._start_worker()

    def reload_config(self) -> None:
        """Reload configuration and refresh GUI if frame exists.

        Should be called when configuration changes (e.g., from prefs_changed).
        """
        # Reload configuration
        self.load_config()

        # Refresh frame if it exists
        frame = self._get_data(key=_IntKeys.FRAME_REF, default_value=None)
        if frame is not None:
            frame.refresh_buttons()
            self.logger.message_debug = "Frame buttons refreshed after config reload"

    def stop(self) -> None:
        """Stop the worker thread gracefully.

        Sets the running flag to False and waits for the thread to finish.
        Should be called during plugin shutdown.
        """
        if not self._get_data(key=_IntKeys.WORKER_RUNNING, default_value=False):
            self.logger.message_debug = "Worker thread not running, nothing to stop"
            return

        self.logger.message_info = "Stopping worker thread..."

        # Signal thread to stop
        self._set_data(key=_IntKeys.WORKER_RUNNING, value=False)

        # Wait for thread to finish
        worker: Optional[threading.Thread] = self._get_data(
            key=_IntKeys.WORKER_THREAD, default_value=None
        )
        if worker and worker.is_alive():
            worker.join(timeout=2.0)  # Wait max 2 seconds

            if worker.is_alive():
                self.logger.message_warning = (
                    "Worker thread did not stop within timeout"
                )
            else:
                self.logger.message_info = "Worker thread stopped successfully"

    # #[PROTECTED METHODS]#################################################################
    def _add_status_entry(
        self, message: str, result_file_path: Optional[str] = None
    ) -> None:
        """Add status entry to GUI frame (if exists).

        ### Arguments:
        * message: str - Status message to display in frame.
        * result_file_path: Optional[str] - Path to result file for "view" button.
        """
        frame = self._get_data(key=_IntKeys.FRAME_REF, default_value=None)
        if frame is not None:
            frame.add_status_entry(message, result_file_path)

    def _process_screenshot(self, data: Dict[str, Any]) -> None:
        """Process screenshot conversion based on configuration.

        ### Arguments:
        * data: Dict[str, Any] - Screenshot data from ScreenshotProcessor containing
          _PCKeys: TIMESTAMP, FILENAME, WIDTH, HEIGHT, SYSTEM, BODY.
        """
        # Extract data
        filename = data.get(_PCKeys.FILENAME, "unknown.bmp")
        timestamp = data.get(_PCKeys.TIMESTAMP, "")
        system = data.get(_PCKeys.SYSTEM, "")
        body = data.get(_PCKeys.BODY, "")

        # Validate directories
        src_dir = self.src_dir
        dst_dir = self.dst_dir

        if not os.path.isdir(src_dir):
            self._add_status_entry(f"❌ {filename}: Source directory not found")
            self.logger.message_error = f"Source directory does not exist: {src_dir}"
            return

        if not os.path.isdir(dst_dir):
            self._add_status_entry(f"❌ {filename}: Destination directory not found")
            self.logger.message_error = (
                f"Destination directory does not exist: {dst_dir}"
            )
            return

        # Check flags
        move_flag = self.move
        convert_flag = self.convert

        if not move_flag and not convert_flag:
            self._add_status_entry(f"⏭️ {filename}: Skipped (no action configured)")
            return

        # Build source path
        src_path = Path(src_dir) / filename

        if not src_path.exists():
            self._add_status_entry(f"❌ {filename}: File not found in source")
            self.logger.message_error = f"Source file not found: {src_path}"
            return

        # Generate new filename
        # Format: "{TIMESTAMP} {name}.{ext}"
        name = f"{system} {body}" if body else system
        name = name.strip()  # Remove extra spaces

        # Determine extension
        if convert_flag:
            ext = self.type  # jpg/png/webp/tiff
        else:
            ext = "bmp"  # Keep original format

        new_filename = f"{timestamp} {name}.{ext}"
        dst_path = Path(dst_dir) / new_filename

        # Handle duplicate filenames
        if dst_path.exists():
            counter = 1
            while counter < 100:  # Safety limit
                new_filename = f"{timestamp} {name} ({counter:02d}).{ext}"
                dst_path = Path(dst_dir) / new_filename
                if not dst_path.exists():
                    break
                counter += 1

            if dst_path.exists():
                # Still exists after 99 attempts - unlikely but possible
                self._add_status_entry(f"❌ {filename}: Too many duplicates (limit 99)")
                self.logger.message_error = (
                    f"Too many duplicate files for: {timestamp} {name}.{ext}"
                )
                return

        try:
            if convert_flag:
                # Conversion with PIL
                self._add_status_entry(f"🔄 {filename}: Converting to {ext.upper()}...")

                with Image.open(src_path) as img:
                    # Convert to RGB if saving as JPEG (no alpha channel)
                    if ext.lower() in ["jpg", "jpeg"]:
                        if img.mode in ("RGBA", "LA", "P"):
                            rgb_img = Image.new("RGB", img.size, (255, 255, 255))
                            if img.mode == "P":
                                img = img.convert("RGBA")
                            rgb_img.paste(
                                img,
                                mask=img.split()[-1] if img.mode == "RGBA" else None,
                            )
                            img = rgb_img

                    # Save converted image
                    img.save(dst_path)

                self._add_status_entry(
                    f"✅ {filename}: Converted to {new_filename}",
                    result_file_path=str(dst_path),
                )
                self.logger.message_info = f"Converted: {filename} -> {new_filename}"
                self.send_status_message(f"Screenshot converted: {new_filename}")

                # Remove source if move flag is set
                if move_flag:
                    src_path.unlink()
                    self.logger.message_debug = f"Removed source file: {src_path}"

            else:
                # Move only (no conversion)
                self._add_status_entry(f"📦 {filename}: Moving to {new_filename}...")

                shutil.move(str(src_path), str(dst_path))

                self._add_status_entry(
                    f"✅ {filename}: Moved to {new_filename}",
                    result_file_path=str(dst_path),
                )
                self.logger.message_info = f"Moved: {filename} -> {new_filename}"
                self.send_status_message(f"Screenshot moved: {new_filename}")
        except Exception as exc:
            self._add_status_entry(
                f"❌ {filename}: Error - {exc.__class__.__name__}: {exc}"
            )
            self.logger.message_error = (
                f"Error processing {filename}: {exc.__class__.__name__}: {exc}"
            )

    def _start_worker(self) -> None:
        """Start the worker thread for processing screenshot conversion queue."""
        # Check if worker is already running
        if self._get_data(key=_IntKeys.WORKER_RUNNING, default_value=False):
            self.logger.message_warning = "Worker thread already running"
            return

        # Set running flag
        self._set_data(key=_IntKeys.WORKER_RUNNING, value=True)

        # Create and start worker thread
        worker = threading.Thread(
            target=self._worker_thread, name="PicConverter-Worker", daemon=True
        )
        self._set_data(key=_IntKeys.WORKER_THREAD, value=worker)
        worker.start()

        self.logger.message_info = "Worker thread started"

    def _worker_thread(self) -> None:
        """Worker thread for processing screenshot conversion requests.

        Reads from dialog_queue in a loop with 0.5s timeout. When a Dict is
        received, processes the screenshot conversion request.
        """
        self.logger.message_info = "Worker thread running"

        while self._get_data(key=_IntKeys.WORKER_RUNNING, default_value=False):
            try:
                # Try to get data from queue with timeout
                data: Dict[str, Any] = self.__dialog_queue.get(timeout=0.5)

                # Log received data
                self.logger.message_info = f"Received screenshot data: {data}"

                # Process screenshot conversion
                self._process_screenshot(data)

            except queue.Empty:
                # Timeout - no data available, continue loop
                continue
            except Exception as exc:
                # Log any unexpected errors
                self.logger.message_error = (
                    f"Error in worker thread: {exc.__class__.__name__}: {exc}"
                )

        self.logger.message_info = "Worker thread stopped"

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def convert(self) -> bool:
        """Get convert flag (True = enabled, False = disabled).

        ### Returns:
        bool - Convert flag value.

        ### Raises:
        * RuntimeError: Convert flag not properly initialized.
        """
        obj = self._get_data(key=_IntKeys.CONVERT, default_value=False)
        if obj is None:
            raise Raise.error(
                "Convert flag not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return obj

    @convert.setter
    def convert(self, value: bool) -> None:
        """Set convert flag."""
        self._set_data(key=_IntKeys.CONVERT, value=value)

    @property
    def dst_dir(self) -> str:
        """Get destination directory path.

        ### Returns:
        str - Destination directory path.

        ### Raises:
        * RuntimeError: Destination directory not properly initialized.
        """
        obj = self._get_data(key=_IntKeys.DST_DIR, default_value="")
        if obj is None:
            raise Raise.error(
                "Destination directory not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return obj

    @dst_dir.setter
    def dst_dir(self, value: str) -> None:
        """Set destination directory path."""
        self._set_data(key=_IntKeys.DST_DIR, value=value)

    @property
    def move(self) -> bool:
        """Get move flag (True = move, False = copy).

        ### Returns:
        bool - Move flag value.

        ### Raises:
        * RuntimeError: Move flag not properly initialized.
        """
        obj = self._get_data(key=_IntKeys.MOVE, default_value=False)
        if obj is None:
            raise Raise.error(
                "Move flag not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return obj

    @move.setter
    def move(self, value: bool) -> None:
        """Set move flag."""
        self._set_data(key=_IntKeys.MOVE, value=value)

    @property
    def src_dir(self) -> str:
        """Get source directory path.

        ### Returns:
        str - Source directory path.

        ### Raises:
        * RuntimeError: Source directory not properly initialized.
        """
        obj = self._get_data(key=_IntKeys.SRC_DIR, default_value="")
        if obj is None:
            raise Raise.error(
                "Source directory not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return obj

    @src_dir.setter
    def src_dir(self, value: str) -> None:
        """Set source directory path."""
        self._set_data(key=_IntKeys.SRC_DIR, value=value)

    @property
    def type(self) -> str:
        """Get selected conversion type.

        ### Returns:
        str - Conversion type (jpg/png/tiff).

        ### Raises:
        * RuntimeError: Conversion type not properly initialized.
        """
        obj = self._get_data(key=_IntKeys.TYPE, default_value="jpg")
        if obj is None:
            raise Raise.error(
                "Conversion type not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return obj

    @type.setter
    def type(self, value: str) -> None:
        """Set selected conversion type."""
        if value not in ["jpg", "png", "tiff"]:
            raise Raise.error(
                f'Invalid conversion type: {value}. Must be "jpg", "png", or "tiff".',
                ValueError,
                self._c_name,
                currentframe(),
            )
        self._set_data(key=_IntKeys.TYPE, value=value)

    # #[PRIVATE PROPERTIES]################################################################
    @property
    def __dialog_queue(self) -> Queue:
        """Get the dialog communication queue.

        ### Returns:
        Queue - The dialog communication queue from ScreenshotProcessor.

        ### Raises:
        * RuntimeError: Dialog queue not properly initialized.
        """
        queue = self._get_data(key=_IntKeys.DIALOG_QUEUE, default_value=None)
        if queue is None:
            raise Raise.error(
                "Dialog queue not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue


class PicConverterFrame(ModuleFrameMixin, ttk.Frame, TkBase, BData):
    """GUI frame for PicConverter runtime display.

    Displays runtime status and controls for the screenshot conversion
    process. This frame is intended to be embedded in TabbedForm within
    the main plugin dialog.

    The frame maintains reference to its parent PicConverter instance
    for accessing configuration and status information.
    """

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, parent: tk.Widget, pic_converter: PicConverter) -> None:
        """Initialize the PicConverter display frame.

        ### Arguments:
        * parent: tk.Widget - Parent widget (typically TabbedForm).
        * pic_converter: PicConverter - Parent PicConverter instance.
        """
        # Initialize ttk.Frame
        ttk.Frame.__init__(self, parent)

        # Configure frame with padding for groove border
        self.configure(padding=2)

        # Store reference to PicConverter
        self._set_data(
            key=_IntKeys.PIC_CONVERTER_REF,
            value=pic_converter,
            set_default_type=PicConverter,
        )

        # Create UI
        self.__setup_ui()

    # #[PUBLIC METHODS]####################################################################
    def add_status_entry(
        self, message: str, result_file_path: Optional[str] = None
    ) -> None:
        """Add status entry frame at the top of scrolled area.

        Creates a GROOVE bordered frame with status message. New entries
        appear at the top (reverse chronological order). If result_file_path
        is provided, adds a button to open the file in system viewer.

        ### Arguments:
        * message: str - Status message to display.
        * result_file_path: Optional[str] - Path to result file for "view" button.
        """
        scrolled: Optional[VerticalScrolledTkFrame] = self._get_data(
            key=_IntKeys.SCROLLED_FRAME
        )
        if scrolled is None:
            raise Raise.error(
                "Scrolled frame not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )

        first_entry: Optional[ttk.Frame] = self._get_data(key=_IntKeys.FIRST_ENTRY)

        # Create entry frame with GROOVE border
        entry_frame = ttk.Frame(
            scrolled.interior, borderwidth=1, relief=tk.GROOVE, padding=2
        )

        # Content frame for label and optional button (using grid for better control)
        content_frame = ttk.Frame(entry_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)

        # Configure grid columns
        content_frame.columnconfigure(0, weight=1)  # Label column - expandable
        content_frame.columnconfigure(1, weight=0)  # Button column - fixed

        # Status label (left side, expandable, will be truncated if needed)
        label = ttk.Label(
            content_frame,
            text=message,
            justify=tk.LEFT,
            anchor=tk.W,
        )
        label.grid(row=0, column=0, sticky=tk.W, padx=(2, 2), pady=1)

        # Optional view button (right side) if result file provided
        if result_file_path:
            view_button = tk.Button(
                content_frame,
                text="🔍",
                command=lambda: self._open_image(result_file_path),
                padx=1,
                pady=0,
                bd=1,
                relief=tk.RAISED,
            )
            view_button.grid(row=0, column=1, sticky=tk.E, padx=(2, 2), pady=1)
            CreateToolTip(view_button, "View image in default viewer")

        # Pack at top (before first entry) or normally if first
        if first_entry is None:
            entry_frame.pack(fill=tk.X, padx=2, pady=0, anchor=tk.NW)
        else:
            entry_frame.pack(
                before=first_entry, fill=tk.X, padx=2, pady=0, anchor=tk.NW
            )

        # Update first entry reference
        self._set_data(
            key=_IntKeys.FIRST_ENTRY, value=entry_frame, set_default_type=ttk.Frame
        )

    def refresh_buttons(self) -> None:
        """Refresh directory buttons state and text.

        Should be called when configuration changes to update button states
        and displayed paths.
        """
        # Get current directories from PicConverter
        converter = self.pic_converter
        src_dir = converter.src_dir
        dst_dir = converter.dst_dir

        # Check if directories exist
        src_exists = os.path.isdir(src_dir) if src_dir else False
        dst_exists = os.path.isdir(dst_dir) if dst_dir else False

        # Get button references
        src_button = self._get_data(key=_IntKeys.SRC_BUTTON, default_value=None)
        dst_button = self._get_data(key=_IntKeys.DST_BUTTON, default_value=None)

        # Update source button
        if src_button is not None:
            src_button.configure(
                text=f"📁 Source: {src_dir if src_dir else '(not set)'}",
                command=lambda: self._open_directory(src_dir),
                state=tk.NORMAL if src_exists else tk.DISABLED,
            )

        # Update destination button
        if dst_button is not None:
            dst_button.configure(
                text=f"📁 Destination: {dst_dir if dst_dir else '(not set)'}",
                command=lambda: self._open_directory(dst_dir),
                state=tk.NORMAL if dst_exists else tk.DISABLED,
            )

    # #[PRIVATE METHODS]###################################################################
    def __setup_ui(self) -> None:
        """Create the user interface.

        Creates two rows:
        - Row 0: Directory browser buttons (source and destination)
        - Row 1: Status/controls placeholder
        """
        inner_frame = self._create_inner_frame()

        # Configure grid for inner frame (2 rows)
        inner_frame.columnconfigure(0, weight=1)
        inner_frame.columnconfigure(1, weight=1)
        inner_frame.rowconfigure(0, weight=0)  # Buttons row - no expansion
        inner_frame.rowconfigure(1, weight=1)  # Content row - expand

        # === ROW 0: Directory browser buttons ===

        # Get directories from PicConverter
        converter = self.pic_converter
        src_dir = converter.src_dir
        dst_dir = converter.dst_dir

        # Check if directories exist
        src_exists = os.path.isdir(src_dir) if src_dir else False
        dst_exists = os.path.isdir(dst_dir) if dst_dir else False

        # Source directory button
        src_button = ttk.Button(
            inner_frame,
            text=f"📁 Source: {src_dir if src_dir else '(not set)'}",
            command=lambda: self._open_directory(src_dir),
            state=tk.NORMAL if src_exists else tk.DISABLED,
        )
        src_button.grid(row=0, column=0, sticky=tk.EW, padx=5, pady=5)
        CreateToolTip(src_button, "Open source directory in file browser")
        self._set_data(
            key=_IntKeys.SRC_BUTTON, value=src_button, set_default_type=ttk.Button
        )

        # Destination directory button
        dst_button = ttk.Button(
            inner_frame,
            text=f"📁 Destination: {dst_dir if dst_dir else '(not set)'}",
            command=lambda: self._open_directory(dst_dir),
            state=tk.NORMAL if dst_exists else tk.DISABLED,
        )
        dst_button.grid(row=0, column=1, sticky=tk.EW, padx=5, pady=5)
        self._set_data(
            key=_IntKeys.DST_BUTTON, value=dst_button, set_default_type=ttk.Button
        )
        CreateToolTip(dst_button, "Open destination directory in file browser")

        # === ROW 1: Scrolled content area ===

        # Create VerticalScrolledTkFrame
        scrolled_frame = VerticalScrolledTkFrame(inner_frame)
        scrolled_frame.grid(
            row=1, column=0, columnspan=2, sticky=tk.NSEW, padx=5, pady=5
        )
        self._set_data(
            key=_IntKeys.SCROLLED_FRAME,
            value=scrolled_frame,
            set_default_type=VerticalScrolledTkFrame,
        )

        # Initialize first entry tracker for reverse order
        self._set_data(key=_IntKeys.FIRST_ENTRY, value=None)

    # #[PROTECTED METHODS]#################################################################
    def _open_directory(self, directory: str) -> None:
        """Open directory in system file browser.

        ### Arguments:
        * directory: str - Directory path to open.
        """
        if not directory or not os.path.isdir(directory):
            return

        try:
            if sys.platform == "win32":
                # Windows
                os.startfile(directory)
            elif sys.platform == "darwin":
                # macOS
                subprocess.run(["open", directory], check=False)
            else:
                # Linux and others
                subprocess.run(["xdg-open", directory], check=False)
        except Exception as exc:
            # Silently ignore errors (directory might be inaccessible)
            pass

    def _open_image(self, file_path: str) -> None:
        """Open image file in system default viewer.

        ### Arguments:
        * file_path: str - Path to image file to open.
        """
        if not file_path or not os.path.isfile(file_path):
            return

        try:
            if sys.platform == "win32":
                # Windows
                os.startfile(file_path)
            elif sys.platform == "darwin":
                # macOS
                subprocess.run(["open", file_path], check=False)
            else:
                # Linux and others
                subprocess.run(["xdg-open", file_path], check=False)
        except Exception as exc:
            # Silently ignore errors (file might be inaccessible)
            pass

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def pic_converter(self) -> PicConverter:
        """Get the parent PicConverter instance.

        ### Returns:
        PicConverter - The parent PicConverter instance.

        ### Raises:
        * RuntimeError: PicConverter reference not properly initialized.
        """
        obj = self._get_data(key=_IntKeys.PIC_CONVERTER_REF)
        if obj is None:
            raise Raise.error(
                "PicConverter reference not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return obj


# #[EOF]#######################################################################
