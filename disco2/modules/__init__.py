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
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .screenshot import PicConverter as PicConverter
    from .screenshot import ScreenshotProcessor as ScreenshotProcessor
    from .screenshot import _PCKeys as _PCKeys
    from .starsystem import StarSystemGui as StarSystemGui
    from .starsystem import StarSystemProcessor as StarSystemProcessor
    from .starsystem import _SSGuiKeys as _SSGuiKeys
    from .status import StatusClientMixin as StatusClientMixin
    from .status import StatusMessage as StatusMessage
    from .status import StatusProcessor as StatusProcessor

__all__ = [
    "PicConverter",
    "ScreenshotProcessor",
    "_PCKeys",
    "StarSystemGui",
    "StarSystemProcessor",
    "_SSGuiKeys",
    "StatusClientMixin",
    "StatusMessage",
    "StatusProcessor",
]

_EXPORT_MAP = {
    "PicConverter": ("screenshot", "PicConverter"),
    "ScreenshotProcessor": ("screenshot", "ScreenshotProcessor"),
    "_PCKeys": ("screenshot", "_PCKeys"),
    "StarSystemGui": ("starsystem", "StarSystemGui"),
    "StarSystemProcessor": ("starsystem", "StarSystemProcessor"),
    "_SSGuiKeys": ("starsystem", "_SSGuiKeys"),
    "StatusClientMixin": ("status", "StatusClientMixin"),
    "StatusMessage": ("status", "StatusMessage"),
    "StatusProcessor": ("status", "StatusProcessor"),
}


def __getattr__(name: str) -> Any:
    """Lazily resolve configured exports."""
    if name not in _EXPORT_MAP:
        raise AttributeError(f"module '{__name__}' has no attribute '{name}'")
    module_name, attr_name = _EXPORT_MAP[name]
    module = import_module(f"{__name__}.{module_name}")
    value = getattr(module, attr_name)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    """Expose lazy exports to dir()."""
    return sorted(__all__)


# #[EOF]#######################################################################
