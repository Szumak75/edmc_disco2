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
from os import name
from pathlib import Path
import queue
from queue import Queue
import sys
import threading
import time

from turtle import up
from typing import TYPE_CHECKING, Any, Dict, List, Optional, cast

from regex import E
from disco2.data import StarSystem
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin, LoggingServer
from disco2.jsktoolbox.basetool.threads import ThBaseObject
from disco2.keys import EDKeys, EDEventNames, EDMCEventFilter, EDScanOrganicTypes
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

    SYSTEM_ADDRESS: str = "__system_address__"
    BODY_ID: str = "__body_id__"
    SCAN_TYPE: str = "__scan_type__"
    GENUS: str = "__genus__"
    SPECIES: str = "__species__"
    VARIANT: str = "__variant__"

    SCAN_ORGANIC: str = "__scan_organic__"
    STAR_SYSTEM: str = "__star_system__"


class _DEntities_Keys(object, metaclass=ReadOnlyClass):
    """Disco2 database entity keys class."""

    ESystem: str = "ESystem"
    ESystem_Features: str = "ESystem_Features"
    ESystem_Factions: str = "ESystem_Factions"
    EBody: str = "EBody"
    EBody_Features: str = "EBody_Features"
    EBody_Genuses: str = "EBody_Genuses"
    ESignal: str = "ESignal"
    EBody_Signals: str = "EBody_Signals"
    EGenus: str = "EGenus"
    EGenus_Scan: str = "EGenus_Scan"
    EBody_Parents: str = "EBody_Parents"
    EBody_Atmosphere_Composition: str = "EBody_Atmosphere_Composition"
    EBody_Rings: str = "EBody_Rings"
    EBody_Materials: str = "EBody_Materials"
    EBody_Composition: str = "EBody_Composition"
    ESystem_Codex: str = "ESystem_Codex"
    EBody_Codex: str = "EBody_Codex"


