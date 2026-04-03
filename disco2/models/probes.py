# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-10-20

Purpose: Probes ORM entity definition for Elite Dangerous exploration data.
"""

from typing import List, Tuple

from disco2.pony312.orm.core import PrimaryKey, Required, Set, Optional as OptionalField


def define_probe_entities(db) -> tuple:
    """Define and bind probes entity class to the database instance.

    ### Arguments:
    * db: Database - Pony ORM database instance to bind entities to.

    ### Returns:
    tuple - (TProbes,)
    """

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

            Uses nearest-neighbour lookup over all stored (radius, count) pairs:
            finds the record whose radius is closest to the query radius and
            returns its count.  This approach always returns a count value that
            was actually observed in the game, which is especially important for
            small planets where the valid counts are 2, 4 or 6 and a smooth
            approximation tends to produce incorrect in-between values.

            When the database contains no valid data points the method returns
            the default fallback value of 6.

            ### Arguments:
            * radius: float - Planetary radius in metres for which to estimate
              the required probe count.

            ### Returns:
            int - Estimated probe count, or 6 when no data is available.
            """
            _FALLBACK: int = 6

            if radius <= 0.0:
                return 1

            points: List[Tuple[float, float]] = [
                (p.radius, float(p.count))
                for p in list(cls.select())
                if p.radius > 0.0 and p.count > 0
            ]

            if not points:
                return _FALLBACK

            closest: Tuple[float, float] = min(points, key=lambda p: abs(p[0] - radius))
            return int(closest[1])

    return (TProbes,)


# #[EOF]#######################################################################
