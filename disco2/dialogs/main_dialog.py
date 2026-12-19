# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-03-14

Purpose: Main application dialog window for the Disco2 plugin.

Implements lazy window initialization to prevent interference with EDMC's
main window positioning. Receives status and info messages from processors
and displays them in the status bar and rotating label.
"""

import time
from inspect import currentframe
from queue import Empty
from typing import Optional, TYPE_CHECKING
import threading
import tkinter as tk

from disco2 import __plugin_name__, __version_string__
from disco2.data import Configuration
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.tktool import TkBase, StatusBarTkFrame
from disco2.widgets import RotatingMultiLabel, TabbedForm
from disco2.comm.messages import StatusMessage, InfoMessage
from disco2.comm.queuetool_adapter import DiscoMessageQueue
from disco2.jsktoolbox.queuetool import MessageQueue
from disco2.dialogs.form_container import FormContainer

if TYPE_CHECKING:
    from disco2.modules import (
        ScreenshotProcessor,
        StarSystemGui,
        VesselGui,
        VesselProcessor,
        CapiDiagnosticProcessor,
    )
    from disco2.core import App

from disco2.keys import DialogKeys


class Disco2MainDialog(tk.Toplevel, TkBase, LoggingComponentMixin):
    """Main dialog for the Disco2 plugin.

    Receives status messages from StatusProcessor and displays them in status bar.
    """

    # #[CONSTANTS]#########################################################################
    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for Disco2MainDialog BData storage."""

        APP: str = "__app__"
        CONFIGURATION: str = "__configuration__"
        GEOMETRY_INITIALIZED: str = "__geometry_initialized__"
        INFO_MSG_QUEUE: str = "__info_msg_queue__"
        INFO_MSG_STOP: str = "__info_msg_stop__"
        INFO_MSG_THREAD: str = "__info_msg_thread__"
        MAXSIZE_SET: str = "__maxsize_set__"
        ROT_LABEL: str = "__rotating_label__"
        SCREENSHOT_TAB: str = "__screenshot_tab__"
        SYSTEM_SEARCH_GUI: str = "__system_search_gui__"
        SYSTEM_SEARCH_TAB: str = "__system_search_tab__"
        STAR_SYSTEM_TAB: str = "__star_system_tab__"
        STARSYSTEM_GUI: str = "__starsystem_gui__"
        STATUS_BAR: str = "__status_bar__"
        STATUS_MSG_QUEUE: str = "__status_msg_queue__"
        STATUS_STOP: str = "__status_stop__"
        STATUS_THREAD: str = "__status_thread__"
        TAB_FORM: str = "__tab_form__"
        VESSEL_GUI: str = "__vessel_gui__"
        VESSEL_TAB: str = "__vessel_tab__"
        COMMANDER_GUI: str = "__commander_gui__"
        COMMANDER_TAB: str = "__commander_tab__"
        FLEET_CARRIER_GUI: str = "__fleet_carrier_gui__"
        FLEET_CARRIER_TAB: str = "__fleet_carrier_tab__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(
        self,
        master: Optional[tk.Widget],
        app: "App",
        screenshot_processor: "ScreenshotProcessor",
        starsystem_queue: MessageQueue,
        system_search_queue: MessageQueue,
        vessel_processor: Optional["VesselProcessor"],
        capi_processor: Optional["CapiDiagnosticProcessor"],
        configuration: "Configuration",
    ) -> None:
        """Initialize the main dialog.

        Creates a hidden window that can be shown later with show() method.

        ### Arguments:
        * master: Optional[tk.Widget] - Parent widget.
        * app: App - Application instance for logging.
        * screenshot_processor: ScreenshotProcessor - Screenshot processor (for accessing dialog_queue).
        * starsystem_queue: MessageQueue - Queue registered with Dispatcher for star system events.
        * system_search_queue: MessageQueue - Queue receiving current-location updates.
        * vessel_processor: Optional[VesselProcessor] - Vessel processor providing dialog queue.
        * configuration: Configuration - Configuration instance for storing window geometry.
        """
        super().__init__(master=master)

        self._set_data(key=self.__Keys.APP, value=app, set_default_type=object)
        self.attach_logger(server=app.logging_server, name=self._c_name)

        self._set_data(
            key=self.__Keys.CONFIGURATION,
            value=configuration,
            set_default_type=Configuration,
        )
        self._set_data(
            key=self.__Keys.GEOMETRY_INITIALIZED,
            value=False,
            set_default_type=bool,
        )

        if app and screenshot_processor:
            from disco2.modules import PicConverter

            pic_converter = PicConverter(app, screenshot_processor.dialog_queue)
            pic_converter.load_config()
            self._set_data(
                key=DialogKeys.PIC_CONVERTER,
                value=pic_converter,
                set_default_type=PicConverter,
            )

        if app and starsystem_queue is not None:
            from disco2.modules import StarSystemGui

            starsystem_gui = StarSystemGui(app, starsystem_queue)
            starsystem_gui.start_worker()
            self._set_data(
                key=self.__Keys.STARSYSTEM_GUI,
                value=starsystem_gui,
                set_default_type=StarSystemGui,
            )

        vessel_gui: Optional["VesselGui"] = None
        if app and vessel_processor is not None:
            from disco2.modules import VesselGui

            vessel_gui = VesselGui(app, vessel_processor.dialog_queue)
            vessel_gui.start_worker()
            self._set_data(
                key=self.__Keys.VESSEL_GUI,
                value=vessel_gui,
                set_default_type=VesselGui,
            )

        if app and capi_processor is not None:
            from disco2.modules import CommanderGui, FleetCarrierGui

            commander_gui = CommanderGui(app, capi_processor.commander_queue)
            commander_gui.start_worker()
            self._set_data(
                key=self.__Keys.COMMANDER_GUI,
                value=commander_gui,
                set_default_type=CommanderGui,
            )

            fleet_carrier_gui = FleetCarrierGui(app, capi_processor.fleet_carrier_queue)
            fleet_carrier_gui.start_worker()
            self._set_data(
                key=self.__Keys.FLEET_CARRIER_GUI,
                value=fleet_carrier_gui,
                set_default_type=FleetCarrierGui,
            )

        if app and system_search_queue is not None:
            from disco2.modules import SystemSearchGui

            system_search_gui = SystemSearchGui(
                app=app,
                input_queue=system_search_queue,
                on_system_selected=self.__open_system_search_result,
                max_jump_range_provider=(
                    lambda: (
                        vessel_gui.vessel_data.max_jump_range
                        if vessel_gui is not None
                        else None
                    )
                ),
            )
            system_search_gui.start_worker()
            self._set_data(
                key=self.__Keys.SYSTEM_SEARCH_GUI,
                value=system_search_gui,
                set_default_type=SystemSearchGui,
            )

        self.__setup_ui()
        self.__start_status_listener()
        self.__start_info_listener()
        self.withdraw()

    # #[PROTECTED PROPERTIES]##############################################################
    @property
    def _star_system_tab(self) -> FormContainer:
        """Get the star system tab widget.

        ### Returns:
        FormContainer - The star system tab widget container.

        ### Raises:
        * RuntimeError: If star_system_tab is None.
        """
        data: Optional[FormContainer] = self._get_data(
            key=self.__Keys.STAR_SYSTEM_TAB, default_value=None
        )
        if data is None:
            raise Raise.error(
                "Main dialog _star_system_tab is None, expected FormContainer.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return data

    # #[PRIVATE PROPERTIES]################################################################
    @property
    def __app(self) -> "App":
        """Get App instance.

        ### Returns:
        App - The application instance.

        ### Raises:
        * RuntimeError: If app is not initialized.
        """
        app = self._get_data(key=self.__Keys.APP)
        if app is None:
            raise Raise.error(
                "App not initialized", RuntimeError, self._c_name, currentframe()
            )
        return app

    @property
    def __info_msg_queue(self) -> MessageQueue:
        """Get info message queue.

        ### Returns:
        MessageQueue - The info message queue.

        ### Raises:
        * RuntimeError: If info message queue is not initialized.
        """
        queue: Optional[MessageQueue] = self._get_data(key=self.__Keys.INFO_MSG_QUEUE)
        if queue is None:
            raise Raise.error(
                "Info message queue not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue

    @property
    def __info_msg_stop_event(self) -> threading.Event:
        """Get info message stop event.

        ### Returns:
        threading.Event - The info message stop event.

        ### Raises:
        * RuntimeError: If info message stop event is not initialized.
        """
        event: Optional[threading.Event] = self._get_data(key=self.__Keys.INFO_MSG_STOP)
        if event is None:
            raise Raise.error(
                "Info message stop event not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return event

    @property
    def __info_msg_thread(self) -> threading.Thread:
        """Get info message worker thread.

        ### Returns:
        threading.Thread - The info message worker thread.

        ### Raises:
        * RuntimeError: If info message worker thread is not initialized.
        """
        thread: Optional[threading.Thread] = self._get_data(
            key=self.__Keys.INFO_MSG_THREAD
        )
        if thread is None:
            raise Raise.error(
                "Info message worker thread not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return thread

    @property
    def __rotating_label(self) -> RotatingMultiLabel:
        """Get the rotating label widget.

        ### Returns:
        RotatingMultiLabel - The rotating label widget.

        ### Raises:
        * RuntimeError: If rotating label is None.
        """
        data: Optional[RotatingMultiLabel] = self._get_data(
            key=self.__Keys.ROT_LABEL, default_value=None
        )
        if data is None:
            raise Raise.error(
                "Main dialog __rotating_label is None, expected RotatingMultiLabel.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return data

    @property
    def __status_bar(self) -> StatusBarTkFrame:
        """Get the status bar widget.

        ### Returns:
        StatusBarTkFrame - The status bar widget.

        ### Raises:
        * RuntimeError: If status_bar is None.
        """
        data: Optional[StatusBarTkFrame] = self._get_data(
            key=self.__Keys.STATUS_BAR, default_value=None
        )
        if data is None:
            raise Raise.error(
                "Main dialog status_bar is None, expected StatusBarTkFrame.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return data

    @property
    def __status_msg_queue(self) -> MessageQueue:
        """Get status message queue.

        ### Returns:
        MessageQueue - The internal status message queue.

        ### Raises:
        * RuntimeError: If status message queue is not initialized.
        """
        queue_obj: Optional[MessageQueue] = self._get_data(
            key=self.__Keys.STATUS_MSG_QUEUE, default_value=None
        )
        if queue_obj is None:
            raise Raise.error(
                "Status message queue not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue_obj

    @property
    def __status_stop_event(self) -> threading.Event:
        """Get status stop event.

        ### Returns:
        threading.Event - The status stop event.

        ### Raises:
        * RuntimeError: If status stop event is not initialized.
        """
        event: Optional[threading.Event] = self._get_data(key=self.__Keys.STATUS_STOP)
        if event is None:
            raise Raise.error(
                "Status stop event not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return event

    @property
    def __tabbed_form(self) -> TabbedForm:
        """Get the tabbed form widget.

        ### Returns:
        TabbedForm - The tabbed form widget.

        ### Raises:
        * RuntimeError: If tabbed_form is None.
        """
        data: Optional[TabbedForm] = self._get_data(
            key=self.__Keys.TAB_FORM, default_value=None
        )
        if data is None:
            raise Raise.error(
                "Main dialog __tabbed_form is None, expected TabbedForm.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return data

    # #[PUBLIC METHODS]####################################################################
    def close(self) -> None:
        """Close the dialog window."""
        self.logger.message_info = "Main dialog closed"

        self._save_geometry()

        pic_converter: Optional[object] = self._get_data(
            key=DialogKeys.PIC_CONVERTER, default_value=None
        )
        if pic_converter:
            pic_converter.stop()  # type: ignore[union-attr]

        starsystem_gui: Optional[object] = self._get_data(
            key=self.__Keys.STARSYSTEM_GUI, default_value=None
        )
        if starsystem_gui:
            starsystem_gui.stop()  # type: ignore[union-attr]

        system_search_gui: Optional[object] = self._get_data(
            key=self.__Keys.SYSTEM_SEARCH_GUI, default_value=None
        )
        if system_search_gui:
            system_search_gui.stop()  # type: ignore[union-attr]

        vessel_gui: Optional[object] = self._get_data(
            key=self.__Keys.VESSEL_GUI, default_value=None
        )
        if vessel_gui:
            vessel_gui.stop()  # type: ignore[union-attr]

        commander_gui: Optional[object] = self._get_data(
            key=self.__Keys.COMMANDER_GUI, default_value=None
        )
        if commander_gui:
            commander_gui.stop()  # type: ignore[union-attr]

        fleet_carrier_gui: Optional[object] = self._get_data(
            key=self.__Keys.FLEET_CARRIER_GUI, default_value=None
        )
        if fleet_carrier_gui:
            fleet_carrier_gui.stop()  # type: ignore[union-attr]

        try:
            self.__info_msg_stop_event.set()
        except RuntimeError:
            pass
        info_thread: threading.Thread = self.__info_msg_thread
        if info_thread and info_thread.is_alive():
            info_thread.join(timeout=1.0)

        try:
            self.__status_stop_event.set()
        except RuntimeError:
            pass

        thread: Optional[threading.Thread] = self._get_data(
            key=self.__Keys.STATUS_THREAD, default_value=None
        )
        if thread and thread.is_alive():
            thread.join(timeout=1.0)

        self.destroy()

    def hide(self) -> None:
        """Hide the dialog window without destroying it."""
        self._save_geometry()
        self.withdraw()
        self.logger.message_info = "Main dialog hidden"

    def send_status_message(self, message: StatusMessage) -> None:
        """Send status message to private status worker queue.

        ### Arguments:
        * message: StatusMessage - The message object to display.
        """
        self.__status_msg_queue.put(message)

    def show(self) -> None:
        """Show the dialog window."""
        maxsize_set: Optional[bool] = self._get_data(
            key=self.__Keys.MAXSIZE_SET, default_value=False
        )
        if not maxsize_set:
            screen_width: int = self.winfo_screenwidth()
            screen_height: int = self.winfo_screenheight()
            self.maxsize(screen_width, screen_height)
            self._set_data(
                key=self.__Keys.MAXSIZE_SET, value=True, set_default_type=bool
            )

            self._restore_geometry()
            self._set_data(
                key=self.__Keys.GEOMETRY_INITIALIZED,
                value=True,
                set_default_type=bool,
            )

        self.deiconify()
        self.lift()
        self.focus_force()
        self.logger.message_info = "Main dialog shown"
        self.send_status_message(StatusMessage("Main dialog opened"))

    # #[PROTECTED METHODS]#################################################################
    def _on_configure(self, event: tk.Event) -> None:
        """Handle window configure event to save geometry.

        ### Arguments:
        * event: tk.Event - Configure event containing window geometry.
        """
        if not self._get_data(
            key=self.__Keys.GEOMETRY_INITIALIZED, default_value=False
        ):
            return
        if self.state() == "withdrawn":
            return
        if self.state() != "normal":
            return

        config = self._get_data(key=self.__Keys.CONFIGURATION, default_value=None)
        if not config:
            return

        config.window_x = self.winfo_x()
        config.window_y = self.winfo_y()
        config.window_width = self.winfo_width()
        config.window_height = self.winfo_height()

    def _restore_geometry(self) -> None:
        """Restore window geometry from configuration."""
        config: Optional[Configuration] = self._get_data(
            key=self.__Keys.CONFIGURATION, default_value=None
        )
        if not config:
            return

        x = config.window_x
        y = config.window_y
        width = config.window_width
        height = config.window_height

        if x is not None and y is not None and width is not None and height is not None:
            self.geometry(f"{width}x{height}+{x}+{y}")
            self.logger.message_debug = (
                f"Restored window geometry: {width}x{height}+{x}+{y}"
            )

    def _save_geometry(self) -> None:
        """Save current window geometry to configuration."""
        config: Optional[Configuration] = self._get_data(
            key=self.__Keys.CONFIGURATION, default_value=None
        )
        if not config:
            return

        config.window_x = self.winfo_x()
        config.window_y = self.winfo_y()
        config.window_width = self.winfo_width()
        config.window_height = self.winfo_height()

        self.logger.message_debug = (
            f"Saved window geometry: {config.window_width}x{config.window_height}"
            f"+{config.window_x}+{config.window_y}"
        )

    # #[PRIVATE METHODS]###################################################################
    def __info_msg_worker(self) -> None:
        """Worker thread for processing info messages."""
        stop_event: threading.Event = self.__info_msg_stop_event
        queue_obj: MessageQueue = self.__info_msg_queue

        self.logger.message_info = "Info message worker started"

        while not stop_event.is_set():
            try:
                msg: InfoMessage = queue_obj.get(timeout=0.5)
                if isinstance(msg, InfoMessage):
                    self.after(
                        0,
                        lambda m=msg: self.__rotating_label.set(
                            m.message,
                            font=m.font,
                            foreground=m.foreground_color,
                            background=m.background_color,
                        ),
                    )
            except Empty:
                pass

        self.logger.message_info = "Info message worker stopped"

    def __open_system_search_result(
        self, system_name: str, system_address: int
    ) -> None:
        """Open a selected database result in the Star System tab.

        ### Arguments:
        * system_name: str - Name shown in the search result.
        * system_address: int - Unique system address.
        """
        gui: Optional["StarSystemGui"] = self._get_data(
            key=self.__Keys.STARSYSTEM_GUI, default_value=None
        )
        if gui is None:
            return
        gui.search_star_system(system_name, system_address=system_address)
        self.__tabbed_form.select_tab(self._star_system_tab.idx)

    def __setup_ui(self) -> None:
        """Set up the user interface components."""
        self.title(f"{__plugin_name__} v{__version_string__}")
        self.minsize(640, 480)
        self.protocol("WM_DELETE_WINDOW", self.hide)
        self.bind("<Configure>", self._on_configure)

        tabbed_form = TabbedForm(self)
        tabbed_form.pack(expand=True, fill=tk.BOTH)
        self._set_data(
            key=self.__Keys.TAB_FORM, value=tabbed_form, set_default_type=TabbedForm
        )

        starsystem_gui = self._get_data(
            key=self.__Keys.STARSYSTEM_GUI, default_value=None
        )
        if starsystem_gui:
            starsystem_frame = starsystem_gui.create_frame(parent=self.__tabbed_form)
            self._set_data(
                key=self.__Keys.STAR_SYSTEM_TAB,
                value=FormContainer(
                    self.__tabbed_form.add_tab("Star System", frame=starsystem_frame)
                ),
                set_default_type=FormContainer,
            )
        else:
            self._set_data(
                key=self.__Keys.STAR_SYSTEM_TAB,
                value=FormContainer(self.__tabbed_form.add_tab("Star System")),
                set_default_type=FormContainer,
            )

        system_search_gui = self._get_data(
            key=self.__Keys.SYSTEM_SEARCH_GUI, default_value=None
        )
        if system_search_gui:
            search_frame = system_search_gui.create_frame(parent=self.__tabbed_form)
            self._set_data(
                key=self.__Keys.SYSTEM_SEARCH_TAB,
                value=FormContainer(
                    self.__tabbed_form.add_tab("System Search", frame=search_frame)
                ),
                set_default_type=FormContainer,
            )

        vessel_gui = self._get_data(key=self.__Keys.VESSEL_GUI, default_value=None)
        if vessel_gui:
            vessel_frame = vessel_gui.create_frame(parent=self.__tabbed_form)
            vessel_container = FormContainer(
                self.__tabbed_form.add_tab(vessel_gui.tab_title, frame=vessel_frame)
            )
            vessel_gui.set_tab_binding(self.__tabbed_form, vessel_container.idx)
            self._set_data(
                key=self.__Keys.VESSEL_TAB,
                value=vessel_container,
                set_default_type=FormContainer,
            )
        else:
            self._set_data(
                key=self.__Keys.VESSEL_TAB,
                value=FormContainer(self.__tabbed_form.add_tab("Vessel")),
                set_default_type=FormContainer,
            )

        commander_gui = self._get_data(
            key=self.__Keys.COMMANDER_GUI, default_value=None
        )
        if commander_gui:
            commander_frame = commander_gui.create_frame(parent=self.__tabbed_form)
            commander_container = FormContainer(
                self.__tabbed_form.add_tab(
                    commander_gui.tab_title, frame=commander_frame
                )
            )
            commander_gui.set_tab_binding(self.__tabbed_form, commander_container.idx)
            self._set_data(
                key=self.__Keys.COMMANDER_TAB,
                value=commander_container,
                set_default_type=FormContainer,
            )

        fleet_carrier_gui = self._get_data(
            key=self.__Keys.FLEET_CARRIER_GUI, default_value=None
        )
        if fleet_carrier_gui:
            fleet_carrier_frame = fleet_carrier_gui.create_frame(
                parent=self.__tabbed_form
            )
            fleet_carrier_container = FormContainer(
                self.__tabbed_form.add_tab(
                    fleet_carrier_gui.tab_title, frame=fleet_carrier_frame
                )
            )
            fleet_carrier_gui.set_tab_binding(
                self.__tabbed_form, fleet_carrier_container.idx
            )
            self._set_data(
                key=self.__Keys.FLEET_CARRIER_TAB,
                value=fleet_carrier_container,
                set_default_type=FormContainer,
            )

        pic_converter = self._get_data(key=DialogKeys.PIC_CONVERTER, default_value=None)
        if pic_converter:
            screenshot_frame = pic_converter.create_frame(parent=self.__tabbed_form)
            self._set_data(
                key=self.__Keys.SCREENSHOT_TAB,
                value=FormContainer(
                    self.__tabbed_form.add_tab(
                        "Screenshot Converter", frame=screenshot_frame
                    )
                ),
                set_default_type=FormContainer,
            )

        rotating = RotatingMultiLabel(
            self,
            capacity=5,
            direction=RotatingMultiLabel.Direction.NEWEST_FIRST,
        )
        rotating.config(relief=tk.GROOVE, borderwidth=2)
        rotating.pack(side=tk.TOP, fill=tk.X, padx=3, pady=3)
        rotating._update_display()
        for i in range(5):
            rotating.set(" ")
        self._set_data(
            key=self.__Keys.ROT_LABEL,
            value=rotating,
            set_default_type=RotatingMultiLabel,
        )

        status_bar = StatusBarTkFrame(self)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        self._set_data(
            key=self.__Keys.STATUS_BAR,
            value=status_bar,
            set_default_type=StatusBarTkFrame,
        )
        self.__status_bar.clear()
        self.__status_bar.set("Ready")
        self.update()

    def __start_info_listener(self) -> None:
        """Initialize and start the info message listener thread."""
        self._set_data(
            key=self.__Keys.INFO_MSG_QUEUE,
            value=DiscoMessageQueue(),
            set_default_type=DiscoMessageQueue,
        )
        self.__app.dispatcher.register_gui_queue(self.__info_msg_queue)

        stop_event = threading.Event()
        self._set_data(
            key=self.__Keys.INFO_MSG_STOP,
            value=stop_event,
            set_default_type=threading.Event,
        )
        thread = threading.Thread(
            target=self.__info_msg_worker, name="InfoMsgWorker", daemon=True
        )
        self._set_data(
            key=self.__Keys.INFO_MSG_THREAD,
            value=thread,
            set_default_type=threading.Thread,
        )
        thread.start()

    def __start_status_listener(self) -> None:
        """Initialize and start the status listener thread."""
        self._set_data(
            key=self.__Keys.STATUS_MSG_QUEUE,
            value=DiscoMessageQueue(),
            set_default_type=DiscoMessageQueue,
        )
        stop_event = threading.Event()
        self._set_data(
            key=self.__Keys.STATUS_STOP,
            value=stop_event,
            set_default_type=threading.Event,
        )
        thread = threading.Thread(
            target=self.__status_listener, name="StatusListener", daemon=True
        )
        self._set_data(
            key=self.__Keys.STATUS_THREAD,
            value=thread,
            set_default_type=threading.Thread,
        )
        thread.start()

    def __status_listener(self) -> None:
        """Worker thread for status messages."""
        stop_event: threading.Event = self.__status_stop_event
        queue_obj: MessageQueue = self.__status_msg_queue

        current_msg: Optional[StatusMessage] = None
        current_start: float = 0.0

        self.logger.message_info = "Status listener started"

        while not stop_event.is_set():
            try:
                wait_time = 0.5
                if current_msg:
                    elapsed = time.time() - current_start
                    remaining = current_msg.timeout - elapsed
                    if remaining <= 0:
                        self.after(0, self.__status_bar.clear)
                        current_msg = None
                    else:
                        wait_time = min(remaining, 0.2)

                new_msg: StatusMessage = queue_obj.get(timeout=wait_time)

                if current_msg:
                    elapsed = time.time() - current_start
                    if elapsed < 3.0:
                        time.sleep(3.0 - elapsed)

                current_msg = new_msg
                current_start = time.time()
                self.after(0, lambda m=current_msg.message: self.__status_bar.set(m))

            except Empty:
                pass

        self.logger.message_info = "Status listener stopped"


# #[EOF]#######################################################################
