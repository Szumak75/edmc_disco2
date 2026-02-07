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


from datetime import datetime, timedelta
from inspect import currentframe
from queue import Queue
import queue
import re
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


class SSC_Keys(object, metaclass=ReadOnlyClass):
    """Disco2 screenshot module settings class."""

    TIMESTAMP: str = "timestamp"
    FILENAME: str = "Filename"
    WIDTH: str = "Width"
    HEIGHT: str = "Height"
    SYSTEM: str = "System"
    BODY: str = "Body"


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

        # create data dict for PicConverter
        data: Dict[str, Any] = {
            SSC_Keys.TIMESTAMP: self.__str_time(journal.get(SSC_Keys.TIMESTAMP, "")),
            SSC_Keys.FILENAME: self.__filename(journal.get(SSC_Keys.FILENAME, "")),
            SSC_Keys.WIDTH: journal.get(SSC_Keys.WIDTH, 0),
            SSC_Keys.HEIGHT: journal.get(SSC_Keys.HEIGHT, 0),
            SSC_Keys.SYSTEM: journal.get(SSC_Keys.SYSTEM, ""),
            SSC_Keys.BODY: journal.get(SSC_Keys.BODY, ""),
        }
        # send data to PicConverter via dialog queue
        self.dialog_queue.put(data)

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
        """
        # create struct_time from timestamp string
        struct_time: time.struct_time = time.strptime(timestamp, "%Y-%m-%dT%H:%M:%SZ")

        # create datetime object from struct_time
        dt_obj: datetime = datetime(*struct_time[:6])
        # conversion local time to game time
        delta: timedelta = datetime(3309, 1, 1, 1, 1, 43) - datetime(
            2023, 1, 1, 2, 1, 43
        )
        # add delta to get game time
        dt_obj2: datetime = dt_obj + delta

        return dt_obj2.strftime("%Y%m%d-%H%M%S")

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

    @property
    def dialog_queue(self) -> Queue:
        """Get the dialog communication queue.

        This queue is used for sending messages from ScreenshotProcessor
        to PicConverter (loose coupling).

        ### Returns:
        Queue - The dialog communication queue.
        """
        queue = self._get_data(key=_Keys.DIALOG_QUEUE, default_value=None)
        if queue is None:
            raise Raise.error(
                f"Dialog queue not properly initialized: {type(queue)}",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue


class PicConverter(LoggingComponentMixin):
    """Runtime processor for converting screenshots.

    Handles configuration loading and screenshot conversion. This class is
    intended to be used as a component of Disco2MainDialog, not standalone.

    Configuration is loaded from EDMC config API. The actual conversion
    processing will be done in a separate worker thread (Phase 4).

    Communication with ScreenshotProcessor happens via Queue for loose coupling.
    """

    def __init__(self, app: "App", dialog_queue: Queue) -> None:
        """Initialize the PicConverter.

        ### Arguments:
        * app: App - Reference to the main App object for logging.
        * dialog_queue: Queue - Communication queue from ScreenshotProcessor.
        """
        # Attach logger
        self.attach_logger(server=app.logging_server, name=self._c_name)

        # Store dialog queue for communication (loose coupling - no direct ScreenshotProcessor dependency)
        self._set_data(
            key=_Keys.DIALOG_QUEUE,
            value=dialog_queue,
            set_default_type=Queue,
        )

        # Initialize configuration with defaults (will be loaded via load_config)
        self._set_data(key=_Keys.SRC_DIR, value="", set_default_type=str)
        self._set_data(key=_Keys.DST_DIR, value="", set_default_type=str)
        self._set_data(key=_Keys.MOVE, value=False, set_default_type=bool)
        self._set_data(key=_Keys.CONVERT, value=False, set_default_type=bool)
        self._set_data(key=_Keys.TYPE, value="jpg", set_default_type=str)

        self.logger.message_info = "PicConverter initialized"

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


# #[EOF]#######################################################################
