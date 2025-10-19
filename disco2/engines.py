# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-03-22

Purpose: Core application engine for Disco2 EDMC plugin.

This module provides the fundamental infrastructure for the Disco2 plugin:
- Application lifecycle management (App class)
- Advanced logging system integration (LoggingServer)
- Journal event coordination (Disco2 class)
- Background journal processing (EdJournalDispatcher class)

The module integrates with EDMC's plugin API and provides a three-tier
architecture: Application → Controller → Worker, enabling non-blocking
journal event processing with comprehensive logging capabilities.
"""

# #[Modules]###################################################################

from inspect import currentframe
from os import path
import queue
import threading
import time
from typing import Dict, Any, Tuple, Optional, cast
from queue import Queue

from .jsktoolbox.attribtool import ReadOnlyClass
from .jsktoolbox.edmctool.base import BLogClient, BLogProcessor
from .jsktoolbox.edmctool.logs import LogLevels, LogClient, LogProcessor, Log
from .jsktoolbox.edmctool.ed_keys import EDKeys
from .jsktoolbox.edmctool.edsm_keys import EdsmKeys
from .jsktoolbox.tktool.base import TkBase
from .jsktoolbox.tktool.widgets import CreateToolTip
from .jsktoolbox.tktool.widgets import (
    VerticalScrolledTkFrame,
    VerticalScrolledTtkFrame,
)
from .jsktoolbox.tktool.widgets import StatusBarTkFrame, StatusBarTtkFrame
from .jsktoolbox.raisetool import Raise
from .jsktoolbox.basetool.threads import ThBaseObject
from .jsktoolbox.basetool.data import BData

from .jsktoolbox.edmctool.logs2 import (
    LoggingServer,
    LoggingComponentMixin,
    LoggerEngineConfig,
)

from .jsktoolbox.systemtool import PathChecker, Path

# import version and author info
from . import __version_string__, __author__, __author_email__, __plugin_name__


# #[Classes]###################################################################


class _Keys(object, metaclass=ReadOnlyClass):
    """Disco2 keys class."""

    BACKGROUND_WORKERS: str = "__background_workers__"
    DEBUG: str = "__debug_mode__"
    EJD: str = "__ed_journal_dispatcher__"
    EJD_QUEUE: str = "__ed_journal_dispatcher_queue__"
    LOGGER_ENGINE_CONFIG: str = "__logger_engine_config__"
    LOG_SRV: str = "__logging_server__"
    PLUGIN_DIR: str = "__plugin_directory__"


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

    def __init__(self) -> None:
        """Initialize App object.

        Sets up default values for plugin directory, logging server,
        and logger engine configuration. Services are not started until
        commit() and start() are called.
        """
        # Initialize base data

        # plugin directory
        # WARNING: this default will be overridden by plugin_dir setter
        # in plugin_start3() function, this is key to proper initialization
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

    @property
    def logging_server(self) -> LoggingServer:
        """Get logging server.

        ### Returns:
        * LoggingServer - The logging server.
        """
        log_srv = self._get_data(key=_Keys.LOG_SRV)
        if not log_srv or not isinstance(log_srv, LoggingServer):
            raise Raise.error(
                "Logging server not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return log_srv

    @property
    def logger_engine_config(self) -> LoggerEngineConfig:
        """Get logger engine config.

        ### Returns:
        * LoggerEngineConfig - The logger engine config.
        """
        lec: Optional[LoggerEngineConfig] = self._get_data(
            key=_Keys.LOGGER_ENGINE_CONFIG
        )
        if not lec or not isinstance(lec, LoggerEngineConfig):
            raise Raise.error(
                "Logger engine config not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return lec

    @property
    def debug(self) -> bool:
        """Get debug mode.

        ### Returns:
        * bool - The debug mode.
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
    def plugin_name(self) -> str:
        """Get plugin name.

        ### Returns:
        * str - The plugin name.
        """
        return __plugin_name__

    @property
    def plugin_version(self) -> str:
        """Get plugin version.

        ### Returns:
        * str - The plugin version.
        """
        return __version_string__

    @property
    def plugin_author(self) -> str:
        """Get plugin author.

        ### Returns:
        * str - The plugin author.
        """
        return __author__

    @property
    def plugin_author_email(self) -> str:
        """Get plugin author email.

        ### Returns:
        * str - The plugin author email.
        """
        return __author_email__

    @property
    def plugin_dir(self) -> str:
        """Get plugin directory.

        ### Returns:
        * str - The plugin directory.
        """
        dir: Optional[str] = self._get_data(key=_Keys.PLUGIN_DIR)
        if not dir or not isinstance(dir, str):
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


