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
from html import entities
from inspect import currentframe
from math import e
from pathlib import Path
import queue
from queue import Queue
import sys
import threading
import time

from typing import TYPE_CHECKING, Any, Dict, Optional
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin, LoggingServer
from disco2.jsktoolbox.basetool.threads import ThBaseObject
from disco2.keys import EDKeys, EDEventNames, EDMCEventFilter
from disco2.models import timestamp_formatter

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

from disco2.models import define_entities_star_system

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
    DB_MANAGER_STAR_SYSTEM: str = "__database_manager_star_system__"
    ENTITIES: str = "__database_entities__"


class _DEntities_Keys(object, metaclass=ReadOnlyClass):
    """Disco2 database entity keys class."""

    ESystem: str = "ESystem"
    ESystem_Features: str = "ESystem_Features"
    EBody: str = "EBody"
    EBody_Features: str = "EBody_Features"
    EBody_Genuses: str = "EBody_Genuses"
    EBody_Codexes: str = "EBody_Codexes"
    ESignal: str = "ESignal"
    EBody_Signals: str = "EBody_Signals"
    EGenus: str = "EGenus"
    EGenus_Scan: str = "EGenus_Scan"
    ECodex: str = "ECodex"


class Disco2Entities(BData):
    """Disco2 database entities class."""

    @property
    def ESystem(self) -> Any:
        """Get ESystem entity.

        ### Returns:
        Any - The ESystem entity class.
        """
        return self._get_data(key=_DEntities_Keys.ESystem)

    @ESystem.setter
    def ESystem(self, value: Any) -> None:
        """Set ESystem entity.

        ### Arguments:
        * value: Any - The ESystem entity class.
        """
        self._set_data(
            key=_DEntities_Keys.ESystem, value=value, set_default_type=type(value)
        )

    @property
    def ESystem_Features(self) -> Any:
        """Get ESystem_Features entity.

        ### Returns:
        Any - The ESystem_Features entity class.
        """
        return self._get_data(key=_DEntities_Keys.ESystem_Features)

    @ESystem_Features.setter
    def ESystem_Features(self, value: Any) -> None:
        """Set ESystem_Features entity.

        ### Arguments:
        * value: Any - The ESystem_Features entity class.
        """
        self._set_data(
            key=_DEntities_Keys.ESystem_Features,
            value=value,
            set_default_type=type(value),
        )

    @property
    def EBody(self) -> Any:
        """Get EBody entity.

        ### Returns:
        Any - The EBody entity class.
        """
        return self._get_data(key=_DEntities_Keys.EBody)

    @EBody.setter
    def EBody(self, value: Any) -> None:
        """Set EBody entity.

        ### Arguments:
        * value: Any - The EBody entity class.
        """
        self._set_data(
            key=_DEntities_Keys.EBody, value=value, set_default_type=type(value)
        )

    @property
    def EBody_Features(self) -> Any:
        """Get EBody_Features entity.

        ### Returns:
        Any - The EBody_Features entity class.
        """
        return self._get_data(key=_DEntities_Keys.EBody_Features)

    @EBody_Features.setter
    def EBody_Features(self, value: Any) -> None:
        """Set EBody_Features entity.

        ### Arguments:
        * value: Any - The EBody_Features entity class.
        """
        self._set_data(
            key=_DEntities_Keys.EBody_Features,
            value=value,
            set_default_type=type(value),
        )

    @property
    def EBody_Genuses(self) -> Any:
        """Get EBody_Genuses entity.

        ### Returns:
        Any - The EBody_Genuses entity class.
        """
        return self._get_data(key=_DEntities_Keys.EBody_Genuses)

    @EBody_Genuses.setter
    def EBody_Genuses(self, value: Any) -> None:
        """Set EBody_Genuses entity.

        ### Arguments:
        * value: Any - The EBody_Genuses entity class.
        """
        self._set_data(
            key=_DEntities_Keys.EBody_Genuses,
            value=value,
            set_default_type=type(value),
        )

    @property
    def EBody_Codexes(self) -> Any:
        """Get EBody_Codexes entity.

        ### Returns:
        Any - The EBody_Codexes entity class.
        """
        return self._get_data(key=_DEntities_Keys.EBody_Codexes)

    @EBody_Codexes.setter
    def EBody_Codexes(self, value: Any) -> None:
        """Set EBody_Codexes entity.

        ### Arguments:
        * value: Any - The EBody_Codexes entity class.
        """
        self._set_data(
            key=_DEntities_Keys.EBody_Codexes,
            value=value,
            set_default_type=type(value),
        )

    @property
    def ESignal(self) -> Any:
        """Get ESignal entity.

        ### Returns:
        Any - The ESignal entity class.
        """
        return self._get_data(key=_DEntities_Keys.ESignal)

    @ESignal.setter
    def ESignal(self, value: Any) -> None:
        """Set ESignal entity.

        ### Arguments:
        * value: Any - The ESignal entity class.
        """
        self._set_data(
            key=_DEntities_Keys.ESignal, value=value, set_default_type=type(value)
        )

    @property
    def EBody_Signals(self) -> Any:
        """Get EBody_Signals entity.

        ### Returns:
        Any - The EBody_Signals entity class.
        """
        return self._get_data(key=_DEntities_Keys.EBody_Signals)

    @EBody_Signals.setter
    def EBody_Signals(self, value: Any) -> None:
        """Set EBody_Signals entity.

        ### Arguments:
        * value: Any - The EBody_Signals entity class.
        """
        self._set_data(
            key=_DEntities_Keys.EBody_Signals,
            value=value,
            set_default_type=type(value),
        )

    @property
    def EGenus(self) -> Any:
        """Get EGenus entity.

        ### Returns:
        Any - The EGenus entity class.
        """
        return self._get_data(key=_DEntities_Keys.EGenus)

    @EGenus.setter
    def EGenus(self, value: Any) -> None:
        """Set EGenus entity.

        ### Arguments:
        * value: Any - The EGenus entity class.
        """
        self._set_data(
            key=_DEntities_Keys.EGenus, value=value, set_default_type=type(value)
        )

    @property
    def EGenus_Scan(self) -> Any:
        """Get EGenus_Scan entity.

        ### Returns:
        Any - The EGenus_Scan entity class.
        """
        return self._get_data(key=_DEntities_Keys.EGenus_Scan)

    @EGenus_Scan.setter
    def EGenus_Scan(self, value: Any) -> None:
        """Set EGenus_Scan entity.

        ### Arguments:
        * value: Any - The EGenus_Scan entity class.
        """
        self._set_data(
            key=_DEntities_Keys.EGenus_Scan, value=value, set_default_type=type(value)
        )

    @property
    def ECodex(self) -> Any:
        """Get ECodex entity.

        ### Returns:
        Any - The ECodex entity class.
        """
        return self._get_data(key=_DEntities_Keys.ECodex)

    @ECodex.setter
    def ECodex(self, value: Any) -> None:
        """Set ECodex entity.

        ### Arguments:
        * value: Any - The ECodex entity class.
        """
        self._set_data(
            key=_DEntities_Keys.ECodex, value=value, set_default_type=type(value)
        )


