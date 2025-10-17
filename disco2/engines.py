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

# #[Classes]###################################################################


class _Keys(object, metaclass=ReadOnlyClass):
    """Disco2 keys class."""

    EJD: str = "__ed_journal_dispatcher__"
    EJD_QUEUE: str = "__ed_journal_dispatcher_queue__"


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
