# -*- coding: utf-8 -*-
"""
engines.py
Author : Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 22.03.2025, 14:52:06

Purpose: Disco2 engines.
"""

# #[Modules]###################################################################

from typing import Dict, Any, Tuple, Optional

from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.edmctool.base import BLogClient, BLogProcessor
from disco2.jsktoolbox.edmctool.logs import LogLevels, LogClient, LogProcessor, Log
from disco2.jsktoolbox.edmctool.ed_keys import EDKeys
from disco2.jsktoolbox.edmctool.edsm_keys import EdsmKeys
from disco2.jsktoolbox.tktool.base import TkBase
from disco2.jsktoolbox.tktool.widgets import CreateToolTip
from disco2.jsktoolbox.tktool.widgets import (
    VerticalScrolledTkFrame,
    VerticalScrolledTtkFrame,
)
from disco2.jsktoolbox.tktool.widgets import StatusBarTkFrame, StatusBarTtkFrame
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.basetool.threads import ThBaseObject
from disco2.jsktoolbox.basetool.data import BData

# #[Classes]###################################################################


class _Keys(object, metaclass=ReadOnlyClass):
    """Disco2 keys class."""


class Disco2(BLogProcessor, BLogClient):
    """Disco2 main class."""

    def __init__(self) -> None:
        """Initialize Disco2 object."""

    def journal_dispatcher(self, cmdr: str, journal: Dict[str, Any]) -> None:
        """Dispatch journal events.

        | Parameter | Type | Description |
        | :-------- | :--: | :---------- |
        | `cmdr`    | str  | Commander   |
        | `journal` | dict | Journal     |
        """
        return None


# #[EOF]#######################################################################
