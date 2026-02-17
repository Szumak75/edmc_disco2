# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-03-22

Purpose: Core application infrastructure for disco2 EDMC plugin.

Provides application lifecycle management (App class) and main plugin
controller (Disco2 class). Manages logging infrastructure, background
workers, and journal event coordination. Implements three-tier architecture:
App (lifecycle) → Disco2 (controller) → EdJournalDispatcher (worker).
"""

import copy
import dis
from queue import Queue
import os
import queue
import threading
import time
from disco2 import __author__, __author_email__, __plugin_name__, __version_string__
from disco2.comm.messages import LocationMessage
from disco2.data import Configuration, StarSystem
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool.data import BData
from disco2.jsktoolbox.edmctool.logs2 import (
    LoggerEngineConfig,
    LoggingComponentMixin,
    LoggingServer,
)
from disco2.jsktoolbox.raisetool import Raise


from inspect import currentframe
from typing import Any, Dict, List, Optional, Union, cast, TYPE_CHECKING
import tkinter as tk
from disco2.jsktoolbox.tktool import CreateToolTip
from disco2.modules import (
    PicConverter,
    StatusProcessor,
)

if TYPE_CHECKING:
    from disco2.comm.dispatcher import Dispatcher
    from disco2.comm.db_processor import DbProcessor
    from disco2.modules import ScreenshotProcessor, StarSystemProcessor

# Optional EDMC imports (not available during testing)
try:
    from theme import theme
    import myNotebook as nb
except ImportError:
    # Mock for testing environment
    theme = None  # type: ignore
    nb = None  # type: ignore


from disco2.jsktoolbox.systemtool import Path, PathChecker

from disco2.dialogs import Disco2MainDialog
from disco2.data import CurrentStarSystem, JumpToStarSystem


class _Keys(object, metaclass=ReadOnlyClass):
    """Disco2 keys class."""

    APP: str = "__app__"
    BACKGROUND_WORKERS: str = "__background_workers__"
    CONFIGURATION: str = "__configuration__"
    CURRENT_STAR_SYSTEM: str = "__current_star_system__"
    DBP: str = "__database_processor__"
    DEBUG: str = "__debug_mode__"
    DISP: str = "__dispatcher__"
    DISP_OUTPUT_QUEUE: str = "__dispatcher_output_queue__"
    DISP_OUTPUT_STOP: str = "__dispatcher_output_stop__"
    DISP_OUTPUT_THREAD: str = "__dispatcher_output_thread__"
    DISP_QUEUE: str = "__dispatcher_queue__"
    JT_LABEL: str = "__jump_to_label__"
    JUMP_TO_STAR_SYSTEM: str = "__jump_to_star_system__"
    LOGGER_ENGINE_CONFIG: str = "__logger_engine_config__"
    LOG_SRV: str = "__logging_server__"
    MASTER: str = "__master_widget__"
    PLUGIN_DIR: str = "__plugin_directory__"
    SSP: str = "__screenshot_processor__"
    SS_LABEL: str = "__star_system_label__"
    SSysP: str = "__starsystem_processor__"
    STATP: str = "__status_processor__"
    STATUS_CLIENT_QUEUE: str = "__status_client_queue__"
    STATUS_DIALOG_QUEUE: str = "__status_dialog_queue__"
    WINDOW: str = "__main_window__"


class App(BData):
    """Application lifecycle manager for Disco2 plugin.

    Manages plugin initialization, logging infrastructure, and service lifecycle.
    Provides access to plugin metadata and configuration through properties.

    Typical usage:
        app = App()
        app.plugin_dir = plugin_directory
        app.logger_engine_config.Console.levels = 'INFO'
        app.commit()  # Initialize logging server
        app.start()   # Start background services
        # ... use app.logging_server for logger attachment
        app.stop()    # Clean shutdown
    """

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self) -> None:
        """Initialize App object.

        Sets up default values for plugin directory, logging server,
        and logger engine configuration. Services are not started until
        commit() and start() are called.
        """
        # Initialize base data

        # plugin directory
        # WARNING: this default will be overridden by plugin_dir setter
        # in plugin_start3() function, this is a key to proper initialization
        self._set_data(
            key=_Keys.PLUGIN_DIR,
            value="/tmp",
            set_default_type=str,
        )

        # logging server
        # type is Optional[LoggingServer] because it starts as None
        # and is only initialized in commit()
        self._set_data(
            key=_Keys.LOG_SRV, value=None, set_default_type=Optional[LoggingServer]
        )

        # logger engine config placeholder
        self._set_data(
            key=_Keys.LOGGER_ENGINE_CONFIG,
            value=LoggerEngineConfig(),
            set_default_type=LoggerEngineConfig,
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def debug(self) -> bool:
        """Get debug mode status.

        ### Returns:
        bool - True if debug mode is enabled, False otherwise.
        """
        debug: Optional[bool] = self._get_data(key=_Keys.DEBUG)
        if debug is None:
            debug = False
        return cast(bool, debug)

    @debug.setter
    def debug(self, value: bool) -> None:
        """Set debug mode.

        ### Arguments:
        * value: bool - The debug mode.

        ### Raises:
        * ValueError: If value is not a boolean.
        """
        if value is None or not isinstance(value, bool):
            raise Raise.error(
                f"Invalid debug mode: '{value}: type {type(value)}'",
                ValueError,
                self._c_name,
                currentframe(),
            )

        self._set_data(
            key=_Keys.DEBUG,
            value=value,
        )

    @property
    def dispatcher(self) -> "Dispatcher":
        """Get the journal dispatcher instance.

        ### Returns:
        Dispatcher - The journal dispatcher instance.

        ### Raises:
        * RuntimeError: If journal dispatcher is not initialized.
        """
        from disco2.comm.dispatcher import Dispatcher

        dispatcher: Optional[Dispatcher] = self._get_data(_Keys.DISP)
        if dispatcher is None:
            raise Raise.error(
                "Journal dispatcher not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return dispatcher

    @dispatcher.setter
    def dispatcher(self, value: "Dispatcher") -> None:
        """Set the journal dispatcher instance.

        ### Arguments:
        * value: Dispatcher - The journal dispatcher instance.

        ### Raises:
        * ValueError: If value is not a Dispatcher instance.
        """
        from disco2.comm.dispatcher import Dispatcher

        if value is None or not isinstance(value, Dispatcher):
            raise Raise.error(
                f"Invalid journal dispatcher: '{value}: type {type(value)}'",
                ValueError,
                self._c_name,
                currentframe(),
            )

        self._set_data(
            key=_Keys.DISP,
            value=value,
            set_default_type=Dispatcher,
        )

    @property
    def logger_engine_config(self) -> LoggerEngineConfig:
        """Get logger engine config.

        ### Returns:
        LoggerEngineConfig - The logger engine configuration instance.
        """
        lec: Optional[LoggerEngineConfig] = self._get_data(
            key=_Keys.LOGGER_ENGINE_CONFIG
        )
        if lec is None:
            raise Raise.error(
                "Logger engine config not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return lec

    @property
    def logging_server(self) -> LoggingServer:
        """Get logging server.

        ### Returns:
        LoggingServer - The logging server instance.
        """
        log_srv: Optional[LoggingServer] = self._get_data(key=_Keys.LOG_SRV)
        if log_srv is None:
            raise Raise.error(
                "Logging server not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return log_srv

    @property
    def plugin_author(self) -> str:
        """Get plugin author.

        ### Returns:
        str - The plugin author name.
        """
        return __author__

    @property
    def plugin_author_email(self) -> str:
        """Get plugin author email.

        ### Returns:
        str - The plugin author email address.
        """
        return __author_email__

    @property
    def plugin_dir(self) -> str:
        """Get plugin directory path.

        ### Returns:
        str - The plugin directory path.
        """
        dir: Optional[str] = self._get_data(key=_Keys.PLUGIN_DIR)
        if dir is None:
            raise Raise.error(
                "Plugin directory not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return dir

    @plugin_dir.setter
    def plugin_dir(self, value: str) -> None:
        """Set plugin directory.

        ### Arguments:
        * value: str - The plugin directory.

        ### Raises:
        * ValueError: If value is not a valid string.
        """
        if value is None or not isinstance(value, str) or value == "":
            raise Raise.error(
                f"Invalid plugin directory: '{value}: type {type(value)}'",
                ValueError,
                self._c_name,
                currentframe(),
            )

        self._set_data(
            key=_Keys.PLUGIN_DIR,
            value=value,
        )

    @property
    def plugin_name(self) -> str:
        """Get plugin name.

        ### Returns:
        str - The plugin name.
        """
        return __plugin_name__

    @property
    def plugin_version(self) -> str:
        """Get plugin version.

        ### Returns:
        str - The plugin version string.
        """
        return __version_string__

    @property
    def status_client_queue(self) -> Queue:
        """Get status client queue.

        This queue is used for sending messages from the client to the StatusProcessor (loose coupling).

        ### Returns:
        Queue - The status client queue instance.
        """
        stat_queue: Optional[Queue] = self._get_data(
            key=_Keys.STATUS_CLIENT_QUEUE, default_value=None
        )
        if stat_queue is None:
            return Queue()  # Return an empty queue if not set
        return stat_queue

    @status_client_queue.setter
    def status_client_queue(self, value: Queue) -> None:
        """Set status client queue.

        ### Arguments:
        * value: Queue - The status client queue instance.
        """
        self._set_data(
            key=_Keys.STATUS_CLIENT_QUEUE,
            value=value,
            set_default_type=Queue,
        )

    @property
    def status_dialog_queue(self) -> Queue:
        """Get status dialog queue.

        This queue is used for sending messages from the StatusProcessor to the client dialog (loose coupling).

        ### Returns:
        Queue - The status dialog queue instance.
        """
        stat_queue: Optional[Queue] = self._get_data(
            key=_Keys.STATUS_DIALOG_QUEUE, default_value=None
        )
        if stat_queue is None:
            return Queue()  # Return an empty queue if not initialized
        return stat_queue

    @status_dialog_queue.setter
    def status_dialog_queue(self, value: Queue) -> None:
        """Set status dialog queue.

        ### Arguments:
        * value: Queue - The status dialog queue instance.
        """
        self._set_data(
            key=_Keys.STATUS_DIALOG_QUEUE,
            value=value,
            set_default_type=Queue,
        )

    # #[PROTECTED METHODS]#################################################################
    def _attach_dispatcher(self, value: "Dispatcher") -> None:
        """Set the journal dispatcher instance.

        ### Arguments:
        * value: Dispatcher - The journal dispatcher instance.

        ### Raises:
        * ValueError: If value is not a Dispatcher instance.
        """
        from disco2.comm.dispatcher import Dispatcher

        if value is None or not isinstance(value, Dispatcher):
            raise Raise.error(
                f"Invalid journal dispatcher: '{value}: type {type(value)}'",
                ValueError,
                self._c_name,
                currentframe(),
            )

        self._set_data(
            key=_Keys.DISP,
            value=value,
            set_default_type=Dispatcher,
        )

    # #[PUBLIC METHODS]####################################################################
    def commit(self) -> None:
        """Commit App initialization.

        Performs late initialization after configuration is complete:
        - Creates logs directory if it doesn't exist
        - Initializes LoggingServer with current configuration
        - Prepares logging infrastructure for service startup

        Must be called after setting plugin_dir and configuring
        logger_engine_config, but before start().

        ### Raises:
        * IOError: Cannot create logs directory.
        """
        self.__logging_srv_initialization()

    def start(self) -> None:
        """Start application services.

        Starts the background LoggingServer thread, enabling logging
        operations for all components. Must be called after commit().

        Includes a 0.2 second delay to ensure the logging server
        has fully initialized before returning.
        """

        # Start logging server
        server: LoggingServer = self.logging_server
        server.start()
        time.sleep(0.2)  # Allow logging server to start

    def stop(self) -> None:
        """Stop application services.

        Cleanly shuts down the LoggingServer, ensuring all pending
        log messages are processed and written before the plugin exits.

        Should be called from plugin_stop() in the EDMC plugin.
        After calling stop(), the logging server reference is set to None.
        """

        # Stop logging server
        server: LoggingServer = self.logging_server
        server.stop()
        self._set_data(
            key=_Keys.LOG_SRV,
            value=None,
            set_default_type=Optional[LoggingServer],
        )

    # #[PRIVATE METHODS]###################################################################
    def __logging_srv_initialization(self) -> None:
        """Initialize logging server.

        Internal method called by commit() to set up the logging infrastructure.
        Creates the logs directory and instantiates LoggingServer with
        configured settings.

        ### Raises:
        * IOError: Cannot create logs directory.
        """
        # logs path
        path_checker = PathChecker(self.plugin_dir + "/logs/")
        if not path_checker.exists:
            if not path_checker.create():
                raise Raise.error(
                    f"Cannot create logs directory: '{path_checker.path}'",
                    IOError,
                    self._c_name,
                    currentframe(),
                )

        log_srv = LoggingServer(
            self.plugin_name,
            Path(f"{path_checker.path}/{self.plugin_name}.log"),
            self.logger_engine_config,
            self.debug,
        )

        # Don't change the type - it's already set as Optional[LoggingServer]
        self._set_data(
            key=_Keys.LOG_SRV,
            value=log_srv,
        )


class Disco2(LoggingComponentMixin):
    """Main controller for Disco2 plugin journal event coordination.

    Coordinates journal event processing by dispatching events to the
    background Dispatcher worker. Implements the controller tier
    of the application architecture.

    Inherits LoggingComponentMixin for automatic logger attachment,
    providing access to logging methods via self.logger.

    Typical usage:
        disco = Disco2(server=app.logging_server)
        disco.logger.message_info = "Plugin initialized"
        disco.journal_dispatcher(cmdr, journal_entry)
    """

    # #[CONSTRUCTOR]#######################################################################
    def __init__(
        self, app: App, config: Configuration, master: Optional[tk.Misc] = None
    ) -> None:
        """Initialize Disco2 object.

        ### Arguments:
        * app: App - Application instance providing logging server and configuration.
        * config: Configuration - Configuration data structure.
        * master: Optional[tk.Misc] - Parent widget for the main dialog. Defaults to None.
        """
        # Initialize base data structure
        self._set_data(
            key=_Keys.CURRENT_STAR_SYSTEM,
            value=CurrentStarSystem(),
            set_default_type=CurrentStarSystem,
        )
        self._set_data(
            key=_Keys.JUMP_TO_STAR_SYSTEM,
            value=JumpToStarSystem(),
            set_default_type=JumpToStarSystem,
        )

        # Import V2 components
        from disco2.comm.dispatcher import Dispatcher
        from disco2.comm.db_processor import DbProcessor
        from disco2.modules import StarSystemProcessor, ScreenshotProcessor

        # Store app reference for lazy dialog initialization
        self._set_data(
            key=_Keys.APP,
            value=app,
            set_default_type=App,
        )

        # Initialize configuration data structure
        self._set_data(
            key=_Keys.CONFIGURATION,
            value=config,
            set_default_type=Configuration,
        )

        # Attach logger
        self.attach_logger(server=app.logging_server, name=self._c_name)

        # Initialize V2 Dispatcher
        dispatcher = Dispatcher(app)
        self._set_data(
            key=_Keys.DISP,
            value=dispatcher,
            set_default_type=Dispatcher,
        )
        app._attach_dispatcher(
            dispatcher
        )  # Set dispatcher reference in App for internal access

        # Initialize V2 Database Processor
        # Get DB path from config or default
        # Assuming database.sqlite in plugin dir
        db_path = os.path.join(app.plugin_dir, "data", "disco2_star_system.db")
        db_processor = DbProcessor(app, db_path)

        self._set_data(
            key=_Keys.DBP,
            value=db_processor,
            set_default_type=DbProcessor,
        )

        # Initialize Adapters
        screenshot_processor = ScreenshotProcessor(app)
        self._set_data(
            key=_Keys.SSP,
            value=screenshot_processor,
            set_default_type=ScreenshotProcessor,
        )

        # Initialize Star System Processor
        starsystem_processor = StarSystemProcessor(app)
        self._set_data(
            key=_Keys.SSysP,
            value=starsystem_processor,
            set_default_type=StarSystemProcessor,
        )

        # Initialize output queue for Dispatcher to send messages to the main dialog (loose coupling)
        output_queue = Queue()
        self._set_data(
            key=_Keys.DISP_OUTPUT_QUEUE, value=output_queue, set_default_type=Queue
        )

        # Register Queues with Dispatcher
        dispatcher.register_db_queue(db_processor.input_queue)
        dispatcher.register_screenshot_queue(screenshot_processor.input_queue)
        dispatcher.register_gui_queue(starsystem_processor.input_queue)
        dispatcher.register_gui_queue(output_queue)

        # Register GUI queues later when created

        # Initialize status processor
        self._set_data(
            key=_Keys.STATP,
            value=StatusProcessor(app),
            set_default_type=StatusProcessor,
        )

        # Start Processors
        self._db_processor.start()
        self._screenshot_processor.start()
        self._starsystem_processor.start()
        self._status_processor.start()

        # Start Dispatcher last
        self._dispatcher.start()
        self.__start_output_listener()

        # Store master widget reference for lazy dialog creation
        if master is not None:
            self._set_data(
                key=_Keys.MASTER,
                value=master,
                set_default_type=tk.Misc,
            )

    # #[PUBLIC METHODS]####################################################################
    def edmc_plugin_app(self, parent: Any) -> tk.Frame:
        """Get EDMC plugin panel.

        ### Arguments:
        * parent: Any - Parent widget (nb.Frame in EDMC, tk.Widget in tests).

        ### Returns:
        tk.Frame - Plugin panel frame.
        """
        frame = tk.Frame(parent)
        frame.columnconfigure(0, weight=0)
        frame.columnconfigure(1, weight=1)
        frame.rowconfigure(0, weight=0)
        frame.rowconfigure(1, weight=0)
        frame.rowconfigure(2, weight=0)

        tk.Label(frame, text="System:").grid(
            row=0, column=0, padx=1, pady=1, sticky=tk.W
        )
        tk.Label(frame, text="Jump to:").grid(
            row=1, column=0, padx=1, pady=1, sticky=tk.W
        )

        system_label = tk.Label(frame, text="")
        jump_to_label = tk.Label(frame, text="")

        self._set_data(
            key=_Keys.SS_LABEL,
            value=system_label,
            set_default_type=tk.Label,
        )

        self._set_data(
            key=_Keys.JT_LABEL,
            value=jump_to_label,
            set_default_type=tk.Label,
        )

        system_label.grid(row=0, column=1, padx=1, pady=1, sticky=tk.W)
        jump_to_label.grid(row=1, column=1, padx=1, pady=1, sticky=tk.W)

        # Panel UI setup goes here
        button = tk.Button(
            frame,
            text="Disco2",
            command=self.__edmc_plugin_app_action,
        )
        button.grid(row=2, column=0, columnspan=2, padx=1, pady=1, sticky=tk.EW)
        CreateToolTip(button, "Show Disco2 dialog")

        if theme:
            theme.update(frame)
        return frame

    def journal_dispatcher(self, cmdr: str, journal: Dict[str, Any]) -> None:
        """Dispatch journal events to background processor.

        Non-blocking method that queues journal events for processing by
        the Dispatcher worker thread. This ensures the EDMC main
        thread remains responsive while journal events are processed.

        This method should be called from EDMC's journal_entry() callback
        to forward journal events to the plugin's processing pipeline.

        ### Arguments:
        * cmdr: str - The current commander name.
        * journal: Dict[str, Any] - The journal event data dictionary.
        """
        dispatcher: "Dispatcher" = self._dispatcher
        dispatcher.journal_dispatcher(cmdr, journal)

    def refresh_screenshot_converter(self) -> None:
        """Refresh screenshot converter configuration and GUI.

        Should be called when screenshot converter configuration changes
        (e.g., from prefs_changed callback). Only refreshes if dialog exists.
        """
        # Check if dialog exists (lazy initialization - might not exist yet)
        dialog: Optional[Disco2MainDialog] = self._get_data(
            key=_Keys.WINDOW, default_value=None
        )
        if dialog is None:
            # Dialog doesn't exist yet, nothing to refresh
            return

        if isinstance(dialog, Disco2MainDialog):
            # Access PicConverter using the dialog's _Keys
            try:
                # Import _Keys from dialogs module
                from disco2.dialogs import _Keys as DialogKeys

                pic_converter: Optional[PicConverter] = dialog._get_data(
                    key=DialogKeys.PIC_CONVERTER, default_value=None
                )
                if pic_converter is not None:
                    pic_converter.reload_config()
                    self.logger.message_debug = (
                        "Screenshot converter configuration refreshed"
                    )
            except Exception as exc:
                self.logger.message_warning = (
                    f"Failed to refresh screenshot converter: {exc}"
                )

    def set_master_widget(self, master: tk.Misc) -> None:
        """Store master widget reference for dialog creation.

        This method should be called from plugin_app() to provide the parent
        widget reference needed for lazy dialog initialization.

        ### Arguments:
        * master: tk.Misc - Parent widget (typically EDMC main window).
        """
        self._set_data(
            key=_Keys.MASTER,
            value=master,
            set_default_type=tk.Misc,
        )

    def stop(self) -> None:
        """Stop the Disco2 plugin.

        Cleanly shuts down journal dispatcher, database processor, screenshot processor,
        and star system processor, ensuring all pending operations are completed.
        """
        self.logger.message_info = "Stopping Disco2 plugin"

        # close main dialog if open (only if already created)
        dialog: Optional[Disco2MainDialog] = self._get_data(
            key=_Keys.WINDOW, default_value=None
        )
        if dialog:
            dialog.hide()
            dialog.close()

        # Stop journal dispatcher and database processor
        self._dispatcher.stop()
        self.__stop_output_listener()
        time.sleep(0.2)  # Allow dispatcher to stop

        # Stop screenshot processor
        self._screenshot_processor.stop()
        time.sleep(0.2)  # Allow screenshot processor to stop

        # Stop star system processor
        self._starsystem_processor.stop()
        time.sleep(0.2)  # Allow star system processor to stop

        # Stop status processor
        self._status_processor.stop()
        time.sleep(0.2)  # Allow status processor to stop

        # Stop database processor
        self._db_processor.stop()
        time.sleep(0.2)  # Allow database processor to stop

        self.logger.message_info = "Disco2 plugin stopped"

    # #[PROTECTED PROPERTIES]##############################################################
    @property
    def _db_processor(self) -> "DbProcessor":
        """Get database processor instance.

        ### Returns:
        DbProcessor - The database processor instance.

        ### Raises:
        * RuntimeError: If database processor is not initialized.
        """
        from disco2.comm.db_processor import DbProcessor

        dbp: Optional[DbProcessor] = self._get_data(_Keys.DBP)
        if dbp is None:
            raise Raise.error(
                "Database processor not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return dbp

    @property
    def _dispatcher(self) -> "Dispatcher":
        """Get journal dispatcher instance.

        ### Returns:
        Dispatcher - The journal dispatcher instance.

        ### Raises:
        * RuntimeError: If journal dispatcher is not initialized.
        """
        from disco2.comm.dispatcher import Dispatcher

        dispatcher: Optional[Dispatcher] = self._get_data(_Keys.DISP)
        if dispatcher is None:
            raise Raise.error(
                "Journal dispatcher not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return dispatcher

    @property
    def _main_dialog(self) -> Disco2MainDialog:
        """Get the main dialog instance.

        Creates the dialog on first access (lazy initialization).

        ### Returns:
        Disco2MainDialog - The main dialog instance.
        """
        dialog: Optional[Disco2MainDialog] = self._get_data(
            key=_Keys.WINDOW, default_value=None
        )

        # Lazy initialization - create dialog on first access
        if dialog is None:
            master = self._get_data(key=_Keys.MASTER, default_value=None)
            app: Optional[App] = self._get_data(key=_Keys.APP, default_value=None)
            screenshot_processor: "ScreenshotProcessor" = self._screenshot_processor
            starsystem_processor: "StarSystemProcessor" = self._starsystem_processor
            configuration: Optional[Configuration] = self._get_data(
                key=_Keys.CONFIGURATION, default_value=None
            )

            if app is None:
                raise Raise.error(
                    "App instance not properly initialized for dialog creation",
                    RuntimeError,
                    self._c_name,
                    currentframe(),
                )
            if configuration is None:
                raise Raise.error(
                    "Configuration not properly initialized for dialog creation",
                    RuntimeError,
                    self._c_name,
                    currentframe(),
                )

            dialog = Disco2MainDialog(
                master=master,
                app=app,
                screenshot_processor=screenshot_processor,
                starsystem_processor=starsystem_processor,
                configuration=configuration,
            )

            # Attach logger to main dialog
            if app and hasattr(app, "logging_server"):
                dialog.attach_logger(
                    server=app.logging_server, name=f"{self._c_name}.MainDialog"
                )

            self._set_data(
                key=_Keys.WINDOW,
                value=dialog,
                set_default_type=Disco2MainDialog,
            )

        return dialog

    @property
    def _screenshot_processor(self) -> "ScreenshotProcessor":
        """Get screenshot processor instance.

        ### Returns:
        ScreenshotProcessor - The screenshot processor instance.

        ### Raises:
        * RuntimeError: If screenshot processor is not initialized.
        """
        from disco2.modules import ScreenshotProcessor

        ssp: Optional[ScreenshotProcessor] = self._get_data(_Keys.SSP)
        if ssp is None:
            raise Raise.error(
                "Screenshot processor not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return ssp

    @property
    def _starsystem_processor(self) -> "StarSystemProcessor":
        """Get star system processor instance.

        ### Returns:
        StarSystemProcessor - The star system processor instance.

        ### Raises:
        * RuntimeError: Star system processor not properly initialized.
        """

        ssysp: Optional[StarSystemProcessor] = self._get_data(_Keys.SSysP)
        if ssysp is None:
            raise Raise.error(
                "Star system processor not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return ssysp

    @property
    def _status_processor(self) -> StatusProcessor:
        """Get status processor instance.

        ### Returns:
        StatusProcessor - The status processor instance.

        ### Raises:
        * RuntimeError: Status processor not properly initialized.
        """
        statp: Optional[StatusProcessor] = self._get_data(_Keys.STATP)
        if statp is None:
            raise Raise.error(
                "Status processor not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return statp

    # #[PRIVATE PROPERTIES]################################################################
    @property
    def __app(self) -> App:
        """Get the App instance.

        ### Returns:
        App - The application lifecycle manager instance.

        ### Raises:
        * RuntimeError: If App instance is not initialized.
        """
        app: Optional[App] = self._get_data(key=_Keys.APP, default_value=None)
        if app is None:
            raise Raise.error(
                "App instance not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return app

    @property
    def __current_star_system(self) -> CurrentStarSystem:
        """Get the current star system data structure.

        ### Returns:
        CurrentStarSystem - The current star system data structure instance.

        ### Raises:
        * RuntimeError: If current star system is not initialized.
        """
        css: Optional[CurrentStarSystem] = self._get_data(
            key=_Keys.CURRENT_STAR_SYSTEM, default_value=None
        )
        if css is None:
            raise Raise.error(
                "Current star system not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return css

    @__current_star_system.setter
    def __current_star_system(self, value: CurrentStarSystem) -> None:
        """Set the current star system data structure.

        ### Arguments:
        * value: CurrentStarSystem - The current star system data structure instance.

        ### Raises:
        * ValueError: If value is not a CurrentStarSystem instance.
        """
        if value is None or not isinstance(value, CurrentStarSystem):
            raise Raise.error(
                f"Invalid current star system: '{value}: type {type(value)}'",
                ValueError,
                self._c_name,
                currentframe(),
            )

        self._set_data(key=_Keys.CURRENT_STAR_SYSTEM, value=value)

    @property
    def __jump_to_star_system(self) -> JumpToStarSystem:
        """Get the jump to star system data structure.

        ### Returns:
        JumpToStarSystem - The jump to star system data structure instance.

        ### Raises:
        * RuntimeError: If jump to star system is not initialized.
        """
        jt_ss: Optional[JumpToStarSystem] = self._get_data(
            key=_Keys.JUMP_TO_STAR_SYSTEM, default_value=None
        )
        if jt_ss is None:
            raise Raise.error(
                "Jump to star system not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return jt_ss

    @property
    def __jump_to_label(self) -> tk.Label:
        """Get the jump to label widget.

        ### Returns:
        tk.Label - The label widget for displaying the jump to star system.

        ### Raises:
        * RuntimeError: If jump to label is not initialized.
        """
        label: Optional[tk.Label] = self._get_data(
            key=_Keys.JT_LABEL, default_value=None
        )
        if label is None:
            raise Raise.error(
                "Jump to label not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return label

    @__jump_to_star_system.setter
    def __jump_to_star_system(self, value: JumpToStarSystem) -> None:
        """Set the jump to star system data structure.

        ### Arguments:
        * value: JumpToStarSystem - The jump to star system data structure instance.

        ### Raises:
        * ValueError: If value is not a JumpToStarSystem instance.
        """
        if value is None or not isinstance(value, JumpToStarSystem):
            raise Raise.error(
                f"Invalid jump to star system: '{value}: type {type(value)}'",
                ValueError,
                self._c_name,
                currentframe(),
            )

        self._set_data(key=_Keys.JUMP_TO_STAR_SYSTEM, value=value)

    @property
    def __output_queue(self) -> Queue:
        """Get OutputDispatcher queue for Disco2.

        ### Returns:
        Queue - Queue registered with OutputDispatcher.

        ### Raises:
        * RuntimeError: If output queue is not initialized.
        """
        queue_obj: Optional[Queue] = self._get_data(
            key=_Keys.DISP_OUTPUT_QUEUE, default_value=None
        )
        if queue_obj is None:
            raise Raise.error(
                "Input queue not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue_obj

    @property
    def __output_stop_event(self) -> threading.Event:
        """Get OutputDispatcher stop event.

        ### Returns:
        threading.Event - Stop event for output listener thread.

        ### Raises:
        * RuntimeError: If stop event is not initialized.
        """
        stop_event: Optional[threading.Event] = self._get_data(
            key=_Keys.DISP_OUTPUT_STOP, default_value=None
        )
        if stop_event is None:
            raise Raise.error(
                "Output stop event not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return stop_event

    @property
    def __star_system_label(self) -> tk.Label:
        """Get the star system label widget.

        ### Returns:
        tk.Label - The label widget for displaying the current star system.

        ### Raises:
        * RuntimeError: If star system label is not initialized.
        """
        label: Optional[tk.Label] = self._get_data(
            key=_Keys.SS_LABEL, default_value=None
        )
        if label is None:
            raise Raise.error(
                "Star system label not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return label

    # #[PRIVATE METHODS]###################################################################
    def __edmc_plugin_app_action(self) -> None:
        """Get EDMC plugin app action.

        ### Returns:
        None - Placeholder for EDMC plugin app method.
        """
        self.logger.message_info = "EDMC plugin app action invoked"
        self._main_dialog.show()

    def __enrich_star_system_from_db(self, star_system: StarSystem) -> None:
        """Enrich StarSystem object with data from database.

        Queries database for star_class, body_count, and scanned_body_count
        using system_address as identifier. Updates StarSystem properties
        with retrieved data.

        ### Arguments:
        * star_system: StarSystem - The star system object to enrich.
        """
        from disco2.comm.messages import DbQueryMessage, DbResponseMessage
        from queue import Queue, Empty

        # Skip if no system_address
        if star_system.system_address is None:
            self.logger.message_debug = "Cannot enrich: system_address is None"
            return

        # Create reply queue
        reply_queue: Queue = Queue()

        # Build query
        query = DbQueryMessage(
            query_object={
                "type": "system_enrichment",
                "system_address": star_system.system_address,
            },
            reply_queue=reply_queue,
        )

        # Send to DbProcessor
        self._dispatcher.input_dispatcher.input_queue.put(query)

        # Wait for response with timeout
        try:
            response: DbResponseMessage = reply_queue.get(timeout=3.0)

            if response.status == "OK" and response.data:
                # Update star_system with DB data
                data: Optional[Union[Dict[str, Any], List]] = response.data
                if not data:
                    self.logger.message_debug = f"No DB data found for system_address {star_system.system_address}"
                    raise Empty()
                if isinstance(data, List):
                    self.logger.message_warning = f"Unexpected list data for system_address {star_system.system_address}"
                    raise Empty()  # No data found for system_address

                if data.get("star_class") is not None:
                    star_system.star_class = data["star_class"]

                if data.get("body_count") is not None:
                    star_system.body_count = data["body_count"]

                if data.get("scanned_body_count") is not None:
                    star_system.scanned_body_count = data["scanned_body_count"]

                self.logger.message_debug = (
                    f"Enriched {star_system.star_system}: "
                    f"star_class={star_system.star_class}, "
                    f"body_count={star_system.body_count}, "
                    f"scanned={star_system.scanned_body_count}"
                )
                # update UI with enriched data
                self.__update_location(star_system)
            elif response.status == "ERROR":
                self.logger.message_warning = (
                    f"DB enrichment failed: {response.error_msg}"
                )
            else:
                self.logger.message_debug = (
                    f"No DB data found for system_address {star_system.system_address}"
                )

        except Empty:
            self.logger.message_warning = (
                f"DB enrichment timeout for system {star_system.star_system}"
            )

    def __output_listener(self) -> None:
        """Worker thread for OutputDispatcher messages."""
        from disco2.comm.messages import DiscoMessage, GuiUpdateMessage, ScanMessage

        stop_event: threading.Event = self.__output_stop_event
        queue_obj: Queue = self.__output_queue

        self.logger.message_info = "Output listener started"
        while not stop_event.is_set():
            try:
                msg: DiscoMessage = queue_obj.get(timeout=0.2)
            except queue.Empty:
                continue

            if isinstance(msg, LocationMessage):
                star_system: Union[CurrentStarSystem, JumpToStarSystem] = (
                    msg.star_system
                )

                # Enrich with DB data if it's JumpToStarSystem or CurrentStarSystem
                if isinstance(star_system, (JumpToStarSystem, CurrentStarSystem)):
                    self.__enrich_star_system_from_db(star_system)

                self.logger.message_debug = f"Output LocationMessage received for system: {star_system.star_system}"
                self.__update_location(star_system)
            elif isinstance(msg, ScanMessage):
                self.logger.message_debug = (
                    f"Output ScanMessage received for system: {msg.star_system}"
                )
                # For now, we just log the scan message. In the future, we could update the UI with scan progress or results.
                if (
                    msg.star_system
                    and msg.star_system == self.__current_star_system.star_system
                ):
                    self.logger.message_debug = (
                        f"ScanMessage is for current system: {msg.star_system}"
                    )
                    requested_system: CurrentStarSystem = copy.deepcopy(
                        self.__current_star_system
                    )
                    self.__enrich_star_system_from_db(requested_system)
                    self.__update_location(requested_system)
            else:
                self.logger.message_debug = (
                    f"Output message received: {type(msg).__name__}"
                )

        self.logger.message_info = "Output listener stopped"

    def __start_output_listener(self) -> None:
        """Initialize and start the output listener thread."""
        stop_event = threading.Event()
        self._set_data(
            key=_Keys.DISP_OUTPUT_STOP,
            value=stop_event,
            set_default_type=threading.Event,
        )
        thread = threading.Thread(
            target=self.__output_listener, name="OutputListener", daemon=True
        )
        self._set_data(
            key=_Keys.DISP_OUTPUT_THREAD,
            value=thread,
            set_default_type=threading.Thread,
        )
        thread.start()

    def __stop_output_listener(self) -> None:
        """Stop the output listener thread."""
        stop_event: Optional[threading.Event] = self._get_data(
            key=_Keys.DISP_OUTPUT_STOP, default_value=None
        )
        if stop_event:
            stop_event.set()

        thread: Optional[threading.Thread] = self._get_data(
            key=_Keys.DISP_OUTPUT_THREAD, default_value=None
        )
        if thread and thread.is_alive():
            thread.join(timeout=1.0)

    def __update_location(self, location: StarSystem) -> None:
        """Update location labels in the GUI.

        ### Arguments:
        * location: StarSystem - The current star system data structure.
        """
        if location is None:
            return

        # Check if labels are initialized (lazy initialization - might not exist yet in unit tests)
        try:
            star_system_label: tk.Label = self.__star_system_label
            jump_to_label: tk.Label = self.__jump_to_label
        except RuntimeError:
            self.logger.message_debug = (
                "Location labels not initialized yet, skipping update"
            )
            return

        # get prefix
        prefix: str = ""
        # scoopable star systems are more interesting, so we add a fuel pump emoji as a prefix to make them stand out in the UI
        if location.is_fuel_scoopable:
            prefix = f"⛽{prefix}"
        else:
            prefix = ""

        # get suffix
        suffix: str = ""
        body_count = "??"
        scanned_body_count = "??"
        if location.body_count is not None:
            body_count = str(location.body_count)
        if location.scanned_body_count is not None:
            scanned_body_count = str(location.scanned_body_count)
        suffix = f"[{scanned_body_count}/{body_count}]"

        if isinstance(location, CurrentStarSystem):
            self.__current_star_system = location
            name: str = location.star_system if location.star_system else ""
            if name:
                self.__star_system_label.config(text=f"{prefix} {name} {suffix}")
            else:
                self.__star_system_label.config(text="")
        elif isinstance(location, JumpToStarSystem):
            self.__jump_to_star_system = location
            name: str = location.star_system if location.star_system else ""
            if name:
                self.__jump_to_label.config(text=f"{prefix} {name} {suffix}")
            else:
                self.__jump_to_label.config(text="")


# #[EOF]#######################################################################
