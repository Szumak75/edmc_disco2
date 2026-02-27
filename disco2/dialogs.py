# -*- coding: utf-8 -*-
"""
dialogs.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-02-06

Purpose: Dialog management system for Disco2 plugin UI.

Provides the main application dialog window (Disco2MainDialog) and supporting
classes for managing tabbed forms and UI components. Implements lazy window
initialization to prevent interference with EDMC's main window positioning.
"""

from logging import INFO
import time
from tkinter import ttk
from disco2 import __author__, __author_email__, __plugin_name__, __version_string__
from disco2.data import Configuration
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.edmctool.logs2 import (
    LoggingComponentMixin,
)
from disco2.jsktoolbox.raisetool import Raise


from inspect import currentframe
from typing import Optional, Tuple, Union, TYPE_CHECKING
import tkinter as tk
from queue import Queue, Empty
import threading
from disco2.jsktoolbox.tktool import TkBase, StatusBarTkFrame


from disco2.modules.screenshot import PicConverter
from disco2.widgets import RotatingLabel, RotatingMultiLabel, TabbedForm

from disco2.comm.messages import StatusMessage, InfoMessage

if TYPE_CHECKING:
    from disco2.comm.dispatcher import Dispatcher
    from disco2.modules import ScreenshotProcessor, StarSystemProcessor, StarSystemGui
    from disco2.core import App


class _Keys(object, metaclass=ReadOnlyClass):
    """Class for holding constant keys used in dialogs."""

    CONFIGURATION: str = "__configuration__"
    GEOMETRY_INITIALIZED: str = "__geometry_initialized__"
    INFO_MSG_QUEUE: str = "__info_msg_queue__"
    INFO_MSG_STOP: str = "__info_msg_stop__"
    INFO_MSG_THREAD: str = "__info_msg_thread__"
    MAXSIZE_SET: str = "__maxsize_set__"
    PIC_CONVERTER: str = "__pic_converter__"
    ROT_LABEL: str = "__rotating_label__"
    STARSYSTEM_GUI: str = "__starsystem_gui__"
    STATUS_BAR: str = "__status_bar__"
    TAB_FORM: str = "__tabbed_form__"

    # tabbed forms
    SCREENSHOT_TAB: str = "__screenshot_tab__"
    STAR_SYSTEM_TAB: str = "__star_system_tab__"

    # FormContainer keys
    IDX: str = "__idx__"
    FORM: str = "__form__"

    # App keys
    APP: str = "__app__"
    STATUS_MSG_QUEUE: str = "__status_msg_queue__"
    STATUS_STOP: str = "__status_stop__"
    STATUS_THREAD: str = "__status_thread__"