class ScanOrganic(BData):
    """ScanOrganic data class."""

    def __init__(self) -> None:
        """Initialize ScanOrganic."""
        self._set_data(key=_Keys.BODY_ID, value=-1, set_default_type=int)
        self._set_data(key=_Keys.SYSTEM_ADDRESS, value=-1, set_default_type=int)
        self._set_data(key=_Keys.SCAN_TYPE, value="", set_default_type=str)
        self._set_data(key=_Keys.GENUS, value="", set_default_type=str)
        self._set_data(key=_Keys.SPECIES, value="", set_default_type=str)
        self._set_data(key=_Keys.VARIANT, value="", set_default_type=str)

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

    @property
    def body_id(self) -> int:
        """Get body ID.

        ### Returns:
        int - The body ID.
        """
        body_id = self._get_data(key=_Keys.BODY_ID, default_value=None)
        if body_id is None:
            raise Raise.error(
                "Body ID is not set.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return body_id

    @body_id.setter
    def body_id(self, value: int) -> None:
        """Set body ID.

        ### Arguments:
        * value: int - The body ID.
        """
        if not isinstance(value, int):
            raise Raise.error(
                f"Expected int for body_id, got {type(value).__name__}",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        self._set_data(key=_Keys.BODY_ID, value=value)

    @property
    def system_address(self) -> int:
        """Get system address.

        ### Returns:
        int - The system address.
        """
        system_address = self._get_data(key=_Keys.SYSTEM_ADDRESS, default_value=None)
        if system_address is None:
            raise Raise.error(
                "System address is not set.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return system_address

    @system_address.setter
    def system_address(self, value: int) -> None:
        """Set system address.

        ### Arguments:
        * value: int - The system address.
        """
        if not isinstance(value, int):
            raise Raise.error(
                f"Expected int for system_address, got {type(value).__name__}",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        self._set_data(key=_Keys.SYSTEM_ADDRESS, value=value)

    @property
    def scan_type(self) -> str:
        """Get scan type.

        ### Returns:
        str - The scan type.
        """
        scan_type = self._get_data(key=_Keys.SCAN_TYPE, default_value=None)
        if scan_type is None:
            raise Raise.error(
                "Scan type is not set.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return scan_type

    @scan_type.setter
    def scan_type(self, value: str) -> None:
        """Set scan type.

        ### Arguments:
        * value: str - The scan type.
        """
        if not isinstance(value, str):
            raise Raise.error(
                f"Expected str for scan_type, got {type(value).__name__}",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        self._set_data(key=_Keys.SCAN_TYPE, value=value)

    @property
    def genus(self) -> str:
        """Get genus.

        ### Returns:
        str - The genus.
        """
        genus = self._get_data(key=_Keys.GENUS, default_value=None)
        if genus is None:
            raise Raise.error(
                "Genus is not set.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return genus

    @genus.setter
    def genus(self, value: str) -> None:
        """Set genus.

        ### Arguments:
        * value: str - The genus.
        """
        if not isinstance(value, str):
            raise Raise.error(
                f"Expected str for genus, got {type(value).__name__}",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        self._set_data(key=_Keys.GENUS, value=value)

    @property
    def species(self) -> str:
        """Get species.

        ### Returns:
        str - The species.
        """
        species = self._get_data(key=_Keys.SPECIES, default_value=None)
        if species is None:
            raise Raise.error(
                "Species is not set.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return species

    @species.setter
    def species(self, value: str) -> None:
        """Set species.
        ### Arguments:
        * value: str - The species.
        """
        if not isinstance(value, str):
            raise Raise.error(
                f"Expected str for species, got {type(value).__name__}",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        self._set_data(key=_Keys.SPECIES, value=value)

    @property
    def variant(self) -> str:
        """Get variant.

        ### Returns:
        str - The variant.
        """
        variant = self._get_data(key=_Keys.VARIANT, default_value=None)
        if variant is None:
            raise Raise.error(
                "Variant is not set.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return variant

    @variant.setter
    def variant(self, value: str) -> None:
        """Set variant.

        ### Arguments:
        * value: str - The variant.
        """
        if not isinstance(value, str):
            raise Raise.error(
                f"Expected str for variant, got {type(value).__name__}",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        self._set_data(key=_Keys.VARIANT, value=value)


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
    def ESystem_Factions(self) -> Any:
        """Get ESystem_Factions entity.

        ### Returns:
        Any - The ESystem_Factions entity class.
        """
        return self._get_data(key=_DEntities_Keys.ESystem_Factions)

    @ESystem_Factions.setter
    def ESystem_Factions(self, value: Any) -> None:
        """Set ESystem_Factions entity.

        ### Arguments:
        * value: Any - The ESystem_Factions entity class.
        """
        self._set_data(
            key=_DEntities_Keys.ESystem_Factions,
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
    def EBody_Parents(self) -> Any:
        """Get EBody_Parents entity.

        ### Returns:
        Any - The EBody_Parents entity class.
        """
        return self._get_data(key=_DEntities_Keys.EBody_Parents)

    @EBody_Parents.setter
    def EBody_Parents(self, value: Any) -> None:
        """Set EBody_Parents entity.

        ### Arguments:
        * value: Any - The EBody_Parents entity class.
        """
        self._set_data(
            key=_DEntities_Keys.EBody_Parents,
            value=value,
            set_default_type=type(value),
        )

    @property
    def EBody_Atmosphere_Composition(self) -> Any:
        """Get EBody_Atmosphere_Composition entity.

        ### Returns:
        Any - The EBody_Atmosphere_Composition entity class.
        """
        return self._get_data(key=_DEntities_Keys.EBody_Atmosphere_Composition)

    @EBody_Atmosphere_Composition.setter
    def EBody_Atmosphere_Composition(self, value: Any) -> None:
        """Set EBody_Atmosphere_Composition entity.

        ### Arguments:
        * value: Any - The EBody_Atmosphere_Composition entity class.
        """
        self._set_data(
            key=_DEntities_Keys.EBody_Atmosphere_Composition,
            value=value,
            set_default_type=type(value),
        )

    @property
    def EBody_Rings(self) -> Any:
        """Get EBody_Rings entity.

        ### Returns:
        Any - The EBody_Rings entity class.
        """
        return self._get_data(key=_DEntities_Keys.EBody_Rings)

    @EBody_Rings.setter
    def EBody_Rings(self, value: Any) -> None:
        """Set EBody_Rings entity.

        ### Arguments:
        * value: Any - The EBody_Rings entity class.
        """
        self._set_data(
            key=_DEntities_Keys.EBody_Rings,
            value=value,
            set_default_type=type(value),
        )

    @property
    def EBody_Materials(self) -> Any:
        """Get EBody_Materials entity.

        ### Returns:
        Any - The EBody_Materials entity class.
        """
        return self._get_data(key=_DEntities_Keys.EBody_Materials)

    @EBody_Materials.setter
    def EBody_Materials(self, value: Any) -> None:
        """Set EBody_Materials entity.

        ### Arguments:
        * value: Any - The EBody_Materials entity class.
        """
        self._set_data(
            key=_DEntities_Keys.EBody_Materials,
            value=value,
            set_default_type=type(value),
        )

    @property
    def EBody_Composition(self) -> Any:
        """Get EBody_Composition entity.

        ### Returns:
        Any - The EBody_Composition entity class.
        """
        return self._get_data(key=_DEntities_Keys.EBody_Composition)

    @EBody_Composition.setter
    def EBody_Composition(self, value: Any) -> None:
        """Set EBody_Composition entity.

        ### Arguments:
        * value: Any - The EBody_Composition entity class.
        """
        self._set_data(
            key=_DEntities_Keys.EBody_Composition,
            value=value,
            set_default_type=type(value),
        )

    @property
    def ESystem_Codex(self) -> Any:
        """Get ESystem_Codex entity.

        ### Returns:
        Any - The ESystem_Codex entity class.
        """
        return self._get_data(key=_DEntities_Keys.ESystem_Codex)

    @ESystem_Codex.setter
    def ESystem_Codex(self, value: Any) -> None:
        """Set ESystem_Codex entity.

        ### Arguments:
        * value: Any - The ESystem_Codex entity class.
        """
        self._set_data(
            key=_DEntities_Keys.ESystem_Codex,
            value=value,
            set_default_type=type(value),
        )

    @property
    def EBody_Codex(self) -> Any:
        """Get EBody_Codex entity.

        ### Returns:
        Any - The EBody_Codex entity class.
        """
        return self._get_data(key=_DEntities_Keys.EBody_Codex)

    @EBody_Codex.setter
    def EBody_Codex(self, value: Any) -> None:
        """Set EBody_Codex entity.

        ### Arguments:
        * value: Any - The EBody_Codex entity class.
        """
        self._set_data(
            key=_DEntities_Keys.EBody_Codex,
            value=value,
            set_default_type=type(value),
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

        #
        self._set_data(
            key=_Keys.STAR_SYSTEM, value=StarSystem(), set_default_type=StarSystem
        )

        # Initialize ScanOrganic container
        self._set_data(
            key=_Keys.SCAN_ORGANIC, value=ScanOrganic(), set_default_type=ScanOrganic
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
    def star_system(self) -> StarSystem:
        """Get the StarSystem container.

        ### Returns:
        StarSystem - The StarSystem container instance.
        """
        star_system: Optional[StarSystem] = self._get_data(
            key=_Keys.STAR_SYSTEM, default=None
        )
        if not star_system:
            raise Raise.error(
                "StarSystem container is not set.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return star_system

    @property
    def scan_organic(self) -> ScanOrganic:
        """Get the ScanOrganic container.

        ### Returns:
        ScanOrganic - The ScanOrganic container instance.
        """
        scan_organic: Optional[ScanOrganic] = self._get_data(
            key=_Keys.SCAN_ORGANIC, default=None
        )
        if not scan_organic:
            raise Raise.error(
                "ScanOrganic container is not set.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return scan_organic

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
            ESystem_Factions,
            EBody,
            EBody_Features,
            ESignal,
            EBody_Signals,
            EGenus_Scan,
            EGenus,
            EBody_Genuses,
            EBody_Rings,
            EBody_Materials,
            EBody_Parents,
            EBody_Composition,
            EBody_Atmosphere_Composition,
            ESystem_Codex,
            EBody_Codex,
        ) = define_entities_star_system(db)

        # Store entity classes in entities container
        entities: Disco2Entities = self.entities
        entities.ESystem = ESystem
        entities.ESystem_Features = ESystem_Features
        entities.ESystem_Factions = ESystem_Factions
        entities.EBody = EBody
        entities.EBody_Features = EBody_Features
        entities.ESignal = ESignal
        entities.EBody_Signals = EBody_Signals
        entities.EGenus = EGenus
        entities.EGenus_Scan = EGenus_Scan
        entities.EBody_Genuses = EBody_Genuses
        entities.EBody_Rings = EBody_Rings
        entities.EBody_Materials = EBody_Materials
        entities.EBody_Parents = EBody_Parents
        entities.EBody_Composition = EBody_Composition
        entities.EBody_Atmosphere_Composition = EBody_Atmosphere_Composition
        entities.ESystem_Codex = ESystem_Codex
        entities.EBody_Codex = EBody_Codex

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
            star_system = ESystem.get(system_address=system_address)
            return star_system

    def get_body(self, system_address: int, body_id: int) -> Optional[Any]:
        """Retrieve body by system address and body ID.

        ### Arguments:
        * system_address: int - The system address of the star system.
        * body_id: int - The body ID within the star system.

        ### Returns:
        Optional[Any] - The body entity instance or None if not found.
        """
        ESystem = self.entities.ESystem
        EBody = self.entities.EBody
        with db_session:
            system = ESystem.get(system_address=system_address)
            if not system:
                return None
            body = EBody.get(system=system, body_id=body_id)
            return body

    def star_system_data_update(self, event: Dict) -> None:
        """Update star system data based on event.

        ### Arguments:
        * event: Dict - The event data containing star system information.
        """
        if (
            event.get(EDKeys.EVENT)
            in EDMCEventFilter.star_system_data_container_event_filter
        ):
            self.logger.message_debug = (
                f"Updating star system data for event: {event.get(EDKeys.EVENT)}"
            )

            # Update StarSystem data container
            self.star_system.update_from_event(event)

    def star_system_event_update(self, event: Dict) -> None:
        """Update star system data based on event.

        ### Arguments:
        * event: Dict - The event data containing star system information.
        """
        if event.get(EDKeys.EVENT) in EDMCEventFilter.jump_and_scan_event_filter:
            self.logger.message_debug = (
                f"Updating star system data for event: {event.get(EDKeys.EVENT)}"
            )

            # Update StarSystem data container
            # self.star_system.update_from_event(event)

            # Placeholder for actual update logic
            system_address = event.get(EDKeys.SYSTEM_ADDRESS, None)
            if system_address:
                star_system = self.get_star_system(system_address)
                if star_system:
                    self.logger.message_debug = f"Star system found: {star_system.name} (Address: {system_address})"
                    # Update star system fields here based on event data
                    if self.__star_system_update(event):
                        self.logger.message_debug = f"Star system updated: {star_system.name} (Address: {system_address})"
                        self.logger.message_debug = f"Before update: {star_system}"
                        self.logger.message_debug = (
                            f"After update: {self.get_star_system(system_address)}"
                        )
                else:
                    self.logger.message_debug = (
                        f"No star system found with Address: {system_address}"
                    )
                    with db_session:
                        ESystem = self.entities.ESystem
                        name = "Unknown"
                        if event.get(EDKeys.NAME, None):
                            name = event.get(EDKeys.NAME, None)
                        elif event.get(EDKeys.SYSTEM_NAME, None):
                            name = event.get(EDKeys.SYSTEM_NAME, None)
                        elif event.get(EDKeys.STAR_SYSTEM, None):
                            name = event.get(EDKeys.STAR_SYSTEM, None)

                        new_system = ESystem(
                            system_address=system_address,
                            name=name,
                            star_class=event.get(EDKeys.STAR_CLASS, ""),
                            timestamp=timestamp_formatter(
                                event.get(EDKeys.TIMESTAMP, 0)
                            ),
                            create_timestamp=timestamp_formatter(
                                event.get(EDKeys.TIMESTAMP, 0)
                            ),
                        )
                        self.db.commit()
                        self.logger.message_debug = f"Created new star system: {new_system.name} (Address: {system_address})"
                        if self.__star_system_update(event):
                            self.logger.message_debug = f"New star system updated: {new_system.name} (Address: {system_address})"
                            self.logger.message_debug = f"Before update: {new_system}"
                            self.logger.message_debug = (
                                f"After update: {self.get_star_system(system_address)}"
                            )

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
            star_system = ESystem.get(system_address=system_address)
            if not star_system:
                return updated
            # Update fields based on event data
            if (
                EDKeys.TIMESTAMP in event
                and star_system.timestamp
                <= timestamp_formatter(event.get(EDKeys.TIMESTAMP, 0))
            ):
                star_system.timestamp = timestamp_formatter(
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

                body_count = event.get(EDKeys.BODY_COUNT, None)
                if body_count is not None and body_count != star_system.body_count:
                    star_system.body_count = body_count

                non_body_count = event.get(EDKeys.NON_BODY_COUNT, None)
                if (
                    non_body_count is not None
                    and non_body_count != star_system.non_body_count
                ):
                    star_system.non_body_count = non_body_count

            if updated:
                self.db.commit()

        # update features (from FSDJump)
        if event.get(EDKeys.SYSTEM_ALLEGIANCE, None):
            updated |= self.__star_system_update_features(event)

        # update bodies (from FSDJump)
        if event.get(EDKeys.BODY, None):
            updated |= self.__star_system_update_bodies(event)

        # update bodies (from Scan)
        if event.get(EDKeys.EVENT, None) == EDEventNames.SCAN:
            updated |= self.__star_system_update_bodies(event)

        # update bodies (from ScanBaryCentre)
        if event.get(EDKeys.EVENT, None) == EDEventNames.SCAN_BARY_CENTRE:
            updated |= self.__star_system_update_bodies(event)

        return updated

    def __star_system_update_features(self, event: Dict) -> bool:
        """Internal method to update star system features from event data.

        ### Arguments:
        * event: Dict - The event data containing star system information.
        """
        updated = False
        with db_session:
            # Placeholder for actual feature update logic
            system_address = event.get(EDKeys.SYSTEM_ADDRESS, None)
            if system_address is None:
                return updated
            ESystem = self.entities.ESystem
            star_system = ESystem.get(system_address=system_address)
            if not star_system:
                return updated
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
            if features.factions:
                features.factions.clear()
            factions = event.get(EDKeys.FACTIONS, [])
            system_faction = event.get(EDKeys.SYSTEM_FACTION, None)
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
                features.timestamp = timestamp_formatter(event.get(EDKeys.TIMESTAMP, 0))
                self.db.commit()
        return updated

    def __star_system_update_bodies(self, event: Dict) -> bool:
        """Internal method to update star system bodies from event data.

        ### Arguments:
        * event: Dict - The event data containing star system information.
        """
        updated = False
        with db_session:
            # Placeholder for actual body update logic
            system_address = event.get(EDKeys.SYSTEM_ADDRESS, None)
            if system_address is None:
                return updated
            ESystem = self.entities.ESystem
            star_system = ESystem.get(system_address=system_address)
            if not star_system:
                return updated

            # FSDJump have Body as single body with BodyID = 0
            body_name = event.get(EDKeys.BODY, None)
            if body_name:
                EBody = self.entities.EBody
                body = EBody.get(system=star_system, body_id=0)
                if not body:
                    body = EBody(
                        system=star_system,
                        body_id=0,
                        body_name=body_name,
                        timestamp=timestamp_formatter(event.get(EDKeys.TIMESTAMP, 0)),
                        create_timestamp=timestamp_formatter(
                            event.get(EDKeys.TIMESTAMP, 0)
                        ),
                    )
                    body.features = self.entities.EBody_Features(
                        body=body,
                        star_type=star_system.star_class,
                    )
                    updated = True
                else:
                    if body.body_name != body_name:
                        body.body_name = body_name
                        updated = True
                    if body.timestamp <= timestamp_formatter(
                        event.get(EDKeys.TIMESTAMP, 0)
                    ):
                        body.timestamp = timestamp_formatter(
                            event.get(EDKeys.TIMESTAMP, 0)
                        )
                        updated = True
            # Scan data for bodies would be processed here if available
            elif event.get(EDKeys.EVENT, None) in (
                EDEventNames.SCAN,
                EDEventNames.SCAN_BARY_CENTRE,
            ):
                # BaryCentre
                if event.get(EDKeys.EVENT, None) == EDEventNames.SCAN_BARY_CENTRE:
                    body_name = event.get(EDKeys.BODY_NAME, "BaryCentre")
                    body_type = "BaryCentre"
                else:
                    body_name = event.get(EDKeys.BODY_NAME, None)
                    body_type = event.get(EDKeys.BODY_TYPE, None)
                # Planets
                ascending_node = event.get(EDKeys.ASCENDING_NODE, None)
                atmosphere = event.get(EDKeys.ATMOSPHERE, None)
                atmosphere_composition = event.get(EDKeys.ATMOSPHERE_COMPOSITION, {})
                atmosphere_type = event.get(EDKeys.ATMOSPHERE_TYPE, None)
                axial_tilt = event.get(EDKeys.AXIAL_TILT, None)
                body_id = event.get(EDKeys.BODY_ID, None)
                composition = event.get(EDKeys.COMPOSITION, {})
                distance_from_arrival_ls = event.get(
                    EDKeys.DISTANCE_FROM_ARRIVAL_LS, None
                )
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
                scan_type = event.get(EDKeys.SCAN_TYPE, None)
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
                # ascending_node = ascending_node
                # axial_tilt = axial_tilt
                # body_id = body_id
                # body_name = body_name
                # distance_from_arrival_ls = distance_from_arrival_ls
                # eccentricity = eccentricity
                luminosity = event.get(EDKeys.LUMINOSITY, None)
                # mean_anomaly = mean_anomaly
                # orbital_inclination = orbital_inclination
                # orbital_period = orbital_period
                # parents = parents
                # periapsis = periapsis
                # radius = radius
                # rotation_period = rotation_period
                # semi_major_axis = semi_major_axis
                star_type = event.get(EDKeys.STAR_TYPE, None)
                stellar_mass = event.get(EDKeys.STELLAR_MASS, None)
                sub_class = event.get(EDKeys.SUBCLASS, None)
                # surface_temperature = surface_temperature
                # was_discovered = was_discovered
                # was_mapped = was_mapped

                # Cluster
                # body_id = body_id
                # body_name = body_name
                # distance_from_arrival_ls = distance_from_arrival_ls
                # parents = parents
                # was_discovered = was_discovered
                # was_mapped = was_mapped

                # Ring
                # ascending_node = ascending_node
                # body_id = body_id
                # body_name = body_name
                # distance_from_arrival_ls = distance_from_arrival_ls
                # eccentricity = eccentricity
                # mean_anomaly = mean_anomaly
                # orbital_inclination = orbital_inclination
                # orbital_period = orbital_period
                # parents = parents
                # periapsis = periapsis
                # semi_major_axis = semi_major_axis
                # was_discovered = was_discovered
                # was_mapped = was_mapped

                if body_id is not None:
                    EBody = self.entities.EBody
                    EFeatures = self.entities.EBody_Features
                    body = EBody.get(system=star_system, body_id=body_id)
                    if body:
                        # update existing body
                        if body.timestamp <= timestamp_formatter(
                            event.get(EDKeys.TIMESTAMP, 0)
                        ):
                            body.timestamp = timestamp_formatter(
                                event.get(EDKeys.TIMESTAMP, 0)
                            )
                            updated = True
                    else:
                        # create new body
                        body = EBody(
                            system=star_system,
                            body_id=body_id,
                            body_name=body_name or "Unknown",
                            timestamp=timestamp_formatter(
                                event.get(EDKeys.TIMESTAMP, 0)
                            ),
                            create_timestamp=timestamp_formatter(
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
                            body.scan_type = scan_type

                        # Parents
                        if parents:
                            if body.parents:
                                body.parents.clear()
                            for item in parents:
                                for parent_name, parent_body_id in item.items():
                                    parent_body = self.entities.EBody_Parents(
                                        body=body,
                                        parent_body_id=parent_body_id,
                                        parent_name=parent_name,
                                    )
                                # self.db.commit()

                        # Rings
                        if rings:
                            if body.rings:
                                body.rings.clear()
                            for ring_data in rings:
                                ring = self.entities.EBody_Rings(
                                    body=body,
                                    name=ring_data.get(EDKeys.NAME, "Unknown"),
                                    inner_radius=ring_data.get(EDKeys.INNER_RAD, 0.0),
                                    outer_radius=ring_data.get(EDKeys.OUTER_RAD, 0.0),
                                    mass=ring_data.get(EDKeys.MASS_MT, 0.0),
                                    ring_class=ring_data.get(EDKeys.RING_CLASS, ""),
                                )
                                # self.db.commit()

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
                        # if composition and features.composition != composition:
                        #     features.composition = composition
                        # body_type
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
                        # if materials and features.materials != materials:
                        #     features.materials = materials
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
                        # if parents and features.parents != parents:
                        #     features.parents = parents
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
                        # if rings and features.rings != rings:
                        #     features.rings = rings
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
                        if (
                            was_discovered is not None
                            and features.was_discovered != was_discovered
                        ):
                            features.was_discovered = was_discovered
                        if (
                            was_footfalled is not None
                            and features.was_footfalled != was_footfalled
                        ):
                            features.was_footfalled = was_footfalled
                        if was_mapped is not None and features.was_mapped != was_mapped:
                            features.was_mapped = was_mapped

                        # # Commit changes before updating related entities
                        # self.db.commit()

                        # Atmosphere Composition
                        if atmosphere_composition:
                            # Clear existing compositions
                            if features.atmosphere_composition:
                                features.atmosphere_composition.clear()
                            for item in atmosphere_composition:
                                self.entities.EBody_Atmosphere_Composition(
                                    features=features,
                                    gas=item.get(EDKeys.NAME, "Unknown"),
                                    percentage=float(item.get(EDKeys.PERCENT, 0)),
                                )
                            # self.db.commit()
                        # Composition
                        if composition:
                            # Clear existing composition
                            if features.composition:
                                features.composition.clear()
                            for element, percent in composition.items():
                                self.entities.EBody_Composition(
                                    features=features,
                                    element=element,
                                    percentage=float(percent),
                                )
                            # self.db.commit()
                        # Materials
                        if materials:
                            # Clear existing materials
                            if features.materials:
                                features.materials.clear()
                            for item in materials:
                                self.entities.EBody_Materials(
                                    features=features,
                                    material=item.get(EDKeys.NAME, "Unknown"),
                                    percentage=float(item.get(EDKeys.PERCENT, 0)),
                                )
                            # self.db.commit()

            if updated:
                self.db.commit()

        return updated

    def star_system_signals_update(self, event: Dict) -> None:
        """Update star system body signals data based on event.

        ### Arguments:
        * event: Dict - The event data containing star system information.
        """
        if event.get(EDKeys.EVENT) in EDMCEventFilter.body_signals_event_filter:
            self.logger.message_debug = f"Updating star system body signals data for event: {event.get(EDKeys.EVENT)}"
            # Placeholder for actual update logic
            system_address = event.get(EDKeys.SYSTEM_ADDRESS, None)
            body_id = event.get(EDKeys.BODY_ID, None)

            if system_address is None or body_id is None:
                self.logger.message_debug = f"Insufficient data to update body signals: System Address: {system_address}, Body ID: {body_id}"
                self.logger.message_debug = f"Event data: {event}"
                return

            body = self.get_body(system_address, body_id)
            if body:
                self.logger.message_debug = f"Body found: {body.body_name} (System Address: {system_address}, Body ID: {body_id})"
                # Update body signals fields here based on event data
                if self.__star_system_update_signals(event):
                    self.logger.message_debug = f"Body signals updated: {body.body_name} (System Address: {system_address}, Body ID: {body_id})"
                    self.logger.message_debug = f"Before update: {body}"
                    self.logger.message_debug = (
                        f"After update: {self.get_body(system_address, body_id)}"
                    )

    def __star_system_update_signals(self, event: Dict) -> bool:
        """Internal method to update star system body signals entity from event data.

        ### Arguments:
        * event: Dict - The event data containing star system information.
        """
        updated = False
        system_address = event.get(EDKeys.SYSTEM_ADDRESS, None)
        body_id = event.get(EDKeys.BODY_ID, None)

        if system_address is None or body_id is None:
            self.logger.message_debug = f"Insufficient data to update body signals: System Address: {system_address}, Body ID: {body_id}"
            self.logger.message_debug = f"Event data: {event}"
            return updated

        with db_session:
            body = self.get_body(system_address, body_id)
            if not body:
                return updated
            # Update signals fields based on event data
            if EDKeys.TIMESTAMP in event and body.timestamp <= timestamp_formatter(
                event.get(EDKeys.TIMESTAMP, 0)
            ):
                body.timestamp = timestamp_formatter(event.get(EDKeys.TIMESTAMP, 0))
                updated = True

                signals = event.get(EDKeys.SIGNALS, [])

                # check BodySignals
                EBody_Signals = self.entities.EBody_Signals
                ESignal = self.entities.ESignal
                body_signals = EBody_Signals.get(body=body)
                if not body_signals:
                    body_signals = EBody_Signals(body=body)

                for signal_data in signals:
                    signal_type = signal_data.get(EDKeys.TYPE, "Unknown")
                    signal_type_localised = signal_data.get(EDKeys.TYPE_LOCALISED, None)
                    signal_count = signal_data.get(EDKeys.COUNT, 0)
                    signal = ESignal.get(
                        body_signals=body_signals,
                        type=signal_type,
                    )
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

                # check body genuses
                genuses = event.get(EDKeys.GENUSES, [])
                if genuses:
                    EBody_Genuses = self.entities.EBody_Genuses
                    # EGenus_Scan = self.entities.EGenus_Scan
                    EGenus = self.entities.EGenus
                    body_genuses = body.genuses
                    if not body_genuses:
                        body_genuses = EBody_Genuses(body=body)
                    for genus_data in genuses:
                        genus = genus_data.get(EDKeys.GENUS, "Unknown")
                        genus_localised = genus_data.get(
                            EDKeys.GENUS_LOCALISED, "Unknown"
                        )
                        body_genus = EGenus.get(
                            body_genuses=body_genuses,
                            genus=genus,
                        )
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
                self.db.commit()

        return updated

    def star_system_event_scan_organic_update(self, event: Dict) -> None:
        """Update star system body organic scan data based on event.

        ### Arguments:
        * event: Dict - The event data containing star system information.
        """
        if event.get(EDKeys.EVENT) == EDEventNames.SCAN_ORGANIC:
            self.logger.message_debug = f"Updating star system body organic scan data for event: {event.get(EDKeys.EVENT)}"
            # Placeholder for actual update logic
            system_address = event.get(EDKeys.SYSTEM_ADDRESS, None)
            body_id = event.get(EDKeys.BODY, None)

            if system_address is None or body_id is None:
                self.logger.message_debug = f"Insufficient data to update body organic scan: System Address: {system_address}, Body ID: {body_id}"
                self.logger.message_debug = f"Event data: {event}"
                return

            body = self.get_body(system_address, body_id)
            if body:
                self.logger.message_debug = f"Body found: {body.body_name} (System Address: {system_address}, Body ID: {body_id})"
                # Update body organic scan fields here based on event data
                if self.__star_system_update_organic(event):
                    self.logger.message_debug = f"Body organic scan updated: {body.body_name} (System Address: {system_address}, Body ID: {body_id})"
                    self.logger.message_debug = f"Before update: {body}"
                    self.logger.message_debug = (
                        f"After update: {self.get_body(system_address, body_id)}"
                    )

    def __star_system_update_organic(self, event: Dict) -> bool:
        """Internal method to update star system body organic scan entity from event data.

        ### Arguments:
        * event: Dict - The event data containing star system information.
        """
        updated = False
        system_address = event.get(EDKeys.SYSTEM_ADDRESS, None)
        body_id = event.get(EDKeys.BODY, None)

        if system_address is None or body_id is None:
            self.logger.message_debug = f"Insufficient data to update body organic scan: System Address: {system_address}, Body ID: {body_id}. Timestamp: {event.get(EDKeys.TIMESTAMP, 0)}"
            self.logger.message_debug = f"Event data: {event}"
            return updated

        with db_session:
            body = self.get_body(system_address, body_id)
            if not body:
                return updated
            # Update organic scan fields based on event data
            if EDKeys.TIMESTAMP in event and body.timestamp <= timestamp_formatter(
                event.get(EDKeys.TIMESTAMP, 0)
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

                body.timestamp = timestamp_formatter(event.get(EDKeys.TIMESTAMP, 0))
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
                    body_genus = EGenus.get(
                        body_genuses=body_genuses,
                        genus=genus,
                    )
                    if not body_genus:
                        self.logger.message_warning = f"WARNING: Body genus '{genus}' not found for Body ID: {body_id}, System Address: {system_address}. Timestamp: {event.get(EDKeys.TIMESTAMP, 0)}"
                        self.logger.message_warning = f"Creating new body genus entry."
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
                        self.logger.message_warning = f"ScanOrganic analyse event does not match previous scan organic log/sample for Body ID: {body_id}, System Address: {system_address}.  Timestamp: {event.get(EDKeys.TIMESTAMP, 0)}"
                        self.logger.message_warning = f"Event data: {event}"
                        return False
                    # update genus scan count
                    body_genuses = body.genuses
                    if not body_genuses:
                        self.logger.message_warning = f"Body genuses not found for Body ID: {body_id}, System Address: {system_address}. Timestamp: {event.get(EDKeys.TIMESTAMP, 0)}"
                        return False
                    body_genus = EGenus.get(
                        body_genuses=body_genuses,
                        genus=genus,
                    )
                    if not body_genus:
                        self.logger.message_warning = f"Body genus '{genus}' not found for Body ID: {body_id}, System Address: {system_address}. Timestamp: {event.get(EDKeys.TIMESTAMP, 0)}"
                        return False
                    scan = EGenus_Scan.get(
                        genus=body_genus,
                        species=species,
                        variant=variant,
                    )
                    if scan and not scan.done:
                        scan.count += 1
                elif scan_type == EDScanOrganicTypes.ANALYSE:
                    if (
                        self.scan_organic.body_id == body_id
                        and self.scan_organic.system_address == system_address
                        and self.scan_organic.scan_type == EDScanOrganicTypes.SAMPLE
                    ):
                        self.scan_organic.clear()
                    else:
                        self.logger.message_warning = f"ScanOrganic analyse event does not match previous scan organic sample for Body ID: {body_id}, System Address: {system_address}.  Timestamp: {event.get(EDKeys.TIMESTAMP, 0)}"
                        self.logger.message_warning = f"Event data: {event}"
                        self.scan_organic.clear()
                    # mark genus scan as done
                    body_genuses = body.genuses
                    if not body_genuses:
                        self.logger.message_warning = f"Body genuses not found for Body ID: {body_id}, System Address: {system_address}. Timestamp: {event.get(EDKeys.TIMESTAMP, 0)}"
                        return False
                    body_genus = EGenus.get(
                        body_genuses=body_genuses,
                        genus=genus,
                    )
                    if not body_genus:
                        self.logger.message_warning = f"Body genus '{genus}' not found for Body ID: {body_id}, System Address: {system_address}. Timestamp: {event.get(EDKeys.TIMESTAMP, 0)}"
                        return False
                    scan = EGenus_Scan.get(
                        genus=body_genus,
                        species=species,
                        variant=variant,
                    )
                    if scan and not scan.done:
                        scan.count = 3
                        scan.done = True
                    elif not scan:
                        scan = EGenus_Scan(
                            genus=body_genus,
                            species=species,
                            species_localised=species_localised,
                            variant=variant,
                            variant_localised=variant_localised,
                            count=3,
                            done=True,
                        )

            if updated:
                self.db.commit()

        return updated

    def __remove_scan_organic_data(self) -> None:
        """Internal method to remove previous scan organic data."""
        with db_session:
            if self.scan_organic.body_id != -1:
                self.logger.message_debug = f"Removing previous ScanOrganic data for Body ID: {self.scan_organic.body_id}, System Address: {self.scan_organic.system_address}"
                EBody_Genuses = self.entities.EBody_Genuses
                EGenus = self.entities.EGenus
                EGenus_Scan = self.entities.EGenus_Scan
                try:

                    body = self.get_body(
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
                                        self.logger.message_debug = f"Deleting ScanOrganic scan data for Species: {self.scan_organic.species}, Variant: {self.scan_organic.variant}"
                                        scan.delete()
                    self.db.commit()
                except Exception as e:
                    self.logger.message_error = (
                        f"Error removing previous ScanOrganic data: {e}"
                    )
                    self.logger.message_error = f"{self.scan_organic}"
        self.scan_organic.clear()

    def star_system_codex_update(self, event: Dict) -> None:
        """Update star system codex data based on event.

        ### Arguments:
        * event: Dict - The event data containing star system information.
        """
        if event.get(EDKeys.EVENT) == EDEventNames.CODEX_ENTRY:
            self.logger.message_debug = (
                f"Updating star system codex data for event: {event.get(EDKeys.EVENT)}"
            )
            # Placeholder for actual update logic
            codex_name = event.get(EDKeys.NAME, None)
            timestamp = event.get(EDKeys.TIMESTAMP, None)

            if codex_name is None or timestamp is None:
                self.logger.message_debug = f"Insufficient data to update codex entry: Name: {codex_name}, Timestamp: {timestamp}"
                self.logger.message_debug = f"Event data: {event}"
                return

            if event.get(EDKeys.BODY_ID, None) is None:
                self.logger.message_debug = f"Update codex entry for Star System: {self.star_system.star_system}, System Address: {self.star_system.system_address}"
                self.__star_system_update_codex(event)
            else:
                self.logger.message_debug = f"Update codex entry for Body Name: {self.star_system.body_name}, Body ID: {self.star_system.body_id}, System Address: {self.star_system.system_address}"
                self.__star_system_update_body_codex(event)

    def __star_system_update_codex(self, event: Dict) -> bool:
        """Internal method to update star system codex entity from event data.

        ### Arguments:
        * event: Dict - The event data containing star system information.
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
        system = event.get(EDKeys.SYSTEM, None)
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

        if name is None or timestamp is None:
            self.logger.message_debug = f"Insufficient data to update codex entry: Name: {name}, Timestamp: {timestamp}"
            self.logger.message_debug = f"Event data: {event}"
            return updated

        if system and system != self.star_system.star_system:
            self.logger.message_warning = f"[WARNING]: Codex entry system '{system}' does not match current star system '{self.star_system.star_system}'. Skipping update."
            return updated

        if system_address and system_address != self.star_system.system_address:
            self.logger.message_warning = f"[WARNING]: Codex entry system address '{system_address}' does not match current system address '{self.star_system.system_address}'. Skipping update."
            return updated

        with db_session:
            # Placeholder for actual codex update logic
            ESystem = self.entities.ESystem
            ESystem_Codex = self.entities.ESystem_Codex

            entry_system = ESystem.get(
                system_address=self.star_system.system_address,
            )

            if not entry_system:
                self.logger.message_warning = f"[WARNING]: Star system with system address '{self.star_system.system_address}' not found. Skipping body codex update."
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
                entry_system.timestamp = timestamp_formatter(timestamp)
                self.db.commit()

        return updated

    def __star_system_update_body_codex(self, event: Dict) -> bool:
        """Internal method to update star system body codex entity from event data.

        ### Arguments:
        * event: Dict - The event data containing star system information.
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
        system = event.get(EDKeys.SYSTEM, None)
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

        if name is None or timestamp is None:
            self.logger.message_debug = f"Insufficient data to update body codex entry: Name: {name}, Timestamp: {timestamp}"
            self.logger.message_debug = f"Event data: {event}"
            return updated

        if system and system != self.star_system.star_system:
            self.logger.message_warning = f"[WARNING]: Body codex entry system '{system}' does not match current star system '{self.star_system.star_system}'. Skipping update."
            return updated

        if system_address and system_address != self.star_system.system_address:
            self.logger.message_warning = f"[WARNING]: Body codex entry system address '{system_address}' does not match current system address '{self.star_system.system_address}'. Skipping update."
            return updated

        if body_id and body_id != self.star_system.body_id:
            self.logger.message_warning = f"[WARNING]: Body codex entry body ID '{body_id}' does not match current body ID '{self.star_system.body_id}'. Skipping update."
            return updated

        with db_session:
            # Placeholder for actual body codex update logic
            ESystem = self.entities.ESystem
            EBody_Codex = self.entities.EBody_Codex
            EBody = self.entities.EBody

            entry_system = ESystem.get(system_address=self.star_system.system_address)

            if not entry_system:
                self.logger.message_warning = f"[WARNING]: Star system with system address '{self.star_system.system_address}' not found. Skipping body codex update."
                return updated

            body = EBody.get(system=entry_system, body_id=self.star_system.body_id)

            if not body:
                self.logger.message_warning = f"[WARNING]: Body with Body ID '{self.star_system.body_id}' and System Address '{self.star_system.system_address}' not found. Create empty one."
                body = EBody(
                    system=entry_system,
                    body_id=self.star_system.body_id,
                    body_name=(
                        self.star_system.body_name
                        if self.star_system.body_name
                        else f"Unknown"
                    ),
                    create_timestamp=timestamp_formatter(timestamp),
                    timestamp=timestamp_formatter(timestamp),
                )

            if name is not None and entry_id is not None:

                codex_entry = EBody_Codex.get(
                    body=body,
                    entry_id=entry_id,
                    name=name,
                )
                if not codex_entry:
                    codex_entry = EBody_Codex(
                        body=body,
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
                entry_system.timestamp = timestamp_formatter(timestamp)
                self.db.commit()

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

    @property
    def __db_manager(self) -> DbManagerStarSystem:
        """Get the database manager for star system operations."""
        dbm: Optional[DbManagerStarSystem] = self._get_data(key=_Keys.DB_MANAGER_STAR_SYSTEM, default_value=None)
        if not dbm:
            raise Raise.error(
                f"Database manager for star system not initialized.",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return dbm

    def _process_entry(self, cmdr: str, journal: Any) -> None:
        """Process a single journal entry.

        ### Arguments:
        * cmdr: str - The commander ID.
        * journal: Any - The journal entry data.
        """
        # Update Star System data container
        if (
            journal.get(EDKeys.EVENT)
            in EDMCEventFilter.star_system_data_container_event_filter
        ):
            self.logger.message_info = f"StarSystem Event: {journal.get(EDKeys.EVENT)}"
            self.__db_manager.star_system_data_update(journal)
        # Placeholder for actual database insertion logic
        if journal.get(EDKeys.EVENT) in EDMCEventFilter.jump_and_scan_event_filter:
            # FSDTarget
            if journal.get(EDKeys.EVENT) == EDEventNames.FSD_TARGET:
                name = journal.get(EDKeys.NAME, "Unknown")
                system_address = journal.get(EDKeys.SYSTEM_ADDRESS, 0)
                star_class = journal.get(EDKeys.STAR_CLASS, "Unknown")
                timestamp = journal.get(EDKeys.TIMESTAMP, "")
                self.logger.message_info = f"FSD Target: Name={name}, SystemAddress={system_address}, StarClass={star_class}, Timestamp={timestamp}"
                # Here you would insert or update the star system in the database
                self.__db_manager.star_system_event_update(journal)
            # CarrierJumpRequest
            elif journal.get(EDKeys.EVENT) == EDEventNames.CARRIER_JUMP_REQUEST:
                carrier_id = journal.get(EDKeys.CARRIER_ID, "Unknown")
                system_name = journal.get(EDKeys.SYSTEM_NAME, "Unknown")
                system_address = journal.get(EDKeys.SYSTEM_ADDRESS, 0)
                timestamp = journal.get(EDKeys.TIMESTAMP, "")
                self.logger.message_info = f"Carrier Jump Request: CarrierID={carrier_id}, Name={system_name}, SystemAddress={system_address}, Timestamp={timestamp}"
                # Here you would insert or update the star system in the database
                self.__db_manager.star_system_event_update(journal)
            # CarrierJump
            elif journal.get(EDKeys.EVENT) == EDEventNames.CARRIER_JUMP:
                carrier_id = journal.get(EDKeys.CARRIER_ID, "Unknown")
                star_system = journal.get(EDKeys.STAR_SYSTEM, "Unknown")
                system_address = journal.get(EDKeys.SYSTEM_ADDRESS, 0)
                timestamp = journal.get(EDKeys.TIMESTAMP, "")
                self.logger.message_info = f"Carrier Jump: CarrierID={carrier_id}, Name={star_system}, SystemAddress={system_address}, Timestamp={timestamp}"
                # Here you would insert or update the star system in the database
                self.__db_manager.star_system_event_update(journal)
            # FSDJump
            elif journal.get(EDKeys.EVENT) == EDEventNames.FSD_JUMP:
                star_system = journal.get(EDKeys.STAR_SYSTEM, "Unknown")
                system_address = journal.get(EDKeys.SYSTEM_ADDRESS, 0)
                timestamp = journal.get(EDKeys.TIMESTAMP, "")
                self.logger.message_info = f"FSD Jump: Name={star_system}, SystemAddress={system_address}, Timestamp={timestamp}"
                # Here you would insert or update the star system in the database
                self.__db_manager.star_system_event_update(journal)
            # FSSDiscoveryScan
            elif journal.get(EDKeys.EVENT) == EDEventNames.FSS_DISCOVERY_SCAN:
                system_name = journal.get(EDKeys.SYSTEM_NAME, "Unknown")
                system_address = journal.get(EDKeys.SYSTEM_ADDRESS, 0)
                timestamp = journal.get(EDKeys.TIMESTAMP, "")
                self.logger.message_info = f"FSD Discovery Scan: SystemName={system_name}, SystemAddress={system_address}, Timestamp={timestamp}"
                # Here you would insert or update the body in the database
                self.__db_manager.star_system_event_update(journal)
            # Scan
            elif journal.get(EDKeys.EVENT) == EDEventNames.SCAN:
                body_name = journal.get(EDKeys.BODY_NAME, "Unknown")
                system_address = journal.get(EDKeys.SYSTEM_ADDRESS, 0)
                timestamp = journal.get(EDKeys.TIMESTAMP, "")
                self.logger.message_info = f"Scan: BodyName={body_name}, SystemAddress={system_address}, Timestamp={timestamp}"
                # Here you would insert or update the body in the database
                self.__db_manager.star_system_event_update(journal)
            # ScanBaryCentre
            elif journal.get(EDKeys.EVENT) == EDEventNames.SCAN_BARY_CENTRE:
                star_system = journal.get(EDKeys.STAR_SYSTEM, "Unknown")
                system_address = journal.get(EDKeys.SYSTEM_ADDRESS, 0)
                timestamp = journal.get(EDKeys.TIMESTAMP, "")
                self.logger.message_info = f"ScanBaryCentre: StarSystem={star_system}, SystemAddress={system_address}, Timestamp={timestamp}"
                # Here you would insert or update the body in the database
                self.__db_manager.star_system_event_update(journal)
        # Body Signals and Codexes
        elif journal.get(EDKeys.EVENT) in EDMCEventFilter.body_signals_event_filter:
            # FSSBodySignals (signals)
            if journal.get(EDKeys.EVENT) == EDEventNames.FSS_BODY_SIGNALS:
                body_name = journal.get(EDKeys.BODY_NAME, "Unknown")
                system_address = journal.get(EDKeys.SYSTEM_ADDRESS, 0)
                timestamp = journal.get(EDKeys.TIMESTAMP, "")
                self.logger.message_info = f"FSSBodySignals: BodyName={body_name}, SystemAddress={system_address}, Timestamp={timestamp}"
                # Here you would insert or update the body in the database
                self.__db_manager.star_system_signals_update(journal)
            # SAASignalsFound (signals, genuses)
            elif journal.get(EDKeys.EVENT) == EDEventNames.SAA_SIGNALS_FOUND:
                body_name = journal.get(EDKeys.BODY_NAME, "Unknown")
                system_address = journal.get(EDKeys.SYSTEM_ADDRESS, 0)
                timestamp = journal.get(EDKeys.TIMESTAMP, "")
                self.logger.message_info = f"SAASignalsFound: BodyName={body_name}, SystemAddress={system_address}, Timestamp={timestamp}"
                # Here you would insert or update the body in the database
                self.__db_manager.star_system_signals_update(journal)
            # CodexEntry (codexes)
            elif journal.get(EDKeys.EVENT) == EDEventNames.CODEX_ENTRY:
                codex_name = journal.get(EDKeys.NAME, "Unknown")
                timestamp = journal.get(EDKeys.TIMESTAMP, "")
                self.logger.message_info = (
                    f"CodexEntry: Name={codex_name}, Timestamp={timestamp}"
                )
                # Here you would insert or update the body in the database
                self.__db_manager.star_system_codex_update(journal)
            # ScanOrganic (genus scan)
            elif journal.get(EDKeys.EVENT) == EDEventNames.SCAN_ORGANIC:
                body_id = journal.get(EDKeys.BODY, "Unknown")
                system_address = journal.get(EDKeys.SYSTEM_ADDRESS, 0)
                timestamp = journal.get(EDKeys.TIMESTAMP, "")
                scan_type = journal.get(EDKeys.SCAN_TYPE, "Unknown")
                self.logger.message_info = f"ScanOrganic: ScanType={scan_type}, BodyID={body_id}, SystemAddress={system_address}, Timestamp={timestamp}"
                # Here you would insert or update the body in the database
                self.__db_manager.star_system_event_scan_organic_update(journal)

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


# #[EOF]#######################################################################
