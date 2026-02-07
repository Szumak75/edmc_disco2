# -*- coding: utf-8 -*-
"""
starsystem.py
Author : Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 7.02.2026, 21:55:19

Purpose: Module for managing star system data and related UI components.
"""

from datetime import datetime, timedelta
from inspect import currentframe
import os
from pathlib import Path
from PIL import Image
from queue import Queue
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
import tkinter as tk

from typing import TYPE_CHECKING, Any, Dict, List, Optional, Tuple, Union
from tkinter import ttk
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool.data import BData
from disco2.jsktoolbox.basetool.threads import ThBaseObject
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.tktool import TkBase, VerticalScrolledTtkFrame
import myNotebook as nb
from theme import theme

if TYPE_CHECKING:
    from disco2.core import App


class _Keys(object, metaclass=ReadOnlyClass):
    """Disco2 screenshot module keys class."""


# #[EOF]#######################################################################
