# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-10-20

Purpose: Pony ORM entity definitions for Elite Dangerous exploration data.

This module defines database entities for storing Elite Dangerous exploration data
including star systems, celestial bodies, biological discoveries, signals, and
codex entries. The entities are designed to work with Pony ORM and provide
comprehensive data storage for exploration tracking and analysis.

Entity relationships:
- TSystem: Root entity for star systems
- TBody: Individual celestial bodies within systems
- TSystemFeatures/TBodyFeatures: Detailed properties and characteristics
- TBodySignals: Surface scan signals (biological, geological, human)
- TBodyGenuses: Biological genus classification and scan progress
- TBodyCodexes: Codex discovery entries
- TNotes: Central text note storage for bodies and systems
- TBodyNotes/TSystemNotes: One-to-one junction tables linking bodies/systems to notes
"""

import datetime
from email.policy import default
from inspect import currentframe
import math
from os import name
from pyexpat import features
import sys
from pathlib import Path
import time
from typing import Dict, List, Optional, Tuple, Union, cast

# Add project root to Python path
project_root: Path = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# Setup pony312 module aliases
from disco2.jsktoolbox.raisetool import Raise
import disco2.pony312

sys.modules["pony"] = disco2.pony312

import disco2.pony312.orm
import disco2.pony312.orm.dbproviders

sys.modules["pony.orm"] = disco2.pony312.orm
sys.modules["pony.orm.dbproviders"] = disco2.pony312.orm.dbproviders

from disco2.pony312.orm.core import PrimaryKey, Required, Set, Optional as OptionalField
from disco2.keys import EDKeys, EDEventNames, EDScanOrganicTypes

# #[HELPER FUNCTIONS]#########################################################


def timestamp_formatter(ts: Union[int, str]) -> int:
    """Convert Elite Dangerous timestamp to Unix epoch integer.

    Handles both integer timestamps (already in Unix epoch format) and
    ISO 8601 string timestamps from Elite Dangerous journal events.
    String timestamps are parsed and converted to Unix epoch seconds.

    ### Arguments:
    * ts: Union[int, str] - Timestamp as integer or ISO 8601 string format.

    ### Returns:
    int - Unix epoch timestamp as integer.
    """
    if isinstance(ts, int):
        return ts
    str_time: time.struct_time = time.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")
    dt_obj = datetime.datetime(*str_time[:6])
    return int(dt_obj.timestamp())


def date_formatter(ts: Union[int, str], game_mode: bool = False) -> str:
    """Convert Elite Dangerous timestamp to human-readable date string.

    Handles both integer timestamps (Unix epoch) and ISO 8601 string timestamps.
    Returns a formatted date string in "YYYY-MM-DD HH:MM:SS" format.

    ### Arguments:
    * ts: Union[int, str] - Timestamp as integer or ISO 8601 string format.

    ### Returns:
    str - Formatted date string.
    """
    year_offset: int = 1286
    if isinstance(ts, int):
        dt_obj: datetime.datetime = datetime.datetime.fromtimestamp(ts)
        if game_mode:
            try:
                dt_obj2: datetime.datetime = dt_obj.replace(
                    year=dt_obj.year + year_offset
                )
                dt_obj = dt_obj2
            except ValueError as exc:
                raise Raise.error(
                    f"Invalid timestamp after year shift: {ts}",
                    ValueError,
                    "date_formatter",
                    currentframe(),
                ) from exc
        return dt_obj.strftime("%Y-%m-%d %H:%M:%S")
    else:
        str_time: time.struct_time = time.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")
        dt_obj: datetime.datetime = datetime.datetime(*str_time[:6])
        if game_mode:
            try:
                dt_obj2: datetime.datetime = dt_obj.replace(
                    year=dt_obj.year + year_offset
                )
                dt_obj = dt_obj2
            except ValueError as exc:
                raise Raise.error(
                    f"Invalid timestamp after year shift: {ts}",
                    ValueError,
                    "date_formatter",
                    currentframe(),
                ) from exc
        return dt_obj.strftime("%Y-%m-%d %H:%M:%S")


# #[ENTITY DEFINITIONS]########################################################


def define_entities_star_system(db) -> Tuple:
    """Define and bind all entity classes to the database instance.

    Creates entity classes for Elite Dangerous exploration data storage,
    including systems, bodies, features, signals, biological discoveries,
    and codex entries. All entities are bound to the provided database
    instance and configured with appropriate relationships.

    This function must be called before calling db.generate_mapping() to
    create the actual database schema.

    ### Arguments:
    * db: Database - Pony ORM database instance to bind entities to.

    ### Returns:
    Tuple - Tuple containing all entity classes in the following order:
           (TSystem, TSystemFeatures, TBody, TBodyFeatures, TSignal,
            TBodySignals, TGenusScan, TGenus, TBodyGenuses, TCodex, TBodyCodexes,
            TNotes, TBodyNotes, TSystemNotes)
    """

    class TSystem(db.Entity):
        """Star system entity for Elite Dangerous exploration data.

        Primary entity representing a star system with its coordinates, body counts,
        and relationships to celestial bodies. Contains system-level information
        extracted from FSDJump and Scan events, including galactic coordinates,
        body counts, and system features like allegiance and security.

        The system serves as the root entity linking all bodies, signals, biological
        discoveries, and codex entries within that system.
        """

        _table_: str = "systems"

        system_address = PrimaryKey(int, size=64)
        name = Required(str, index=True)
        star_class = OptionalField(str, default="")
        # Coordinates (x, y, z) - optional
        pos_x = OptionalField(float, nullable=True, index=True)
        pos_y = OptionalField(float, nullable=True, index=True)
        pos_z = OptionalField(float, nullable=True, index=True)
        body_count = OptionalField(int, nullable=True, index=True)
        non_body_count = OptionalField(int, nullable=True)
        timestamp = Required(int, default=0)
        create_timestamp = Required(int)

        # Relationships One-To-One
        features = OptionalField("TSystemFeatures")
        notes = OptionalField("TSystemNotes")
        # Relationships One-To-Many
        bodies = Set("TBody")
        codexes = Set("TSystemCodex")

        def get_body(self, body_id: int) -> Optional["TBody"]:
            """Get body by BodyID.

            ### Arguments:
            * body_id: int - The body identifier.

            ### Returns:
            * Optional[TBody] - Body entity or None if not found.
            """
            for body in cast(List[TBody], self.bodies):
                if body.body_id == body_id:
                    return body
            return None

        @classmethod
        def get_systems_in_cube(
            cls,
            point_a: Tuple[float, float, float],
            point_b: Tuple[float, float, float],
        ) -> List["TSystem"]:
            """Get systems located inside a 3D Cartesian cube.

            The cube is defined by two opposite vertices. Coordinate bounds are
            normalized internally, so argument order does not matter.

            ### Arguments:
            * point_a: Tuple[float, float, float] - First cube vertex as (x, y, z).
            * point_b: Tuple[float, float, float] - Opposite cube vertex as (x, y, z).

            ### Returns:
            List[TSystem] - List of systems with coordinates inside the cube.
            """
            x_min, x_max = sorted((point_a[0], point_b[0]))
            y_min, y_max = sorted((point_a[1], point_b[1]))
            z_min, z_max = sorted((point_a[2], point_b[2]))
            systems = cls.select(
                lambda s: s.pos_x is not None
                and s.pos_y is not None
                and s.pos_z is not None
            )
            systems = systems.filter(lambda s: s.pos_x >= x_min and s.pos_x <= x_max)
            systems = systems.filter(lambda s: s.pos_y >= y_min and s.pos_y <= y_max)
            systems = systems.filter(lambda s: s.pos_z >= z_min and s.pos_z <= z_max)
            return list(systems)

        @classmethod
        def get_systems_in_sphere(
            cls, center_system_address: int, radius: float, include_center: bool = False
        ) -> List["TSystem"]:
            """Get systems located inside a 3D Cartesian sphere.

            Uses a two-step approach for performance:
            1. Bounding-cube prefilter in SQL,
            2. Exact Euclidean distance check in Python.

            ### Arguments:
            * center_system_address: int - SystemAddress of the sphere center.
            * radius: float - Sphere radius in LY.
            * include_center: bool - Include center system in results. Defaults to False.

            ### Returns:
            List[TSystem] - List of systems with coordinates inside the sphere.
            """
            center: Optional[TSystem] = cls.get(system_address=center_system_address)
            if center is None:
                return []
            if center.pos_x is None or center.pos_y is None or center.pos_z is None:
                return []
            if radius < 0.0:
                return []

            center_x: float = center.pos_x  # type: ignore
            center_y: float = center.pos_y  # type: ignore
            center_z: float = center.pos_z  # type: ignore

            candidates: List[TSystem] = cls.get_systems_in_cube(
                point_a=(center_x - radius, center_y - radius, center_z - radius),
                point_b=(center_x + radius, center_y + radius, center_z + radius),
            )

            out: List[TSystem] = []
            radius_sq: float = radius * radius
            for item in candidates:
                if item.pos_x is None or item.pos_y is None or item.pos_z is None:
                    continue
                if not include_center and item.system_address == center_system_address:
                    continue

                delta_x: float = item.pos_x - center_x  # type: ignore
                delta_y: float = item.pos_y - center_y  # type: ignore
                delta_z: float = item.pos_z - center_z  # type: ignore
                if (
                    delta_x * delta_x + delta_y * delta_y + delta_z * delta_z
                    <= radius_sq
                ):
                    out.append(item)

            return out

        def __repr__(self) -> str:
            """String representation of System entity.

            ### Returns:
            str - Formatted string representation.
            """
            return (
                f"TSystem(name='{self.name}', "
                f"star_class='{self.star_class}', "
                f"system_address={self.system_address}, "
                f"coords=[{self.pos_x}, {self.pos_y}, {self.pos_z}], "
                f"timestamp={self.timestamp})"
            )

        @property
        def star_pos(self) -> Optional[List[float]]:
            """Get star position as list.

            ### Returns:
            Optional[List[float]] - [x, y, z] coordinates, or None if not set.
            """
            if self.pos_x is None or self.pos_y is None or self.pos_z is None:
                return None
            return cast(List[float], [self.pos_x, self.pos_y, self.pos_z])

        @property
        def total_bodies(self) -> Optional[int]:
            """Get total count of all bodies (regular + non-body).

            ### Returns:
            Optional[int] - Total body count, or None if counts not available.
            """
            if self.body_count is None or self.non_body_count is None:
                return None
            return cast(int, self.body_count) + cast(int, self.non_body_count)

        @property
        def scanned_body_count(self) -> int:
            """Count discovered bodies with type information.

            ### Returns:
            int - Number of scanned bodies.
            """
            count = 0
            for body in cast(List[TBody], self.bodies):
                features: Optional[TBodyFeatures] = cast(
                    Optional[TBodyFeatures], body.features
                )
                if features:
                    if features.star_type or (features.body_type == EDKeys.PLANET):
                        count += 1
            return count

        @property
        def progress(self) -> str:
            """Get discovery progress string.

            ### Returns:
            str - Progress formatted as "scanned/total".
            """
            if self.body_count is None:
                return f"??/??"
            return f"{self.scanned_body_count}/{self.body_count}"

    class TSystemFeatures(db.Entity):
        """System features entity for political and security information.

        Stores additional system properties including political allegiance,
        security level, and population data for inhabited systems. This entity
        provides extended information about system governance and safety that
        supplements the basic system data in TSystem.
        """

        _table_: str = "system_features"

        id = PrimaryKey(int, size=64, auto=True)
        system = Required(TSystem, index=True)
        allegiance = OptionalField(str, default="")
        economy = OptionalField(str, default="")
        economy_localised = OptionalField(str, default="")
        second_economy = OptionalField(str, default="")
        second_economy_localised = OptionalField(str, default="")
        government = OptionalField(str, default="")
        government_localised = OptionalField(str, default="")
        security = OptionalField(str, default="")
        security_localised = OptionalField(str, default="")
        population = Required(int, size=64, default=0)
        timestamp = Required(int, default=0)
        # Relationship to Faction entity One-To-Many
        factions = Set("TSystemFactions")
        # Relationship to Faction entity One-To-One (controlling faction)
        # system_faction = OptionalField("TSystemFactions", reverse="features")

        def __repr__(self) -> str:
            """String representation of SystemFeatures entity.

            ### Returns:
            str - Formatted string representation.
            """
            return (
                f"TSystemFeatures(allegiance='{self.allegiance}', "
                f"security='{self.security}', "
                f"security_localised='{self.security_localised}', "
                f"population={self.population})"
            )

    class TSystemFactions(db.Entity):
        """System factions entity for storing faction information.

        Represents factions present within a star system, including their
        names, states, and influence levels. This entity captures the political
        landscape of the system by tracking multiple factions and their
        relationships to the system.
        """

        _table_: str = "system_factions"

        id = PrimaryKey(int, size=64, auto=True)
        features = Required(TSystemFeatures, index=True)
        name = Required(str)
        state = OptionalField(str, default="")
        government = OptionalField(str, default="")
        influence = Required(float, default=0.0)
        allegiance = OptionalField(str, default="")
        happiness = OptionalField(str, default="")
        happiness_localised = OptionalField(str, default="")
        my_reputation = Required(float, default=0.0)

        def __repr__(self) -> str:
            """String representation of SystemFactions entity.

            ### Returns:
            str - Formatted string representation.
            """
            return (
                f"TSystemFactions(name='{self.name}', "
                f"state='{self.state}', "
                f"influence={self.influence})"
            )

    class TBody(db.Entity):
        """Celestial body entity for planets, stars, and other objects.

        Represents individual celestial bodies within a star system, including
        planets, stars, moons, and other astronomical objects. Contains basic
        identification information and relationships to detailed features,
        signals, biological discoveries, and codex entries.

        Each body is uniquely identified by its BodyID within the system and
        maintains parent-child relationships for orbital hierarchies.
        """

        _table_: str = "bodies"

        id = PrimaryKey(int, size=64, auto=True)

        # Relationships Many-To-One
        system = Required(TSystem)
        body_name = Required(str)
        body_id = Required(int, index=True)
        scan_type = OptionalField(str, default="")
        timestamp = Required(int, default=0)
        create_timestamp = Required(int)

        # Relationships One-To-One
        features = OptionalField("TBodyFeatures")
        genuses = OptionalField("TBodyGenuses")
        notes = OptionalField("TBodyNotes")
        signals = OptionalField("TBodySignals")
        # Parents: Relationships One-To-Many
        parents = Set("TBodyParents")
        # Codex: Relationships One-To-Many
        codexes = Set("TBodyCodex")
        # Rings: Relationships One-To-Many
        rings = Set("TBodyRings")

        def __repr__(self) -> str:
            """String representation of Body entity.

            ### Returns:
            str - Formatted string representation.
            """
            return f"TBody(body_name='{self.body_name}', body_id={self.body_id})"

    class TBodyFeatures(db.Entity):
        """Detailed physical and orbital characteristics of celestial bodies.

        Stores comprehensive properties extracted from Scan events including
        physical characteristics (mass, radius, temperature), orbital parameters
        (period, inclination, eccentricity), atmospheric composition, surface
        conditions, and discovery status (discovered/mapped by player or others).

        This entity contains the bulk of scientific data about each celestial body,
        supporting both stellar and planetary object types with appropriate fields.
        """

        _table_: str = "body_features"

        id = PrimaryKey(int, size=64, auto=True)

        # Relationships One-To-One
        body = Required(TBody)

        absolute_magnitude = OptionalField(float, nullable=True)
        age_my = OptionalField(int, nullable=True)
        ascending_node = OptionalField(float, nullable=True)
        atmosphere = OptionalField(str, nullable=True)
        # Atmosphere Composition: Relationships One-To-Many
        atmosphere_composition = Set("TBodyAtmosphereComposition")
        atmosphere_type = OptionalField(str, nullable=True)
        axial_tilt = OptionalField(float, nullable=True)
        # Composition: Relationships One-To-Many
        composition = Set("TBodyComposition")
        body_type = OptionalField(str, nullable=True)
        distance_from_arrival_ls = OptionalField(float, nullable=True)
        eccentricity = OptionalField(float, nullable=True)
        landable = OptionalField(bool, nullable=True)
        luminosity = OptionalField(str, nullable=True)
        mass_em = OptionalField(float, nullable=True)
        # Materials: Relationships One-To-Many
        materials = Set("TBodyMaterials")
        mean_anomaly = OptionalField(float, nullable=True)
        orbital_inclination = OptionalField(float, nullable=True)
        orbital_period = OptionalField(float, nullable=True)
        periapsis = OptionalField(float, nullable=True)
        planet_class = OptionalField(str, nullable=True)
        radius = OptionalField(float, nullable=True)
        reserve_level = OptionalField(str, nullable=True)
        rotation_period = OptionalField(float, nullable=True)
        semi_major_axis = OptionalField(float, nullable=True)
        star_type = OptionalField(str, nullable=True)
        stellar_mass = OptionalField(float, nullable=True)
        sub_class = OptionalField(int, nullable=True)
        surface_gravity = OptionalField(float, nullable=True)
        surface_pressure = OptionalField(float, nullable=True)
        surface_temperature = OptionalField(float, nullable=True)
        terraform_state = OptionalField(str, nullable=True)
        tidal_lock = OptionalField(bool, nullable=True)
        volcanism = OptionalField(str, nullable=True)
        was_discovered = OptionalField(bool, nullable=True)
        was_discovered_first = Required(bool, default=False)
        was_footfalled = OptionalField(bool, nullable=True)
        was_mapped = OptionalField(bool, nullable=True)
        was_mapped_first = Required(bool, default=False)

        def __repr__(self) -> str:
            """String representation of BodyFeatures entity.

            ### Returns:
            str - Formatted string representation.
            """
            return f"TBodyFeatures(body_type='{self.body_type}')"

    class TBodyAtmosphereComposition(db.Entity):
        """Atmospheric composition entity for celestial bodies.

        Represents the atmospheric composition of celestial bodies, capturing
        details about the types and proportions of gases present. This entity
        is associated with bodies to provide insights into their atmospheric
        characteristics and potential habitability.
        """

        _table_: str = "body_atmosphere_composition"

        id = PrimaryKey(int, size=64, auto=True)

        # Relationships Many-To-One
        features = Required(TBodyFeatures)

        gas = Required(str)
        percentage = Required(float, default=0.0)

        def __repr__(self) -> str:
            """String representation of BodyAtmosphereComposition entity.

            ### Returns:
            str - Formatted string representation.
            """
            return f"TBodyAtmosphereComposition(gas='{self.gas}', percentage={self.percentage})"

    class TBodyParents(db.Entity):
        """Parent-child relationships for celestial bodies.

        Represents the hierarchical relationships between celestial bodies
        within a star system, capturing parent-child associations for
        orbital structures. This entity helps model the complex arrangements
        of bodies orbiting stars, planets, and moons.
        """

        _table_: str = "body_parents"

        id = PrimaryKey(int, size=64, auto=True)

        # Relationships Many-To-One
        body = Required(TBody)

        parent_body_id = Required(int, index=True)
        parent_name = OptionalField(str, nullable=True)

        def __repr__(self) -> str:
            """String representation of BodyParents entity.

            ### Returns:
            str - Formatted string representation.
            """
            return f"TBodyParents(body_id={self.body.body_id}, parent_body_id={self.parent_body_id})"  # type: ignore

    class TBodyComposition(db.Entity):
        """Composition entity for celestial bodies.

        Represents the elemental and material composition of celestial bodies,
        capturing details about the types and proportions of elements and
        compounds present. This entity is associated with bodies to provide
        insights into their physical makeup and resource potential.
        """

        _table_: str = "body_composition"

        id = PrimaryKey(int, size=64, auto=True)

        # Relationships Many-To-One
        features = Required(TBodyFeatures)

        element = Required(str)
        percentage = Required(float, default=0.0)

        def __repr__(self) -> str:
            """String representation of BodyComposition entity.

            ### Returns:
            str - Formatted string representation.
            """
            return f"TBodyComposition(element='{self.element}', percentage={self.percentage})"

    class TBodyMaterials(db.Entity):
        """Materials entity for celestial bodies.

        Represents the materials composition of celestial bodies, capturing
        details about the types and quantities of materials present. This
        entity is associated with bodies to provide insights into their
        resource availability and mining potential.
        """

        _table_: str = "body_materials"

        id = PrimaryKey(int, size=64, auto=True)

        # Relationships Many-To-One
        features = Required(TBodyFeatures)

        material = Required(str)
        percentage = Required(float, default=0.0)

        def __repr__(self) -> str:
            """String representation of BodyMaterials entity.

            ### Returns:
            str - Formatted string representation.
            """
            return f"TBodyMaterials(material='{self.material}', percentage={self.percentage})"

    class TBodyRings(db.Entity):
        """Rings entity for celestial bodies with ring systems.

        Represents the ring systems of celestial bodies, capturing details
        such as ring class, mass, inner and outer radii. This entity is
        associated with bodies that possess rings, providing additional
        information about their physical characteristics.
        """

        _table_: str = "body_rings"

        id = PrimaryKey(int, size=64, auto=True)

        # Relationships Many-To-One
        body = Required(TBody)

        name = OptionalField(str)
        ring_class = Required(str)
        mass = OptionalField(float, nullable=True)
        inner_radius = OptionalField(float, nullable=True)
        outer_radius = OptionalField(float, nullable=True)

        def __repr__(self) -> str:
            """String representation of BodyRings entity.

            ### Returns:
            str - Formatted string representation.
            """
            return f"TBodyRings(ring_class='{self.ring_class}')"

    class TSignal(db.Entity):
        """Individual surface signal detected during detailed scans.

        Represents a specific type of signal detected on a celestial body's surface,
        including its classification (biological, geological, human), localized name,
        and occurrence count. Signals indicate points of interest for exploration
        and potential data collection opportunities.
        """

        _table_: str = "signals"

        id = PrimaryKey(int, size=64, auto=True)

        # Relationships Many-To-One
        body_signals = Required("TBodySignals")

        type = Required(str)
        type_localised = OptionalField(str, nullable=True)
        count = Required(int, default=0)

        def __repr__(self) -> str:
            """String representation of Signal entity.

            ### Returns:
            str - Formatted string representation.
            """
            return f"TSignal(id={self.id}, type='{self.type}', count={self.count})"

    class TBodySignals(db.Entity):
        """Surface scan signals aggregation for celestial bodies.

        Aggregates all surface signals detected during detailed surface scans,
        including biological, geological, and human signals. Each signal type
        is tracked with its count, providing overview of surface features and
        points of interest for exploration and data collection.
        """

        _table_: str = "body_signals"

        id = PrimaryKey(int, size=64, auto=True)
        body = Required(TBody)

        # Relationships One-To-Many
        signals = Set(TSignal)

        @property
        def count_bio_signals(self) -> int:
            """Count biological signals.

            ### Returns:
            int - Number of biological signals.
            """
            for sig in cast(List[TSignal], self.signals):
                if sig.type == "$SAA_SignalType_Biological;":
                    return cast(int, sig.count)
                # if sig.type_localised == "Biological":
                #     return cast(int, sig.count)
            return 0

        @property
        def count_geo_signals(self) -> int:
            """Count geological signals.

            ### Returns:
            int - Number of geological signals.
            """
            for sig in cast(List[TSignal], self.signals):
                if sig.type == "$SAA_SignalType_Geological;":
                    return cast(int, sig.count)
                # if sig.type_localised == "Geological":
                #     return cast(int, sig.count)
            return 0

        @property
        def count_human_signals(self) -> int:
            """Count human signals.

            ### Returns:
            int - Number of human signals.
            """
            for sig in cast(List[TSignal], self.signals):
                if sig.type == "$SAA_SignalType_Human;":
                    return cast(int, sig.count)
                # if sig.type_localised == "Human":
                #     return cast(int, sig.count)
            return 0

        @property
        def count_other_signals(self) -> int:
            """Count other signals.

            ### Returns:
            int - Number of other signals.
            """
            for sig in cast(List[TSignal], self.signals):
                if sig.type == "$SAA_SignalType_Other;":
                    return cast(int, sig.count)
            return 0

        def __repr__(self) -> str:
            """String representation of BodySignals entity.

            ### Returns:
            str - Formatted string representation.
            """
            return (
                f"TBodySignals(signals_count={len(cast(List[TSignal], self.signals))})"
            )

    class TGenusScan(db.Entity):
        """Individual biological scan progress tracking for species/variants.

        Tracks the scanning progress for a specific species or variant within
        a genus, recording the scan count and completion status. Manages the
        three-stage exobiology scanning process: log (1), sample (2-3), and
        analyze (completion) for biological research rewards.
        """

        _table_: str = "genus_scan"

        id = PrimaryKey(int, size=64, auto=True)

        # Relationships Many-To-One
        genus = Required("TGenus")

        species = Required(str)
        species_localised = Required(str)
        variant = OptionalField(str, default="")
        variant_localised = OptionalField(str, default="")
        count = Required(int, default=0)
        done = Required(bool, default=False)

        def __repr__(self) -> str:
            """String representation of GenusScan entity.

            ### Returns:
            str - Formatted string representation.
            """
            return (
                f"TGenusScan(id={self.id}, species='{self.species_localised}', "
                f"count={self.count}, done={self.done})"
            )

    class TGenus(db.Entity):
        """Biological genus classification for discovered life forms.

        Represents a specific biological genus found on a celestial body,
        containing both technical and localized names. Each genus can contain
        multiple species and variants, tracked through associated scan records
        for exobiology research progress.
        """

        _table_: str = "genuses"

        id = PrimaryKey(int, size=64, auto=True)

        # Relationships Many-To-One
        body_genuses = Required("TBodyGenuses")

        genus = Required(str)
        genus_localised = OptionalField(str)
        scans = Set(TGenusScan)

        def __repr__(self) -> str:
            """String representation of Genus entity.

            ### Returns:
            str - Formatted string representation.
            """
            return f"TGenus(id={self.id}, genus='{self.genus_localised}')"

    class TBodyGenuses(db.Entity):
        """Biological genus classification and scan progress tracking.

        Aggregates all biological genera discovered on a celestial body and tracks
        the scanning progress for each species and variant. Manages the three-stage
        biological scanning process: logging, sampling, and analysis completion.

        This entity bridges the gap between surface signal detection and detailed
        biological classification, maintaining scan progress for exobiology rewards.
        """

        _table_: str = "body_genuses"

        id = PrimaryKey(int, size=64, auto=True)

        # Relationships Many-To-One
        body = Required(TBody)

        # Relationships One-To-Many
        genuses = Set(TGenus)

        def __repr__(self) -> str:
            """String representation of BodyGenuses entity.

            ### Returns:
            str - Formatted string representation.
            """
            return (
                f"TBodyGenuses(genuses_count={len(cast(List[TGenus], self.genuses))})"
            )

    class TSystemCodex(db.Entity):
        """System-level Codex discovery entity."""

        _table_: str = "system_codex"

        id = PrimaryKey(int, size=64, auto=True)

        category = OptionalField(str)
        category_localised = OptionalField(str)
        entry_id = Required(int, index=True)
        is_new_entry = Required(bool, default=False)
        latitude = OptionalField(float, nullable=True)
        longitude = OptionalField(float, nullable=True)
        name = Required(str)
        name_localised = OptionalField(str, nullable=True)
        nearest_destination = OptionalField(str, nullable=True)
        nearest_destination_localised = OptionalField(str, nullable=True)
        region = OptionalField(str, nullable=True)
        region_localised = OptionalField(str, nullable=True)
        sub_category = OptionalField(str, nullable=True)
        sub_category_localised = OptionalField(str, nullable=True)
        voucher_amount = Required(int, default=0)
        # Check:
        # "Traits":[ "o_l_turn01_idle", "o_l_turn01_observe" ]
        # NewTraitsDiscovered:true/false

        # Relationships Many-To-One
        system = Required(TSystem)

    class TBodyCodex(db.Entity):
        """Body-level Codex discovery entity."""

        _table_: str = "body_codex"

        id = PrimaryKey(int, size=64, auto=True)

        category = OptionalField(str)
        category_localised = OptionalField(str)
        entry_id = Required(int, index=True)
        is_new_entry = Required(bool, default=False)
        latitude = OptionalField(float, nullable=True)
        longitude = OptionalField(float, nullable=True)
        name = Required(str)
        name_localised = OptionalField(str, nullable=True)
        nearest_destination = OptionalField(str, nullable=True)
        nearest_destination_localised = OptionalField(str, nullable=True)
        region = OptionalField(str, nullable=True)
        region_localised = OptionalField(str, nullable=True)
        sub_category = OptionalField(str, nullable=True)
        sub_category_localised = OptionalField(str, nullable=True)
        voucher_amount = Required(int, default=0)

        # Relationships Many-To-One
        body = Required(TBody)

    class TNotes(db.Entity):
        """Notes entity for storing user-defined text notes.

        Central text storage for notes attached to bodies or systems.
        Contains only a primary key and the note text. Linked exclusively
        via TBodyNotes or TSystemNotes junction entities (one-to-one each).
        """

        _table_: str = "notes"

        id = PrimaryKey(int, size=64, auto=True)
        note = OptionalField(str, default="")

        # Relationships One-To-One (back-references)
        body_note = OptionalField("TBodyNotes")
        system_note = OptionalField("TSystemNotes")

    class TBodyNotes(db.Entity):
        """Junction entity linking TBody to TNotes (one-to-one).

        Index table that connects a celestial body entity to a single notes
        entry. Enforces one-to-one cardinality between TBody and TNotes.
        """

        _table_: str = "body_notes"

        id = PrimaryKey(int, size=64, auto=True)

        # Relationships One-To-One
        body = Required(TBody, index=True)
        note = Required(TNotes)

    class TSystemNotes(db.Entity):
        """Junction entity linking TSystem to TNotes (one-to-one).

        Index table that connects a star system entity to a single notes
        entry. Enforces one-to-one cardinality between TSystem and TNotes.
        """

        _table_: str = "system_notes"

        id = PrimaryKey(int, size=64, auto=True)

        # Relationships One-To-One
        note = Required(TNotes)
        system = Required(TSystem, index=True)

    class TProbes(db.Entity):
        """Probes data entity for storing FSS probe radius and count.

        Standalone entity with no relationships to other tables.
        Stores the exploration probe parameters captured during FSS scanning.
        """

        _table_: str = "probes"

        id = PrimaryKey(int, size=64, auto=True)
        count = Required(int, default=0, index=True)
        radius = Required(float, default=0.0, index=True)

        # #[STATIC/CLASS METHODS]##################################################

        @classmethod
        def estimate_count_for_radius(cls, radius: float) -> int:
            """Estimate the probe count required to map a planet of the given radius.

            Uses power-law regression (log-log least-squares fit) over all stored
            (radius, count) pairs.  In log-log space the relationship becomes
            linear:

                log(count) = a + b * log(radius)

            which is equivalent to count = exp(a) * radius^b.  The estimate
            improves automatically as more data accumulates in the database.

            When the database contains fewer than two valid data points the
            regression cannot be performed and the method returns the default
            fallback value of 6 (a reasonable mid-range starting estimate).

            ### Arguments:
            * radius: float - Planetary radius in metres for which to estimate
              the required probe count.

            ### Returns:
            int - Estimated probe count (minimum 1), or 6 when insufficient
            data is available for regression.
            """
            _FALLBACK: int = 6

            if radius <= 0.0:
                return 1

            points: List[Tuple[float, float]] = [
                (p.radius, float(p.count))
                for p in list(cls.select())
                if p.radius > 0.0 and p.count > 0
            ]

            if len(points) < 2:
                return _FALLBACK

            log_pts: List[Tuple[float, float]] = [
                (math.log(r), math.log(c)) for r, c in points
            ]

            n: int = len(log_pts)
            sum_x: float = sum(x for x, _ in log_pts)
            sum_y: float = sum(y for _, y in log_pts)
            sum_xy: float = sum(x * y for x, y in log_pts)
            sum_xx: float = sum(x * x for x, _ in log_pts)

            denom: float = n * sum_xx - sum_x * sum_x
            if abs(denom) < 1e-12:
                # All radii identical – regression undefined, return fallback.
                return _FALLBACK

            b: float = (n * sum_xy - sum_x * sum_y) / denom
            a: float = (sum_y - b * sum_x) / n

            estimated: float = math.exp(a + b * math.log(radius))
            return max(1, int(round(estimated)))

    return (
        TSystem,
        TSystemFeatures,
        TSystemFactions,
        TBody,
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
    )


# #[EOF]#######################################################################
