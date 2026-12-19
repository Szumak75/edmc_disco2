# -*- coding: utf-8 -*-
"""
db_processor.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-02-09

Purpose: Database Processor implementation (v2 Architecture).

Handles all database operations in a dedicated background thread using
Pony ORM (via disco2.pony312 alias). Processes messages from an input queue:
- DbArchivalMessage: Persists journal event data (scan results, system data).
- DbQueryMessage: Executes search/enrichment queries and returns results via
  reply queue as DbResponseMessage.
- SystemSearchMessage: Finds systems with incomplete or unknown scan counts.
- ScanMessage: Processes and stores body/scan event data.

Key classes:
- DbProcessor: Background worker thread consuming the database queue.
- Disco2Entities: Container for all Pony ORM entity class references.
- ScanOrganic: Helper for handling organic scan data persistence.
"""

from inspect import currentframe
from math import sqrt
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, TYPE_CHECKING
from queue import Empty
import threading

# Setup Pony ORM (Project specific)
# Ensure project root is in path
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import disco2.pony312

sys.modules["pony"] = disco2.pony312
import disco2.pony312.orm
import disco2.pony312.orm.dbproviders

sys.modules["pony.orm"] = disco2.pony312.orm
sys.modules["pony.orm.dbproviders"] = disco2.pony312.orm.dbproviders

from disco2.pony312.orm.core import Database, db_session, commit

if TYPE_CHECKING:
    from disco2.core import App

from disco2.keys import (
    EDKeys,
    EDEventNames,
    EDScanOrganicTypes,
    EDMCEventFilter,
    EDScanTypes,
)
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.basetool import BData, ThBaseObject
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin

from disco2.comm.messages import (
    DiscoMessage,
    DbArchivalMessage,
    DbQueryMessage,
    DbResponseMessage,
    NotesUpdateMessage,
    ProbesMessage,
    ScanMessage,
    SystemSearchMessage,
)
from disco2.comm.mixins import MessageConsumerMixin
from disco2.comm.queuetool_adapter import DiscoMessageQueueBridge, DiscoMessageWorker
from disco2.jsktoolbox.queuetool import MessageQueue
from disco2.models import define_entities_star_system
from disco2.tools import DateTimeHelper
from disco2.keys import ResponseDbQueryStatusKeys


