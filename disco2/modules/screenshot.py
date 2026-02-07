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
from typing import TYPE_CHECKING, Any, Dict, Optional, Tuple
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool.threads import ThBaseObject
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin
from disco2.jsktoolbox.raisetool import Raise

if TYPE_CHECKING:
    from disco2.core import App


class _Keys(object, metaclass=ReadOnlyClass):
    """Disco2 database keys class."""

    EVENT_QUEUE: str = "__event_queue__"
    DIALOG_QUEUE: str = "__dialog_queue__"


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


# #[EOF]#######################################################################
