# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-03-22

Purpose: Application lifecycle manager for Disco2 EDMC plugin.

Provides the App class which manages plugin initialization, logging
infrastructure, and service lifecycle. Handles plugin directory setup,
logger engine configuration, and LoggingServer management.
"""

import time
from disco2 import __author__, __author_email__, __plugin_name__, __version_string__
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.edmctool.logs2 import (
    LoggerEngineConfig,
    LoggingServer,
)
from disco2.jsktoolbox.raisetool import Raise

from inspect import currentframe
from typing import Optional, TYPE_CHECKING, cast

if TYPE_CHECKING:
    from disco2.comm.dispatcher import Dispatcher

from disco2.jsktoolbox.systemtool import Path, PathChecker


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

    class __Keys(object, metaclass=ReadOnlyClass):
        """App keys class."""

        DEBUG: str = "__debug_mode__"
        DISP: str = "__dispatcher__"
        LOGGER_ENGINE_CONFIG: str = "__logger_engine_config__"
        LOG_SRV: str = "__logging_server__"
        PLUGIN_DIR: str = "__plugin_directory__"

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
            key=self.__Keys.PLUGIN_DIR,
            value="/tmp",
            set_default_type=str,
        )

        # logging server
        # type is Optional[LoggingServer] because it starts as None
        # and is only initialized in commit()
        self._set_data(
            key=self.__Keys.LOG_SRV,
            value=None,
            set_default_type=Optional[LoggingServer],
        )

        # logger engine config placeholder
        self._set_data(
            key=self.__Keys.LOGGER_ENGINE_CONFIG,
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
        debug: Optional[bool] = self._get_data(key=self.__Keys.DEBUG)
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
            key=self.__Keys.DEBUG,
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

        dispatcher: Optional[Dispatcher] = self._get_data(self.__Keys.DISP)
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
            key=self.__Keys.DISP,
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
            key=self.__Keys.LOGGER_ENGINE_CONFIG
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
        log_srv: Optional[LoggingServer] = self._get_data(key=self.__Keys.LOG_SRV)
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
        dir: Optional[str] = self._get_data(key=self.__Keys.PLUGIN_DIR)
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
            key=self.__Keys.PLUGIN_DIR,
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
            key=self.__Keys.LOG_SRV,
            value=None,
            set_default_type=Optional[LoggingServer],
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
            key=self.__Keys.DISP,
            value=value,
            set_default_type=Dispatcher,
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
            key=self.__Keys.LOG_SRV,
            value=log_srv,
        )


# #[EOF]###############################################################################
