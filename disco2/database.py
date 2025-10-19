# -*- coding: utf-8 -*-
"""
database.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-10-19

Purpose: Database management and processing for disco2 plugin.

Provides database infrastructure using Pony ORM for persistent storage
of exploration data. Includes DatabaseManager for connection management
and DbProcessor for background database operations.
"""
from inspect import currentframe
from pathlib import Path
import queue
from queue import Queue
import sys
import threading
import time

from typing import TYPE_CHECKING, Any, Optional
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin, LoggingServer
from disco2.jsktoolbox.basetool.threads import ThBaseObject

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# Setup pony312 module aliases
import disco2.pony312

sys.modules["pony"] = disco2.pony312
import disco2.pony312.orm
import disco2.pony312.orm.dbproviders

sys.modules["pony.orm"] = disco2.pony312.orm
sys.modules["pony.orm.dbproviders"] = disco2.pony312.orm.dbproviders

from disco2.pony312.orm.core import (
    Database,
    PrimaryKey,
    Required,
    Set,
    db_session,
    select,
    avg,
    sql_debug,
)

if TYPE_CHECKING:
    from disco2.core import App


class _Keys(object, metaclass=ReadOnlyClass):
    """Disco2 database keys class."""

    DB_PATH: str = "__database_path__"
    DB: str = "__database__"
    DB_QUEUE: str = "__database_queue__"


class DatabaseManager(LoggingComponentMixin):
    """Database manager for initializing the database."""

    def __init__(self, app: "App") -> None:
        """Initialize DatabaseManager.

        ### Arguments:
        * app: App - Application instance with logging server and configuration.
        """

        # Attach logger
        self.attach_logger(server=app.logging_server, name=self._c_name)

        db_path = f"{app.plugin_dir}/data/disco2_database.db"
        self._set_data(key=_Keys.DB_PATH, value=db_path, set_default_type=str)

        # self.connection = self._connect_to_database(db_path)

    def _create_database(self) -> None:
        """Establish a database connection.

        ### Arguments:
        * path: str - The path to the database file.

        ### Returns:
        * DatabaseConnection - The established database connection.
        """
        # Implementation for establishing a database connection

        # db=Database()

    @property
    def db_path(self) -> str:
        """Get the database path.

        ### Returns:
        * str - The path to the database file.
        """
        db_path: Optional[str] = self._get_data(key=_Keys.DB_PATH, default="")
        if not db_path:
            raise Raise.error(
                "Database path is not set.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return db_path


class DbProcessor(ThBaseObject, LoggingComponentMixin):
    """Database processor for reading journal entries and processing database operations."""

    _thread: Optional[threading.Thread] = None

    def __init__(self, app: "App", queue: Queue) -> None:
        """Initialize DbProcessor.

        ### Arguments:
        * app: App - Application instance with logging server and configuration.
        * queue: Queue - Database operation queue for background processing.
        """

        # Attach logger
        self.attach_logger(server=app.logging_server, name=self._c_name)

        self._stop_event = threading.Event()
        self._thread = None
        self._debug = False
        if app.debug:
            self._debug = True

        # Initialize database queue
        self._set_data(
            key=_Keys.DB_QUEUE,
            value=queue,
            set_default_type=Queue,
        )

    def start(self) -> None:
        """Start the database processor thread."""
        if self._thread and self._thread.is_alive():
            return

        self.logger.message_info = "Starting Database Processor"
        self._thread = threading.Thread(
            target=self._run, name="DatabaseProcessorThread", daemon=False
        )
        self._thread.start()

    def stop(self) -> None:
        """Stop the database processor thread."""
        if self._thread and self._thread.is_alive():
            self.logger.message_info = "Stopping Database Processor"
            if self._stop_event:
                self._stop_event.set()
            self._thread.join()
            time.sleep(0.2)  # Allow thread to stop

    def _process_entry(self, cmdr: str, journal: Any) -> None:
        """Process a single journal entry.

        ### Arguments:
        * cmdr: str - The commander ID.
        * journal: Any - The journal entry data.
        """
        pass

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
                cmdr, journal = self.__database_dispatch_queue.get(timeout=0.2)

            except queue.Empty:
                continue
            self._process_entry(cmdr, journal)

    @property
    def __database_dispatch_queue(self) -> Queue:
        """Get database dispatch queue.

        ### Returns:
        * Queue - The database operation queue.
        """
        queue: Optional[Queue] = self._get_data(key=_Keys.DB_QUEUE)
        if not queue or not isinstance(queue, Queue):
            raise Raise.error(
                "Database dispatch queue not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue

    @__database_dispatch_queue.setter
    def __database_dispatch_queue(self, value: Queue) -> None:
        """Set database dispatch queue.

        ### Arguments:
        * value: Queue - The database operation queue.
        """
        if not value or not isinstance(value, Queue):
            raise Raise.error(
                f"Invalid database dispatch queue: '{value}: type {type(value)}'",
                ValueError,
                self._c_name,
                currentframe(),
            )

        self._set_data(
            key=_Keys.DB_QUEUE,
            value=value,
        )


# #[EOF]#######################################################################
