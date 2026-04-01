# -*- coding: utf-8 -*-
"""disco2.data package - data structures and models for disco2 plugin.

Re-exports all public classes for backward-compatible imports:
    from disco2.data import Configuration, StarSystemData, ...
"""

from disco2.data.config import Configuration
from disco2.data.starsystem import (
    CurrentStarSystem,
    CurrentStarSystemMixin,
    JumpToStarSystem,
    JumpToStarSystemMixin,
    SearchStarSystem,
    SearchStarSystemMixin,
    StarSystem,
    StarSystemData,
)

__all__ = [
    "Configuration",
    "CurrentStarSystem",
    "CurrentStarSystemMixin",
    "JumpToStarSystem",
    "JumpToStarSystemMixin",
    "SearchStarSystem",
    "SearchStarSystemMixin",
    "StarSystem",
    "StarSystemData",
]

# #[EOF]#######################################################################
