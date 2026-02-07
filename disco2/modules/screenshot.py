# -*- coding: utf-8 -*-
"""
screenshot.py
Author : Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 7.02.2026, 10:48:44

Purpose: Screenshot event processing module.
"""

# Event examples:
# { "timestamp":"2026-01-31T11:48:16Z",
# "event":"Screenshot",
# "Filename":"\\ED_Pictures\\Screenshot_0000.bmp",
# "Width":1920,
# "Height":1080,
# "System":"Synuefe CX-Z b46-2",
# "Body":"Caleson City",
# "Latitude":-2.525547,
# "Longitude":-51.486774,
# "Heading":0 }
#
# { "timestamp":"2025-09-26T20:34:57Z",
# "event":"Screenshot",
# "Filename":"\\ED_Pictures\\Screenshot_0000.bmp",
# "Width":1920,
# "Height":1080,
# "System":"Synuefe AB-N c23-1",
# "Body":"Synuefe AB-N c23-1 5 a",
# "Latitude":-61.164551,
# "Longitude":86.136353,
# "Heading":318,
# "Altitude":453.280304 }
#
# { "timestamp":"2025-11-23T15:46:06Z",
# "event":"Screenshot",
# "Filename":"\\ED_Pictures\\Screenshot_0000.bmp",
# "Width":1920,
# "Height":1080,
# "System":"Synuefe CX-Z b46-2",
# "Body":"Synuefe CX-Z b46-2 1" }


from inspect import currentframe
from queue import Queue
import queue
import threading
import time
import tkinter as tk
from tkinter import filedialog
from typing import TYPE_CHECKING, Any, Dict, List, Optional, Tuple, Union
from tkinter import ttk
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool.data import BData
from disco2.jsktoolbox.basetool.threads import ThBaseObject
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin
from disco2.jsktoolbox.raisetool import Raise
import myNotebook as nb
from theme import theme

if TYPE_CHECKING:
    from disco2.core import App


class _Keys(object, metaclass=ReadOnlyClass):
    """Disco2 screenshot module keys class."""

    EVENT_QUEUE: str = "__event_queue__"
    DIALOG_QUEUE: str = "__dialog_queue__"

    # PicConverter keys
    SRC_DIR: str = "__src_dir__"
    DST_DIR: str = "__dst_dir__"
    MOVE: str = "__move__"
    CONVERT: str = "__convert__"
    TYPE: str = "__type__"


