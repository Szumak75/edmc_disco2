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
from typing import Dict, Any, Tuple, Optional
from queue import Queue

from disco2.core import App
from disco2.keys import EDEventNames, EDMCEventFilter, EDKeys

from .jsktoolbox.attribtool import ReadOnlyClass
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

from .jsktoolbox.edmctool.logs2 import (
    LoggingServer,
    LoggingComponentMixin,
)


# #[Classes]###################################################################


class _Keys(object, metaclass=ReadOnlyClass):
    """Disco2 keys class."""

    JOURNAL_QUEUE_IDENTIFIER: str = "__ed_journal_dispatcher_queue__"
    DATABASE_QUEUE_IDENTIFIER: str = "__ed_database_dispatcher_queue__"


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

    def __init__(self, app: App) -> None:
        """Initialize EDJournalDispatcher object.

        ### Arguments:
        * app: App - Application instance providing logging server and configuration.
        """

        self._stop_event = threading.Event()
        self._thread = None
        self._debug = False
        if app.debug:
            self._debug = True

        # Attach logger
        self.attach_logger(server=app.logging_server, name=self._c_name)

        # Initialize journal dispatcher queue
        self._set_data(
            key=_Keys.JOURNAL_QUEUE_IDENTIFIER,
            value=Queue(),
            set_default_type=Queue,
        )

        # Initialize database dispatcher queue
        self._set_data(
            key=_Keys.DATABASE_QUEUE_IDENTIFIER,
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
    def journal_dispatch_queue(self) -> Queue:
        """Get journal dispatcher queue.

        ### Returns:
        Queue - The journal event queue.
        """
        queue: Optional[Queue] = self._get_data(key=_Keys.JOURNAL_QUEUE_IDENTIFIER)
        if not queue or not isinstance(queue, Queue):
            raise Raise.error(
                "Journal dispatcher queue not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue

    @property
    def database_dispatch_queue(self) -> Queue:
        """Get database dispatcher queue.

        ### Returns:
        Queue - The database operation queue.
        """
        queue: Optional[Queue] = self._get_data(key=_Keys.DATABASE_QUEUE_IDENTIFIER)
        if not queue or not isinstance(queue, Queue):
            raise Raise.error(
                "Database dispatcher queue not properly initialized",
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

        # Database Processor Placeholder
        if journal.get(EDKeys.EVENT) in (
            list(EDMCEventFilter.jump_and_scan_event_filter.keys())
            + list(EDMCEventFilter.body_signals_event_filter.keys())
            + list(EDMCEventFilter.star_system_data_container_event_filter.keys())
        ):
            self.logger.message_debug = f"Queuing database operation for journal event: {journal.get(EDKeys.EVENT)}"
            self.database_dispatch_queue.put((cmdr, journal))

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
                cmdr, journal = self.journal_dispatch_queue.get(timeout=0.2)
            except queue.Empty:
                continue
            self._process_entry(cmdr, journal)


# #[EOF]#######################################################################