class EdJournalDispatcher(ThBaseObject, LoggingComponentMixin):
    """ED Journal dispatcher for background journal event processing.

    Background worker thread that processes queued journal events without
    blocking the EDMC main thread. Implements the worker tier of the
    application architecture.

    Inherits from:
    - ThBaseObject: Provides thread control (stopped flag and lifecycle)
    - LoggingComponentMixin: Provides automatic logger attachment

    The _process_entry() method should be overridden in subclasses to
    implement custom journal event processing logic.
    """

    _thread: Optional[threading.Thread] = None

    def __init__(self, server: LoggingServer) -> None:
        """Initialize EDJournalDispatcher object.

        ### Arguments:
        * server: LoggingServer - Active logging server for logger attachment.
        """

        self._stop_event = threading.Event()
        self._thread = None
        self._debug = False
        if server._debug:
            self._debug = True

        # Attach logger
        self.attach_logger(server=server, name=self._c_name)

        # Initialize journal dispatcher queue
        self._set_data(
            key=_Keys.EJD_QUEUE,
            value=Queue(),
            set_default_type=Queue,
        )

    def start(self) -> None:
        """Start the background worker thread."""
        if self._thread and self._thread.is_alive():
            return

        self.logger.message_info = "Starting ED Journal Dispatcher"
        self._thread = threading.Thread(
            target=self._run, name="EdJournalDispatcherThread", daemon=False
        )
        self._thread.start()

    def stop(self) -> None:
        """Stop the background worker thread."""
        if self._thread and self._thread.is_alive():
            self.logger.message_info = "Stopping ED Journal Dispatcher"
            if self._stop_event:
                self._stop_event.set()
                # self.queue.put((None, None))  # Unblock queue.get()
            self._thread.join()
            time.sleep(0.2)  # Allow thread to stop

    @property
    def queue(self) -> Queue:
        """Get journal dispatcher queue.

        ### Returns:
        * Queue - The journal event queue.
        """
        queue: Optional[Queue] = self._get_data(key=_Keys.EJD_QUEUE)
        if not queue or not isinstance(queue, Queue):
            raise Raise.error(
                "Journal dispatcher queue not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue

    def _process_entry(self, cmdr: str, journal: Dict[str, Any]) -> None:
        """Process single journal entry.

        Protected method that handles processing of individual journal events.
        Default implementation does nothing - override in subclasses to add
        custom journal event processing logic.

        This method runs in the background worker thread, so it's safe to
        perform blocking operations without affecting EDMC responsiveness.

        ### Arguments:
        * cmdr: str - The current commander name.
        * journal: Dict[str, Any] - The journal event data dictionary.
        """
        self.logger.message_debug = (
            f"Processing journal entry for cmdr '{cmdr}': {journal}"
        )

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
                cmdr, journal = self.queue.get(timeout=0.2)
            except queue.Empty:
                continue
            self._process_entry(cmdr, journal)


class Disco2(LoggingComponentMixin):
    """Main controller for Disco2 plugin journal event coordination.

    Coordinates journal event processing by dispatching events to the
    background EdJournalDispatcher worker. Implements the controller tier
    of the application architecture.

    Inherits LoggingComponentMixin for automatic logger attachment,
    providing access to logging methods via self.logger.

    Typical usage:
        disco = Disco2(server=app.logging_server)
        disco.logger.message_info = "Plugin initialized"
        disco.journal_dispatcher(cmdr, journal_entry)
    """

    def __init__(self, server: LoggingServer) -> None:
        """Initialize Disco2 object.

        ### Arguments:
        * server: LoggingServer - Active logging server for logger attachment.
        """

        # Attach logger
        self.attach_logger(server=server, name=self._c_name)

        # Initialize journal dispatcher
        self._set_data(
            key=_Keys.EJD,
            value=EdJournalDispatcher(server),
            set_default_type=EdJournalDispatcher,
        )

        # Start journal dispatcher
        self._journal_dispatcher.start()

    def stop(self) -> None:
        """Stop the Disco2 plugin.

        ### Returns:
        None
        """
        self.logger.message_info = "Stopping Disco2 plugin"
        self._journal_dispatcher.stop()

    def journal_dispatcher(self, cmdr: str, journal: Dict[str, Any]) -> None:
        """Dispatch journal events to background processor.

        Non-blocking method that queues journal events for processing by
        the EdJournalDispatcher worker thread. This ensures the EDMC main
        thread remains responsive while journal events are processed.

        This method should be called from EDMC's journal_entry() callback
        to forward journal events to the plugin's processing pipeline.

        ### Arguments:
        * cmdr: str - The current commander name.
        * journal: Dict[str, Any] - The journal event data dictionary.
        """
        dispatcher: EdJournalDispatcher = self._journal_dispatcher
        dispatcher.queue.put((cmdr, journal))

    # #[Protected properties]##################################################

    @property
    def _journal_dispatcher(self) -> EdJournalDispatcher:
        """Get journal dispatcher.

        ### Returns:
        * EdJournalDispatcher - The journal dispatcher.
        """
        dispatcher = self._get_data(_Keys.EJD)
        if not isinstance(dispatcher, EdJournalDispatcher):
            raise Raise.error(
                "Journal dispatcher not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return dispatcher


# #[EOF]#######################################################################
