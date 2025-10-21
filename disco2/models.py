# -*- coding: utf-8 -*-
"""
models.py
Author : Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 20.10.2025, 18:41:15

Purpose:
"""


import datetime
import sys
from pathlib import Path
import time
from typing import Optional, Tuple, Union, cast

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

from disco2.pony312.orm.core import PrimaryKey, Required, Set, Optional
from disco2.jsktoolbox.edmctool.ed_keys import EDKeys

# #[Helper Functions]#########################################################


def timestamp_formatter(ts: Union[int, str]) -> int:
    """Convert timestamp to integer format.

    ### Arguments:
    * ts: Union[int, str] - Timestamp as integer or string.

    ### Returns:
    * int - Converted timestamp as integer.
    """
    if isinstance(ts, int):
        return ts
    str_time: time.struct_time = time.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")
    dt_obj = datetime.datetime(*str_time[:6])
    return int(dt_obj.timestamp())


# #[Entity Definitions]########################################################


def define_entities(db) -> Tuple:
    """Define entity classes for the database.

    This function creates entity classes bound to the provided database
    instance. Must be called before db.generate_mapping().

    """

    class TStarSystem(db.Entity):
        """StarSystem entity representing a star system in Elite Dangerous.

        Stores system-level information including position coordinates,
        body counts, and relationships to features and bodies.
        """

        _table_ = "TStarSystem"

        systemaddress = PrimaryKey(int, size=64)
        name = Required(str)
        pos_x = Required(float)
        pos_y = Required(float)
        pos_z = Required(float)
        bodycount = Required(int, default=0)
        nonbodycount = Required(int, default=0)

        features = Set("TStarSystemFeature")
        bodies = Set("TBody")

        def update_from_event(self, event: dict) -> bool:
            """Update star system attributes from event data.

            ### Arguments:
            * event: dict - Event data from Elite Dangerous journal.

            ### Returns:
            * bool - True if update was successful, False otherwise.
            """
            try:
                if EDKeys.STAR_SYSTEM in event:
                    self.name = str(event[EDKeys.STAR_SYSTEM])

                if EDKeys.STAR_POS in event:
                    star_pos = event[EDKeys.STAR_POS]
                    self.pos_x = float(star_pos[0])
                    self.pos_y = float(star_pos[1])
                    self.pos_z = float(star_pos[2])

                if EDKeys.BODY_COUNT in event:
                    self.bodycount = int(event[EDKeys.BODY_COUNT])

                if EDKeys.NON_BODY_COUNT in event:
                    self.nonbodycount = int(event[EDKeys.NON_BODY_COUNT])

                return True
            except (ValueError, TypeError, KeyError, IndexError):
                return False

        def __repr__(self) -> str:
            """String representation of StarSystem entity.

            ### Returns:
            * str - Formatted string representation.
            """
            return f"<TStarSystem #{self.systemaddress}: {self.name}>"

        @property
        def starpos(self) -> Tuple[float, float, float]:
            """Get the star position as a tuple.

            ### Returns:
            * Tuple[float, float, float] - (x, y, z) coordinates of the star.
            """
            return cast(
                Tuple[float, float, float], (self.pos_x, self.pos_y, self.pos_z)
            )

        def set_starpos(self, x: float, y: float, z: float) -> None:
            """Set the star position coordinates.

            ### Arguments:
            * x: float - X coordinate.
            * y: float - Y coordinate.
            * z: float - Z coordinate.
            """
            self.pos_x = x
            self.pos_y = y
            self.pos_z = z

        @property
        def total_bodies(self) -> int:
            """Get total count of all bodies (regular + non-body).

            ### Returns:
            * int - Total body count.
            """
            return self.bodycount + self.nonbodycount

    class TStarSystemFeature(db.Entity):
        """StarSystemFeature entity representing features of a star system.

        Links specific features (like conflict zones, settlements, etc.)
        to star systems.
        """

        _table_ = "TStarSystemFeature"

        id = PrimaryKey(int, auto=True)
        system = Required(TStarSystem)
        feature = Required(str)

        def __repr__(self) -> str:
            """String representation of StarSystemFeature entity.

            ### Returns:
            * str - Formatted string representation.
            """
            return (
                f"<TStarSystemFeature #{self.id}: {self.feature} in {self.system.name}>"
            )

    class TBody(db.Entity):
        """Body entity representing celestial bodies in star systems.

        Placeholder entity for system bodies (planets, stars, etc.).
        To be fully implemented later.
        """

        _table_ = "TBody"

        id = PrimaryKey(int, auto=True)
        system = Required(TStarSystem)
        name = Required(str)
        bodyid = Optional(int)

        def __repr__(self) -> str:
            """String representation of Body entity.

            ### Returns:
            * str - Formatted string representation.
            """
            return f"<TBody #{self.id}: {self.name}>"

    return TStarSystem, TStarSystemFeature, TBody


# #[EOF]#######################################################################
