# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-10-20

Purpose: Biological entity ORM definitions for Elite Dangerous exploration data.
"""

from typing import List, cast

from disco2.pony312.orm.core import PrimaryKey, Required, Set, Optional as OptionalField


def define_bio_entities(db, TBody) -> tuple:
    """Define and bind biological entity classes to the database instance.

    ### Arguments:
    * db: Database - Pony ORM database instance to bind entities to.
    * TBody: type - Already-defined TBody entity class.

    ### Returns:
    tuple - (TGenusScan, TGenus, TBodyGenuses)
    """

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

    return (TGenusScan, TGenus, TBodyGenuses)


# #[EOF]#######################################################################
