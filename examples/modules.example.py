# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-03-11

Purpose: Template module — GUI module without a separate Processor class.

Demonstrates the standard pattern for adding a new GUI tab module to the
Disco2 plugin. ExampleGui registers its input queue directly with the
Dispatcher broadcast list (no Processor intermediary).

Communication flow:
    Dispatcher ──► ExampleGui.input_queue ──► ExampleGui._run()
                                                     │
                                               process_message()
                                                     │
                                              ExampleFrame (Tkinter)

    ExampleGui ──► (DB query) ──► Dispatcher.input_dispatcher.input_queue
                ◄── DbResponseMessage via temporary reply_queue ──────────

# ── MESSAGE CLASSES ─────────────────────────────────────────────────────────
# TODO: Define module-specific DiscoMessage subclasses in:
#       disco2/comm/messages.py
#
# Typical types needed:
#   class ExampleEventMessage(DiscoMessage):
#       ...
#
# Export them via disco2/comm/__init__.py (__all__ + _EXPORT_MAP).
# ────────────────────────────────────────────────────────────────────────────

# ── INTEGRATION CHECKLIST ────────────────────────────────────────────────────
#
# 1. disco2/core.py  — class Disco2 (_Keys + __init__ + property + stop)
#
#    class _Keys(object, metaclass=ReadOnlyClass):
#        ExampleQ: str = "__example_queue__"     # add this key
#
#    In Disco2.__init__():
#        example_queue = DiscoMessageQueue()
#        self._set_data(key=_Keys.ExampleQ, value=example_queue,
#                       set_default_type=DiscoMessageQueue)
#        dispatcher.register_gui_queue(example_queue)
#        # Pass to Disco2MainDialog:
#        # example_queue=example_queue
#
#    New property:
#        @property
#        def _example_queue(self) -> DiscoMessageQueue:
#            q: Optional[DiscoMessageQueue] = self._get_data(_Keys.ExampleQ)
#            if q is None:
#                raise Raise.error("Example queue not initialized",
#                                  RuntimeError, self._c_name, currentframe())
#            return q
#
#    In _main_dialog property — extend Disco2MainDialog call:
#        example_queue: DiscoMessageQueue = self._example_queue
#        dialog = Disco2MainDialog(
#            ...
#            example_queue=example_queue,
#        )
#
#    No start()/stop() needed — ExampleGui manages its own thread.
#
# 2. disco2/dialogs.py  — class Disco2MainDialog
#
#    TYPE_CHECKING imports:
#        from disco2.modules import ExampleGui, ExampleFrame
#
#    class _Keys(object, metaclass=ReadOnlyClass):
#        EXAMPLE_GUI: str = "__example_gui__"    # add this key
#
#    In Disco2MainDialog.__init__() signature:
#        example_queue: DiscoMessageQueue,
#
#    In body of __init__():
#        if app and example_queue is not None:
#            from disco2.modules import ExampleGui
#            example_gui = ExampleGui(app, example_queue)
#            example_gui.start_worker()
#            self._set_data(key=_Keys.EXAMPLE_GUI, value=example_gui,
#                           set_default_type=ExampleGui)
#
#    In stop/close logic:
#        example_gui = self._get_data(key=_Keys.EXAMPLE_GUI, default_value=None)
#        if example_gui:
#            example_gui.stop()
#
#    In __create_tabs() (or wherever tabs are built):
#        example_gui = self._get_data(key=_Keys.EXAMPLE_GUI, default_value=None)
#        if example_gui:
#            example_frame = example_gui.create_frame(parent=self.__tabbed_form)
#            self.__tabbed_form.add_tab(example_frame, text="Example")
#
# 3. disco2/modules/__init__.py
#
#    In TYPE_CHECKING block:
#        from .example import ExampleGui as ExampleGui
#        from .example import ExampleFrame as ExampleFrame
#
#    In __all__:
#        "ExampleGui",
#        "ExampleFrame",
#
#    In _EXPORT_MAP:
#        "ExampleGui":   ("example", "ExampleGui"),
#        "ExampleFrame": ("example", "ExampleFrame"),
#
#    (Replace "example" with the real module filename without .py suffix)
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
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.tktool import TkBase

if TYPE_CHECKING:
    from disco2.core import App

# #[CLASSES]###########################################################################


class _GuiKeys(object, metaclass=ReadOnlyClass):
    """Internal BData storage keys for ExampleGui."""

    FRAME_REF: str = "__frame_ref__"
    WORKER_RUNNING: str = "__worker_running__"
    WORKER_THREAD: str = "__worker_thread__"


class _FrameKeys(object, metaclass=ReadOnlyClass):
    """Internal BData storage keys for ExampleFrame."""

    GUI_REF: str = "__gui_ref__"


class ExampleGui(LoggingComponentMixin, MessageConsumerMixin, QueryableMixin):
    """GUI manager for the Example tab.

    Owns the worker thread that consumes messages from the Dispatcher
    broadcast queue and updates ExampleFrame accordingly.

    QueryableMixin enables synchronous DB round-trips via a temporary
    reply queue (send DbQueryMessage → wait for DbResponseMessage).

    Lifecycle managed by Disco2MainDialog:
        gui = ExampleGui(app, example_queue)
        gui.start_worker()   # called once after construction
        gui.stop()           # called on plugin shutdown
        frame = gui.create_frame(parent)  # called when tab is built
    """

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, app: "App", queue: DiscoMessageQueue) -> None:
        """Initialize the ExampleGui.

        ### Arguments:
        * app: App - Application instance providing logger and dispatcher.
        * queue: DiscoMessageQueue - Broadcast queue pre-created in core.py
          and registered
          with Dispatcher. Messages arrive here from the Dispatcher broadcast
          list without a Processor intermediary.
        """
        self.attach_logger(server=app.logging_server, name=self._c_name)

        # MessageConsumerMixin: sets self.input_queue = queue
        self._init_consumer(queue)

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

    def process_message(self, msg: DiscoMessage) -> None:
        """Dispatch an incoming message to the appropriate handler.

        Called from the worker thread (_run). Override message type checks
        to match the DiscoMessage subclasses relevant to this module.

        ### Arguments:
        * msg: DiscoMessage - Message received from the Dispatcher broadcast queue.
        """
        # TODO: add isinstance checks for module-specific message types, e.g.:
        # if isinstance(msg, ExampleEventMessage):
        #     self.__handle_example_event(msg)
        self.logger.message_debug = f"Unhandled message type in ExampleGui: {type(msg)}"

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
        remains responsive. Delegates each message to process_message().
        """
        self.logger.message_info = "ExampleGui worker thread running"

        while self._get_data(key=_GuiKeys.WORKER_RUNNING, default_value=False):
            try:
                msg = self.input_queue.get(timeout=0.5)
                if isinstance(msg, DiscoMessage):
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
    """Tkinter frame for the Example tab.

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
