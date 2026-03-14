# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-10-20

Purpose: Body-related ORM entity definitions for Elite Dangerous exploration data.
"""

from typing import List, Optional, Tuple, cast

from disco2.pony312.orm.core import PrimaryKey, Required, Set, Optional as OptionalField


def define_body_entities(db, TSystem) -> tuple:
    """Define and bind body-related entity classes to the database instance.

    ### Arguments:
    * db: Database - Pony ORM database instance to bind entities to.
    * TSystem: type - Already-defined TSystem entity class.

    ### Returns:
    tuple - (TBody, TBodyFeatures, TBodyAtmosphereComposition, TBodyParents,
             TBodyComposition, TBodyMaterials, TBodyRings)
    """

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

    return (
        TBody,
        TBodyFeatures,
        TBodyAtmosphereComposition,
        TBodyParents,
        TBodyComposition,
        TBodyMaterials,
        TBodyRings,
    )


# #[EOF]#######################################################################
