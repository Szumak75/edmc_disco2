# -*- coding: utf-8 -*-
"""
starsystem.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-02-07

Purpose: Module for managing star system data and related UI components.
"""

# #[MODULES]###########################################################################
from inspect import currentframe
from queue import Queue
import queue
import threading
import time
import tkinter as tk

from typing import TYPE_CHECKING, Any, Dict, Optional
from tkinter import ttk
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool.data import BData
from disco2.jsktoolbox.basetool.threads import ThBaseObject
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.tktool import TkBase

if TYPE_CHECKING:
    from disco2.core import App


class _Keys(object, metaclass=ReadOnlyClass):
    """Keys for StarSystemProcessor internal storage."""

    EVENT_QUEUE: str = "__event_queue__"
    DIALOG_QUEUE: str = "__dialog_queue__"


class StarSystemProcessor(ThBaseObject, LoggingComponentMixin):
    """Processor for handling star system journal events.

    Background worker thread that processes star system-related journal events
    from the event queue and performs necessary actions based on the events received.
    """

    _thread: Optional[threading.Thread] = None

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, app: "App", queue: Queue) -> None:
        """Initialize the StarSystemProcessor.

        ### Arguments:
        * app: App - Reference to the main App object for accessing
          configuration, logging, and other components.
        * queue: Queue - Queue for handling star system events.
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

        # Note: The actual processing logic will be implemented in the worker thread
        # method, which will be started separately after initialization.
        self._set_data(
            key=_Keys.DIALOG_QUEUE,
            value=Queue(),
            set_default_type=Queue,
        )

    # #[PUBLIC METHODS]####################################################################
    def start(self) -> None:
        """Start the star system processor thread."""
        if self._thread and self._thread.is_alive():
            return

        self.logger.message_info = "Starting Star System Processor"
        self._thread = threading.Thread(
            target=self._run, name="StarSystemProcessorThread", daemon=False
        )
        self._thread.start()

    def stop(self) -> None:
        """Stop the star system processor thread."""
        if self._thread and self._thread.is_alive():
            self.logger.message_info = "Stopping Star System Processor"
            if self._stop_event:
                self._stop_event.set()
            self._thread.join()
            time.sleep(0.2)  # Allow thread to stop

    # #[PROTECTED METHODS]#################################################################
    def _process_entry(self, cmdr: str, journal: Dict[str, Any]) -> None:
        """Process a single journal entry.

        ### Arguments:
        * cmdr: str - Commander name associated with the journal entry.
        * journal: Dict[str, Any] - Journal event data to process.
        """
        # Placeholder for actual processing logic
        self.logger.message_info = (
            f"Processing star system event for commander {cmdr} with data: {journal}"
        )

    def _run(self) -> None:
        """Worker thread method for processing star system events.

        Processes events from the event queue and performs necessary actions
        based on the star system-related events received.
        """
        while not self.stopped:
            try:
                cmdr, journal = self.__event_dispatch_queue.get(timeout=0.2)
            except queue.Empty:
                continue
            self._process_entry(cmdr, journal)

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
            key=_Keys.DIALOG_QUEUE, default_value=None
        )
        if queue is None:
            raise Raise.error(
                f"Dialog queue not properly initialized: {type(queue)}",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue

    # #[PRIVATE PROPERTIES]################################################################
    @property
    def __event_dispatch_queue(self) -> Queue:
        """Get event dispatch queue.

        ### Returns:
        Queue - The event operation queue.

        ### Raises:
        * RuntimeError: If event dispatch queue is not initialized.
        """
        queue: Optional[Queue] = self._get_data(key=_Keys.EVENT_QUEUE)
        if queue is None:
            raise Raise.error(
                "Event dispatch queue not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue


class _SSGuiKeys(object, metaclass=ReadOnlyClass):
    """Keys for StarSystemGui internal storage."""

    DIALOG_QUEUE: str = "__dialog_queue__"
    WORKER_RUNNING: str = "__worker_running__"
    WORKER_THREAD: str = "__worker_thread__"
    FRAME_REF: str = "__frame_ref__"


class StarSystemGui(LoggingComponentMixin):
    """Runtime GUI manager for star system data display.

    Handles GUI frame creation and worker thread management for displaying
    star system information. This class is intended to be used as a component
    of Disco2MainDialog, not standalone.

    Communication with StarSystemProcessor happens via Queue for loose coupling.

    Note: LoggingComponentMixin already inherits from BData, so we don't need
    to inherit from BData explicitly.
    """

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, app: "App", dialog_queue: Queue) -> None:
        """Initialize the StarSystemGui.

        ### Arguments:
        * app: App - Reference to the main App object for logging.
        * dialog_queue: Queue - Communication queue from StarSystemProcessor.
        """
        # Attach logger
        self.attach_logger(server=app.logging_server, name=self._c_name)

        # Store dialog queue for communication (loose coupling)
        self._set_data(
            key=_SSGuiKeys.DIALOG_QUEUE,
            value=dialog_queue,
            set_default_type=Queue,
        )

        # Initialize worker thread control
        self._set_data(
            key=_SSGuiKeys.WORKER_RUNNING, value=False, set_default_type=bool
        )
        self._set_data(
            key=_SSGuiKeys.WORKER_THREAD,
            value=None,
            set_default_type=Optional[threading.Thread],
        )

        # Frame reference (will be set when create_frame is called)
        self._set_data(
            key=_SSGuiKeys.FRAME_REF,
            value=None,
        )

    # #[PUBLIC METHODS]####################################################################
    def create_frame(self, parent: tk.Widget) -> "StarSystemFrame":
        """Create GUI frame for star system display.

        ### Arguments:
        * parent: tk.Widget - Parent widget for the frame.

        ### Returns:
        StarSystemFrame - The created frame instance.
        """
        frame: "StarSystemFrame" = StarSystemFrame(parent=parent, gui=self)
        # Store reference for future updates
        self._set_data(
            key=_SSGuiKeys.FRAME_REF, value=frame, set_default_type=StarSystemFrame
        )
        return frame


class StarSystemFrame(ttk.Frame, TkBase, BData):
    """GUI frame for star system data display.

    Displays star system information and related data. This frame is
    intended to be embedded in TabbedForm within the main plugin dialog.

    The frame maintains reference to its parent StarSystemGui instance
    for bidirectional communication.
    """

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, parent: tk.Widget, gui: StarSystemGui) -> None:
        """Initialize the StarSystemFrame.

        ### Arguments:
        * parent: tk.Widget - Parent widget.
        * gui: StarSystemGui - Parent StarSystemGui instance.
        """
        # Initialize the ttk.Frame
        ttk.Frame.__init__(self, parent)

        # Store reference to parent GUI manager
        self._set_data(
            key="__gui_ref__",
            value=gui,
            set_default_type=StarSystemGui,
        )

        # Configure frame appearance
        self.configure(padding=2)

        # Create UI components (placeholder)
        self._create_ui()

    # #[PROTECTED METHODS]#################################################################
    def _create_ui(self) -> None:
        """Create UI components.

        Placeholder method - UI implementation pending.
        """
        # Create inner frame with groove border
        inner_frame = tk.Frame(
            self,
            relief=tk.GROOVE,
            borderwidth=2,
        )
        inner_frame.grid(row=0, column=0, sticky=tk.NSEW, padx=0, pady=0)

        # Configure grid for main frame
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        # Configure grid for inner frame (2 rows)
        inner_frame.columnconfigure(0, weight=1)
        inner_frame.rowconfigure(0, weight=1)

        # Placeholder label
        label: tk.Label = tk.Label(
            inner_frame,
            text="Star System Display - Implementation Pending",
            font=("TkDefaultFont", 10),
        )
        label.pack(expand=True)


# #[EOF]#######################################################################
