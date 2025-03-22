# -*- coding: utf-8 -*-
"""
load.py
Author : Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 22.03.2025, 13:30:44

Purpose: EDMC plugin entry point.
"""

# #[Modules]###################################################################
import tkinter as tk
from tkinter import ttk
from typing import Dict, Optional, Union, Tuple, Any

from config import config
import myNotebook as nb

from disco2.jsktoolbox.tktool.widgets import CreateToolTip
from disco2.jsktoolbox.edmctool.logs import LogLevels
from disco2.jsktoolbox.edmctool.ed_keys import EDKeys

# import version and author info
from disco2 import __version__
from disco2 import __author__

from disco2.engines import Disco2

# #[Plugin global variables]###################################################
my_setting: Optional[tk.IntVar] = None
status: Optional[tk.Label]

disco = Disco2()


# #[Functions]#################################################################
def plugin_prefs(
    parent: nb.Notebook, cmdr: str, is_beta: bool
) -> Optional[Union[tk.Frame, nb.Frame]]:
    """
    Return a TK Frame for adding to the EDMarketConnector settings dialog.

    | Parameter |     Type      | Description                                      |
    | :-------- | :-----------: | :----------------------------------------------- |
    | `parent`  | `nb.Notebook` | Root Notebook object the preferences window uses |
    | `cmdr`    |     `str`     | The current commander                            |
    | `is_beta` |    `bool`     | If the game is currently a beta version          |
    """
    global my_setting
    my_setting = tk.IntVar(
        value=config.get_int("MyPluginSetting")
    )  # Retrieve saved value from config
    frame = nb.Frame(parent)
    nb.Label(frame, text="Hello").grid()
    nb.Label(frame, text="Commander").grid()
    nb.Checkbutton(frame, text="My Setting", variable=my_setting).grid()

    return frame


def prefs_changed(cmdr: str, is_beta: bool) -> None:
    """
    Save settings.

    | Parameter |  Type  | Description                             |
    | :-------- | :----: | :-------------------------------------- |
    | `cmdr`    | `str`  | The current commander                   |
    | `is_beta` | `bool` | If the game is currently a beta version |
    """
    # config.set("MyPluginSetting", my_setting.get())  # Store new value in config


def plugin_start3(plugin_dir: str) -> str:
    """
    Load this plugin into EDMarketConnector

    | Parameter    | Type  | Description                                             |
    | :----------- | :---: | :------------------------------------------------------ |
    | `plugin_dir` | `str` | The directory that your plugin is located in.           |
    | `RETURN`     | `str` | The name you want to be used for your plugin internally |
    """
    print(f"I am loaded! My plugin folder is {plugin_dir}")
    return "Test"


def plugin_stop() -> None:
    """Stop plugin if EDMC is closing."""
    pass


def plugin_app(parent: tk.Frame) -> ttk.Button:
    """Create a pair of TK widgets for the EDMarketConnector main window.

    | Parameter |                      Type                       | Description                                                 |
    | :-------- | :---------------------------------------------: | :---------------------------------------------------------- |
    | `parent`  |                   `tk.Frame`                    | The root EDMarketConnector window                           |
    | `RETURN`  | `Union[tk.Widget, Tuple[tk.Widget, tk.Widget]]` | A widget to add to the main window. See below for more info |
    """
    btn = ttk.Button(parent, text="Disco2")
    CreateToolTip(btn, "Disco2 plugin")
    return btn


# def plugin_app(parent: tk.Frame) -> Tuple[tk.Label, tk.Label]:
#     """
#     Create a pair of TK widgets for the EDMarketConnector main window
#     """
#     global status
#     label = tk.Label(
#         parent, text="Status:"
#     )  # By default widgets inherit the current theme's colors
#     status = tk.Label(
#         parent, text="", foreground="yellow"
#     )  # Override theme's foreground color
#     return label, status


def journal_entry(
    cmdr: str,
    is_beta: bool,
    system: Optional[str],
    station: Optional[str],
    entry: Dict[str, Any],
    state: Dict[str, Any],
) -> Optional[str]:
    """
    Get new entry in the game's journal.

    | Parameter |  Type            | Description                                                |
    | :-------- | :--------------: | :--------------------------------------------------------: |
    | `cmdr`    | `str`            | The current commander                                      |
    | `is_beta` | `bool`           | If the game is currently a beta version                    |
    | `system`  | `Optional[str]`  | Current system, if known                                   |
    | `station` | `Optional[str]`  | Current station, if any                                    |
    | `entry`   | `Dict[str, Any]` | The journal event                                          |
    | `state`   | `Dict[str, Any]` | More info about the commander, their ship, and their cargo |
    """

    disco.journal_dispatcher(cmdr, entry)
    return None


# #[EOF]#######################################################################
