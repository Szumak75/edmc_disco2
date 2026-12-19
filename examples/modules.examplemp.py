# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-03-11

Purpose: Template module — GUI module WITH a separate ExampleProcessor class.

Demonstrates the three-class pattern for adding a new GUI tab module to the
Disco2 plugin when the Processor performs meaningful work (e.g. message format
transformation, non-trivial filtering, or adaptation between message types and
internal data structures). If the Processor would only forward messages without
transformation, prefer the two-class pattern in modules.example.py.

Communication flow:
    Dispatcher ──► ExampleProcessor.input_queue ──► ExampleProcessor._run()
                                                              │
                                                     process_message()   ← transformation here
                                                              │
                                                     ExampleGui.input_queue ──► ExampleGui._run()
                                                                                       │
                                                                                process_message()
                                                                                       │
                                                                               ExampleFrame (Tkinter)

    ExampleGui ──► (DB query) ──► Dispatcher.input_dispatcher.input_queue
               ◄── DbResponseMessage via temporary reply_queue ───────────

# ── MESSAGE CLASSES ─────────────────────────────────────────────────────────
# TODO: Define module-specific DiscoMessage subclasses in:
#       disco2/comm/messages.py
#
# Typical types needed:
#   class ExampleRawMessage(DiscoMessage):
#       # Raw journal event as received from Dispatcher.
#       ...
#
#   class ExampleProcessedData(dict):  # or a dedicated DTO
#       # Transformed payload produced by ExampleProcessor.
#       ...
#
# Export them via disco2/comm/__init__.py (__all__ + _EXPORT_MAP).
# ────────────────────────────────────────────────────────────────────────────

