# -*- coding: utf-8 -*-
"""
engines.py
Author : Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 22.03.2025, 14:52:06

Purpose: Disco2 engines.
"""

# #[Modules]###################################################################

from inspect import currentframe
from os import path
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

    EJD: str = "__ed_journal_dispatcher__"
    EJD_QUEUE: str = "__ed_journal_dispatcher_queue__"
    LOG_SRV: str = "__logging_server__"
    PLUGIN_DIR: str = "__plugin_directory__"
    LOGGER_ENGINE_CONFIG: str = "__logger_engine_config__"
    DEBUG: str = "__debug_mode__"
    BACKGROUND_WORKERS: str = "__background_workers__"


class App(BData):
    """Disco2 application class."""

    def __init__(self) -> None:
        """Initialize App object."""
        self._set_data(
            key=_Keys.PLUGIN_DIR,
            value=None,
            set_default_type=Optional[str],
        )

        self._set_data(
            key=_Keys.LOG_SRV, value=None, set_default_type=Optional[LoggingServer]
        )

        self._set_data(
            key=_Keys.LOGGER_ENGINE_CONFIG,
            value=LoggerEngineConfig(),
            set_default_type=LoggerEngineConfig,
        )

    def commit(self) -> None:
        """Commit App initialization."""
        self.__logging_srv_initialization()

    def __logging_srv_initialization(self) -> None:
        """Initialize logging server."""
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

        self._set_data(
            key=_Keys.LOG_SRV,
            value=log_srv,
            set_default_type=LoggingServer,
        )

    def start(self) -> None:
        """Start application services."""
        # if self._get_data(key=_Keys.BACKGROUND_WORKERS):
        #     raise Raise.error(
        #         "Application services already started",
        #         RuntimeError,
        #         self._c_name,
        #         currentframe(),
        #     )

        # Start logging server
        server = self.logging_server
        server.start()
        time.sleep(0.2)  # Allow logging server to start

        # # Start background worker
        # worker = LogsBackgroundWorker(
        #     server=self.logging_server,
        #     worker_id=1,
        #     interval=0.5,
        #     debug=self.debug,
        # )
        # worker.start()

        # self._set_data(
        #     key=_Keys.BACKGROUND_WORKERS,
        #     value=worker,
        #     set_default_type=LogsBackgroundWorker,
        # )

    def stop(self) -> None:
        """Stop application services."""
        # # Stop background worker
        # worker: Optional[LogsBackgroundWorker] = self._get_data(
        #     key=_Keys.BACKGROUND_WORKERS
        # )
        # if worker:
        #     worker.stop()
        #     self._delete_data(key=_Keys.BACKGROUND_WORKERS)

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
        lec = self._get_data(key=_Keys.LOGGER_ENGINE_CONFIG)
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
        debug = self._get_data(key=_Keys.DEBUG)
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
        plugin_dir = self._get_data(key=_Keys.PLUGIN_DIR)
        if plugin_dir is None:
            plugin_dir = ""
        return cast(str, plugin_dir)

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


class EdJournalDispatcher(ThBaseObject,LoggingComponentMixin):
    """ED Journal dispatcher class."""

    def __init__(self, server: LoggingServer) -> None:
        """Initialize EDJournalDispatcher object."""

        # Attach logger
        self.attach_logger(server=server, name=self._c_name)
        
        # Initialize journal dispatcher queue
        self._set_data(
            key=_Keys.EJD_QUEUE,
            value=Queue(),
            set_default_type=Queue,
        )

    @property
    def queue(self) -> Queue:
        """Get journal dispatcher queue.

        ### Returns:
        * Queue - The journal event queue.
        """
        return self._get_data(key=_Keys.EJD_QUEUE)  # type: ignore

    def _process_entry(self, cmdr: str, journal: Dict[str, Any]) -> None:
        """Process single journal entry.

        ### Arguments:
        * cmdr: str - The current commander.
        * journal: Dict[str, Any] - The journal event.
        """
        pass

    def run(self) -> None:
        """Run loop."""
        while not self.stopped:
            cmdr, journal = self.queue.get(timeout=0.2)
            self._process_entry(cmdr, journal)


class Disco2(LoggingComponentMixin):
    """Disco2 main class."""

    def __init__(self, server: LoggingServer) -> None:
        """Initialize Disco2 object."""

        # Attach logger
        self.attach_logger(server=server, name=self._c_name)

        # Initialize journal dispatcher
        self._set_data(
            key=_Keys.EJD,
            value=EdJournalDispatcher(server),
            set_default_type=EdJournalDispatcher,
        )

    def journal_dispatcher(self, cmdr: str, journal: Dict[str, Any]) -> None:
        """Dispatch journal events.

        ### Arguments:
        * cmdr: str - The current commander.
        * journal: Dict[str, Any] - The journal event.
        """
        dispatcher: EdJournalDispatcher = self.__journal_dispatcher
        dispatcher.queue.put((cmdr, journal))

    # #[Private properties]####################################################

    @property
    def __journal_dispatcher(self) -> EdJournalDispatcher:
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
