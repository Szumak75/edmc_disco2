# -*- coding: utf-8 -*-
"""
modules/__init__.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-02-07

Purpose: Disco2 modules package initialization.

This package contains specialized processor modules for handling different
types of Elite Dangerous journal events. Each processor runs in its own
background thread and communicates via queues for non-blocking event handling.
"""

from disco2.modules.screenshot import ScreenshotProcessor, PicConverter
from disco2.modules.starsystem import StarSystemProcessor, StarSystemGui

__all__ = [
    "ScreenshotProcessor",
    "PicConverter",
    "StarSystemProcessor",
    "StarSystemGui",
]


# #[EOF]#######################################################################