class FormContainer(BData):
    """Container for holding references to dialog forms and widgets."""

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, idx_form_tuple: Tuple[int, Union[tk.Frame, ttk.Frame]]) -> None:
        """Initialize the FormContainer.

        ### Arguments:
        * idx_form_tuple: Tuple[int, Union[tk.Frame, ttk.Frame]] - A tuple containing
          the index of the form and the form frame widget.
        """
        idx, form = idx_form_tuple
        self._set_data(key=_Keys.IDX, value=idx, set_default_type=int)
        self._set_data(
            key=_Keys.FORM, value=form, set_default_type=Union[tk.Frame, ttk.Frame]
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def form(self) -> Union[tk.Frame, ttk.Frame]:
        """Get the form frame widget.

        ### Returns:
        Union[tk.Frame, ttk.Frame] - The form frame widget.

        ### Raises:
        * RuntimeError: If form is None.
        """
        data: Optional[Union[tk.Frame, ttk.Frame]] = self._get_data(
            key=_Keys.FORM, default_value=None
        )
        if data is None:
            raise Raise.error(
                f"FormContainer form is None, expected tk.Frame or ttk.Frame.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return data

    @property
    def idx(self) -> int:
        """Get the index of the form.

        ### Returns:
        int - The index of the form.

        ### Raises:
        * RuntimeError: If idx is None.
        """
        data: Optional[int] = self._get_data(key=_Keys.IDX, default_value=None)
        if data is None:
            raise Raise.error(
                f"FormContainer idx is None, expected int.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return data


class Disco2MainDialog(tk.Toplevel, TkBase, LoggingComponentMixin):
    """Main dialog for the Disco2 plugin.

    Receives status messages from StatusProcessor and displays them in status bar.
    """

    # #[CONSTRUCTOR]#######################################################################
    def __init__(
        self,
        master: Optional[tk.Widget],
        app: "App",
        screenshot_processor: "ScreenshotProcessor",
        starsystem_processor: "StarSystemProcessor",
        configuration: "Configuration",
    ) -> None:
        """Initialize the main dialog.

        Creates a hidden window that can be shown later with show() method.

        ### Arguments:
        * master: Optional[tk.Widget] - Parent widget.
        * app: App - Application instance for logging.
        * screenshot_processor: ScreenshotProcessor - Screenshot processor (for accessing dialog_queue).
        * starsystem_processor: StarSystemProcessor - Star system processor (for accessing dialog_queue).
        * configuration: Configuration - Configuration instance for storing window geometry.
        """
        super().__init__(master=master)

        # Store app reference
        self._set_data(key=_Keys.APP, value=app, set_default_type=object)

        # Attach logger
        self.attach_logger(server=app.logging_server, name=self._c_name)

        # Store configuration reference
        self._set_data(
            key=_Keys.CONFIGURATION,
            value=configuration,
            set_default_type=Configuration,
        )

        # Flag to prevent saving geometry during initialization
        self._set_data(
            key=_Keys.GEOMETRY_INITIALIZED,
            value=False,
            set_default_type=bool,
        )

        # Create PicConverter if we have required dependencies
        if app and screenshot_processor:
            from disco2.modules import PicConverter

            # Get dialog_queue from processor (loose coupling via property)
            pic_converter = PicConverter(app, screenshot_processor.dialog_queue)
            pic_converter.load_config()  # Load from EDMC config
            self._set_data(
                key=_Keys.PIC_CONVERTER,
                value=pic_converter,
                set_default_type=PicConverter,
            )

        # Create StarSystemGui if we have required dependencies
        if app and starsystem_processor:
            from disco2.modules import StarSystemGui

            # Get dialog_queue from processor (loose coupling via property)
            starsystem_gui = StarSystemGui(app, starsystem_processor.dialog_queue)
            # Start worker thread
            starsystem_gui.start_worker()
            self._set_data(
                key=_Keys.STARSYSTEM_GUI,
                value=starsystem_gui,
                set_default_type=StarSystemGui,
            )

        # Set up UI components
        self._setup_ui()

        # Start status listener thread
        self.__start_status_listener()

        # Info Msg Worker thread
        self.__start_info_listener()

        # Start hidden to avoid interfering with EDMC's main window positioning
        self.withdraw()

    # #[PUBLIC METHODS]####################################################################
    def close(self) -> None:
        """Close the dialog window."""
        self.logger.message_info = "Main dialog closed"

        # Save geometry before closing
        self._save_geometry()

        # Stop PicConverter worker thread
        pic_converter: Optional[PicConverter] = self._get_data(
            key=_Keys.PIC_CONVERTER, default_value=None
        )
        if pic_converter:
            pic_converter.stop()

        # Stop StarSystemGui worker thread
        starsystem_gui: Optional["StarSystemGui"] = self._get_data(
            key=_Keys.STARSYSTEM_GUI, default_value=None
        )
        if starsystem_gui:
            starsystem_gui.stop()

        # Stop info message worker thread
        try:
            self.__info_msg_stop_event.set()
        except RuntimeError:
            # Ignore if not initialized
            pass
        info_thread: threading.Thread = self.__info_msg_thread
        if info_thread and info_thread.is_alive():
            info_thread.join(timeout=1.0)

        # Stop status listener
        try:
            self.__status_stop_event.set()
        except RuntimeError:
            # Ignore if not initialized
            pass

        thread: Optional[threading.Thread] = self._get_data(
            key=_Keys.STATUS_THREAD, default_value=None
        )
        if thread and thread.is_alive():
            thread.join(timeout=1.0)

        self.destroy()

    def hide(self) -> None:
        """Hide the dialog window without destroying it."""
        # Save geometry before hiding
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
        # Set maxsize on first show (querying screen size during __init__ can affect parent)
        maxsize_set: Optional[bool] = self._get_data(
            key=_Keys.MAXSIZE_SET, default_value=False
        )
        if not maxsize_set:
            screen_width: int = self.winfo_screenwidth()
            screen_height: int = self.winfo_screenheight()
            self.maxsize(screen_width, screen_height)
            self._set_data(key=_Keys.MAXSIZE_SET, value=True, set_default_type=bool)

            # Restore saved geometry on first show
            self._restore_geometry()

            # Mark geometry as initialized (allow saving from now on)
            self._set_data(
                key=_Keys.GEOMETRY_INITIALIZED,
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
        # Don't save during initialization
        if not self._get_data(key=_Keys.GEOMETRY_INITIALIZED, default_value=False):
            return

        # Only save geometry if window is visible (not withdrawn)
        if self.state() == "withdrawn":
            return

        # Debounce - save only if window is in normal state
        if self.state() != "normal":
            return

        config = self._get_data(key=_Keys.CONFIGURATION, default_value=None)
        if not config:
            return

        # Save current geometry
        config.window_x = self.winfo_x()
        config.window_y = self.winfo_y()
        config.window_width = self.winfo_width()
        config.window_height = self.winfo_height()

    def _restore_geometry(self) -> None:
        """Restore window geometry from configuration."""
        config: Optional[Configuration] = self._get_data(
            key=_Keys.CONFIGURATION, default_value=None
        )
        if not config:
            return

        x = config.window_x
        y = config.window_y
        width = config.window_width
        height = config.window_height

        if x is not None and y is not None and width is not None and height is not None:
            # Apply saved geometry
            self.geometry(f"{width}x{height}+{x}+{y}")
            self.logger.message_debug = (
                f"Restored window geometry: {width}x{height}+{x}+{y}"
            )

    def _save_geometry(self) -> None:
        """Save current window geometry to configuration."""
        config: Optional[Configuration] = self._get_data(
            key=_Keys.CONFIGURATION, default_value=None
        )
        if not config:
            return

        # Save current geometry
        config.window_x = self.winfo_x()
        config.window_y = self.winfo_y()
        config.window_width = self.winfo_width()
        config.window_height = self.winfo_height()

        self.logger.message_debug = (
            f"Saved window geometry: {config.window_width}x{config.window_height}"
            f"+{config.window_x}+{config.window_y}"
        )

    def _setup_ui(self) -> None:
        """Set up the user interface components."""
        self.title(f"{__plugin_name__} v{__version_string__}")
        self.minsize(640, 480)

        # Don't query screen dimensions during init - can affect parent window
        # Will be set when window is shown

        self.protocol("WM_DELETE_WINDOW", self.hide)

        # Bind configure event to save geometry
        self.bind("<Configure>", self._on_configure)

        # Create TabbedForm for main content
        tabbed_form = TabbedForm(self)
        tabbed_form.pack(expand=True, fill=tk.BOTH)
        self._set_data(
            key=_Keys.TAB_FORM, value=tabbed_form, set_default_type=TabbedForm
        )

        # Create tabs and store references in FormContainer

        # Create Star System tab if StarSystemGui is available
        starsystem_gui = self._get_data(key=_Keys.STARSYSTEM_GUI, default_value=None)
        if starsystem_gui:
            # Use StarSystemGui.create_frame() method
            starsystem_frame = starsystem_gui.create_frame(parent=self.__tabbed_form)

            self._set_data(
                key=_Keys.STAR_SYSTEM_TAB,
                value=FormContainer(
                    self.__tabbed_form.add_tab("Star System", frame=starsystem_frame)
                ),
                set_default_type=FormContainer,
            )
        else:
            # Fallback to empty tab if StarSystemGui not available
            self._set_data(
                key=_Keys.STAR_SYSTEM_TAB,
                value=FormContainer(self.__tabbed_form.add_tab("Star System")),
                set_default_type=FormContainer,
            )

        # Create Screenshot Converter tab if PicConverter is available
        pic_converter = self._get_data(key=_Keys.PIC_CONVERTER, default_value=None)
        if pic_converter:
            # Use PicConverter.create_frame() method
            screenshot_frame = pic_converter.create_frame(parent=self.__tabbed_form)

            self._set_data(
                key=_Keys.SCREENSHOT_TAB,
                value=FormContainer(
                    self.__tabbed_form.add_tab(
                        "Screenshot Converter", frame=screenshot_frame
                    )
                ),
                set_default_type=FormContainer,
            )

        # Rotating label for status messages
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
            key=_Keys.ROT_LABEL,
            value=rotating,
            set_default_type=RotatingMultiLabel,
        )

        # Create status bar
        status_bar = StatusBarTkFrame(self)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        self._set_data(
            key=_Keys.STATUS_BAR, value=status_bar, set_default_type=StatusBarTkFrame
        )
        self.__status_bar.clear()
        self.__status_bar.set("Ready")
        self.update()

    # #[PRIVATE METHODS]###################################################################
    def __info_msg_worker(self) -> None:
        """Worker thread for processing info messages."""
        stop_event: threading.Event = self.__info_msg_stop_event
        queue_obj: Queue = self.__info_msg_queue

        self.logger.message_info = "Info message worker started"

        while not stop_event.is_set():
            try:
                msg: InfoMessage = queue_obj.get(timeout=0.5)
                # Display message in rotating label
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

    def __start_info_listener(self) -> None:
        """Initialize and start the info message listener thread."""
        # Info Msg Queue for sending info messages to the status tab
        self._set_data(
            key=_Keys.INFO_MSG_QUEUE,
            value=Queue(),
            set_default_type=Queue,
        )

        # Register the info message queue with the app's dispatcher so other components can send messages to it
        self.__app.dispatcher.register_gui_queue(self.__info_msg_queue)

        stop_event = threading.Event()
        self._set_data(
            key=_Keys.INFO_MSG_STOP, value=stop_event, set_default_type=threading.Event
        )
        thread = threading.Thread(
            target=self.__info_msg_worker, name="InfoMsgWorker", daemon=True
        )
        self._set_data(
            key=_Keys.INFO_MSG_THREAD, value=thread, set_default_type=threading.Thread
        )
        thread.start()

    def __start_status_listener(self) -> None:
        """Initialize and start the status listener thread."""
        self._set_data(
            key=_Keys.STATUS_MSG_QUEUE,
            value=Queue(),
            set_default_type=Queue,
        )
        stop_event = threading.Event()
        self._set_data(
            key=_Keys.STATUS_STOP, value=stop_event, set_default_type=threading.Event
        )
        thread = threading.Thread(
            target=self.__status_listener, name="StatusListener", daemon=True
        )
        self._set_data(
            key=_Keys.STATUS_THREAD, value=thread, set_default_type=threading.Thread
        )
        thread.start()

    def __status_listener(self) -> None:
        """Worker thread for status messages."""
        stop_event: threading.Event = self.__status_stop_event
        queue_obj: Queue = self.__status_msg_queue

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
                        # Timeout - clear
                        self.after(0, self.__status_bar.clear)
                        current_msg = None
                    else:
                        wait_time = min(remaining, 0.2)

                # Check for new message
                new_msg: StatusMessage = queue_obj.get(timeout=wait_time)

                # New message arrived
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
            key=_Keys.STAR_SYSTEM_TAB, default_value=None
        )
        if data is None:
            raise Raise.error(
                f"Main dialog _star_system_tab is None, expected FormContainer.",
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
        app = self._get_data(key=_Keys.APP)
        if app is None:
            raise Raise.error(
                "App not initialized", RuntimeError, self._c_name, currentframe()
            )
        return app

    @property
    def __info_msg_queue(self) -> Queue:
        """Get info message queue.

        ### Returns:
        Queue - The info message queue.

        ### Raises:
        * RuntimeError: If info message queue is not initialized.
        """
        queue: Optional[Queue] = self._get_data(key=_Keys.INFO_MSG_QUEUE)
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
        event: Optional[threading.Event] = self._get_data(key=_Keys.INFO_MSG_STOP)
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
        thread: Optional[threading.Thread] = self._get_data(key=_Keys.INFO_MSG_THREAD)
        if thread is None:
            raise Raise.error(
                "Info message worker thread not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return thread

    @property
    def __status_bar(self) -> StatusBarTkFrame:
        """Get the status bar widget.

        ### Returns:
        StatusBarTkFrame - The status bar widget.

        ### Raises:
        * RuntimeError: If status_bar is None.
        """
        data: Optional[StatusBarTkFrame] = self._get_data(
            key=_Keys.STATUS_BAR, default_value=None
        )
        if data is None:
            raise Raise.error(
                f"Main dialog status_bar is None, expected StatusBarTkFrame.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return data

    @property
    def __status_msg_queue(self) -> Queue:
        """Get status message queue.

        ### Returns:
        Queue - The internal status message queue.

        ### Raises:
        * RuntimeError: If status message queue is not initialized.
        """
        queue_obj: Optional[Queue] = self._get_data(
            key=_Keys.STATUS_MSG_QUEUE, default_value=None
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
        event: Optional[threading.Event] = self._get_data(key=_Keys.STATUS_STOP)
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
            key=_Keys.TAB_FORM, default_value=None
        )
        if data is None:
            raise Raise.error(
                f"Main dialog __tabbed_form is None, expected TabbedForm.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return data

    @property
    def __rotating_label(self) -> RotatingMultiLabel:
        """Get the rotating label widget.

        ### Returns:
        RotatingMultiLabel - The rotating label widget.

        ### Raises:
        * RuntimeError: If rotating label is None.
        """
        data: Optional[RotatingMultiLabel] = self._get_data(
            key=_Keys.ROT_LABEL, default_value=None
        )
        if data is None:
            raise Raise.error(
                f"Main dialog __rotating_label is None, expected RotatingMultiLabel.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return data


# #[EOF]#######################################################################