class ScanOrganic(BData):
    """ScanOrganic data class."""

    class __Keys(object, metaclass=ReadOnlyClass):
        BODY_ID: str = "BodyID"
        SYSTEM_ADDRESS: str = "SystemAddress"
        SCAN_TYPE: str = "ScanType"
        GENUS: str = "Genus"
        SPECIES: str = "Species"
        VARIANT: str = "Variant"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self) -> None:
        """Initialize ScanOrganic."""
        self._set_data(key=self.__Keys.BODY_ID, value=-1, set_default_type=int)
        self._set_data(key=self.__Keys.SYSTEM_ADDRESS, value=-1, set_default_type=int)
        self._set_data(key=self.__Keys.SCAN_TYPE, value="", set_default_type=str)
        self._set_data(key=self.__Keys.GENUS, value="", set_default_type=str)
        self._set_data(key=self.__Keys.SPECIES, value="", set_default_type=str)
        self._set_data(key=self.__Keys.VARIANT, value="", set_default_type=str)

    # #[PUBLIC METHODS]####################################################################
    def __str__(self) -> str:
        """String representation of ScanOrganic.

        ### Returns:
        str - String representation of ScanOrganic data.
        """
        return (
            f"ScanOrganic(BodyID={self.body_id}, SystemAddress={self.system_address}, "
            f"ScanType='{self.scan_type}', Genus='{self.genus}', "
            f"Species='{self.species}', Variant='{self.variant}')"
        )

    def clear(self) -> None:
        """Clear ScanOrganic data."""
        self.body_id = -1
        self.system_address = -1
        self.scan_type = ""
        self.genus = ""
        self.species = ""
        self.variant = ""

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def body_id(self) -> int:
        """Get body ID.

        ### Returns:
        int - The body ID.
        """
        out: Optional[int] = self._get_data(key=self.__Keys.BODY_ID)
        if out is None:
            raise Raise.error(
                "Body ID is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    @body_id.setter
    def body_id(self, value: int) -> None:
        """Set body ID.

        ### Arguments:
        * value: int - The body ID.
        """
        self._set_data(key=self.__Keys.BODY_ID, value=value)

    @property
    def genus(self) -> str:
        """Get genus.

        ### Returns:
        str - The genus.
        """
        out: Optional[str] = self._get_data(key=self.__Keys.GENUS)
        if out is None:
            raise Raise.error(
                "Genus is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    @genus.setter
    def genus(self, value: str) -> None:
        """Set genus.

        ### Arguments:
        * value: str - The genus.
        """
        self._set_data(key=self.__Keys.GENUS, value=value)

    @property
    def scan_type(self) -> str:
        """Get scan type.

        ### Returns:
        str - The scan type.
        """
        out: Optional[str] = self._get_data(key=self.__Keys.SCAN_TYPE)
        if out is None:
            raise Raise.error(
                "Scan type is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    @scan_type.setter
    def scan_type(self, value: str) -> None:
        """Set scan type.

        ### Arguments:
        * value: str - The scan type.
        """
        self._set_data(key=self.__Keys.SCAN_TYPE, value=value)

    @property
    def species(self) -> str:
        """Get species.

        ### Returns:
        str - The species.
        """
        out: Optional[str] = self._get_data(key=self.__Keys.SPECIES)
        if out is None:
            raise Raise.error(
                "Species is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    @species.setter
    def species(self, value: str) -> None:
        """Set species.

        ### Arguments:
        * value: str - The species.
        """
        self._set_data(key=self.__Keys.SPECIES, value=value)

    @property
    def system_address(self) -> int:
        """Get system address.

        ### Returns:
        int - The system address.
        """
        out: Optional[int] = self._get_data(key=self.__Keys.SYSTEM_ADDRESS)
        if out is None:
            raise Raise.error(
                "System address is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    @system_address.setter
    def system_address(self, value: int) -> None:
        """Set system address.

        ### Arguments:
        * value: int - The system address.
        """
        self._set_data(key=self.__Keys.SYSTEM_ADDRESS, value=value)

    @property
    def variant(self) -> str:
        """Get variant.

        ### Returns:
        str - The variant.
        """
        out: Optional[str] = self._get_data(key=self.__Keys.VARIANT)
        if out is None:
            raise Raise.error(
                "Variant is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    @variant.setter
    def variant(self, value: str) -> None:
        """Set variant.

        ### Arguments:
        * value: str - The variant.
        """
        self._set_data(key=self.__Keys.VARIANT, value=value)


class _DEntities_Keys(object, metaclass=ReadOnlyClass):
    """Keys for Entities storage."""

    ESystem: str = "ESystem"
    ESystem_Features: str = "ESystem_Features"
    ESystem_Factions: str = "ESystem_Factions"
    EBody: str = "EBody"
    EBody_Features: str = "EBody_Features"
    EBody_Notes: str = "EBody_Notes"
    ESignal: str = "ESignal"
    EBody_Signals: str = "EBody_Signals"
    EGenus_Scan: str = "EGenus_Scan"
    EGenus: str = "EGenus"
    EBody_Genuses: str = "EBody_Genuses"
    EBody_Rings: str = "EBody_Rings"
    EBody_Materials: str = "EBody_Materials"
    EBody_Parents: str = "EBody_Parents"
    EBody_Composition: str = "EBody_Composition"
    EBody_Atmosphere_Composition: str = "EBody_Atmosphere_Composition"
    ENotes: str = "ENotes"
    EProbes: str = "EProbes"
    ESystem_Codex: str = "ESystem_Codex"
    ESystem_Notes: str = "ESystem_Notes"
    ESystem_Bookmark: str = "ESystem_Bookmark"
    EBody_Codex: str = "EBody_Codex"


class Disco2Entities(BData):
    """Container for Pony ORM Entity classes."""

    # #[PRIVATE METHODS]###################################################################
    def _register(self, key: str, value: Any) -> None:
        """Register entity class.

        ### Arguments:
        * key: str - Entity key.
        * value: Any - Entity class.
        """
        self._set_data(key=key, value=value, set_default_type=type(value))

    def _get(self, key: str) -> Any:
        """Get entity class.

        ### Arguments:
        * key: str - Entity key.

        ### Returns:
        Any - The entity class.
        """
        return self._get_data(key=key)

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def ESystem(self) -> Any:
        return self._get(_DEntities_Keys.ESystem)

    @ESystem.setter
    def ESystem(self, v: Any) -> None:
        self._register(_DEntities_Keys.ESystem, v)

    @property
    def ESystem_Features(self) -> Any:
        return self._get(_DEntities_Keys.ESystem_Features)

    @ESystem_Features.setter
    def ESystem_Features(self, v: Any) -> None:
        self._register(_DEntities_Keys.ESystem_Features, v)

    @property
    def ESystem_Factions(self) -> Any:
        return self._get(_DEntities_Keys.ESystem_Factions)

    @ESystem_Factions.setter
    def ESystem_Factions(self, v: Any) -> None:
        self._register(_DEntities_Keys.ESystem_Factions, v)

    @property
    def EBody(self) -> Any:
        return self._get(_DEntities_Keys.EBody)

    @EBody.setter
    def EBody(self, v: Any) -> None:
        self._register(_DEntities_Keys.EBody, v)

    @property
    def EBody_Features(self) -> Any:
        return self._get(_DEntities_Keys.EBody_Features)

    @EBody_Features.setter
    def EBody_Features(self, v: Any) -> None:
        self._register(_DEntities_Keys.EBody_Features, v)

    @property
    def ESignal(self) -> Any:
        return self._get(_DEntities_Keys.ESignal)

    @ESignal.setter
    def ESignal(self, v: Any) -> None:
        self._register(_DEntities_Keys.ESignal, v)

    @property
    def EBody_Signals(self) -> Any:
        return self._get(_DEntities_Keys.EBody_Signals)

    @EBody_Signals.setter
    def EBody_Signals(self, v: Any) -> None:
        self._register(_DEntities_Keys.EBody_Signals, v)

    @property
    def EGenus_Scan(self) -> Any:
        return self._get(_DEntities_Keys.EGenus_Scan)

    @EGenus_Scan.setter
    def EGenus_Scan(self, v: Any) -> None:
        self._register(_DEntities_Keys.EGenus_Scan, v)

    @property
    def EGenus(self) -> Any:
        return self._get(_DEntities_Keys.EGenus)

    @EGenus.setter
    def EGenus(self, v: Any) -> None:
        self._register(_DEntities_Keys.EGenus, v)

    @property
    def EBody_Genuses(self) -> Any:
        return self._get(_DEntities_Keys.EBody_Genuses)

    @EBody_Genuses.setter
    def EBody_Genuses(self, v: Any) -> None:
        self._register(_DEntities_Keys.EBody_Genuses, v)

    @property
    def EBody_Rings(self) -> Any:
        return self._get(_DEntities_Keys.EBody_Rings)

    @EBody_Rings.setter
    def EBody_Rings(self, v: Any) -> None:
        self._register(_DEntities_Keys.EBody_Rings, v)

    @property
    def EBody_Materials(self) -> Any:
        return self._get(_DEntities_Keys.EBody_Materials)

    @EBody_Materials.setter
    def EBody_Materials(self, v: Any) -> None:
        self._register(_DEntities_Keys.EBody_Materials, v)

    @property
    def EBody_Parents(self) -> Any:
        return self._get(_DEntities_Keys.EBody_Parents)

    @EBody_Parents.setter
    def EBody_Parents(self, v: Any) -> None:
        self._register(_DEntities_Keys.EBody_Parents, v)

    @property
    def EBody_Composition(self) -> Any:
        return self._get(_DEntities_Keys.EBody_Composition)

    @EBody_Composition.setter
    def EBody_Composition(self, v: Any) -> None:
        self._register(_DEntities_Keys.EBody_Composition, v)

    @property
    def EBody_Atmosphere_Composition(self) -> Any:
        return self._get(_DEntities_Keys.EBody_Atmosphere_Composition)

    @EBody_Atmosphere_Composition.setter
    def EBody_Atmosphere_Composition(self, v: Any) -> None:
        self._register(_DEntities_Keys.EBody_Atmosphere_Composition, v)

    @property
    def ESystem_Codex(self) -> Any:
        return self._get(_DEntities_Keys.ESystem_Codex)

    @ESystem_Codex.setter
    def ESystem_Codex(self, v: Any) -> None:
        self._register(_DEntities_Keys.ESystem_Codex, v)

    @property
    def EBody_Codex(self) -> Any:
        return self._get(_DEntities_Keys.EBody_Codex)

    @EBody_Codex.setter
    def EBody_Codex(self, v: Any) -> None:
        self._register(_DEntities_Keys.EBody_Codex, v)

    @property
    def EBody_Notes(self) -> Any:
        return self._get(_DEntities_Keys.EBody_Notes)

    @EBody_Notes.setter
    def EBody_Notes(self, v: Any) -> None:
        self._register(_DEntities_Keys.EBody_Notes, v)

    @property
    def ENotes(self) -> Any:
        return self._get(_DEntities_Keys.ENotes)

    @ENotes.setter
    def ENotes(self, v: Any) -> None:
        self._register(_DEntities_Keys.ENotes, v)

    @property
    def EProbes(self) -> Any:
        return self._get(_DEntities_Keys.EProbes)

    @EProbes.setter
    def EProbes(self, v: Any) -> None:
        self._register(_DEntities_Keys.EProbes, v)

    @property
    def ESystem_Notes(self) -> Any:
        return self._get(_DEntities_Keys.ESystem_Notes)

    @ESystem_Notes.setter
    def ESystem_Notes(self, v: Any) -> None:
        self._register(_DEntities_Keys.ESystem_Notes, v)

    @property
    def ESystem_Bookmark(self) -> Any:
        return self._get(_DEntities_Keys.ESystem_Bookmark)

    @ESystem_Bookmark.setter
    def ESystem_Bookmark(self, v: Any) -> None:
        self._register(_DEntities_Keys.ESystem_Bookmark, v)


class DbProcessor(ThBaseObject, MessageConsumerMixin, LoggingComponentMixin):
    """Database processor handling Pony ORM operations in a background thread."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for DbProcessor."""

        DB: str = "__db__"
        DB_PATH: str = "__db_path__"
        ENTITIES: str = "__entities__"
        THREAD: str = "__thread__"
        SCAN_ORGANIC: str = "__scan_organic__"
        BRIDGE: str = "__db_queue_bridge__"
        TRANSPORT_QUEUE: str = "__db_transport_queue__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, app: "App", db_path: str) -> None:
        """Initialize DbProcessor.

        ### Arguments:
        * app: App - The main application instance.
        * db_path: str - Path to the database file.
        """
        self._stop_event = threading.Event()
        self._init_consumer()
        self.attach_logger(server=app.logging_server, name=self._c_name)
        self._set_data(
            key=self.__Keys.BRIDGE,
            value=None,
            set_default_type=None,
        )
        self._set_data(
            key=self.__Keys.TRANSPORT_QUEUE,
            value=MessageQueue(),
            set_default_type=MessageQueue,
        )

        self._set_data(key=self.__Keys.DB_PATH, value=db_path, set_default_type=str)
        self._set_data(
            key=self.__Keys.ENTITIES,
            value=Disco2Entities(),
            set_default_type=Disco2Entities,
        )
        self._set_data(
            key=self.__Keys.SCAN_ORGANIC,
            value=ScanOrganic(),
            set_default_type=ScanOrganic,
        )

        # Initialize DB immediately (or lazy? Better immediately to fail fast)
        self._init_db()

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def entities(self) -> Disco2Entities:
        """Get entities container.

        ### Returns:
        Disco2Entities - The entities container.
        """
        obj: Optional[Disco2Entities] = self._get_data(key=self.__Keys.ENTITIES)
        if obj is None:
            raise Raise.error(
                "Entities container not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return obj

    @property
    def scan_organic(self) -> ScanOrganic:
        """Get scan organic container.

        ### Returns:
        ScanOrganic - The scan organic container.
        """
        obj: Optional[ScanOrganic] = self._get_data(key=self.__Keys.SCAN_ORGANIC)
        if obj is None:
            raise Raise.error(
                "ScanOrganic container not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return obj

    @property
    def db(self) -> Database:
        """Get database instance.

        ### Returns:
        Database - Pony ORM Database instance.
        """
        obj: Optional[Database] = self._get_data(key=self.__Keys.DB)
        if obj is None:
            raise Raise.error(
                "Database not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return obj

    # #[PRIVATE METHODS]###################################################################
    def _get_body(self, system_address: int, body_id: int) -> Any:
        """Get body by system address and body ID.

        ### Arguments:
        * system_address: int - System address.
        * body_id: int - Body ID.

        ### Returns:
        Any - Body entity or None.
        """
        star_system = self._get_star_system(system_address)
        if not star_system:
            return None
        EBody = self.entities.EBody
        return EBody.get(system=star_system, body_id=body_id)

    def _get_star_system(self, system_address: int) -> Any:
        """Get star system by address.

        ### Arguments:
        * system_address: int - System address.

        ### Returns:
        Any - Star system entity or None.
        """
        ESystem = self.entities.ESystem
        return ESystem.get(system_address=system_address)

    def _init_db(self) -> None:
        """Initialize Pony ORM database and entities."""
        try:
            db = Database()

            # Define entities
            (
                ESystem,
                TSystemFeatures,
                TSystemFactions,
                EBody,
                TBodyFeatures,
                TSignal,
                TBodySignals,
                TGenusScan,
                TGenus,
                TBodyGenuses,
                TBodyRings,
                TBodyMaterials,
                TBodyParents,
                TBodyComposition,
                TBodyAtmosphereComposition,
                TSystemCodex,
                TBodyCodex,
                TNotes,
                TBodyNotes,
                TSystemNotes,
                TProbes,
                TSystemBookmark,
            ) = define_entities_star_system(db)

            # Store in entities container
            ent = self.entities
            ent.ESystem = ESystem
            ent.ESystem_Features = TSystemFeatures
            ent.ESystem_Factions = TSystemFactions
            ent.EBody = EBody
            ent.EBody_Features = TBodyFeatures
            ent.ESignal = TSignal
            ent.EBody_Signals = TBodySignals
            ent.EGenus_Scan = TGenusScan
            ent.EGenus = TGenus
            ent.EBody_Genuses = TBodyGenuses
            ent.EBody_Rings = TBodyRings
            ent.EBody_Materials = TBodyMaterials
            ent.EBody_Parents = TBodyParents
            ent.EBody_Composition = TBodyComposition
            ent.EBody_Atmosphere_Composition = TBodyAtmosphereComposition
            ent.ESystem_Codex = TSystemCodex
            ent.EBody_Codex = TBodyCodex
            ent.ENotes = TNotes
            ent.EBody_Notes = TBodyNotes
            ent.ESystem_Notes = TSystemNotes
            ent.EProbes = TProbes
            ent.ESystem_Bookmark = TSystemBookmark

            # Bind to SQLite
            db_path = self._get_data(key=self.__Keys.DB_PATH)

            @db.on_connect(provider="sqlite")
            def _set_sqlite_journal_mode(_: Any, connection: Any) -> None:
                """Set SQLite journal_mode PRAGMA for each new connection.

                Available journal modes:
                * DELETE   - Default. Journal file is deleted after each
                             successful commit. Safest, small I/O overhead on
                             every transaction (file create/delete syscalls).
                * TRUNCATE - Journal file is truncated to zero length instead
                             of deleted. Slightly faster than DELETE on some
                             filesystems; file always present after first write.
                * PERSIST  - Journal file is kept and reused; header is zeroed
                             after commit to mark it inactive. Avoids
                             create/delete overhead but journal file always
                             remains on disk — can be mistaken for uncommitted
                             data even when all transactions are clean.
                * MEMORY   - Journal stored in RAM only. Fastest, but a crash
                             or power loss causes database corruption. Use only
                             for temporary / in-memory databases.
                * WAL      - Write-Ahead Log. Writes go to a separate -wal
                             file; readers never block writers and writers never
                             block readers. A checkpoint (flushing WAL → main
                             db file) happens automatically on db.disconnect()
                             and periodically during operation. Creates two
                             extra files (-wal, -shm) but they are cleaned up
                             on a full checkpoint. Best choice for desktop /
                             GUI applications with concurrent reads and writes.
                * OFF       - No journaling at all. Any crash or rollback
                             causes permanent corruption. Never use in
                             production.
                """
                connection.execute("PRAGMA journal_mode = TRUNCATE;")

            db.bind(provider="sqlite", filename=db_path, create_db=True)
            db.generate_mapping(create_tables=True)

            self._set_data(key=self.__Keys.DB, value=db, set_default_type=Database)
            self.logger.message_info = f"Database initialized at {db_path}"

        except Exception as e:
            self.logger.message_error = f"Failed to initialize database: {e}"
            raise

    # #[PUBLIC METHODS]####################################################################
    def process_message(self, msg: DiscoMessage) -> None:
        """Process incoming DB message.

        ### Arguments:
        * msg: DiscoMessage - The message to process.
        """
        try:
            if isinstance(msg, DbQueryMessage):
                self._handle_query(msg)
            elif isinstance(msg, SystemSearchMessage):
                self._handle_system_search(msg)
            elif isinstance(msg, DbArchivalMessage):
                self._handle_archival(msg)
            elif isinstance(msg, NotesUpdateMessage):
                self._handle_notes_update(msg)
            elif isinstance(msg, ProbesMessage):
                self._handle_probes(msg)
            elif isinstance(msg, ScanMessage):
                self._handle_scan(msg)
            else:
                self.logger.message_warning = f"Unknown message type: {type(msg)}"
        except Exception as e:
            self.logger.message_error = f"Error processing message {type(msg)}: {e}"

    def start(self) -> None:
        """Start the database processor thread."""
        self.logger.message_info = "Starting DbProcessor"
        transport_queue: Optional[MessageQueue] = self._get_data(
            key=self.__Keys.TRANSPORT_QUEUE
        )
        if transport_queue is None:
            raise Raise.error(
                "Transport queue is not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        thread = DiscoMessageWorker(
            queue=transport_queue,
            processor=self,
            message_type=(
                DbQueryMessage,
                SystemSearchMessage,
                DbArchivalMessage,
                NotesUpdateMessage,
                ProbesMessage,
                ScanMessage,
            ),
        )
        self._set_data(
            key=self.__Keys.THREAD, value=thread, set_default_type=threading.Thread
        )
        thread.start()
        bridge = DiscoMessageQueueBridge(
            source_queue=self.input_queue,
            target_queue=transport_queue,
        )
        self._set_data(key=self.__Keys.BRIDGE, value=bridge)
        bridge.start()

    def stop(self) -> None:
        """Stop the database processor thread."""
        self.logger.message_info = "Stopping DbProcessor"
        if self._stop_event:
            self._stop_event.set()

        thread: Optional[threading.Thread] = self._get_data(key=self.__Keys.THREAD)
        if thread and thread.is_alive():
            bridge: Optional[DiscoMessageQueueBridge] = self._get_data(
                key=self.__Keys.BRIDGE
            )
            if bridge is not None:
                bridge.request_stop()
                bridge.join()
            if isinstance(thread, DiscoMessageWorker):
                thread.request_stop()
            thread.join()

        try:
            db: Optional[Database] = self._get_data(key=self.__Keys.DB)
            if db is not None:
                db.disconnect()
                self.logger.message_info = "Database disconnected"
        except Exception as e:
            self.logger.message_error = f"Error disconnecting database: {e}"

    def _handle_archival(self, msg: DbArchivalMessage) -> None:
        """Handle archival of journal data.

        ### Arguments:
        * msg: DbArchivalMessage - The archival message.
        """
        data = msg.data
        event_name = data.get(EDKeys.EVENT)

        with db_session:
            if event_name in EDMCEventFilter.body_signals_event_filter:
                if event_name == EDEventNames.CODEX_ENTRY:
                    if data.get(EDKeys.BODY_ID) is None:
                        self.__star_system_update_codex(data)
                    else:
                        self.__star_system_update_body_codex(data)
                elif event_name == EDEventNames.SCAN_ORGANIC:
                    self.__star_system_update_organic(data)
                else:
                    self.__star_system_update_signals(data)
                return

            # Logic ported from database.py star_system_event_update
            event = data
            system_address = event.get(EDKeys.SYSTEM_ADDRESS, None)

            if system_address:
                ESystem = self.entities.ESystem
                star_system = ESystem.get(system_address=system_address)

                if star_system:
                    self.logger.message_debug = f"Star system found: {star_system.name} (Address: {system_address})"
                    if self.__star_system_update(event):
                        self.logger.message_debug = f"Star system updated: {star_system.name} (Address: {system_address})"
                else:
                    self.logger.message_debug = (
                        f"No star system found with Address: {system_address}"
                    )

                    name = "Unknown"
                    if event.get(EDKeys.NAME, None):
                        name = event.get(EDKeys.NAME, None)
                    elif event.get(EDKeys.SYSTEM_NAME, None):
                        name = event.get(EDKeys.SYSTEM_NAME, None)
                    elif event.get(EDKeys.STAR_SYSTEM, None):
                        name = event.get(EDKeys.STAR_SYSTEM, None)

                    create_timestamp = DateTimeHelper.timestamp_formatter(
                        event.get(EDKeys.TIMESTAMP, 0)
                    )
                    if (
                        event.get(EDKeys.EVENT, "")
                        in EDMCEventFilter.jump_request_event_filter
                    ):
                        new_system = ESystem(
                            system_address=system_address,
                            name=name,
                            star_class=event.get(EDKeys.STAR_CLASS, ""),
                            timestamp=0,
                            create_timestamp=create_timestamp,
                        )
                        commit()  # Need to commit to establish ID/existence for updates
                    else:
                        new_system = ESystem(
                            system_address=system_address,
                            name=name,
                            star_class=event.get(EDKeys.STAR_CLASS, ""),
                            timestamp=DateTimeHelper.timestamp_formatter(
                                event.get(EDKeys.TIMESTAMP, 0)
                            ),
                            create_timestamp=DateTimeHelper.timestamp_formatter(
                                event.get(EDKeys.TIMESTAMP, 0)
                            ),
                        )
                        commit()  # Need to commit to establish ID/existence for updates

                        if self.__star_system_update(event):
                            self.logger.message_debug = (
                                f"New star system updated: {new_system.name}"
                            )

    def _query_system_enrichment(self, query: Dict) -> Optional[Dict]:
        """Query system enrichment data for StarSystemData objects.

        Retrieves star_class, body_count, and scanned_body_count from database.
        Scanned bodies are those with TBodyFeatures that have either star_type
        or a non-null planet_class.

        ### Arguments:
        * query: Dict - Query parameters with system_address.

        ### Returns:
        Optional[Dict] - Enrichment data or None if system not found.
        """
        system_address = query.get("system_address")
        if not system_address:
            self.logger.message_warning = (
                "system_enrichment query missing system_address"
            )
            return None

        ESystem = self.entities.ESystem
        EBody = self.entities.EBody
        EBodyFeatures = self.entities.EBody_Features

        # Find system
        star_system = ESystem.get(system_address=system_address)
        if not star_system:
            self.logger.message_debug = f"System not found: {system_address}"
            return None

        # Get star_class and body_count (simple fields)
        star_class = star_system.star_class
        body_count = star_system.body_count

        # Calculate scanned_body_count (complex query)
        # Count bodies with features that are either stars or planets
        scanned_count = 0

        # Query all bodies for this system that have features
        bodies_with_features = EBody.select(
            lambda b: b.system == star_system and b.features is not None
        )

        for body in bodies_with_features:
            features = body.features
            # Check if it's a star (has star_type) or planet (planet_class is not None)
            if features.star_type is not None:
                scanned_count += 1
            elif features.planet_class is not None:
                scanned_count += 1

        self.logger.message_debug = (
            f"System enrichment for {star_system.name}: "
            f"star_class={star_class}, body_count={body_count}, "
            f"scanned_body_count={scanned_count}"
        )

        return {
            "star_class": star_class,
            "body_count": body_count,
            "scanned_body_count": scanned_count,
        }

    def _query_system_enrichment_full(self, query: Dict) -> Optional[Dict]:
        """Query full system data structure from database.

        Retrieves complete system data including all related tables:
        - System basic data and features
        - All bodies with their features, signals, genuses, and codexes
        - System factions
        - Body atmosphere composition, materials, rings, and parents

        ### Arguments:
        * query: Dict - Query parameters. Must contain either:
          - system_address: int - The unique system address (preferred), or
          - system_name: str - The system name (case-insensitive; first match used,
            see TODO for disambiguation).

        ### Returns:
        Optional[Dict] - Complete system data structure or None if system not found.
        """
        from typing import Any, Dict, List

        # Get entity references
        ESystem = self.entities.ESystem
        EBody = self.entities.EBody
        EProbes = self.entities.EProbes

        system_address = query.get("system_address")
        if system_address:
            # Fast path: look up by unique system_address
            star_system = ESystem.get(system_address=system_address)
            if not star_system:
                self.logger.message_debug = (
                    f"System not found for full query: {system_address}"
                )
                return None
        else:
            system_name = query.get("system_name")
            if not system_name:
                self.logger.message_warning = "system_enrichment_full query missing system_address and system_name"
                return None
            normalized_system_name: str = system_name.strip().lower()
            if not normalized_system_name:
                self.logger.message_warning = (
                    "system_enrichment_full query has empty system_name after trim"
                )
                return None
            # Name-based lookup: use first match (duplicates handled in future disambiguation)
            matches = ESystem.select(lambda s: s.name.lower() == normalized_system_name)
            match_count = matches.count()
            if match_count == 0:
                self.logger.message_debug = f"System not found for name: {system_name}"
                return None
            if match_count > 1:
                self.logger.message_warning = (
                    f"Multiple systems found for name '{system_name}' "
                    f"({match_count} records) – returning first match. "
                    "See TODO: disambiguation"
                )
            star_system = matches.first()

        # Build complete data structure
        result: Dict[str, Any] = {
            "system_address": star_system.system_address,
            "name": star_system.name,
            "is_bookmarked": star_system.bookmark is not None,
            "star_class": star_system.star_class,
            "pos_x": star_system.pos_x,
            "pos_y": star_system.pos_y,
            "pos_z": star_system.pos_z,
            "body_count": star_system.body_count,
            "non_body_count": star_system.non_body_count,
            "timestamp": star_system.timestamp,
            "create_timestamp": star_system.create_timestamp,
            "features": None,
            "factions": [],
            "bodies": [],
            "codexes": [],
            "notes": "",
        }

        # Add system notes text
        if star_system.notes and star_system.notes.note:
            result["notes"] = star_system.notes.note.note or ""

        # Add system features and factions
        if star_system.features:
            features = star_system.features
            result["features"] = {
                "allegiance": features.allegiance,
                "economy": features.economy,
                "economy_localised": features.economy_localised,
                "second_economy": features.second_economy,
                "second_economy_localised": features.second_economy_localised,
                "government": features.government,
                "government_localised": features.government_localised,
                "security": features.security,
                "security_localised": features.security_localised,
                "population": features.population,
                "timestamp": features.timestamp,
            }

            # Add factions
            for faction in features.factions:
                result["factions"].append(
                    {
                        "name": faction.name,
                        "state": faction.state,
                        "government": faction.government,
                        "influence": faction.influence,
                        "allegiance": faction.allegiance,
                        "happiness": faction.happiness,
                        "happiness_localised": faction.happiness_localised,
                        "my_reputation": faction.my_reputation,
                    }
                )

        # Add system codexes
        for codex in star_system.codexes:
            result["codexes"].append(
                {
                    "entry_id": codex.entry_id,
                    "name": codex.name,
                    "name_localised": codex.name_localised,
                    "sub_category": codex.sub_category,
                    "sub_category_localised": codex.sub_category_localised,
                    "category": codex.category,
                    "category_localised": codex.category_localised,
                    "region": codex.region,
                    "region_localised": codex.region_localised,
                    "voucher_amount": codex.voucher_amount,
                }
            )

        # Count bodies with features that are either stars or planets
        scanned_count = 0

        # Add bodies with all related data
        for body in star_system.bodies:
            body_data: Dict[str, Any] = {
                "body_id": body.body_id,
                "body_name": body.body_name,
                "scan_type": body.scan_type,
                "system_address": star_system.system_address,
                "timestamp": body.timestamp,
                "create_timestamp": body.create_timestamp,
                "features": None,
                "parents": [],
                "rings": [],
                "signals": None,
                "genuses": None,
                "codexes": [],
                "notes": "",
            }

            # Add body features with composition and materials
            if body.features:
                feat = body.features
                if feat.star_type is not None or feat.planet_class is not None:
                    scanned_count += 1
                body_data["features"] = {
                    "star_type": feat.star_type,
                    "body_type": feat.body_type,
                    "planet_class": feat.planet_class,
                    "distance_from_arrival_ls": feat.distance_from_arrival_ls,
                    "was_discovered": feat.was_discovered,
                    "was_mapped": feat.was_mapped,
                    "absolute_magnitude": feat.absolute_magnitude,
                    "stellar_mass": feat.stellar_mass,
                    "radius": feat.radius,
                    "age_my": feat.age_my,
                    "surface_temperature": feat.surface_temperature,
                    "surface_gravity": feat.surface_gravity,
                    "surface_pressure": feat.surface_pressure,
                    "volcanism": feat.volcanism,
                    "atmosphere": feat.atmosphere,
                    "atmosphere_type": feat.atmosphere_type,
                    "terraform_state": feat.terraform_state,
                    "orbital_period": feat.orbital_period,
                    "rotation_period": feat.rotation_period,
                    "axial_tilt": feat.axial_tilt,
                    "tidal_lock": feat.tidal_lock,
                    "semi_major_axis": feat.semi_major_axis,
                    "eccentricity": feat.eccentricity,
                    "orbital_inclination": feat.orbital_inclination,
                    "periapsis": feat.periapsis,
                    "ascending_node": feat.ascending_node,
                    "mean_anomaly": feat.mean_anomaly,
                    "landable": feat.landable,
                    "luminosity": feat.luminosity,
                    "mass_em": feat.mass_em,
                    "reserve_level": feat.reserve_level,
                    "sub_class": feat.sub_class,
                    "was_discovered_first": feat.was_discovered_first,
                    "was_footfalled": feat.was_footfalled,
                    "was_mapped_first": feat.was_mapped_first,
                    "timestamp": body.timestamp,
                    "atmosphere_composition": [],
                    "composition": [],
                    "materials": [],
                    "nprobes": None,
                }

                # Add atmosphere composition
                for atm_comp in feat.atmosphere_composition:
                    body_data["features"]["atmosphere_composition"].append(
                        {"gas": atm_comp.gas, "percentage": atm_comp.percentage}
                    )

                # Add composition
                for comp in feat.composition:
                    body_data["features"]["composition"].append(
                        {"element": comp.element, "percentage": comp.percentage}
                    )

                # Add materials
                for mat in feat.materials:
                    body_data["features"]["materials"].append(
                        {"material": mat.material, "percentage": mat.percentage}
                    )

            # Add parents
            for parent in body.parents:
                body_data["parents"].append(
                    {
                        "parent_body_id": parent.parent_body_id,
                        "parent_name": parent.parent_name,
                    }
                )

            # Add rings
            for ring in body.rings:
                body_data["rings"].append(
                    {
                        "name": ring.name,
                        "ring_class": ring.ring_class,
                        "mass": ring.mass,
                        "inner_radius": ring.inner_radius,
                        "outer_radius": ring.outer_radius,
                    }
                )

            # Add signals with detailed signal data
            if body.signals:
                signals_data = body.signals
                body_data["signals"] = {
                    "signals": [],
                }

                for signal in signals_data.signals:
                    body_data["signals"]["signals"].append(
                        {
                            "type": signal.type,
                            "type_localised": signal.type_localised,
                            "count": signal.count,
                        }
                    )

            # Add genuses with scans
            if body.genuses:
                genuses_data = body.genuses
                body_data["genuses"] = {
                    "genuses": [],
                }

                for genus in genuses_data.genuses:
                    genus_dict = {
                        "genus": genus.genus,
                        "genus_localised": genus.genus_localised,
                        "scans": [],
                    }

                    for scan in genus.scans:
                        genus_dict["scans"].append(
                            {
                                "species": scan.species,
                                "species_localised": scan.species_localised,
                                "variant": scan.variant,
                                "variant_localised": scan.variant_localised,
                                "count": scan.count,
                                "done": scan.done,
                            }
                        )

                    body_data["genuses"]["genuses"].append(genus_dict)

            # Add codexes
            for codex in body.codexes:
                body_data["codexes"].append(
                    {
                        "entry_id": codex.entry_id,
                        "name": codex.name,
                        "name_localised": codex.name_localised,
                        "sub_category": codex.sub_category,
                        "sub_category_localised": codex.sub_category_localised,
                        "category": codex.category,
                        "category_localised": codex.category_localised,
                        "region": codex.region,
                        "region_localised": codex.region_localised,
                        "voucher_amount": codex.voucher_amount,
                    }
                )

            # Add body notes text
            if body.notes and body.notes.note:
                body_data["notes"] = body.notes.note.note or ""

            # Estimate probe count for planets with a known radius
            if body_data["features"] is not None:
                body_feat = body_data["features"]
                if (
                    body_feat.get("planet_class") is not None
                    and body_feat.get("star_type") is None
                ):
                    body_radius: Optional[float] = body_feat.get("radius")
                    if body_radius is not None and body_radius > 0.0:
                        body_feat["nprobes"] = EProbes.estimate_count_for_radius(
                            body_radius
                        )

            result["bodies"].append(body_data)

        # Update scanned_body_count in result (for convenience, even though it's redundant with body features)
        result["scanned_body_count"] = scanned_count

        self.logger.message_debug = (
            f"Full system query for {star_system.name}: "
            f"{len(result['bodies'])} bodies, "
            f"{len(result['factions'])} factions"
        )

        return result

    def _handle_query(self, msg: DbQueryMessage) -> None:
        """Handle synchronous query request.

        ### Arguments:
        * msg: DbQueryMessage - The query message.
        """
        query_obj = msg.query_object
        reply_q = msg.reply_queue

        try:
            with db_session:
                result_data = None
                status = ResponseDbQueryStatusKeys.OK
                error = None

                # Handle system enrichment query
                if (
                    isinstance(query_obj, dict)
                    and query_obj.get("type") == "system_enrichment"
                ):
                    result_data = self._query_system_enrichment(query_obj)
                elif (
                    isinstance(query_obj, Dict)
                    and query_obj.get("type") == "system_enrichment_full"
                ):
                    result_data = self._query_system_enrichment_full(query_obj)
                elif (
                    isinstance(query_obj, dict)
                    and query_obj.get("type") == "system_name_search"
                ):
                    result_data = self._query_system_name_search(query_obj)
                elif (
                    isinstance(query_obj, dict)
                    and query_obj.get("type") == "system_bookmark_toggle"
                ):
                    result_data = self._toggle_system_bookmark(query_obj)
                # Legacy: attribute-based query
                elif hasattr(query_obj, "system_address"):
                    ESystem = self.entities.ESystem
                    sys_addr = getattr(query_obj, "system_address")
                    entity = ESystem.get(system_address=sys_addr)
                    if entity:
                        result_data = entity.to_dict(with_collections=True)
                    else:
                        result_data = None  # Not found
                else:
                    error = f"Unsupported query type: {type(query_obj)}"
                    status = ResponseDbQueryStatusKeys.ERROR

                # Send response
                response = DbResponseMessage(
                    status=status, data=result_data, error_msg=error
                )
                reply_q.put(response)

        except Exception as e:
            self.logger.message_error = f"Query failed: {e}"
            response = DbResponseMessage(
                status=ResponseDbQueryStatusKeys.ERROR, error_msg=str(e)
            )
            reply_q.put(response)

    def _handle_system_search(self, msg: SystemSearchMessage) -> None:
        """Execute a system search and return results through its one-shot queue.

        ### Arguments:
        * msg: SystemSearchMessage - Search criteria and response queue.
        """
        try:
            with db_session:
                result_data = self._query_system_search(msg)
            response = DbResponseMessage(
                status=ResponseDbQueryStatusKeys.OK,
                data=result_data,
            )
        except Exception as exc:
            self.logger.message_error = f"System search failed: {exc}"
            response = DbResponseMessage(
                status=ResponseDbQueryStatusKeys.ERROR,
                error_msg=str(exc),
            )
        msg.reply_queue.put(response)

    def _query_system_search(self, msg: SystemSearchMessage) -> Dict[str, Any]:
        """Find systems whose body-scan progress is incomplete or unknown.

        ### Arguments:
        * msg: SystemSearchMessage - Search scope and pagination criteria.

        ### Returns:
        Dict[str, Any] - Paginated systems and total result count.
        """
        ESystem = self.entities.ESystem
        EBody = self.entities.EBody
        center_position = msg.center_position

        if msg.search_all:
            systems = ESystem.select().order_by(lambda system: system.system_address)
        else:
            if center_position is None:
                raise ValueError("A current position is required for radius search")
            systems = ESystem.get_systems_in_sphere_by_position(
                center_position=center_position,
                radius=msg.radius_ly,
            )

        scanned_counts: Dict[int, int] = {}
        if msg.search_all:
            bodies = EBody.select(lambda body: body.features is not None).prefetch(
                EBody.system, EBody.features
            )
        else:
            if center_position is None:
                raise ValueError("A current position is required for radius search")
            x_min = center_position[0] - msg.radius_ly
            x_max = center_position[0] + msg.radius_ly
            y_min = center_position[1] - msg.radius_ly
            y_max = center_position[1] + msg.radius_ly
            z_min = center_position[2] - msg.radius_ly
            z_max = center_position[2] + msg.radius_ly
            bodies = EBody.select(lambda body: body.features is not None)
            bodies = bodies.filter(lambda body: body.system.pos_x is not None)
            bodies = bodies.filter(lambda body: body.system.pos_y is not None)
            bodies = bodies.filter(lambda body: body.system.pos_z is not None)
            bodies = bodies.filter(
                lambda body: body.system.pos_x >= x_min and body.system.pos_x <= x_max
            )
            bodies = bodies.filter(
                lambda body: body.system.pos_y >= y_min and body.system.pos_y <= y_max
            )
            bodies = bodies.filter(
                lambda body: body.system.pos_z >= z_min and body.system.pos_z <= z_max
            )
            bodies = bodies.prefetch(EBody.system, EBody.features)

        for body in bodies:
            features = body.features
            if features is not None and (
                features.star_type is not None or features.planet_class is not None
            ):
                system_address = body.system.system_address
                scanned_counts[system_address] = (
                    scanned_counts.get(system_address, 0) + 1
                )

        page_start = (msg.page - 1) * msg.page_size
        page_end = page_start + msg.page_size
        matching_systems: List[Dict[str, Any]] = []
        total_count = 0

        for system in systems:
            scanned_count = scanned_counts.get(system.system_address, 0)
            if system.body_count is not None and scanned_count >= system.body_count:
                continue

            distance: Optional[float] = None
            if (
                center_position is not None
                and system.pos_x is not None
                and system.pos_y is not None
                and system.pos_z is not None
            ):
                distance = sqrt(
                    (system.pos_x - center_position[0]) ** 2
                    + (system.pos_y - center_position[1]) ** 2
                    + (system.pos_z - center_position[2]) ** 2
                )

            row = {
                "name": system.name,
                "system_address": system.system_address,
                "star_pos": (
                    [system.pos_x, system.pos_y, system.pos_z]
                    if system.pos_x is not None
                    and system.pos_y is not None
                    and system.pos_z is not None
                    else None
                ),
                "body_count": system.body_count,
                "scanned_body_count": scanned_count,
                "distance_ly": distance,
            }
            if not msg.search_all:
                matching_systems.append(row)
            elif page_start <= total_count < page_end:
                matching_systems.append(row)
            total_count += 1

        if not msg.search_all:
            matching_systems.sort(
                key=lambda row: (
                    row["distance_ly"],
                    row["name"].casefold(),
                    row["system_address"],
                )
            )
            total_count = len(matching_systems)
            matching_systems = matching_systems[page_start:page_end]

        return {
            "items": matching_systems,
            "total_count": total_count,
            "page": msg.page,
            "page_size": msg.page_size,
        }

    def _query_system_name_search(self, query: Dict) -> Dict:
        """Query autocomplete systems and all saved system bookmarks.

        Bookmarks are returned regardless of prefix. Matching non-bookmarked
        systems are limited and include their unique address for selection.

        ### Arguments:
        * query: Dict - Query parameters containing:
          - prefix: str - The prefix to search for.
          - limit: int - Maximum number of results (default: 15).

        ### Returns:
        Dict - Contains `names`, `systems`, and `bookmarks` lists.
        """
        prefix: str = query.get("prefix", "")
        limit: int = query.get("limit", 15)
        ESystem = self.entities.ESystem
        ESystem_Bookmark = self.entities.ESystem_Bookmark

        bookmark_entities = list(ESystem_Bookmark.select())
        bookmarks: List[Dict[str, Any]] = [
            {
                "name": bookmark.system.name,
                "system_address": bookmark.system.system_address,
                "coords": [
                    bookmark.system.pos_x,
                    bookmark.system.pos_y,
                    bookmark.system.pos_z,
                ],
            }
            for bookmark in bookmark_entities
        ]
        bookmarks.sort(
            key=lambda item: (item["name"].casefold(), item["system_address"])
        )
        bookmarked_addresses = {item["system_address"] for item in bookmarks}

        normalized_prefix: str = prefix.strip().lower()
        systems: List[Dict[str, Any]] = []
        if normalized_prefix and limit > 0:
            results = ESystem.select(
                lambda s: s.name.lower().startswith(normalized_prefix)
            ).order_by(lambda s: s.name)
            for system in results:
                if system.system_address in bookmarked_addresses:
                    continue
                systems.append(
                    {
                        "name": system.name,
                        "system_address": system.system_address,
                        "coords": [system.pos_x, system.pos_y, system.pos_z],
                    }
                )
                if len(systems) >= limit:
                    break

        return {
            "names": [system["name"] for system in systems],
            "systems": systems,
            "bookmarks": bookmarks,
        }

    def _toggle_system_bookmark(self, query: Dict) -> Dict[str, bool]:
        """Add or remove a bookmark for a locally stored star system.

        ### Arguments:
        * query: Dict - Query parameters containing the system_address.

        ### Returns:
        Dict[str, bool] - New bookmark state.

        ### Raises:
        * ValueError: If the system address is invalid or not stored locally.
        """
        system_address = query.get("system_address")
        if not isinstance(system_address, int) or isinstance(system_address, bool):
            raise ValueError("A valid system_address is required")

        system = self.entities.ESystem.get(system_address=system_address)
        if system is None:
            raise ValueError(f"System {system_address} is not stored in the database")

        bookmark_entity = self.entities.ESystem_Bookmark
        bookmark = bookmark_entity.get(system=system)
        if bookmark is not None:
            bookmark.delete()
            return {"is_bookmarked": False}

        bookmark_entity(system=system)
        return {"is_bookmarked": True}

    def _handle_notes_update(self, msg: NotesUpdateMessage) -> None:
        """Save or update a notes record for a body or system.

        If ``msg.body_id`` is None the note belongs to the star system;
        otherwise it belongs to the specified body within the system.

        ### Arguments:
        * msg: NotesUpdateMessage - The notes update message.
        """
        try:
            with db_session:
                system = self.entities.ESystem.get(system_address=msg.system_address)
                if system is None:
                    self.logger.message_warning = (
                        f"Notes update: system {msg.system_address} not found"
                    )
                    return

                if msg.body_id is not None:
                    body = self.entities.EBody.get(system=system, body_id=msg.body_id)
                    if body is None:
                        self.logger.message_warning = (
                            f"Notes update: body {msg.body_id} not found "
                            f"in system {msg.system_address}"
                        )
                        return
                    if body.notes is None:
                        new_note = self.entities.ENotes(note=msg.note_text)
                        self.entities.EBody_Notes(body=body, note=new_note)
                    else:
                        body.notes.note.note = msg.note_text
                else:
                    if system.notes is None:
                        new_note = self.entities.ENotes(note=msg.note_text)
                        self.entities.ESystem_Notes(system=system, note=new_note)
                    else:
                        system.notes.note.note = msg.note_text
                commit()
        except Exception as e:
            self.logger.message_error = f"Error saving note: {e}"

    def _handle_probes(self, msg: ProbesMessage) -> None:
        """Save a probe scan result to the TProbes table.

        ### Arguments:
        * msg: ProbesMessage - The probes message containing radius and count.
        """
        try:
            with db_session:
                self.entities.EProbes(radius=msg.radius, count=msg.count)
                commit()
        except Exception as e:
            self.logger.message_error = f"Error saving probes: {e}"

    def _handle_scan(self, msg: ScanMessage) -> None:
        """Handle Scan event (Parallel Push).

        ### Arguments:
        * msg: ScanMessage - The scan message.
        """
        # Logic similar to archival but specific for ScanMessage DTO
        # For now, reuse the generic update logic via scan_data
        with db_session:
            self.__star_system_update(msg.scan_data)

    def __star_system_update(self, event: Dict) -> bool:
        """Internal method to update star system entity from event data.
        Ported from database.py.

        ### Arguments:
        * event: Dict - The event data.

        ### Returns:
        bool - True if updated, False otherwise.
        """
        if event.get(EDKeys.EVENT) == EDEventNames.FSD_TARGET:
            return False

        updated = False

        system_address = event.get(EDKeys.SYSTEM_ADDRESS, None)
        if system_address is None:
            return updated

        ESystem = self.entities.ESystem
        star_system = ESystem.get(system_address=system_address)
        if not star_system:
            return updated

        # Update fields based on event data
        if (
            EDKeys.TIMESTAMP in event
            and star_system.timestamp
            <= DateTimeHelper.timestamp_formatter(event.get(EDKeys.TIMESTAMP, 0))
        ):
            star_system.timestamp = DateTimeHelper.timestamp_formatter(
                event.get(EDKeys.TIMESTAMP, 0)
            )
            updated = True

            name = event.get(EDKeys.NAME, None)
            if not name and event.get(EDKeys.SYSTEM_NAME, None):
                name = event.get(EDKeys.SYSTEM_NAME, None)
            if not name and event.get(EDKeys.STAR_SYSTEM, None):
                name = event.get(EDKeys.STAR_SYSTEM, None)

            if name and name != star_system.name:
                star_system.name = name

            star_class = event.get(EDKeys.STAR_CLASS, None)
            if star_class and star_class != star_system.star_class:
                star_system.star_class = star_class

            star_pos = event.get(EDKeys.STAR_POS, None)
            if star_pos and star_system.star_pos != star_pos:
                star_system.pos_x = float(star_pos[0])
                star_system.pos_y = float(star_pos[1])
                star_system.pos_z = float(star_pos[2])

            non_body_count = event.get(EDKeys.NON_BODY_COUNT, None)
            if (
                non_body_count is not None
                and non_body_count != star_system.non_body_count
            ):
                star_system.non_body_count = non_body_count

        body_count = event.get(EDKeys.BODY_COUNT)
        if (
            isinstance(body_count, int)
            and not isinstance(body_count, bool)
            and body_count != star_system.body_count
        ):
            star_system.body_count = body_count
            updated = True

        if updated:
            # In Pony, commit happens automatically at end of db_session usually,
            # but explicit commit might be needed if logic relies on it immediately?
            # database.py used self.db.commit() inside session which is fine.
            commit()

        # update features (from FSDJump)
        if event.get(EDKeys.SYSTEM_ALLEGIANCE, None):
            updated |= self.__star_system_update_features(event, star_system)

        # update bodies (from FSDJump, Scan, ScanBaryCentre)
        if event.get(EDKeys.BODY, None) or event.get(EDKeys.EVENT, None) in (
            EDEventNames.SCAN,
            EDEventNames.SAA_SCAN_COMPLETE,
            EDEventNames.SCAN_BARY_CENTRE,
        ):
            updated |= self.__star_system_update_bodies(event, star_system)

        return updated

    def __star_system_update_bodies(self, event: Dict, star_system: Any) -> bool:
        """Internal method to update bodies.

        ### Arguments:
        * event: Dict - The event data.
        * star_system: Any - The star system entity.

        ### Returns:
        bool - True if updated, False otherwise.
        """
        updated = False

        # rings for clusters
        cluster_ring: List[Dict[str, Any]] = []

        # FSDJump single body
        if event.get(EDKeys.EVENT, None) in (
            EDEventNames.FSD_JUMP,
            EDEventNames.CARRIER_JUMP,
        ):
            body_name = event.get(EDKeys.BODY, None)
            body_id = event.get(EDKeys.BODY_ID, 0)
            if body_name:
                EBody = self.entities.EBody
                body = EBody.get(system=star_system, body_id=body_id)
                if not body:
                    body = EBody(
                        system=star_system,
                        body_id=body_id,
                        body_name=body_name,
                        timestamp=DateTimeHelper.timestamp_formatter(
                            event.get(EDKeys.TIMESTAMP, 0)
                        ),
                        create_timestamp=DateTimeHelper.timestamp_formatter(
                            event.get(EDKeys.TIMESTAMP, 0)
                        ),
                    )
                    # features star_type
                    self.entities.EBody_Features(
                        body=body, star_type=star_system.star_class
                    )
                    updated = True
                else:
                    if body.body_name != body_name:
                        body.body_name = body_name
                        updated = True
                    if body.timestamp <= DateTimeHelper.timestamp_formatter(
                        event.get(EDKeys.TIMESTAMP, 0)
                    ):
                        body.timestamp = DateTimeHelper.timestamp_formatter(
                            event.get(EDKeys.TIMESTAMP, 0)
                        )
                        updated = True
        # Scan data
        elif event.get(EDKeys.EVENT, None) in (
            EDEventNames.SCAN,
            EDEventNames.SCAN_BARY_CENTRE,
        ):
            # ScanType is present in both Scan and ScanBaryCentre, but for the latter it's always "BaryCentre"
            scan_type = event.get(EDKeys.SCAN_TYPE, None)

            # BaryCentre
            if event.get(EDKeys.EVENT, None) == EDEventNames.SCAN_BARY_CENTRE:
                body_name = event.get(EDKeys.BODY_NAME, EDKeys.BARY_CENTRE)
                body_type = EDKeys.BARY_CENTRE
                scan_type = EDKeys.BARY_CENTRE
            else:
                body_name = event.get(EDKeys.BODY_NAME, None)
                if event.get(EDKeys.PLANET_CLASS, None):
                    body_type = EDKeys.PLANET
                elif event.get(EDKeys.STAR_TYPE, None):
                    body_type = EDKeys.STAR
                else:
                    body_type = None

            # Planets
            ascending_node = event.get(EDKeys.ASCENDING_NODE, None)
            atmosphere = event.get(EDKeys.ATMOSPHERE, None)
            atmosphere_composition = event.get(EDKeys.ATMOSPHERE_COMPOSITION, {})
            atmosphere_type = event.get(EDKeys.ATMOSPHERE_TYPE, None)
            axial_tilt = event.get(EDKeys.AXIAL_TILT, None)
            body_id = event.get(EDKeys.BODY_ID, None)
            composition = event.get(EDKeys.COMPOSITION, {})
            distance_from_arrival_ls = event.get(EDKeys.DISTANCE_FROM_ARRIVAL_LS, None)
            eccentricity = event.get(EDKeys.ECCENTRICITY, None)
            landable = event.get(EDKeys.LANDABLE, None)
            mass_em = event.get(EDKeys.MASS_EM, None)
            materials = event.get(EDKeys.MATERIALS, [])
            mean_anomaly = event.get(EDKeys.MEAN_ANOMALY, None)
            orbital_inclination = event.get(EDKeys.ORBITAL_INCLINATION, None)
            orbital_period = event.get(EDKeys.ORBITAL_PERIOD, None)
            parents = event.get(EDKeys.PARENTS, [])
            periapsis = event.get(EDKeys.PERIAPSIS, None)
            planet_class = event.get(EDKeys.PLANET_CLASS, None)
            radius = event.get(EDKeys.RADIUS, None)
            reserve_level = event.get(EDKeys.RESERVE_LEVEL, None)
            rings = event.get(EDKeys.RINGS, [])
            rotation_period = event.get(EDKeys.ROTATION_PERIOD, None)
            semi_major_axis = event.get(EDKeys.SEMI_MAJOR_AXIS, None)
            surface_gravity = event.get(EDKeys.SURFACE_GRAVITY, None)
            surface_pressure = event.get(EDKeys.SURFACE_PRESSURE, None)
            surface_temperature = event.get(EDKeys.SURFACE_TEMPERATURE, None)
            terraform_state = event.get(EDKeys.TERRAFORM_STATE, None)
            tidal_lock = event.get(EDKeys.TIDAL_LOCK, None)
            volcanism = event.get(EDKeys.VOLCANISM, None)
            was_discovered = event.get(EDKeys.WAS_DISCOVERED, None)
            was_footfalled = event.get(EDKeys.WAS_FOOTFALLED, None)
            was_mapped = event.get(EDKeys.WAS_MAPPED, None)

            # Star
            absolute_magnitude = event.get(EDKeys.ABSOLUTE_MAGNITUDE, None)
            age_my = event.get(EDKeys.AGE_MY, None)
            luminosity = event.get(EDKeys.LUMINOSITY, None)
            star_type = event.get(EDKeys.STAR_TYPE, None)
            stellar_mass = event.get(EDKeys.STELLAR_MASS, None)
            sub_class = event.get(EDKeys.SUBCLASS, None)

            if body_id is not None:
                EBody = self.entities.EBody
                body = EBody.get(system=star_system, body_id=body_id)
                if body:
                    # Update existing
                    if body.timestamp <= DateTimeHelper.timestamp_formatter(
                        event.get(EDKeys.TIMESTAMP, 0)
                    ):
                        body.timestamp = DateTimeHelper.timestamp_formatter(
                            event.get(EDKeys.TIMESTAMP, 0)
                        )
                        updated = True
                else:
                    # Create
                    body = EBody(
                        system=star_system,
                        body_id=body_id,
                        body_name=body_name or "Unknown",
                        timestamp=DateTimeHelper.timestamp_formatter(
                            event.get(EDKeys.TIMESTAMP, 0)
                        ),
                        create_timestamp=DateTimeHelper.timestamp_formatter(
                            event.get(EDKeys.TIMESTAMP, 0)
                        ),
                    )
                    updated = True

                # Update body fields here based on scan data
                if updated:
                    # TBody related properties
                    if body_name and body.body_name != body_name:
                        body.body_name = body_name

                    if scan_type and body.scan_type != scan_type:
                        if body.scan_type is None:
                            body.scan_type = scan_type
                        elif EDScanTypes.scan_type_metrics.get(
                            scan_type, -1
                        ) > EDScanTypes.scan_type_metrics.get(body.scan_type, -1):
                            body.scan_type = scan_type

                    # Parents
                    if parents:
                        if body.parents:
                            body.parents.clear()
                        for item in parents:
                            for parent_name, parent_body_id in item.items():
                                if parent_name == EDKeys.RING:
                                    cluster_ring.append(
                                        {
                                            "body_id": parent_body_id,
                                            "parents": parents,
                                            "timestamp": DateTimeHelper.timestamp_formatter(
                                                event.get(EDKeys.TIMESTAMP, 0)
                                            ),
                                        }
                                    )
                                self.entities.EBody_Parents(
                                    body=body,
                                    parent_body_id=parent_body_id,
                                    parent_name=parent_name,
                                )

                    # Rings
                    if rings:
                        if body.rings:
                            body.rings.clear()
                        for ring_data in rings:
                            self.entities.EBody_Rings(
                                body=body,
                                name=ring_data.get(EDKeys.NAME, "Unknown"),
                                inner_radius=ring_data.get(EDKeys.INNER_RAD, 0.0),
                                outer_radius=ring_data.get(EDKeys.OUTER_RAD, 0.0),
                                mass=ring_data.get(EDKeys.MASS_MT, 0.0),
                                ring_class=ring_data.get(EDKeys.RING_CLASS, ""),
                            )

                    # TBody_Features related properties
                    features = body.features
                    if not features:
                        features = self.entities.EBody_Features(body=body)

                    if (
                        absolute_magnitude is not None
                        and features.absolute_magnitude != absolute_magnitude
                    ):
                        features.absolute_magnitude = absolute_magnitude
                    if age_my is not None and features.age_my != age_my:
                        features.age_my = age_my
                    if (
                        ascending_node is not None
                        and features.ascending_node != ascending_node
                    ):
                        features.ascending_node = ascending_node
                    if atmosphere is not None and features.atmosphere != atmosphere:
                        features.atmosphere = atmosphere
                    if (
                        atmosphere_type is not None
                        and features.atmosphere_type != atmosphere_type
                    ):
                        features.atmosphere_type = atmosphere_type
                    if axial_tilt is not None and features.axial_tilt != axial_tilt:
                        features.axial_tilt = axial_tilt
                    if body_type and features.body_type != body_type:
                        features.body_type = body_type
                    if (
                        distance_from_arrival_ls is not None
                        and features.distance_from_arrival_ls
                        != distance_from_arrival_ls
                    ):
                        features.distance_from_arrival_ls = distance_from_arrival_ls
                    if (
                        eccentricity is not None
                        and features.eccentricity != eccentricity
                    ):
                        features.eccentricity = eccentricity
                    if landable is not None and features.landable != landable:
                        features.landable = landable
                    if luminosity is not None and features.luminosity != luminosity:
                        features.luminosity = luminosity
                    if mass_em is not None and features.mass_em != mass_em:
                        features.mass_em = mass_em
                    if (
                        mean_anomaly is not None
                        and features.mean_anomaly != mean_anomaly
                    ):
                        features.mean_anomaly = mean_anomaly
                    if (
                        orbital_inclination is not None
                        and features.orbital_inclination != orbital_inclination
                    ):
                        features.orbital_inclination = orbital_inclination
                    if (
                        orbital_period is not None
                        and features.orbital_period != orbital_period
                    ):
                        features.orbital_period = orbital_period
                    if periapsis is not None and features.periapsis != periapsis:
                        features.periapsis = periapsis
                    if (
                        planet_class is not None
                        and features.planet_class != planet_class
                    ):
                        features.planet_class = planet_class
                    if radius is not None and features.radius != radius:
                        features.radius = radius
                    if (
                        reserve_level is not None
                        and features.reserve_level != reserve_level
                    ):
                        features.reserve_level = reserve_level
                    if (
                        rotation_period is not None
                        and features.rotation_period != rotation_period
                    ):
                        features.rotation_period = rotation_period
                    if (
                        semi_major_axis is not None
                        and features.semi_major_axis != semi_major_axis
                    ):
                        features.semi_major_axis = semi_major_axis
                    if star_type and features.star_type != star_type:
                        features.star_type = star_type
                    if (
                        stellar_mass is not None
                        and features.stellar_mass != stellar_mass
                    ):
                        features.stellar_mass = stellar_mass
                    if sub_class is not None and features.sub_class != sub_class:
                        features.sub_class = sub_class
                    if (
                        surface_gravity is not None
                        and features.surface_gravity != surface_gravity
                    ):
                        features.surface_gravity = surface_gravity
                    if (
                        surface_pressure is not None
                        and features.surface_pressure != surface_pressure
                    ):
                        features.surface_pressure = surface_pressure
                    if (
                        surface_temperature is not None
                        and features.surface_temperature != surface_temperature
                    ):
                        features.surface_temperature = surface_temperature
                    if (
                        terraform_state is not None
                        and features.terraform_state != terraform_state
                    ):
                        features.terraform_state = terraform_state
                    if tidal_lock is not None and features.tidal_lock != tidal_lock:
                        features.tidal_lock = tidal_lock
                    if volcanism is not None and features.volcanism != volcanism:
                        features.volcanism = volcanism
                    if was_mapped is not None and features.was_mapped != was_mapped:
                        features.was_mapped = was_mapped
                    if was_discovered is not None:
                        if was_discovered:
                            if features.was_discovered != True:
                                features.was_discovered = True
                        else:
                            # WasDiscovered=False means we are the first discoverer.
                            # Guard against overwriting True with False (once True, stays True).
                            if features.was_discovered != True:
                                features.was_discovered = False
                            if features.was_mapped != True:
                                # If we are the first discoverer, we are also the first mapper until proven otherwise.
                                features.was_discovered_first = True
                    if (
                        was_footfalled is not None
                        and features.was_footfalled != was_footfalled
                    ):
                        features.was_footfalled = was_footfalled

                    # Atmosphere Composition
                    if atmosphere_composition:
                        if features.atmosphere_composition:
                            features.atmosphere_composition.clear()
                        for item in atmosphere_composition:
                            self.entities.EBody_Atmosphere_Composition(
                                features=features,
                                gas=item.get(EDKeys.NAME, "Unknown"),
                                percentage=float(item.get(EDKeys.PERCENT, 0)),
                            )

                    # Composition
                    if composition:
                        if features.composition:
                            features.composition.clear()
                        for element, percent in composition.items():
                            self.entities.EBody_Composition(
                                features=features,
                                element=element,
                                percentage=float(percent),
                            )

                    # Materials
                    if materials:
                        if features.materials:
                            features.materials.clear()
                        for item in materials:
                            self.entities.EBody_Materials(
                                features=features,
                                material=item.get(EDKeys.NAME, "Unknown"),
                                percentage=float(item.get(EDKeys.PERCENT, 0)),
                            )

                    commit()

        elif event.get(EDKeys.EVENT, None) == EDEventNames.SAA_SCAN_COMPLETE:
            # update body was_mapped_first if not already mapped
            body_name = event.get(EDKeys.BODY_NAME, None)
            body_id = event.get(EDKeys.BODY_ID, None)
            if body_id is not None:
                EBody = self.entities.EBody
                body = EBody.get(system=star_system, body_id=body_id)
                if body:
                    if body.timestamp <= DateTimeHelper.timestamp_formatter(
                        event.get(EDKeys.TIMESTAMP, 0)
                    ):
                        body.timestamp = DateTimeHelper.timestamp_formatter(
                            event.get(EDKeys.TIMESTAMP, 0)
                        )
                        updated = True
                else:
                    body = EBody(
                        system=star_system,
                        body_id=body_id,
                        body_name=body_name or "Unknown",
                        timestamp=DateTimeHelper.timestamp_formatter(
                            event.get(EDKeys.TIMESTAMP, 0)
                        ),
                        create_timestamp=DateTimeHelper.timestamp_formatter(
                            event.get(EDKeys.TIMESTAMP, 0)
                        ),
                    )
                    updated = True
                # TBody_Features related properties
                features = body.features
                if not features:
                    features = self.entities.EBody_Features(body=body)
                if features.was_mapped != True:
                    features.was_mapped_first = True
                commit()

        if cluster_ring:
            # Handle cluster rings - create separate body entries with type "Ring"
            updated |= self.__star_system_update_cluster(cluster_ring, star_system)

        return updated

    def __star_system_update_cluster(
        self, cluster_ring: List[Dict[str, Any]], star_system: Any
    ) -> bool:
        """Internal method to update cluster bodies based on ring data.

        ### Arguments:
        * cluster_ring: List[Dict[str, Any]] - The cluster ring data.
        * star_system: Any - The star system entity.

        ### Returns:
        bool - True if updated, False otherwise.
        """
        new_parents = []
        found_ring = False
        updated = False

        # This method would handle creating/updating bodies for cluster rings
        # based on the cluster_ring list populated in __star_system_update_bodies.
        # For each body_id in cluster_ring, we would create or update a body with body_type "Ring" and link it to the star_system.
        for item in cluster_ring:
            body_id = item.get("body_id")
            parents = item.get("parents", [])
            timestamp = item.get("timestamp")
            # build parents list for the cluster ring body
            for item in parents:
                if found_ring:
                    new_parents.append(item)
                elif EDKeys.RING in item:
                    found_ring = True

            EBody = self.entities.EBody
            body = EBody.get(system=star_system, body_id=body_id)
            if body:
                # Update existing cluster ring body
                if body.timestamp <= timestamp:
                    body.timestamp = timestamp
                    updated = True
            else:
                # Create new cluster ring body
                body = EBody(
                    system=star_system,
                    body_id=body_id,
                    body_name=f"Cluster Ring {body_id}",
                    timestamp=timestamp,
                    create_timestamp=timestamp,
                )
                self.entities.EBody_Features(body=body, body_type=EDKeys.RING)
                updated = True

            # Update parents for the cluster ring body
            if new_parents:
                if body.parents:
                    body.parents.clear()
                for parent in new_parents:
                    for parent_name, parent_body_id in parent.items():
                        self.entities.EBody_Parents(
                            body=body,
                            parent_body_id=parent_body_id,
                            parent_name=parent_name,
                        )
                updated = True

        return updated

    def __star_system_update_features(self, event: Dict, star_system: Any) -> bool:
        """Internal method to update star system features.

        ### Arguments:
        * event: Dict - The event data.
        * star_system: Any - The star system entity.

        ### Returns:
        bool - True if updated, False otherwise.
        """
        updated = False

        # Update features based on event data
        allegiance = event.get(EDKeys.SYSTEM_ALLEGIANCE, None)
        economy = event.get(EDKeys.SYSTEM_ECONOMY, None)
        economy_localised = event.get(EDKeys.SYSTEM_ECONOMY_LOCALISED, None)
        second_economy = event.get(EDKeys.SYSTEM_SECOND_ECONOMY, None)
        second_economy_localised = event.get(
            EDKeys.SYSTEM_SECOND_ECONOMY_LOCALISED, None
        )
        government = event.get(EDKeys.SYSTEM_GOVERNMENT, None)
        government_localised = event.get(EDKeys.SYSTEM_GOVERNMENT_LOCALISED, None)
        security = event.get(EDKeys.SYSTEM_SECURITY, None)
        security_localised = event.get(EDKeys.SYSTEM_SECURITY_LOCALISED, None)
        population = event.get(EDKeys.POPULATION, 0)

        features = star_system.features
        if not features:
            features = self.entities.ESystem_Features(system=star_system)

        if allegiance is not None and features.allegiance != allegiance:
            features.allegiance = allegiance
            updated = True
        if economy is not None and features.economy != economy:
            features.economy = economy
            updated = True
        if (
            economy_localised is not None
            and features.economy_localised != economy_localised
        ):
            features.economy_localised = economy_localised
            updated = True
        if second_economy is not None and features.second_economy != second_economy:
            features.second_economy = second_economy
            updated = True
        if (
            second_economy_localised is not None
            and features.second_economy_localised != second_economy_localised
        ):
            features.second_economy_localised = second_economy_localised
            updated = True
        if government is not None and features.government != government:
            features.government = government
            updated = True
        if (
            government_localised is not None
            and features.government_localised != government_localised
        ):
            features.government_localised = government_localised
            updated = True
        if security is not None and features.security != security:
            features.security = security
            updated = True
        if (
            security_localised is not None
            and features.security_localised != security_localised
        ):
            features.security_localised = security_localised
            updated = True
        if features.population != population:
            features.population = population
            updated = True

        # Factions list
        factions = event.get(EDKeys.FACTIONS, [])
        system_faction = event.get(EDKeys.SYSTEM_FACTION, None)

        if factions:
            if features.factions:
                features.factions.clear()

            for faction_data in factions:
                faction = self.entities.ESystem_Factions(
                    features=features,
                    name=faction_data.get(EDKeys.NAME, "Unknown"),
                    state=faction_data.get(EDKeys.FACTION_STATE, ""),
                    government=faction_data.get(EDKeys.GOVERNMENT, ""),
                    influence=faction_data.get(EDKeys.INFLUENCE, 0.0),
                    allegiance=faction_data.get(EDKeys.ALLEGIANCE, ""),
                    happiness=faction_data.get(EDKeys.HAPPINESS, ""),
                    happiness_localised=faction_data.get(
                        EDKeys.HAPPINESS_LOCALISED, ""
                    ),
                    my_reputation=faction_data.get(EDKeys.MY_REPUTATION, 0.0),
                )
                if system_faction and faction.name == system_faction.get(
                    EDKeys.NAME, ""
                ):
                    features.system_faction = faction
            updated = True

        if updated:
            features.timestamp = DateTimeHelper.timestamp_formatter(
                event.get(EDKeys.TIMESTAMP, 0)
            )
            commit()

        return updated

    def __star_system_update_signals(self, event: Dict) -> bool:
        """Internal method to update star system body signals entity from event data.

        ### Arguments:
        * event: Dict - The event data.

        ### Returns:
        bool - True if updated, False otherwise.
        """
        updated = False
        system_address = event.get(EDKeys.SYSTEM_ADDRESS, None)
        body_id = event.get(EDKeys.BODY_ID, None)

        if system_address is None or body_id is None:
            self.logger.message_debug = f"Insufficient data to update body signals: System Address: {system_address}, Body ID: {body_id}"
            return updated

        with db_session:
            body = self._get_body(system_address, body_id)
            if not body:
                # Body not yet scanned – create a minimal TBody so signals can be stored.
                # The missing features (star_type, planet_class, parents, etc.) will be
                # populated when the corresponding Scan event arrives later.
                star_system = self._get_star_system(system_address)
                if star_system is None:
                    self.logger.message_debug = (
                        f"System {system_address} not found, cannot save signals"
                        f" for body {body_id}"
                    )
                    return updated
                body_name: str = event.get(EDKeys.BODY_NAME, f"Body {body_id}")
                EBody = self.entities.EBody
                ts = DateTimeHelper.timestamp_formatter(event.get(EDKeys.TIMESTAMP, 0))
                body = EBody(
                    system=star_system,
                    body_id=body_id,
                    body_name=body_name,
                    timestamp=0,  # Use 0 so the timestamp check below always passes
                    create_timestamp=ts,
                )
                self.logger.message_debug = (
                    f"Created minimal body record for body_id={body_id}"
                    f" in system {system_address} (signals arrived before Scan)"
                )

            if (
                EDKeys.TIMESTAMP in event
                and body.timestamp
                <= DateTimeHelper.timestamp_formatter(event.get(EDKeys.TIMESTAMP, 0))
            ):
                body.timestamp = DateTimeHelper.timestamp_formatter(
                    event.get(EDKeys.TIMESTAMP, 0)
                )
                updated = True

                signals = event.get(EDKeys.SIGNALS, [])
                EBody_Signals = self.entities.EBody_Signals
                ESignal = self.entities.ESignal

                body_signals = EBody_Signals.get(body=body)
                if not body_signals:
                    body_signals = EBody_Signals(body=body)

                for signal_data in signals:
                    signal_type = signal_data.get(EDKeys.TYPE, "Unknown")
                    signal_type_localised = signal_data.get(EDKeys.TYPE_LOCALISED, None)
                    signal_count = signal_data.get(EDKeys.COUNT, 0)

                    signal = ESignal.get(body_signals=body_signals, type=signal_type)
                    if not signal:
                        signal = ESignal(
                            body_signals=body_signals,
                            type=signal_type,
                            type_localised=signal_type_localised,
                            count=signal_count,
                        )
                    else:
                        if (
                            signal_type_localised
                            and signal.type_localised != signal_type_localised
                        ):
                            signal.type_localised = signal_type_localised
                        if signal.count != signal_count:
                            signal.count = signal_count

                genuses = event.get(EDKeys.GENUSES, [])
                if genuses:
                    EBody_Genuses = self.entities.EBody_Genuses
                    EGenus = self.entities.EGenus

                    body_genuses = body.genuses
                    if not body_genuses:
                        body_genuses = EBody_Genuses(body=body)

                    for genus_data in genuses:
                        genus = genus_data.get(EDKeys.GENUS, "Unknown")
                        genus_localised = genus_data.get(
                            EDKeys.GENUS_LOCALISED, "Unknown"
                        )

                        body_genus = EGenus.get(body_genuses=body_genuses, genus=genus)
                        if not body_genus:
                            body_genus = EGenus(
                                body_genuses=body_genuses,
                                genus=genus,
                                genus_localised=genus_localised,
                            )
                        else:
                            if (
                                genus_localised
                                and body_genus.genus_localised != genus_localised
                            ):
                                body_genus.genus_localised = genus_localised

                updated = True

            if updated:
                commit()

        return updated

    def __star_system_update_codex(self, event: Dict) -> bool:
        """Internal method to update star system codex entity from event data.

        ### Arguments:
        * event: Dict - The event data.

        ### Returns:
        bool - True if updated, False otherwise.
        """
        updated = False
        entry_id = event.get(EDKeys.ENTRY_ID, None)
        name = event.get(EDKeys.NAME, None)
        name_localised = event.get(EDKeys.NAME_LOCALISED, None)
        category = event.get(EDKeys.CATEGORY, None)
        category_localised = event.get(EDKeys.CATEGORY_LOCALISED, None)
        sub_category = event.get(EDKeys.SUB_CATEGORY, None)
        sub_category_localised = event.get(EDKeys.SUB_CATEGORY_LOCALISED, None)
        region = event.get(EDKeys.REGION, None)
        region_localised = event.get(EDKeys.REGION_LOCALISED, None)
        system_address = event.get(EDKeys.SYSTEM_ADDRESS, None)
        nearest_destination = event.get(EDKeys.NEAREST_DESTINATION, None)
        nearest_destination_localised = event.get(
            EDKeys.NEAREST_DESTINATION_LOCALISED, None
        )
        longitude = event.get(EDKeys.LONGITUDE, None)
        latitude = event.get(EDKeys.LATITUDE, None)
        is_new_entry = event.get(EDKeys.IS_NEW_ENTRY, None)
        voucher_amount = event.get(EDKeys.VOUCHER_AMOUNT, None)
        timestamp = event.get(EDKeys.TIMESTAMP, None)

        if name is None or timestamp is None or system_address is None:
            return updated

        with db_session:
            ESystem = self.entities.ESystem
            ESystem_Codex = self.entities.ESystem_Codex

            entry_system = ESystem.get(system_address=system_address)
            if not entry_system:
                return updated

            if name is not None and entry_id is not None:
                codex_entry = ESystem_Codex.get(
                    system=entry_system,
                    entry_id=entry_id,
                    name=name,
                )
                if not codex_entry:
                    codex_entry = ESystem_Codex(
                        system=entry_system,
                        entry_id=entry_id,
                        name=name,
                    )
                    updated = True

                if name_localised and codex_entry.name_localised != name_localised:
                    codex_entry.name_localised = name_localised
                    updated = True
                if category and codex_entry.category != category:
                    codex_entry.category = category
                    updated = True
                if (
                    category_localised
                    and codex_entry.category_localised != category_localised
                ):
                    codex_entry.category_localised = category_localised
                    updated = True
                if sub_category and codex_entry.sub_category != sub_category:
                    codex_entry.sub_category = sub_category
                    updated = True
                if (
                    sub_category_localised
                    and codex_entry.sub_category_localised != sub_category_localised
                ):
                    codex_entry.sub_category_localised = sub_category_localised
                    updated = True
                if region and codex_entry.region != region:
                    codex_entry.region = region
                    updated = True
                if (
                    region_localised
                    and codex_entry.region_localised != region_localised
                ):
                    codex_entry.region_localised = region_localised
                    updated = True
                if (
                    nearest_destination
                    and codex_entry.nearest_destination != nearest_destination
                ):
                    codex_entry.nearest_destination = nearest_destination
                    updated = True
                if (
                    nearest_destination_localised
                    and codex_entry.nearest_destination_localised
                    != nearest_destination_localised
                ):
                    codex_entry.nearest_destination_localised = (
                        nearest_destination_localised
                    )
                    updated = True
                if longitude is not None and codex_entry.longitude != longitude:
                    codex_entry.longitude = longitude
                    updated = True
                if latitude is not None and codex_entry.latitude != latitude:
                    codex_entry.latitude = latitude
                    updated = True
                if (
                    is_new_entry is not None
                    and codex_entry.is_new_entry != is_new_entry
                ):
                    codex_entry.is_new_entry = is_new_entry
                    updated = True
                if (
                    voucher_amount is not None
                    and codex_entry.voucher_amount != voucher_amount
                ):
                    codex_entry.voucher_amount = voucher_amount
                    updated = True

            if updated:
                entry_system.timestamp = DateTimeHelper.timestamp_formatter(timestamp)
                commit()

        return updated

    def __star_system_update_body_codex(self, event: Dict) -> bool:
        """Internal method to update star system body codex entity from event data.

        ### Arguments:
        * event: Dict - The event data.

        ### Returns:
        bool - True if updated, False otherwise.
        """
        updated = False
        entry_id = event.get(EDKeys.ENTRY_ID, None)
        body_id = event.get(EDKeys.BODY_ID, None)
        name = event.get(EDKeys.NAME, None)
        name_localised = event.get(EDKeys.NAME_LOCALISED, None)
        category = event.get(EDKeys.CATEGORY, None)
        category_localised = event.get(EDKeys.CATEGORY_LOCALISED, None)
        sub_category = event.get(EDKeys.SUB_CATEGORY, None)
        sub_category_localised = event.get(EDKeys.SUB_CATEGORY_LOCALISED, None)
        region = event.get(EDKeys.REGION, None)
        region_localised = event.get(EDKeys.REGION_LOCALISED, None)
        system_address = event.get(EDKeys.SYSTEM_ADDRESS, None)
        nearest_destination = event.get(EDKeys.NEAREST_DESTINATION, None)
        nearest_destination_localised = event.get(
            EDKeys.NEAREST_DESTINATION_LOCALISED, None
        )
        longitude = event.get(EDKeys.LONGITUDE, None)
        latitude = event.get(EDKeys.LATITUDE, None)
        is_new_entry = event.get(EDKeys.IS_NEW_ENTRY, None)
        voucher_amount = event.get(EDKeys.VOUCHER_AMOUNT, None)
        timestamp = event.get(EDKeys.TIMESTAMP, None)

        if (
            name is None
            or timestamp is None
            or system_address is None
            or body_id is None
        ):
            return updated

        with db_session:
            ESystem = self.entities.ESystem
            EBody_Codex = self.entities.EBody_Codex
            EBody = self.entities.EBody

            entry_system = ESystem.get(system_address=system_address)
            if not entry_system:
                self.logger.message_debug = (
                    f"CodexEntry: system not found in DB (address={system_address})"
                )
                return updated

            body = EBody.get(system=entry_system, body_id=body_id)
            if not body:
                # Create minimal body so the codex entry can be stored.
                # Use timestamp=0 so a subsequent Scan event always overwrites it.
                body = EBody(
                    system=entry_system,
                    body_id=body_id,
                    body_name="Unknown",
                    create_timestamp=DateTimeHelper.timestamp_formatter(timestamp),
                    timestamp=0,
                )

            if name is not None and entry_id is not None:
                codex_entry = EBody_Codex.get(body=body, entry_id=entry_id, name=name)
                if not codex_entry:
                    codex_entry = EBody_Codex(body=body, entry_id=entry_id, name=name)
                    updated = True

                if name_localised and codex_entry.name_localised != name_localised:
                    codex_entry.name_localised = name_localised
                    updated = True
                if category and codex_entry.category != category:
                    codex_entry.category = category
                    updated = True
                if (
                    category_localised
                    and codex_entry.category_localised != category_localised
                ):
                    codex_entry.category_localised = category_localised
                    updated = True
                if sub_category and codex_entry.sub_category != sub_category:
                    codex_entry.sub_category = sub_category
                    updated = True
                if (
                    sub_category_localised
                    and codex_entry.sub_category_localised != sub_category_localised
                ):
                    codex_entry.sub_category_localised = sub_category_localised
                    updated = True
                if region and codex_entry.region != region:
                    codex_entry.region = region
                    updated = True
                if (
                    region_localised
                    and codex_entry.region_localised != region_localised
                ):
                    codex_entry.region_localised = region_localised
                    updated = True
                if (
                    nearest_destination
                    and codex_entry.nearest_destination != nearest_destination
                ):
                    codex_entry.nearest_destination = nearest_destination
                    updated = True
                if (
                    nearest_destination_localised
                    and codex_entry.nearest_destination_localised
                    != nearest_destination_localised
                ):
                    codex_entry.nearest_destination_localised = (
                        nearest_destination_localised
                    )
                    updated = True
                if longitude is not None and codex_entry.longitude != longitude:
                    codex_entry.longitude = longitude
                    updated = True
                if latitude is not None and codex_entry.latitude != latitude:
                    codex_entry.latitude = latitude
                    updated = True
                if (
                    is_new_entry is not None
                    and codex_entry.is_new_entry != is_new_entry
                ):
                    codex_entry.is_new_entry = is_new_entry
                    updated = True
                if (
                    voucher_amount is not None
                    and codex_entry.voucher_amount != voucher_amount
                ):
                    codex_entry.voucher_amount = voucher_amount
                    updated = True

            if updated:
                self.logger.message_debug = (
                    f"CodexEntry: saved entry_id={entry_id} name={name}"
                    f" body_id={body_id} system_address={system_address}"
                )
                entry_system.timestamp = DateTimeHelper.timestamp_formatter(timestamp)
                commit()

        return updated

    def __remove_scan_organic_data(self) -> None:
        """Internal method to remove previous scan organic data."""
        with db_session:
            if self.scan_organic.body_id != -1:
                EGenus = self.entities.EGenus
                EGenus_Scan = self.entities.EGenus_Scan
                try:
                    body = self._get_body(
                        self.scan_organic.system_address, self.scan_organic.body_id
                    )
                    if body:
                        body_genuses = body.genuses
                        if body_genuses:
                            body_genus = EGenus.get(
                                body_genuses=body_genuses,
                                genus=self.scan_organic.genus,
                            )
                            if body_genus:
                                scans = body_genus.scans
                                if scans:
                                    scan = EGenus_Scan.get(
                                        genus=body_genus,
                                        species=self.scan_organic.species,
                                        variant=self.scan_organic.variant,
                                    )
                                    if scan:
                                        scan.delete()
                    commit()
                except Exception as e:
                    self.logger.message_error = (
                        f"Error removing previous ScanOrganic data: {e}"
                    )

    def __star_system_update_organic(self, event: Dict) -> bool:
        """Internal method to update star system body organic scan entity from event data.

        ### Arguments:
        * event: Dict - The event data.

        ### Returns:
        bool - True if updated, False otherwise.
        """
        updated = False
        system_address = event.get(EDKeys.SYSTEM_ADDRESS, None)
        body_id = event.get(EDKeys.BODY, None)

        if system_address is None or body_id is None:
            return updated

        with db_session:
            body = self._get_body(system_address, body_id)
            if not body:
                return updated

            if (
                EDKeys.TIMESTAMP in event
                and body.timestamp
                <= DateTimeHelper.timestamp_formatter(event.get(EDKeys.TIMESTAMP, 0))
            ):
                scan_type = event.get(EDKeys.SCAN_TYPE, None)
                genus = event.get(EDKeys.GENUS, None)
                genus_localised = event.get(EDKeys.GENUS_LOCALISED, None)
                species = event.get(EDKeys.SPECIES, None)
                species_localised = event.get(EDKeys.SPECIES_LOCALISED, None)
                variant = event.get(EDKeys.VARIANT, "")
                variant_localised = event.get(EDKeys.VARIANT_LOCALISED, "")

                if scan_type is None or genus is None or species is None:
                    return updated

                EBody_Genuses = self.entities.EBody_Genuses
                EGenus = self.entities.EGenus
                EGenus_Scan = self.entities.EGenus_Scan

                body.timestamp = DateTimeHelper.timestamp_formatter(
                    event.get(EDKeys.TIMESTAMP, 0)
                )
                updated = True

                body_genuses = body.genuses
                if not body_genuses:
                    body_genuses = EBody_Genuses(body=body)

                if scan_type == EDScanOrganicTypes.LOG:
                    # check ScanOrganic
                    if self.scan_organic.body_id != -1:
                        # Remove previous scan organic data
                        self.__remove_scan_organic_data()

                    self.scan_organic.body_id = body_id
                    self.scan_organic.system_address = system_address
                    self.scan_organic.scan_type = scan_type
                    self.scan_organic.genus = genus
                    self.scan_organic.species = species
                    self.scan_organic.variant = variant

                    # add scan organic data
                    body_genus = EGenus.get(body_genuses=body_genuses, genus=genus)
                    if not body_genus:
                        body_genus = EGenus(
                            body_genuses=body_genuses,
                            genus=genus,
                            genus_localised=genus_localised,
                        )
                    scans = body_genus.scans
                    if not scans:
                        scans = EGenus_Scan(
                            genus=body_genus,
                            species=species,
                            species_localised=species_localised,
                            count=1,
                        )
                        if variant:
                            scans.variant = variant
                        if variant_localised:
                            scans.variant_localised = variant_localised
                    else:
                        scan = EGenus_Scan.get(
                            genus=body_genus,
                            species=species,
                            variant=variant,
                        )
                        if not scan:
                            scan = EGenus_Scan(
                                genus=body_genus,
                                species=species,
                                species_localised=species_localised,
                                count=1,
                            )
                            if variant:
                                scan.variant = variant
                            if variant_localised:
                                scan.variant_localised = variant_localised
                        else:
                            if not scan.done:
                                scan.count = 1
                elif scan_type == EDScanOrganicTypes.SAMPLE:
                    if (
                        self.scan_organic.body_id == body_id
                        and self.scan_organic.system_address == system_address
                        and self.scan_organic.scan_type
                        in [EDScanOrganicTypes.LOG, EDScanOrganicTypes.SAMPLE]
                    ):
                        self.scan_organic.scan_type = scan_type
                    else:
                        return False
                    # update genus scan count
                    body_genuses = body.genuses
                    if not body_genuses:
                        body_genuses = EBody_Genuses(body=body)

                    body_genus = EGenus.get(body_genuses=body_genuses, genus=genus)
                    if body_genus:
                        scan = EGenus_Scan.get(
                            genus=body_genus,
                            species=species,
                            variant=variant,
                        )
                        if scan:
                            scan.count = 2

                elif scan_type == EDScanOrganicTypes.ANALYSE:
                    if (
                        self.scan_organic.body_id == body_id
                        and self.scan_organic.system_address == system_address
                        and self.scan_organic.scan_type == EDScanOrganicTypes.SAMPLE
                    ):
                        # update genus scan count
                        body_genuses = body.genuses
                        if not body_genuses:
                            body_genuses = EBody_Genuses(body=body)

                        body_genus = EGenus.get(body_genuses=body_genuses, genus=genus)
                        if body_genus:
                            scan = EGenus_Scan.get(
                                genus=body_genus,
                                species=species,
                                variant=variant,
                            )
                            if scan:
                                scan.count = 3
                                scan.done = True
                        self.scan_organic.clear()
                    else:
                        return False

            if updated:
                commit()

        return updated

    def _run(self) -> None:
        """Worker thread loop."""
        while True:
            try:
                msg = self.input_queue.get(timeout=0.2)
                self.process_message(msg)
            except Empty:
                if self.stopped:
                    break
                continue
            except Exception as e:
                self.logger.message_error = f"DbProcessor loop error: {e}"


# #[EOF]#############################################################################
