# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-10-20

Purpose: System-related ORM entity definitions for Elite Dangerous exploration data.
"""

from math import isfinite
from typing import Any, Iterable, List, Optional, Tuple, cast

from disco2.pony312.orm.core import PrimaryKey, Required, Set, Optional as OptionalField


def define_system_entities(db) -> tuple:
    """Define and bind system-related entity classes to the database instance.

    Creates entity classes for star systems, their features, and faction data.

    ### Arguments:
    * db: Database - Pony ORM database instance to bind entities to.

    ### Returns:
    tuple - (TSystem, TSystemFeatures, TSystemFactions, TSystemBookmark)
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
        bookmark = OptionalField("TSystemBookmark")
        # Relationships One-To-Many
        bodies = Set("TBody")
        codexes = Set("TSystemCodex")

        def get_body(self, body_id: int) -> Optional["TBody"]:  # type: ignore
            """Get body by BodyID.

            ### Arguments:
            * body_id: int - The body identifier.

            ### Returns:
            * Optional[TBody] - Body entity or None if not found.
            """
            for body in cast(Iterable[Any], self.bodies):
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
            center_position: Tuple[float, float, float] = ( 
                center.pos_x,
                center.pos_y,
                center.pos_z,
            ) # type: ignore
            exclude_system_address: Optional[int] = (
                None if include_center else center_system_address
            )
            return cls.get_systems_in_sphere_by_position(
                center_position=center_position,
                radius=radius,
                exclude_system_address=exclude_system_address,
            )

        @classmethod
        def get_systems_in_sphere_by_position(
            cls,
            center_position: Tuple[float, float, float],
            radius: float,
            exclude_system_address: Optional[int] = None,
        ) -> List["TSystem"]:
            """Get systems inside a sphere defined by arbitrary coordinates.

            The bounding cube is queried from the database, then candidates
            are filtered by exact Euclidean distance.

            ### Arguments:
            * center_position: Tuple[float, float, float] - Sphere center (x, y, z).
            * radius: float - Sphere radius in LY.
            * exclude_system_address: Optional[int] - Optional system to exclude.

            ### Returns:
            List[TSystem] - Systems with coordinates inside the sphere.
            """
            if radius < 0.0 or not isfinite(radius):
                return []
            if len(center_position) != 3 or not all(
                isfinite(coordinate) for coordinate in center_position
            ):
                return []

            center_x, center_y, center_z = center_position
            candidates: List[TSystem] = cls.get_systems_in_cube(
                point_a=(center_x - radius, center_y - radius, center_z - radius),
                point_b=(center_x + radius, center_y + radius, center_z + radius),
            )

            out: List[TSystem] = []
            radius_sq: float = radius * radius
            for item in candidates:
                if item.pos_x is None or item.pos_y is None or item.pos_z is None:
                    continue
                if item.system_address == exclude_system_address:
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
            for body in cast(Iterable[Any], self.bodies):
                features = body.features
                if features:
                    if (
                        features.star_type is not None
                        or features.planet_class is not None
                    ):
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

    class TSystemBookmark(db.Entity):
        """Bookmark linking one locally stored star system to the user's list."""

        _table_: str = "system_bookmarks"

        id = PrimaryKey(int, size=64, auto=True)
        system = Required(TSystem, unique=True)

    return (TSystem, TSystemFeatures, TSystemFactions, TSystemBookmark)


# #[EOF]#######################################################################
