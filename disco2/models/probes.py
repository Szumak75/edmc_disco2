# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-10-20

Purpose: Probes ORM entity definition for Elite Dangerous exploration data.
"""

import math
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

    return (TProbes,)


# #[EOF]#######################################################################