class ScreenshotProcessor(ThBaseObject, LoggingComponentMixin):
    """Processor for handling Screenshot journal events."""

    _thread: Optional[threading.Thread] = None

    def __init__(self, app: "App", queue: Queue) -> None:
        """Initialize the ScreenshotProcessor.

        ### Arguments:
        * app: App - Reference to the main App object for accessing
          configuration, logging, and other components.
        * queue: Queue - Queue for handling screenshot events.
        """
        # Attach logger
        self.attach_logger(server=app.logging_server, name=self._c_name)

        self._stop_event = threading.Event()
        self._thread = None
        self._debug = False
        if app.debug:
            self._debug = True

        # Store the event queue in the processor's data storage for access in the worker thread
        self._set_data(
            key=_Keys.EVENT_QUEUE,
            value=queue,
            set_default_type=Queue,
        )

        # Note: The actual processing logic will be implemented in the worker thread method, which will be started separately after initialization.
        self._set_data(
            key=_Keys.DIALOG_QUEUE,
            value=Queue(),
            set_default_type=Queue,
        )

    def start(self) -> None:
        """Start the screenshot processor thread."""
        if self._thread and self._thread.is_alive():
            return

        self.logger.message_info = "Starting Screenshot Processor"
        self._thread = threading.Thread(
            target=self._run, name="ScreenshotProcessorThread", daemon=False
        )
        self._thread.start()

    def stop(self) -> None:
        """Stop the screenshot processor thread."""
        if self._thread and self._thread.is_alive():
            self.logger.message_info = "Stopping Screenshot Processor"
            if self._stop_event:
                self._stop_event.set()
            self._thread.join()
            time.sleep(0.2)  # Allow thread to stop

    def _run(self) -> None:
        """Run loop for background worker thread.

        Continuously processes queued journal events until the thread
        is stopped via the stopped flag (inherited from ThBaseObject).

        The method blocks on queue.get() with a 0.2 second timeout,
        allowing periodic checks of the stopped flag for clean shutdown.

        This method should not be called directly - it's invoked by
        threading.Thread.start() when the worker thread is started.
        """
        while not self.stopped:
            try:
                cmdr, journal = self.__event_dispatch_queue.get(timeout=0.2)
            except queue.Empty:
                continue
            self._process_entry(cmdr, journal)

    def _process_entry(self, cmdr: str, journal: Dict[str, Any]) -> None:
        """Process a single journal entry.

        ### Arguments:
        * cmdr: str - Commander name associated with the journal entry.
        * journal: Dict[str, Any] - Journal event data to process.
        """
        # Placeholder for actual processing logic
        self.logger.message_info = (
            f"Processing screenshot event for commander {cmdr} with data: {journal}"
        )

    @property
    def __event_dispatch_queue(self) -> Queue:
        """Get event dispatch queue.

        ### Returns:
        Queue - The event operation queue.
        """
        queue: Optional[Queue] = self._get_data(key=_Keys.EVENT_QUEUE)
        if not queue or not isinstance(queue, Queue):
            raise Raise.error(
                "Event dispatch queue not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue

    @__event_dispatch_queue.setter
    def __event_dispatch_queue(self, value: Queue) -> None:
        """Set event dispatch queue.

        ### Arguments:
        * value: Queue - The event operation queue.
        """
        if not value or not isinstance(value, Queue):
            raise Raise.error(
                f"Invalid event dispatch queue: '{value}: type {type(value)}'",
                ValueError,
                self._c_name,
                currentframe(),
            )

        self._set_data(
            key=_Keys.EVENT_QUEUE,
            value=value,
        )


class PicConverter(LoggingComponentMixin):
    """Processor for converting screenshots to PNG format.

    Handles configuration and conversion of Elite Dangerous screenshots
    from BMP to various formats (JPG, PNG, TIFF).
    """

    def __init__(self, app: "App") -> None:
        """Initialize the PicConverter.

        ### Arguments:
        * app: App - Reference to the main App object for accessing
          configuration, logging, and other components.
        """
        # Attach logger
        self.attach_logger(server=app.logging_server, name=self._c_name)

        # Initialize configuration with defaults
        self._set_data(key=_Keys.SRC_DIR, value="", set_default_type=str)
        self._set_data(key=_Keys.DST_DIR, value="", set_default_type=str)
        self._set_data(key=_Keys.MOVE, value=False, set_default_type=bool)
        self._set_data(key=_Keys.CONVERT, value=False, set_default_type=bool)
        self._set_data(key=_Keys.TYPE, value="jpg", set_default_type=str)

    @property
    def src_dir(self) -> str:
        """Get source directory path."""
        out = self._get_data(key=_Keys.SRC_DIR, default_value="")
        if not isinstance(out, str):
            raise Raise.error(
                f"Invalid type for src_dir: expected str, got {type(out)}",
                TypeError,
                self._c_name,
                currentframe(),
            )
        return out

    @src_dir.setter
    def src_dir(self, value: str) -> None:
        """Set source directory path."""
        self._set_data(key=_Keys.SRC_DIR, value=value)

    @property
    def dst_dir(self) -> str:
        """Get destination directory path."""
        out = self._get_data(key=_Keys.DST_DIR, default_value="")
        if not isinstance(out, str):
            raise Raise.error(
                f"Invalid type for dst_dir: expected str, got {type(out)}",
                TypeError,
                self._c_name,
                currentframe(),
            )
        return out

    @dst_dir.setter
    def dst_dir(self, value: str) -> None:
        """Set destination directory path."""
        self._set_data(key=_Keys.DST_DIR, value=value)

    @property
    def move(self) -> bool:
        """Get move flag (True = move, False = copy)."""
        out = self._get_data(key=_Keys.MOVE, default_value=False)
        if not isinstance(out, bool):
            raise Raise.error(
                f"Invalid type for move: expected bool, got {type(out)}",
                TypeError,
                self._c_name,
                currentframe(),
            )
        return out

    @move.setter
    def move(self, value: bool) -> None:
        """Set move flag."""
        self._set_data(key=_Keys.MOVE, value=value)

    @property
    def convert(self) -> bool:
        """Get convert flag (True = enabled, False = disabled)."""
        out = self._get_data(key=_Keys.CONVERT, default_value=False)
        if not isinstance(out, bool):
            raise Raise.error(
                f"Invalid type for convert: expected bool, got {type(out)}",
                TypeError,
                self._c_name,
                currentframe(),
            )
        return out

    @convert.setter
    def convert(self, value: bool) -> None:
        """Set convert flag."""
        self._set_data(key=_Keys.CONVERT, value=value)

    @property
    def type(self) -> str:
        """Get selected conversion type."""
        out = self._get_data(key=_Keys.TYPE, default_value="jpg")
        if not isinstance(out, str):
            raise Raise.error(
                f"Invalid type for type: expected str, got {type(out)}",
                TypeError,
                self._c_name,
                currentframe(),
            )
        return out

    @type.setter
    def type(self, value: str) -> None:
        """Set selected conversion type."""
        if value not in ["jpg", "png", "tiff"]:
            raise Raise.error(
                f"Invalid conversion type: {value}. Must be 'jpg', 'png', or 'tiff'.",
                ValueError,
                self._c_name,
                currentframe(),
            )
        self._set_data(key=_Keys.TYPE, value=value)

    def create_config_panel(self, parent: ttk.Notebook) -> nb.Frame:
        """Create configuration panel for plugin preferences.

        ### Arguments:
        * parent: ttk.Notebook - Parent notebook widget (TabbedForm or nb.Notebook).

        ### Returns:
        nb.Frame - Configured panel with all settings widgets (ttk.Frame subclass).
        """
        frame = nb.Frame(parent)

        # Configure grid weights
        frame.columnconfigure(1, weight=1)

        # Source directory
        row = 0
        nb.Label(frame, text="Source Directory:").grid(
            row=row, column=0, sticky=tk.W, padx=5, pady=5
        )

        src_entry = tk.Entry(frame)
        src_entry.insert(0, self.src_dir)
        src_entry.grid(row=row, column=1, sticky=tk.EW, padx=5, pady=5)

        src_button = tk.Button(
            frame,
            text="Browse...",
            command=lambda: self._browse_directory(
                src_entry, "Select Source Directory"
            ),
        )
        src_button.grid(row=row, column=2, padx=5, pady=5)

        # Destination directory
        row += 1
        nb.Label(frame, text="Destination Directory:").grid(
            row=row, column=0, sticky=tk.W, padx=5, pady=5
        )

        dst_entry = tk.Entry(frame)
        dst_entry.insert(0, self.dst_dir)
        dst_entry.grid(row=row, column=1, sticky=tk.EW, padx=5, pady=5)

        dst_button = tk.Button(
            frame,
            text="Browse...",
            command=lambda: self._browse_directory(
                dst_entry, "Select Destination Directory"
            ),
        )
        dst_button.grid(row=row, column=2, padx=5, pady=5)

        # Move checkbox
        row += 1
        move_var = tk.BooleanVar(value=self.move)
        move_check = nb.Checkbutton(
            frame,
            text="Move files (instead of copy)",
            variable=move_var,
            command=lambda: setattr(self, "move", move_var.get()),
        )
        move_check.grid(row=row, column=0, columnspan=3, sticky=tk.W, padx=5, pady=5)

        # Convert checkbox
        row += 1
        convert_var = tk.BooleanVar(value=self.convert)
        convert_check = nb.Checkbutton(
            frame,
            text="Enable screenshot conversion",
            variable=convert_var,
            command=lambda: setattr(self, "convert", convert_var.get()),
        )
        convert_check.grid(row=row, column=0, columnspan=3, sticky=tk.W, padx=5, pady=5)

        # Conversion type (radio buttons)
        row += 1
        nb.Label(frame, text="Conversion Type:").grid(
            row=row, column=0, sticky=tk.W, padx=5, pady=5
        )

        # Type radio buttons frame (ttk.Frame for nested frame inside nb.Frame)
        type_frame = ttk.Frame(frame)
        type_frame.grid(row=row, column=1, columnspan=2, sticky=tk.W, padx=5, pady=5)

        type_var = tk.StringVar(value=self.type)

        available_types = ["jpg", "png", "tiff"]
        for idx, file_type in enumerate(available_types):
            radio = nb.Radiobutton(
                type_frame,
                text=file_type.upper(),
                variable=type_var,
                value=file_type,
                command=lambda: setattr(self, "type", type_var.get()),
            )
            radio.pack(side=tk.LEFT, padx=10)

        # Store references for saving
        self._set_data(key="__src_entry__", value=src_entry, set_default_type=tk.Entry)
        self._set_data(key="__dst_entry__", value=dst_entry, set_default_type=tk.Entry)
        self._set_data(
            key="__move_var__", value=move_var, set_default_type=tk.BooleanVar
        )
        self._set_data(
            key="__convert_var__", value=convert_var, set_default_type=tk.BooleanVar
        )
        self._set_data(
            key="__type_var__", value=type_var, set_default_type=tk.StringVar
        )

        # Apply theme
        theme.update(frame)

        return frame

    def _browse_directory(self, entry: tk.Entry, title: str) -> None:
        """Open directory selection dialog.

        ### Arguments:
        * entry: tk.Entry - Entry widget to update with selected path.
        * title: str - Dialog title.
        """
        initial_dir = entry.get() or "/"
        directory = filedialog.askdirectory(title=title, initialdir=initial_dir)

        if directory:
            entry.delete(0, tk.END)
            entry.insert(0, directory)
            # Update internal state
            if "Source" in title:
                self.src_dir = directory
            else:
                self.dst_dir = directory

    def save_config(self) -> None:
        """Save configuration from UI widgets to internal state.

        Should be called when preferences dialog is closed.
        """
        # Get widgets
        src_entry: Optional[tk.Entry] = self._get_data(key="__src_entry__")
        dst_entry: Optional[tk.Entry] = self._get_data(key="__dst_entry__")
        move_var: Optional[tk.BooleanVar] = self._get_data(key="__move_var__")
        convert_var: Optional[tk.BooleanVar] = self._get_data(key="__convert_var__")
        type_var: Optional[tk.StringVar] = self._get_data(key="__type_var__")

        if src_entry:
            self.src_dir = src_entry.get()
        if dst_entry:
            self.dst_dir = dst_entry.get()
        if move_var:
            self.move = move_var.get()
        if convert_var:
            self.convert = convert_var.get()
        if type_var:
            self.type = type_var.get()

        self.logger.message_info = (
            f"Config saved: src={self.src_dir}, dst={self.dst_dir}, "
            f"move={self.move}, convert={self.convert}, type={self.type}"
        )


# #[EOF]#######################################################################
