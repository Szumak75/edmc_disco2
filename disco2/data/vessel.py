# -*- coding: utf-8 -*-
"""
vessel.py
Author : Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 1.04.2026, 19:31:11

Purpose:
"""

from inspect import currentframe
from typing import Dict, List, Optional, Type

from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.raisetool import Raise
from disco2.keys import EDKeys, EDEventNames


class VesselData(BData):
    """Vessel data."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Vessel data keys."""

    def __init__(self) -> None:
        """Initialize vessel data."""

    def update_from_event(self, event: Dict) -> None:
        """Update vessel data from event."""


# #[EOF]#######################################################################
