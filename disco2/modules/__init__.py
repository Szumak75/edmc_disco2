# -*- coding: utf-8 -*-
"""
modules/__init__.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-02-07

Purpose: Disco2 modules package initialization.

This package contains specialized processor modules for handling different
types of Elite Dangerous journal events. Each processor runs in its own
background thread and communicates via queues for non-blocking event handling.

Exports are loaded lazily to keep import costs low while maintaining IDE hints.
"""

from importlib import import_module
from typing import TYPE_CHECKING, Any, List, Dict, Tuple

if TYPE_CHECKING:
    from .capi import CapiDiagnosticProcessor as CapiDiagnosticProcessor
    from .commander import CommanderFrame as CommanderFrame
    from .commander import CommanderGui as CommanderGui
    from .fleet_carrier import FleetCarrierFrame as FleetCarrierFrame
    from .fleet_carrier import FleetCarrierGui as FleetCarrierGui
    from .screenshot import PicConverter as PicConverter
    from .screenshot import ScreenshotProcessor as ScreenshotProcessor
    from .screenshot import _PCKeys as _PCKeys
    from .starsystem import StarSystemGui as StarSystemGui
    from .starsystem import _SSGuiKeys as _SSGuiKeys
    from .status import StatusClientMixin as StatusClientMixin
    from .status import StatusProcessor as StatusProcessor
    from .system_search import SystemSearchFrame as SystemSearchFrame
    from .system_search import SystemSearchGui as SystemSearchGui
    from .vessel import VesselFrame as VesselFrame
    from .vessel import VesselGui as VesselGui
    from .vessel import VesselProcessor as VesselProcessor

__all__: List[str] = [
    "CapiDiagnosticProcessor",
    "CommanderFrame",
    "CommanderGui",
    "FleetCarrierFrame",
    "FleetCarrierGui",
    "PicConverter",
    "ScreenshotProcessor",
    "_PCKeys",
    "StarSystemGui",
    "_SSGuiKeys",
    "StatusClientMixin",
    "StatusProcessor",
    "SystemSearchFrame",
    "SystemSearchGui",
    "VesselFrame",
    "VesselGui",
    "VesselProcessor",
]

_EXPORT_MAP: Dict[str, Tuple[str, str]] = {
    "CapiDiagnosticProcessor": ("capi", "CapiDiagnosticProcessor"),
    "CommanderFrame": ("commander", "CommanderFrame"),
    "CommanderGui": ("commander", "CommanderGui"),
    "FleetCarrierFrame": ("fleet_carrier", "FleetCarrierFrame"),
    "FleetCarrierGui": ("fleet_carrier", "FleetCarrierGui"),
    "PicConverter": ("screenshot", "PicConverter"),
    "ScreenshotProcessor": ("screenshot", "ScreenshotProcessor"),
    "_PCKeys": ("screenshot", "_PCKeys"),
    "StarSystemGui": ("starsystem", "StarSystemGui"),
    "_SSGuiKeys": ("starsystem", "_SSGuiKeys"),
    "StatusClientMixin": ("status", "StatusClientMixin"),
    "StatusProcessor": ("status", "StatusProcessor"),
    "SystemSearchFrame": ("system_search", "SystemSearchFrame"),
    "SystemSearchGui": ("system_search", "SystemSearchGui"),
    "VesselFrame": ("vessel", "VesselFrame"),
    "VesselGui": ("vessel", "VesselGui"),
    "VesselProcessor": ("vessel", "VesselProcessor"),
}


def __getattr__(name: str) -> Any:
    """Lazily resolve configured exports.

    ### Arguments:
    * name: str - Requested attribute name.

    ### Returns:
    Any - Resolved attribute from the target submodule.

    ### Raises:
    * AttributeError: Raised when the attribute is not registered.
    """
    if name not in _EXPORT_MAP:
        raise AttributeError(f"module '{__name__}' has no attribute '{name}'")
    module_name, attr_name = _EXPORT_MAP[name]
    module = import_module(f"{__name__}.{module_name}")
    value = getattr(module, attr_name)
    globals()[name] = value
    return value


def __dir__() -> List[str]:
    """Expose lazy exports to dir().

    ### Returns:
    List[str] - Sorted list of all exported names.
    """
    return sorted(__all__)


# #[EOF]#######################################################################