# ── INTEGRATION CHECKLIST ────────────────────────────────────────────────────
#
# 1. disco2/core.py  — class Disco2 (_Keys + __init__ + properties + stop)
#
#    In TYPE_CHECKING block:
#        from disco2.modules import ExampleProcessor
#
#    class _Keys(object, metaclass=ReadOnlyClass):
#        ExampleP: str = "__example_processor__"   # add this key
#
#    In Disco2.__init__():
#        from disco2.modules import ExampleProcessor
#        example_processor = ExampleProcessor(app)
#        self._set_data(key=_Keys.ExampleP, value=example_processor,
#                       set_default_type=ExampleProcessor)
#        dispatcher.register_gui_queue(example_processor.input_queue)
#
#    Start the processor thread:
#        self._example_processor.start()
#
#    Pass dialog_queue to Disco2MainDialog:
#        example_processor=example_processor
#
#    New property:
#        @property
#        def _example_processor(self) -> "ExampleProcessor":
#            p: Optional[ExampleProcessor] = self._get_data(_Keys.ExampleP)
#            if p is None:
#                raise Raise.error("Example processor not initialized",
#                                  RuntimeError, self._c_name, currentframe())
#            return p
#
#    In _main_dialog property — extend Disco2MainDialog call:
#        example_processor: "ExampleProcessor" = self._example_processor
#        dialog = Disco2MainDialog(
#            ...
#            example_processor=example_processor,
#        )
#
#    In stop():
#        self._example_processor.stop()
#        time.sleep(0.2)
#
# 2. disco2/dialogs.py  — class Disco2MainDialog
#
#    TYPE_CHECKING imports:
#        from disco2.modules import ExampleProcessor, ExampleGui, ExampleFrame
#
#    class _Keys(object, metaclass=ReadOnlyClass):
#        EXAMPLE_GUI: str = "__example_gui__"      # add this key
#
#    In Disco2MainDialog.__init__() signature:
#        example_processor: "ExampleProcessor",
#
#    In body of __init__():
#        if app and example_processor:
#            from disco2.modules import ExampleGui
#            example_gui = ExampleGui(app, example_processor.dialog_queue)
#            example_gui.start_worker()
#            self._set_data(key=_Keys.EXAMPLE_GUI, value=example_gui,
#                           set_default_type=ExampleGui)
#
#    In stop/close logic:
#        example_gui = self._get_data(key=_Keys.EXAMPLE_GUI, default_value=None)
#        if example_gui:
#            example_gui.stop()
#
#    In __create_tabs():
#        example_gui = self._get_data(key=_Keys.EXAMPLE_GUI, default_value=None)
#        if example_gui:
#            example_frame = example_gui.create_frame(parent=self.__tabbed_form)
#            self.__tabbed_form.add_tab(example_frame, text="Example")
#
# 3. disco2/modules/__init__.py
#
#    In TYPE_CHECKING block:
#        from .examplemp import ExampleProcessor as ExampleProcessor
#        from .examplemp import ExampleGui as ExampleGui
#        from .examplemp import ExampleFrame as ExampleFrame
#
#    In __all__:
#        "ExampleProcessor",
#        "ExampleGui",
#        "ExampleFrame",
#
#    In _EXPORT_MAP:
#        "ExampleProcessor": ("examplemp", "ExampleProcessor"),
#        "ExampleGui":       ("examplemp", "ExampleGui"),
#        "ExampleFrame":     ("examplemp", "ExampleFrame"),
#
#    (Replace "examplemp" with the real module filename without .py suffix)
# ────────────────────────────────────────────────────────────────────────────
"""

# #[MODULES]###########################################################################
import threading
import tkinter as tk

from inspect import currentframe
from queue import Empty
from tkinter import ttk
from typing import TYPE_CHECKING, Optional

from disco2.comm import DiscoMessage, MessageConsumerMixin
from disco2.comm.mixins import QueryableMixin
from disco2.comm.queuetool_adapter import DiscoMessageQueue
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData, ThBaseObject
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.tktool import TkBase

if TYPE_CHECKING:
    from disco2.core import App

# #[CLASSES]###########################################################################


class _ProcKeys(object, metaclass=ReadOnlyClass):
    """Internal BData storage keys for ExampleProcessor."""

    DIALOG_QUEUE: str = "__dialog_queue__"


class _GuiKeys(object, metaclass=ReadOnlyClass):
    """Internal BData storage keys for ExampleGui."""

    FRAME_REF: str = "__frame_ref__"
    WORKER_RUNNING: str = "__worker_running__"
    WORKER_THREAD: str = "__worker_thread__"


class _FrameKeys(object, metaclass=ReadOnlyClass):
    """Internal BData storage keys for ExampleFrame."""

    GUI_REF: str = "__gui_ref__"


class ExampleProcessor(ThBaseObject, LoggingComponentMixin, MessageConsumerMixin):
    """Dispatcher-facing processor thread for the Example module.

    Justified when the processor performs meaningful work between the
    Dispatcher broadcast and the GUI worker, such as:
    - Converting raw DiscoMessage payloads to an internal data structure
    - Filtering or aggregating multiple events before forwarding
    - Adapting between message protocol versions

    If the only operation is self.dialog_queue.put(msg), remove this class
    and use the two-class pattern from modules.example.py instead.

    Lifecycle managed by Disco2 (core.py):
        processor = ExampleProcessor(app)
        dispatcher.register_gui_queue(processor.input_queue)
        processor.start()   # at startup
        processor.stop()    # at shutdown
        # dialog_queue passed to ExampleGui via Disco2MainDialog
    """

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, app: "App", queue: Optional[DiscoMessageQueue] = None) -> None:
        """Initialize the ExampleProcessor.

        ### Arguments:
        * app: App - Application instance providing logger and debug flag.
        * queue: Optional[DiscoMessageQueue] - Input queue. If None, a new
          DiscoMessageQueue is created
          by MessageConsumerMixin._init_consumer().
        """
        self.attach_logger(server=app.logging_server, name=self._c_name)

        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._debug: bool = bool(app.debug)

        # MessageConsumerMixin: sets self.input_queue = queue (or new queue)
        self._init_consumer(queue)

        # Separate output queue consumed by ExampleGui
        self._set_data(
            key=_ProcKeys.DIALOG_QUEUE,
            value=DiscoMessageQueue(),
            set_default_type=DiscoMessageQueue,
        )

    # #[PUBLIC METHODS]####################################################################
    def process_message(self, msg: DiscoMessage) -> None:
        """Transform an incoming message and forward to the dialog queue.

        Implement the actual transformation here. The result placed on
        dialog_queue is consumed by ExampleGui.process_message().

        ### Arguments:
        * msg: DiscoMessage - Raw message from the Dispatcher broadcast queue.
        """
        # TODO: add isinstance checks and transformation logic, e.g.:
        # if isinstance(msg, ExampleRawMessage):
        #     processed = self.__transform(msg)   # domain-specific conversion
        #     self.dialog_queue.put(processed)
        # else:
        #     self.logger.message_warning = f"Unexpected message type: {type(msg)}"
        self.logger.message_debug = (
            f"ExampleProcessor: unhandled message type {type(msg)}"
        )

    def start(self) -> None:
        """Start the processor thread.

        Safe to call only once; subsequent calls are no-ops while alive.
        """
        if self._thread and self._thread.is_alive():
            return

        if self._stop_event:
            self._stop_event.clear()
        self._thread = threading.Thread(
            target=self._run,
            name="ExampleProcessor-Thread",
            daemon=False,
        )
        self._thread.start()
        self.logger.message_info = "ExampleProcessor started"

    def stop(self) -> None:
        """Signal the processor thread to stop and wait for it to finish."""
        if not (self._thread and self._thread.is_alive()):
            return

        self.logger.message_info = "Stopping ExampleProcessor"
        if self._stop_event:
            self._stop_event.set()
        self._thread.join()
        self.logger.message_info = "ExampleProcessor stopped"

    # #[PROTECTED METHODS]#################################################################
    def _run(self) -> None:
        """Processor thread main loop.

        Drains input_queue with a short timeout to remain responsive to the
        stop event. Delegates each message to process_message().
        """
        self.logger.message_info = "ExampleProcessor thread running"

        while not self.stopped:
            try:
                msg = self.input_queue.get(timeout=0.2)
                if isinstance(msg, DiscoMessage):
                    self.process_message(msg)
            except Empty:
                continue

        self.logger.message_info = "ExampleProcessor thread stopped"

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def dialog_queue(self) -> DiscoMessageQueue:
        """Output queue consumed by ExampleGui.

        Passed to ExampleGui.__init__ via Disco2MainDialog.

        ### Returns:
        DiscoMessageQueue - The dialog queue instance.

        ### Raises:
        * RuntimeError: If the dialog queue is not properly initialized.
        """
        q: Optional[DiscoMessageQueue] = self._get_data(
            key=_ProcKeys.DIALOG_QUEUE, default_value=None
        )
        if q is None:
            raise Raise.error(
                "ExampleProcessor dialog_queue not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return q


# #[EOF-ExampleProcessor]##############################################################


class ExampleGui(LoggingComponentMixin, MessageConsumerMixin, QueryableMixin):
    """GUI manager for the Example tab (Processor variant).

    Receives transformed data from ExampleProcessor.dialog_queue instead of
    raw Dispatcher broadcast messages. All further processing and Tkinter
    updates happen here.

    QueryableMixin enables synchronous DB round-trips via a temporary
    reply queue (send DbQueryMessage → wait for DbResponseMessage).

    Lifecycle managed by Disco2MainDialog:
        gui = ExampleGui(app, processor.dialog_queue)
        gui.start_worker()
        gui.stop()
        frame = gui.create_frame(parent)
    """

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, app: "App", dialog_queue: DiscoMessageQueue) -> None:
        """Initialize the ExampleGui.

        ### Arguments:
        * app: App - Application instance providing logger and dispatcher.
        * dialog_queue: DiscoMessageQueue - Output queue of ExampleProcessor.
          Messages
          arriving here are already transformed/filtered by the processor.
        """
        self.attach_logger(server=app.logging_server, name=self._c_name)

        # MessageConsumerMixin: sets self.input_queue = dialog_queue
        self._init_consumer(dialog_queue)

        # QueryableMixin (via MessageProducerMixin): enables self.query_database()
        self._init_producer(app.dispatcher.input_dispatcher.input_queue)

        self._set_data(key=_GuiKeys.WORKER_RUNNING, value=False, set_default_type=bool)
        self._set_data(
            key=_GuiKeys.WORKER_THREAD,
            value=None,
            set_default_type=Optional[threading.Thread],
        )
        self._set_data(key=_GuiKeys.FRAME_REF, value=None)

    # #[PUBLIC METHODS]####################################################################
    def create_frame(self, parent: tk.Widget) -> "ExampleFrame":
        """Create and return the ExampleFrame to embed in TabbedForm.

        ### Arguments:
        * parent: tk.Widget - Parent container (TabbedForm or similar).

        ### Returns:
        ExampleFrame - The Tkinter frame instance for this tab.
        """
        frame = ExampleFrame(parent=parent, gui=self)
        self._set_data(
            key=_GuiKeys.FRAME_REF,
            value=frame,
            set_default_type=ExampleFrame,
        )
        return frame

    def process_message(self, msg: object) -> None:
        """Handle transformed data arriving from ExampleProcessor.

        The type of msg here matches whatever ExampleProcessor places on
        dialog_queue — it need not be a DiscoMessage subclass.

        ### Arguments:
        * msg: object - Processed payload from ExampleProcessor.
        """
        # TODO: handle the specific processed data type, e.g.:
        # if isinstance(msg, ExampleProcessedData):
        #     self.__update_frame(msg)
        self.logger.message_debug = f"ExampleGui: unhandled payload type {type(msg)}"

    def start_worker(self) -> None:
        """Start the background worker thread.

        Safe to call only once. Subsequent calls are ignored with a warning.
        """
        if self._get_data(key=_GuiKeys.WORKER_RUNNING, default_value=False):
            self.logger.message_warning = "ExampleGui worker already running"
            return

        self._set_data(key=_GuiKeys.WORKER_RUNNING, value=True)
        worker = threading.Thread(
            target=self._run,
            name="ExampleGui-Worker",
            daemon=True,
        )
        self._set_data(key=_GuiKeys.WORKER_THREAD, value=worker)
        worker.start()
        self.logger.message_info = "ExampleGui worker started"

    def stop(self) -> None:
        """Stop the worker thread and wait for it to finish.

        Called by Disco2MainDialog during plugin shutdown.
        """
        if not self._get_data(key=_GuiKeys.WORKER_RUNNING, default_value=False):
            return

        self._set_data(key=_GuiKeys.WORKER_RUNNING, value=False)
        worker: Optional[threading.Thread] = self._get_data(
            key=_GuiKeys.WORKER_THREAD, default_value=None
        )
        if worker and worker.is_alive():
            worker.join(timeout=2.0)
            if worker.is_alive():
                self.logger.message_warning = "ExampleGui worker did not stop in time"

        self.logger.message_info = "ExampleGui worker stopped"

    # #[PROTECTED METHODS]#################################################################
    def _run(self) -> None:
        """Worker thread main loop.

        Drains input_queue with a short timeout so the running-flag check
        remains responsive. Delegates each item to process_message().
        """
        self.logger.message_info = "ExampleGui worker thread running"

        while self._get_data(key=_GuiKeys.WORKER_RUNNING, default_value=False):
            try:
                msg = self.input_queue.get(timeout=0.5)
                self.process_message(msg)
            except Empty:
                continue

        self.logger.message_info = "ExampleGui worker thread stopped"

    # #[PRIVATE METHODS]###################################################################
    def __frame(self) -> Optional["ExampleFrame"]:
        """Return stored ExampleFrame reference, or None if not yet created."""
        return self._get_data(key=_GuiKeys.FRAME_REF, default_value=None)


# #[EOF-ExampleGui]####################################################################


class ExampleFrame(ttk.Frame, TkBase, BData):
    """Tkinter frame for the Example tab (Processor variant).

    Created by ExampleGui.create_frame() and embedded in TabbedForm.
    Holds a back-reference to its owning ExampleGui so that widget
    event handlers can invoke business-logic methods on the manager.

    This implementation creates an empty frame only.
    Business-logic widgets are to be defined per concrete module.
    """

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, parent: tk.Widget, gui: "ExampleGui") -> None:
        """Initialize the ExampleFrame.

        ### Arguments:
        * parent: tk.Widget - Parent container provided by TabbedForm.
        * gui: ExampleGui - Owning GUI manager for business-logic callbacks.
        """
        ttk.Frame.__init__(self, parent)

        self._set_data(
            key=_FrameKeys.GUI_REF,
            value=gui,
            set_default_type=ExampleGui,
        )

        # TODO: build tab UI widgets here
        # All widget event handlers should delegate to self.__gui() methods.

    # #[PRIVATE METHODS]###################################################################
    def __gui(self) -> "ExampleGui":
        """Return the owning ExampleGui manager.

        ### Returns:
        ExampleGui - The parent GUI manager instance.

        ### Raises:
        * RuntimeError: If GUI reference is not set.
        """
        ref: Optional["ExampleGui"] = self._get_data(
            key=_FrameKeys.GUI_REF, default_value=None
        )
        if ref is None:
            raise Raise.error(
                "ExampleFrame has no ExampleGui reference",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return ref


# #[EOF]###############################################################################