class DbManagerStarSystem(LoggingComponentMixin):
    """Database manager for initializing the database."""

    def __init__(self, app: "App") -> None:
        """Initialize DatabaseManager.

        ### Arguments:
        * app: App - Application instance with logging server and configuration.
        """

        # Attach logger
        self.attach_logger(server=app.logging_server, name=self._c_name)

        db_path = f"{app.plugin_dir}/data/disco2_star_system.db"
        self._set_data(key=_Keys.DB_PATH, value=db_path, set_default_type=str)

        # Initialize entities container
        self._set_data(
            key=_Keys.ENTITIES, value=Disco2Entities(), set_default_type=Disco2Entities
        )

        # Initialize database connection
        self._set_data(
            key=_Keys.DB, value=self.__create_database(), set_default_type=Database
        )

        # Generate mappings and create tables if needed
        self.__generate_mappings()

    def __del__(self) -> None:
        """Destructor to ensure database connection is closed."""
        self.close()

    @property
    def entities(self) -> Disco2Entities:
        """Get the entities container.

        ### Returns:
        Disco2Entities - The entities container instance.
        """
        entities: Optional[Disco2Entities] = self._get_data(
            key=_Keys.ENTITIES, default=None
        )
        if not entities:
            raise Raise.error(
                "Entities container is not set.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return entities

    def __create_database(self) -> Database:
        """Establish a database connection.

        Creates database instance, defines entities, and binds to SQLite file.

        ### Returns:
        Database - The established database connection instance.
        """
        # Implementation for establishing a database connection
        db = Database()

        # Define entities
        (
            ESystem,
            ESystem_Features,
            EBody,
            EBody_Features,
            ESignal,
            EBody_Signals,
            EGenus_Scan,
            EGenus,
            EBody_Genuses,
            ECodex,
            EBody_Codexes,
        ) = define_entities_star_system(db)

        # Store entity classes in entities container
        entities = self.entities
        entities.ESystem = ESystem
        entities.ESystem_Features = ESystem_Features
        entities.EBody = EBody
        entities.EBody_Features = EBody_Features
        entities.ESignal = ESignal
        entities.EBody_Signals = EBody_Signals
        entities.EGenus = EGenus
        entities.EGenus_Scan = EGenus_Scan
        entities.EBody_Genuses = EBody_Genuses
        entities.ECodex = ECodex
        entities.EBody_Codexes = EBody_Codexes

        # Bind database to SQLite
        db.bind(provider="sqlite", filename=self.db_path, create_db=True)
        return db

    def __generate_mappings(self) -> None:
        """Generate database mappings and create tables if needed."""
        db: Database = self.db
        # Define entities here using db.Entity subclasses

        db.generate_mapping(create_tables=True)

    @property
    def db(self) -> Database:
        """Get the database instance.

        ### Returns:
        Database - The database instance.
        """
        db: Optional[Database] = self._get_data(key=_Keys.DB, default=None)
        if not db:
            raise Raise.error(
                "Database instance is not set.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return db

    @property
    def db_path(self) -> str:
        """Get the database path.

        ### Returns:
        str - The path to the database file.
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

    def close(self) -> None:
        """Close the database connection."""
        db: Database = self.db
        with db_session:
            db.flush()
        db.disconnect()

    def get_star_system(self, system_address: int) -> Optional[Any]:
        """Retrieve star system by system address.

        ### Arguments:
        * system_address: int - The system address of the star system.

        ### Returns:
        Optional[Any] - The star system entity instance or None if not found.
        """
        ESystem = self.entities.ESystem
        with db_session:
            star_system = ESystem.get(systemaddress=system_address)
            return star_system

    def star_system_event_update(self, event: Dict) -> None:
        """Update star system data based on event.

        ### Arguments:
        * event: Dict - The event data containing star system information.
        """
        if event.get(EDKeys.EVENT) in EDMCEventFilter.jump_and_scan_event_filter:
            self.logger.message_debug = (
                f"Updating star system data for event: {event.get(EDKeys.EVENT)}"
            )
            # Placeholder for actual update logic
            system_address = event.get(EDKeys.SYSTEM_ADDRESS, None)
            if system_address:
                star_system = self.get_star_system(system_address)
                if star_system:
                    self.logger.message_debug = f"Star system found: {star_system.name} (Address: {system_address})"
                    self.logger.message_debug = f"Before update: {star_system}"
                    # Update star system fields here based on event data
                    if self.__star_system_update(event):
                        self.logger.message_debug = f"Star system updated: {star_system.name} (Address: {system_address})"
                else:
                    self.logger.message_debug = (
                        f"No star system found with Address: {system_address}"
                    )
                    with db_session:
                        ESystem = self.entities.ESystem
                        new_system = ESystem(
                            systemaddress=system_address,
                            name=event.get(EDKeys.NAME, "Unknown"),
                            star_class=event.get(EDKeys.STAR_CLASS, ""),
                            timestamp=timestamp_formatter(
                                event.get(EDKeys.TIMESTAMP, 0)
                            ),
                            create_timestamp=timestamp_formatter(
                                event.get(EDKeys.TIMESTAMP, 0)
                            ),
                        )
                        self.logger.message_debug = f"Created new star system: {new_system.name} (Address: {system_address})"

    def __star_system_update(self, event: Dict) -> bool:
        """Internal method to update star system entity from event data.

        ### Arguments:
        * star_system: Any - The star system entity instance to update.
        * event: Dict - The event data containing star system information.
        """
        updated = False
        with db_session:
            system_address = event.get(EDKeys.SYSTEM_ADDRESS, None)
            if system_address is None:
                return updated
            ESystem = self.entities.ESystem
            star_system = ESystem.get(systemaddress=system_address)
            if not star_system:
                return updated
            # Update fields based on event data
            if (
                EDKeys.TIMESTAMP in event
                and star_system.timestamp < timestamp_formatter(event[EDKeys.TIMESTAMP])
            ):
                star_system.timestamp = timestamp_formatter(event[EDKeys.TIMESTAMP])
                updated = True

                name = event.get(EDKeys.NAME, None)
                if name and name != star_system.name:
                    star_system.name = name
                    updated = True

                star_class = event.get(EDKeys.STAR_CLASS, None)
                if star_class and star_class != star_system.star_class:
                    star_system.star_class = star_class
                    updated = True

                star_pos = event.get(EDKeys.STAR_POS, None)
                if star_pos and star_system.star_pos != star_pos:
                    star_system.pos_x = float(star_pos[0])
                    star_system.pos_y = float(star_pos[1])
                    star_system.pos_z = float(star_pos[2])
                    updated = True
        return updated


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

        # Initialize database manager
        self._set_data(
            key=_Keys.DB_MANAGER_STAR_SYSTEM,
            value=DbManagerStarSystem(app=app),
            set_default_type=DbManagerStarSystem,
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
        Queue - The database operation queue.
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

    @property
    def __dbm_star_system(self) -> DbManagerStarSystem:
        """Get database manager for star system.

        ### Returns:
        DbManagerStarSystem - The database manager instance.
        """
        db_manager: Optional[DbManagerStarSystem] = self._get_data(
            key=_Keys.DB_MANAGER_STAR_SYSTEM
        )
        if not db_manager:
            raise Raise.error(
                "Database manager is not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return db_manager


# #[EOF]#######################################################################
