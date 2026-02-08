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
import queue
import threading
import time
from typing import Any, Dict, Optional, Tuple
from queue import Queue

from disco2.core import App
from disco2.keys import EDEventNames, EDMCEventFilter, EDKeys

from .jsktoolbox.attribtool import ReadOnlyClass
from .jsktoolbox.raisetool import Raise
from .jsktoolbox.basetool import ThBaseObject
from .jsktoolbox.edmctool.logs2 import LoggingComponentMixin


# #[Classes]###################################################################


class _Keys(object, metaclass=ReadOnlyClass):
    """Disco2 keys class."""

    JOURNAL_QUEUE_IDENTIFIER: str = "__ed_journal_dispatcher_queue__"
    DATABASE_QUEUE_IDENTIFIER: str = "__ed_database_dispatcher_queue__"
    SCREENSHOT_QUEUE_IDENTIFIER: str = "__ed_screenshot_dispatcher_queue__"
    STARSYSTEM_QUEUE_IDENTIFIER: str = "__ed_starsystem_dispatcher_queue__"
    THREAD: str = "__thread__"


class EdJournalDispatcher(ThBaseObject, LoggingComponentMixin):
    """ED Journal dispatcher for background journal event processing.

    Background worker thread that processes queued journal events without
    blocking the EDMC main thread. Implements the worker tier of the
    application architecture.

    Inherits from:
    - ThBaseObject: Provides thread control (stopped flag and lifecycle)
    - LoggingComponentMixin: Provides automatic logger attachment
    - BData: Provides type-safe data storage (via ThBaseObject)

    The _process_entry() method should be overridden in subclasses to
    implement custom journal event processing logic.
    """

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, app: App) -> None:
        """Initialize EDJournalDispatcher object.

        ### Arguments:
        * app: App - Application instance providing logging server and configuration.
        """
        # Initialize thread control - use properties from ThBaseObject
        self._stop_event = threading.Event()
        self._debug = app.debug

        # Initialize thread storage
        self._set_data(
            key=_Keys.THREAD,
            value=None,
            set_default_type=Optional[threading.Thread],
        )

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

        # Initialize picture converter dispatcher queue
        self._set_data(
            key=_Keys.SCREENSHOT_QUEUE_IDENTIFIER,
            value=Queue(),
            set_default_type=Queue,
        )

        # Initialize star system dispatcher queue
        self._set_data(
            key=_Keys.STARSYSTEM_QUEUE_IDENTIFIER,
            value=Queue(),
            set_default_type=Queue,
        )

    # #[PUBLIC METHODS]####################################################################
    def start(self) -> None:
        """Start the background worker thread."""
        thread: Optional[threading.Thread] = self._get_data(key=_Keys.THREAD)
        if thread and thread.is_alive():
            return

        self.logger.message_info = "Starting ED Journal Dispatcher"
        thread = threading.Thread(
            target=self._run, name="EdJournalDispatcherThread", daemon=False
        )
        self._set_data(key=_Keys.THREAD, value=thread)
        thread.start()

    def stop(self) -> None:
        """Stop the background worker thread."""
        thread: Optional[threading.Thread] = self._get_data(key=_Keys.THREAD)
        if thread and thread.is_alive():
            self.logger.message_info = "Stopping ED Journal Dispatcher"
            # Use property from ThBaseObject
            if self._stop_event:
                self._stop_event.set()
            thread.join()
            time.sleep(0.2)  # Allow thread to stop

    # #[PROTECTED METHODS]#################################################################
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
            self.logger.message_debug = (
                f"Queuing database operation for journal event: {journal.get(EDKeys.EVENT)}"
            )
            self.database_dispatch_queue.put((cmdr, journal))
        elif journal.get(EDKeys.EVENT) in (
            list(EDMCEventFilter.screenshot_event_filter.keys())
        ):
            self.logger.message_debug = (
                f"Queuing picture converter operation for journal event: {journal.get(EDKeys.EVENT)}"
            )
            self.screenshot_dispatch_queue.put((cmdr, journal))
        else:
            self.logger.message_debug = (
                f"No specific processor for journal event: {journal.get(EDKeys.EVENT)}"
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
                cmdr, journal = self.journal_dispatch_queue.get(timeout=0.2)
            except queue.Empty:
                continue
            self._process_entry(cmdr, journal)

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def database_dispatch_queue(self) -> Queue:
        """Get database dispatcher queue.

        ### Returns:
        Queue - The database operation queue.
        """
        queue: Optional[Queue] = self._get_data(key=_Keys.DATABASE_QUEUE_IDENTIFIER)
        if queue is None:
            raise Raise.error(
                "Database dispatcher queue not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue

    @property
    def journal_dispatch_queue(self) -> Queue:
        """Get journal dispatcher queue.

        ### Returns:
        Queue - The journal event queue.
        """
        queue: Optional[Queue] = self._get_data(key=_Keys.JOURNAL_QUEUE_IDENTIFIER)
        if queue is None:
            raise Raise.error(
                "Journal dispatcher queue not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue

    @property
    def screenshot_dispatch_queue(self) -> Queue:
        """Get screenshot dispatcher queue.

        ### Returns:
        Queue - The screenshot operation queue.
        """
        queue: Optional[Queue] = self._get_data(key=_Keys.SCREENSHOT_QUEUE_IDENTIFIER)
        if queue is None:
            raise Raise.error(
                "Screenshot dispatcher queue not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue

    @property
    def starsystem_dispatch_queue(self) -> Queue:
        """Get star system dispatcher queue.

        ### Returns:
        Queue - The star system operation queue.

        ### Raises:
        * RuntimeError: Star system dispatcher queue not properly initialized.
        """
        queue: Optional[Queue] = self._get_data(key=_Keys.STARSYSTEM_QUEUE_IDENTIFIER)
        if queue is None:
            raise Raise.error(
                "Star system dispatcher queue not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue


# #[EOF]#######################################################################
