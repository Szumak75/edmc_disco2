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
"""

import datetime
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
import disco2.pony312

sys.modules["pony"] = disco2.pony312

import disco2.pony312.orm
import disco2.pony312.orm.dbproviders

sys.modules["pony.orm"] = disco2.pony312.orm
sys.modules["pony.orm.dbproviders"] = disco2.pony312.orm.dbproviders

from disco2.pony312.orm.core import PrimaryKey, Required, Set, Optional as OptionalField
from disco2.keys import EDKeys, EDEventNames, EDScanOrganicTypes

# #[Helper Functions]#########################################################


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


# #[Entity Definitions]########################################################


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
            TBodySignals, TGenusScan, TGenus, TBodyGenuses, TCodex, TBodyCodexes)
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

        systemaddress = PrimaryKey(int, size=64)
        name = Required(str)
        star_class = OptionalField(str, default="")
        # Coordinates (x, y, z) - optional
        pos_x = OptionalField(float, nullable=True)
        pos_y = OptionalField(float, nullable=True)
        pos_z = OptionalField(float, nullable=True)
        bodycount = OptionalField(int, nullable=True)
        nonbodycount = OptionalField(int, nullable=True)
        timestamp = Required(int, default=0)
        create_timestamp = Required(int, default=lambda: int(time.time()))

        features = OptionalField("TSystemFeatures")
        bodies = Set("TBody")

        def update_from_event(self, event: Dict) -> bool:
            """Update system attributes from journal event data.

            ### Arguments:
            * event: Dict - Event data from Elite Dangerous journal.

            ### Returns:
            * bool - True if update was successful, False otherwise.
            """
            updated = False
            try:
                if EDKeys.SYSTEM_ADDRESS in event:
                    self.systemaddress = int(event[EDKeys.SYSTEM_ADDRESS])
                    updated = True

                if EDKeys.STAR_SYSTEM in event:
                    self.name = str(event[EDKeys.STAR_SYSTEM])
                    updated = True

                if EDKeys.TIMESTAMP in event:
                    self.timestamp = timestamp_formatter(event[EDKeys.TIMESTAMP])
                    updated = True

                if EDKeys.STAR_POS in event:
                    star_pos = event[EDKeys.STAR_POS]
                    self.pos_x = float(star_pos[0])
                    self.pos_y = float(star_pos[1])
                    self.pos_z = float(star_pos[2])
                    updated = True

                if EDKeys.BODY_COUNT in event:
                    self.bodycount = int(event[EDKeys.BODY_COUNT])
                    updated = True

                if EDKeys.NON_BODY_COUNT in event:
                    self.nonbodycount = int(event[EDKeys.NON_BODY_COUNT])
                    updated = True

                return updated
            except (ValueError, TypeError, KeyError, IndexError):
                return False

        def get_body(self, body_id: int) -> Optional["TBody"]:
            """Get body by BodyID.

            ### Arguments:
            * body_id: int - The body identifier.

            ### Returns:
            * Optional[TBody] - Body entity or None if not found.
            """
            for body in cast(List[TBody], self.bodies):
                if body.bodyid == body_id:
                    return body
            return None

        def __repr__(self) -> str:
            """String representation of System entity.

            ### Returns:
            str - Formatted string representation.
            """
            return (
                f"TSystem(name='{self.name}', "
                f"star_class='{self.star_class}', "
                f"systemaddress={self.systemaddress}, "
                f"coords=[{self.pos_x}, {self.pos_y}, {self.pos_z}])"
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
            if self.bodycount is None or self.nonbodycount is None:
                return None
            return cast(int, self.bodycount) + cast(int, self.nonbodycount)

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
            if self.bodycount is None:
                return f"??/??"
            return f"{self.scanned_body_count}/{self.bodycount}"

    class TSystemFeatures(db.Entity):
        """System features entity for political and security information.

        Stores additional system properties including political allegiance,
        security level, and population data for inhabited systems. This entity
        provides extended information about system governance and safety that
        supplements the basic system data in TSystem.
        """

        _table_: str = "system_features"

        id = PrimaryKey(int, auto=True)
        system = Required(TSystem)
        allegiance = OptionalField(str, default="")
        security = OptionalField(str, default="")
        population = Required(int, default=0)

        def update_from_event(self, event: Dict) -> None:
            """Update features from journal event.

            ### Arguments:
            * event: Dict - Event data from Elite Dangerous journal.
            """
            if EDKeys.SYSTEM_ALLEGIANCE in event:
                new_val = event[EDKeys.SYSTEM_ALLEGIANCE]
                if new_val != self.allegiance:
                    self.allegiance = new_val

            if EDKeys.SYSTEM_SECURITY_LOCALISED in event:
                new_val = event[EDKeys.SYSTEM_SECURITY_LOCALISED]
                if new_val != self.security:
                    self.security = new_val

            if EDKeys.POPULATION in event:
                new_val = int(event[EDKeys.POPULATION])
                if new_val != self.population:
                    self.population = new_val

        def __repr__(self) -> str:
            """String representation of SystemFeatures entity.

            ### Returns:
            str - Formatted string representation.
            """
            return (
                f"TSystemFeatures(id={self.id}, "
                f"allegiance='{self.allegiance}', "
                f"security='{self.security}', "
                f"population={self.population})"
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

        id = PrimaryKey(int, auto=True)
        system = Required(TSystem)
        name = Required(str)
        bodyid = Required(int, index=True)
        parentid = Required(int, default=0, index=True)

        features = OptionalField("TBodyFeatures")
        signals = OptionalField("TBodySignals")
        genuses = OptionalField("TBodyGenuses")
        codexes = OptionalField("TBodyCodexes")

        def update_from_event(self, event: Dict) -> None:
            """Update body from journal event.

            ### Arguments:
            * event: Dict - Event data from Elite Dangerous journal.
            """
            if EDKeys.BODY in event and event[EDKeys.BODY] != self.name:
                self.name = str(event[EDKeys.BODY])

            if EDKeys.BODY_NAME in event and event[EDKeys.BODY_NAME] != self.name:
                self.name = str(event[EDKeys.BODY_NAME])

            if EDKeys.BODY_ID in event and event[EDKeys.BODY_ID] != self.bodyid:
                self.bodyid = int(event[EDKeys.BODY_ID])

            if EDKeys.PARENTS in event and event[EDKeys.PARENTS]:
                parent_id = list(event[EDKeys.PARENTS][0].values())[0]
                if self.parentid != parent_id:
                    self.parentid = int(parent_id)

        def __repr__(self) -> str:
            """String representation of Body entity.

            ### Returns:
            str - Formatted string representation.
            """
            return f"TBody(id={self.id}, name='{self.name}', bodyid={self.bodyid})"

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

        id = PrimaryKey(int, auto=True)
        body = Required(TBody)

        absolutemagnitude = OptionalField(float, nullable=True)
        atmosphere = OptionalField(str, nullable=True)
        atmospheretype = OptionalField(str, nullable=True)
        axialtilt = OptionalField(float, nullable=True)
        body_type = OptionalField(str, nullable=True)
        discovered = OptionalField(bool, nullable=True)
        discovered_first = Required(bool, default=False)
        distance = OptionalField(float, nullable=True)
        eccentricity = OptionalField(float, nullable=True)
        landable = OptionalField(bool, nullable=True)
        luminosity = OptionalField(str, nullable=True)
        mapped = OptionalField(bool, nullable=True)
        mapped_first = Required(bool, default=False)
        massem = OptionalField(float, nullable=True)
        orbitalinclination = OptionalField(float, nullable=True)
        orbitalperiod = OptionalField(float, nullable=True)
        periapsis = OptionalField(float, nullable=True)
        planet_class = OptionalField(str, nullable=True)
        radius = OptionalField(float, nullable=True)
        rotationperiod = OptionalField(float, nullable=True)
        semimajoraxis = OptionalField(float, nullable=True)
        star_type = OptionalField(str, nullable=True)
        stellarmass = OptionalField(float, nullable=True)
        subclass = OptionalField(int, nullable=True)
        surfacegravity = OptionalField(float, nullable=True)
        surfacepressure = OptionalField(float, nullable=True)
        surfacetemperature = OptionalField(float, nullable=True)
        terraformstate = OptionalField(str, nullable=True)
        volcanism = OptionalField(str, nullable=True)

        def update_from_event(self, event: Dict) -> None:
            """Update features from journal event.

            ### Arguments:
            * event: Dict - Event data from Elite Dangerous journal.
            """
            if EDKeys.ABSOLUTE_MAGNITUDE in event:
                self.absolutemagnitude = float(event[EDKeys.ABSOLUTE_MAGNITUDE])
            if EDKeys.ATMOSPHERE in event:
                self.atmosphere = str(event[EDKeys.ATMOSPHERE])
            if EDKeys.ATMOSPHERE_TYPE in event:
                self.atmospheretype = str(event[EDKeys.ATMOSPHERE_TYPE])
            if EDKeys.AXIAL_TILT in event:
                self.axialtilt = float(event[EDKeys.AXIAL_TILT])
            if EDKeys.BODY_TYPE in event:
                self.body_type = str(event[EDKeys.BODY_TYPE])
            elif EDKeys.PLANET_CLASS in event:
                self.body_type = EDKeys.PLANET
                self.planet_class = str(event[EDKeys.PLANET_CLASS])
            if EDKeys.WAS_DISCOVERED in event and not self.discovered:
                self.discovered = bool(event[EDKeys.WAS_DISCOVERED])
            if EDKeys.DISTANCE_FROM_ARRIVAL_LS in event:
                self.distance = float(event[EDKeys.DISTANCE_FROM_ARRIVAL_LS])
            if EDKeys.ECCENTRICITY in event:
                self.eccentricity = float(event[EDKeys.ECCENTRICITY])
            if EDKeys.LANDABLE in event:
                self.landable = bool(event[EDKeys.LANDABLE])
            if EDKeys.LUMINOSITY in event:
                self.luminosity = str(event[EDKeys.LUMINOSITY])
            if EDKeys.WAS_MAPPED in event and not self.mapped:
                self.mapped = bool(event[EDKeys.WAS_MAPPED])
            if EDKeys.MASS_EM in event:
                self.massem = float(event[EDKeys.MASS_EM])
            if EDKeys.ORBITAL_INCLINATION in event:
                self.orbitalinclination = float(event[EDKeys.ORBITAL_INCLINATION])
            if EDKeys.ORBITAL_PERIOD in event:
                self.orbitalperiod = float(event[EDKeys.ORBITAL_PERIOD])
            if EDKeys.PERIAPSIS in event:
                self.periapsis = float(event[EDKeys.PERIAPSIS])
            if EDKeys.RADIUS in event:
                self.radius = float(event[EDKeys.RADIUS])
            if EDKeys.ROTATION_PERIOD in event:
                self.rotationperiod = float(event[EDKeys.ROTATION_PERIOD])
            if EDKeys.SEMI_MAJOR_AXIS in event:
                self.semimajoraxis = float(event[EDKeys.SEMI_MAJOR_AXIS])
            if EDKeys.STAR_TYPE in event:
                self.star_type = str(event[EDKeys.STAR_TYPE])
            if EDKeys.STELLAR_MASS in event:
                self.stellarmass = float(event[EDKeys.STELLAR_MASS])
            if EDKeys.SUBCLASS in event:
                self.subclass = int(event[EDKeys.SUBCLASS])
            if EDKeys.SURFACE_GRAVITY in event:
                self.surfacegravity = float(event[EDKeys.SURFACE_GRAVITY])
            if EDKeys.SURFACE_PRESSURE in event:
                self.surfacepressure = float(event[EDKeys.SURFACE_PRESSURE])
            if EDKeys.SURFACE_TEMPERATURE in event:
                self.surfacetemperature = float(event[EDKeys.SURFACE_TEMPERATURE])
            if EDKeys.TERRAFORM_STATE in event:
                self.terraformstate = str(event[EDKeys.TERRAFORM_STATE])
            if EDKeys.VOLCANISM in event:
                self.volcanism = str(event[EDKeys.VOLCANISM])

        def __repr__(self) -> str:
            """String representation of BodyFeatures entity.

            ### Returns:
            str - Formatted string representation.
            """
            return f"TBodyFeatures(id={self.id}, body_type='{self.body_type}')"

    class TSignal(db.Entity):
        """Individual surface signal detected during detailed scans.

        Represents a specific type of signal detected on a celestial body's surface,
        including its classification (biological, geological, human), localized name,
        and occurrence count. Signals indicate points of interest for exploration
        and potential data collection opportunities.
        """

        _table_: str = "signals"

        id = PrimaryKey(int, auto=True)
        body_signals = Required("TBodySignals")
        signal_type = Required(str)
        type_localised = OptionalField(str, nullable=True)
        count = Required(int, default=0)

        def __repr__(self) -> str:
            """String representation of Signal entity.

            ### Returns:
            str - Formatted string representation.
            """
            return (
                f"TSignal(id={self.id}, type='{self.signal_type}', count={self.count})"
            )

    class TBodySignals(db.Entity):
        """Surface scan signals aggregation for celestial bodies.

        Aggregates all surface signals detected during detailed surface scans,
        including biological, geological, and human signals. Each signal type
        is tracked with its count, providing overview of surface features and
        points of interest for exploration and data collection.
        """

        _table_: str = "body_signals"

        id = PrimaryKey(int, auto=True)
        body = Required(TBody)
        signals = Set(TSignal)

        def update_from_event(self, event: Dict) -> bool:
            """Update signals from journal event.

            ### Arguments:
            * event: Dict - Event data from Elite Dangerous journal.

            ### Returns:
            * bool - True if signals were updated, False otherwise.
            """
            updated = False
            if EDKeys.SIGNALS in event and event[EDKeys.SIGNALS]:
                for e_signal in event[EDKeys.SIGNALS]:
                    signal_type = e_signal[EDKeys.TYPE]
                    existing = None

                    for sig in cast(List[TSignal], self.signals):
                        if sig.signal_type == signal_type:
                            existing = sig
                            break

                    if existing:
                        new_count = int(e_signal[EDKeys.COUNT])
                        if existing.count != new_count:
                            existing.count = new_count
                            updated = True
                    else:
                        new_sig = TSignal(
                            body_signals=self,
                            signal_type=signal_type,
                            type_localised=e_signal.get(EDKeys.TYPE_LOCALISED),
                            count=int(e_signal[EDKeys.COUNT]),
                        )
                        updated = True

            return updated

        @property
        def count_bio_signals(self) -> int:
            """Count biological signals.

            ### Returns:
            int - Number of biological signals.
            """
            for sig in cast(List[TSignal], self.signals):
                if sig.type_localised == "Biological":
                    return cast(int, sig.count)
            return 0

        @property
        def count_geo_signals(self) -> int:
            """Count geological signals.

            ### Returns:
            int - Number of geological signals.
            """
            for sig in cast(List[TSignal], self.signals):
                if sig.type_localised == "Geological":
                    return cast(int, sig.count)
            return 0

        @property
        def count_human_signals(self) -> int:
            """Count human signals.

            ### Returns:
            int - Number of human signals.
            """
            for sig in cast(List[TSignal], self.signals):
                if sig.type_localised == "Human":
                    return cast(int, sig.count)
            return 0

        def __repr__(self) -> str:
            """String representation of BodySignals entity.

            ### Returns:
            str - Formatted string representation.
            """
            return f"TBodySignals(id={self.id}, signals_count={len(cast(List[TSignal], self.signals))})"

    class TGenusScan(db.Entity):
        """Individual biological scan progress tracking for species/variants.

        Tracks the scanning progress for a specific species or variant within
        a genus, recording the scan count and completion status. Manages the
        three-stage exobiology scanning process: log (1), sample (2-3), and
        analyze (completion) for biological research rewards.
        """

        _table_: str = "genus_scan"

        id = PrimaryKey(int, auto=True)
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

        id = PrimaryKey(int, auto=True)
        body_genuses = Required("TBodyGenuses")
        genus = Required(str)
        genus_localised = Required(str)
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

        id = PrimaryKey(int, auto=True)
        body = Required(TBody)
        genuses = Set(TGenus)

        def update_from_event(self, event: Dict) -> bool:
            """Update genuses from journal event.

            ### Arguments:
            * event: Dict - Event data from Elite Dangerous journal.

            ### Returns:
            * bool - True if genuses were updated, False otherwise.
            """
            updated = False

            if EDKeys.GENUSES in event and event[EDKeys.GENUSES]:
                for e_genus in event[EDKeys.GENUSES]:
                    genus_name = e_genus[EDKeys.GENUS]
                    genus_loc = e_genus[EDKeys.GENUS_LOCALISED]
                    exists = False

                    for gen in cast(List[TGenus], self.genuses):
                        if gen.genus == genus_name and gen.genus_localised == genus_loc:
                            exists = True
                            break

                    if not exists:
                        TGenus(
                            body_genuses=self,
                            genus=genus_name,
                            genus_localised=genus_loc,
                        )
                        updated = True

            elif event.get(EDKeys.EVENT) == EDEventNames.SCAN_ORGANIC:
                genus_name = event[EDKeys.GENUS]
                genus_loc = event[EDKeys.GENUS_LOCALISED]

                for gen in cast(List[TGenus], self.genuses):
                    if gen.genus == genus_name and gen.genus_localised == genus_loc:
                        scan: Optional[TGenusScan] = None
                        variant = event.get(EDKeys.VARIANT, "")

                        if variant:
                            for sc in cast(List[TGenusScan], gen.scans):
                                if (
                                    sc.variant_localised
                                    == event[EDKeys.VARIANT_LOCALISED]
                                ):
                                    scan = sc
                                    break
                        else:
                            for sc in cast(List[TGenusScan], gen.scans):
                                if (
                                    sc.species_localised
                                    == event[EDKeys.SPECIES_LOCALISED]
                                ):
                                    scan = sc
                                    break

                        if not scan:
                            scan = TGenusScan(
                                genus=gen,
                                species=event[EDKeys.SPECIES],
                                species_localised=event[EDKeys.SPECIES_LOCALISED],
                                variant=variant,
                                variant_localised=event.get(
                                    EDKeys.VARIANT_LOCALISED, ""
                                ),
                            )

                        if not scan.done:
                            if event[EDKeys.SCAN_TYPE] == EDScanOrganicTypes.LOG:
                                scan.count = 1
                            elif event[EDKeys.SCAN_TYPE] == EDScanOrganicTypes.SAMPLE:
                                scan.count = cast(int, scan.count) + 1
                            elif event[EDKeys.SCAN_TYPE] == EDScanOrganicTypes.ANALYSE:
                                scan.done = True

                            updated = True
                        break

            return updated

        def __repr__(self) -> str:
            """String representation of BodyGenuses entity.

            ### Returns:
            str - Formatted string representation.
            """
            return f"TBodyGenuses(id={self.id}, genuses_count={len(cast(List[TGenus], self.genuses))})"

    class TCodex(db.Entity):
        """Individual codex discovery entry with classification and location.

        Represents a specific codex discovery including its name, category
        classification (biological, geological, etc.), and optional surface
        coordinates. Codex entries document notable phenomena and discoveries
        worthy of inclusion in the galactic knowledge database.
        """

        _table_: str = "codex"

        id = PrimaryKey(int, auto=True)
        body_codexes = Required("TBodyCodexes")
        name = Required(str)
        name_localised = Required(str)
        subcategory = Required(str)
        subcategory_localised = Required(str)
        category = Required(str)
        category_localised = Required(str)
        latitude = OptionalField(float, nullable=True)
        longitude = OptionalField(float, nullable=True)

        def __repr__(self) -> str:
            """String representation of Codex entity.

            ### Returns:
            str - Formatted string representation.
            """
            return f"TCodex(id={self.id}, name='{self.name_localised}')"

    class TBodyCodexes(db.Entity):
        """Codex discovery entries aggregation for celestial bodies.

        Aggregates all codex entries discovered on or related to a specific
        celestial body. Codex entries represent notable discoveries including
        geological formations, biological phenomena, and other significant
        features worth documenting in the galactic database.
        """

        _table_: str = "body_codexes"

        id = PrimaryKey(int, auto=True)
        body = Required(TBody)
        codexes = Set(TCodex)

        def update_from_event(self, event: Dict) -> bool:
            """Update codexes from journal event.

            ### Arguments:
            * event: Dict - Event data from Elite Dangerous journal.

            ### Returns:
            * bool - True if codexes were updated, False otherwise.
            """
            updated = False

            if event.get(EDKeys.EVENT) == EDEventNames.CODEX_ENTRY:
                name = event[EDKeys.NAME]
                name_loc = event[EDKeys.NAME_LOCALISED]
                exists = False

                for cdx in cast(List[TCodex], self.codexes):
                    if cdx.name == name and cdx.name_localised == name_loc:
                        exists = True
                        break

                if not exists:
                    TCodex(
                        body_codexes=self,
                        name=name,
                        name_localised=name_loc,
                        category=event[EDKeys.CATEGORY],
                        category_localised=event[EDKeys.CATEGORY_LOCALISED],
                        subcategory=event[EDKeys.SUB_CATEGORY],
                        subcategory_localised=event[EDKeys.SUB_CATEGORY_LOCALISED],
                        latitude=event.get(EDKeys.LATITUDE),
                        longitude=event.get(EDKeys.LONGITUDE),
                    )
                    updated = True

            return updated

        def __repr__(self) -> str:
            """String representation of BodyCodexes entity.

            ### Returns:
            str - Formatted string representation.
            """
            return f"TBodyCodexes(id={self.id}, codexes_count={len(cast(List[TCodex], self.codexes))})"

    return (
        TSystem,
        TSystemFeatures,
        TBody,
        TBodyFeatures,
        TSignal,
        TBodySignals,
        TGenusScan,
        TGenus,
        TBodyGenuses,
        TCodex,
        TBodyCodexes,
    )


# #[EOF]#######################################################################
