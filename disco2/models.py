# -*- coding: utf-8 -*-
"""
models.py
Author : Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 20.10.2025, 18:41:15

Purpose:
"""


import datetime
from pyexpat import features
import sys
from pathlib import Path
import time
from turtle import st
from typing import Tuple, Union, cast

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

from disco2.pony312.orm.core import PrimaryKey, Required, Set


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
        """StarSystem entity representing a star system.

        ### Attributes:
        * id: Primary key.
        * name: Required string field.
        * planets: Set of related Planet instances.
        """

        _table_: str = "TStarSystem"
        systemaddress = PrimaryKey(int)
        name = Required(str)
        pos_x = Required(float)
        pos_y = Required(float)
        pos_z = Required(float)
        bodycount = Required(int)
        nonbodycount = Required(int)
        features = Set("TStarSystemFeature")
        bodies = Set("TBody")

        def event_parser(self, event: dict) -> bool:
            """Parse event data to update star system attributes.

            ### Arguments:
            * event: dict - Event data containing star system information.

            ### Returns:
            * bool - True if parsing was successful, False otherwise.
            """
            try:
                self.systemaddress = int(event.get("SystemAddress", self.systemaddress))
                self.name = event.get("StarSystem", self.name)
                self.pos_x = float(event.get("StarPos", [self.pos_x, 0, 0])[0])
                self.pos_y = float(event.get("StarPos", [0, self.pos_y, 0])[1])
                self.pos_z = float(event.get("StarPos", [0, 0, self.pos_z])[2])
                self.bodycount = int(event.get("BodyCount", self.bodycount))
                self.nonbodycount = int(event.get("NonBodyCount", self.nonbodycount))
                return True
            except (ValueError, TypeError):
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

        @starpos.setter
        def starpos(self, value: Tuple[float, float, float]) -> None:
            """Set the star position from a tuple.

            ### Arguments:
            * value: Tuple[float, float, float] - (x, y, z) coordinates to set.
            """
            self.pos_x, self.pos_y, self.pos_z = value

    class TStarSystemFeature(db.Entity):
        """StarSystemFeature entity representing features of a star system.

        ### Attributes:
        * id: Primary key.
        * system: Required reference to TStarSystem.
        * feature: Required string field.
        """

        _table_: str = "TStarSystemFeature"
        id = PrimaryKey(int, auto=True)
        system = Required(TStarSystem)
        feature = Required(str)

    return (TStarSystem)


# #[EOF]#######################################################################
