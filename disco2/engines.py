# -*- coding: utf-8 -*-
"""
engines.py
Author : Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 22.03.2025, 14:52:06

Purpose: Disco2 engines.
"""

# #[Modules]###################################################################

from inspect import currentframe
from typing import Dict, Any, Tuple, Optional
from queue import Queue

from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.edmctool.base import BLogClient, BLogProcessor
from disco2.jsktoolbox.edmctool.logs import LogLevels, LogClient, LogProcessor, Log
from disco2.jsktoolbox.edmctool.ed_keys import EDKeys
from disco2.jsktoolbox.edmctool.edsm_keys import EdsmKeys
from disco2.jsktoolbox.tktool.base import TkBase
from disco2.jsktoolbox.tktool.widgets import CreateToolTip
from disco2.jsktoolbox.tktool.widgets import (
    VerticalScrolledTkFrame,
    VerticalScrolledTtkFrame,
)
from disco2.jsktoolbox.tktool.widgets import StatusBarTkFrame, StatusBarTtkFrame
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.basetool.threads import ThBaseObject
from disco2.jsktoolbox.basetool.data import BData

from disco2.jsktoolbox.edmctool.logs2 import LoggingServer, LoggingComponentMixin

# import version and author info
from disco2 import __version_string__, __author__, __author_email__, __plugin_name__

# #[Classes]###################################################################


class _Keys(object, metaclass=ReadOnlyClass):
    """Disco2 keys class."""

    EJD: str = "__ed_journal_dispatcher__"
    EJD_QUEUE: str = "__ed_journal_dispatcher_queue__"
    LOG_SRV: str = "__logging_server__"
    PLUGIN_DIR: str = "__plugin_directory__"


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

    def __logging_srv_initialization(self) -> None:
        """Initialize logging server."""
        log_srv = None  # LoggingServer()

        self._set_data(
            key=_Keys.LOG_SRV,
            value=log_srv,
            set_default_type=LoggingServer,
        )

    @property
    def plugin_dir(self) -> Optional[str]:
        """Get plugin directory.

        ### Returns:
        * Optional[str] - The plugin directory.
        """
        plugin_dir: Optional[str] = self._get_data(key=_Keys.PLUGIN_DIR)
        if plugin_dir is None:
            raise Raise.error(
                "Plugin directory not set",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return plugin_dir

    @plugin_dir.setter
    def plugin_dir(self, value: str) -> None:
        """Set plugin directory.

        ### Arguments:
        * value: str - The plugin directory.
        """
        if value is None or not isinstance(value, str) or value == "":
            raise Raise.error(
                "Invalid plugin directory",
                ValueError,
                self._c_name,
                currentframe(),
            )

        self._set_data(
            key=_Keys.PLUGIN_DIR,
            value=value,
        )


class EdJournalDispatcher(ThBaseObject, BLogClient):
    """ED Journal dispatcher class."""

    def __init__(self) -> None:
        """Initialize EDJournalDispatcher object."""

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
            cmdr, journal = self.queue.get()
            self._process_entry(cmdr, journal)


class Disco2(BLogProcessor, BLogClient):
    """Disco2 main class."""

    def __init__(self) -> None:
        """Initialize Disco2 object."""

        # Initialize journal dispatcher
        self._set_data(
            key=_Keys.EJD,
            value=EdJournalDispatcher(),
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
