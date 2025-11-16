# -*- coding: utf-8 -*-
"""
load.py
Author : Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 22.03.2025, 13:30:44

Purpose: EDMC plugin entry point.
"""

# #[Modules]###################################################################
from inspect import currentframe
import tkinter as tk
from tkinter import ttk
from typing import Dict, Optional, Union, Any

from config import config
from disco2.core import App
from disco2.core import Disco2
from disco2.jsktoolbox.raisetool import Raise
import myNotebook as nb

from disco2.jsktoolbox.tktool.widgets import CreateToolTip


# #[Plugin global variables]###################################################
my_setting: Optional[tk.IntVar] = None
status: Optional[tk.Label]

app = App()
app.debug = True
disco = None


# #[Functions]#################################################################
def plugin_prefs(
    parent: nb.Notebook, cmdr: str, is_beta: bool
) -> Optional[Union[tk.Frame, nb.Frame]]:
    """Return a TK Frame for adding to the EDMarketConnector settings dialog.

    ### Arguments:
    * parent: nb.Notebook - Root Notebook object the preferences window uses.
    * cmdr: str - The current commander.
    * is_beta: bool - If the game is currently a beta version.

    ### Returns:
    * Optional[Union[tk.Frame, nb.Frame]] - A TK Frame for the settings dialog.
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
    """Save settings.

    ### Arguments:
    * cmdr: str - The current commander.
    * is_beta: bool - If the game is currently a beta version.
    """
    # config.set("MyPluginSetting", my_setting.get())  # Store new value in config


def plugin_start3(plugin_dir: str) -> str:
    """Load this plugin into EDMarketConnector.

    ### Arguments:
    * plugin_dir: str - The directory that your plugin is located in.

    ### Returns:
    * str - The name you want to be used for your plugin internally.
    """
    global disco, app

    # Initialize app if needed
    if app is None:
        app = App()
        app.debug = True

    app.plugin_dir = str(plugin_dir)  # PosixPath(plugin_dir)
    # Initialize application config
    app.logger_engine_config.Console.levels = config.get_str(
        key="loglevel", default="INFO"
    )
    app.logger_engine_config.File.levels = config.get_str(
        key="loglevel", default="INFO"
    )
    app.logger_engine_config.File.backup_count = config.get_int(
        key=f"{app.plugin_name}.logbackupcount", default=7
    )
    app.logger_engine_config.File.max_file_size = config.get_int(
        key=f"{app.plugin_name}.logmaxfilesize", default=128 * 1024 * 1  # 128 KB
    )

    app.commit()  # Commit app initialization
    app.start()  # Start application services
    disco = Disco2(app)
    disco.logger.message_info = "Disco2 plugin started"
    disco.logger.message_alert = "Disco2 plugin alert test"
    disco.logger.message_warning = "Disco2 plugin warning test"
    disco.logger.message_notice = "Disco2 plugin notice test"
    disco.logger.message_debug = "Disco2 plugin debug test"

    return "Test"


def plugin_stop() -> None:
    """Stop plugin if EDMC is closing."""
    global disco, app
    if disco:
        disco.logger.message_info = "Stopping Disco2 plugin"
        disco.stop()
    if app:
        app.stop()


def plugin_app(parent: tk.Frame) -> ttk.Button:
    """Create a pair of TK widgets for the EDMarketConnector main window.

    ### Arguments:
    * parent: tk.Frame - The root EDMarketConnector window.

    ### Returns:
    * ttk.Button - A widget to add to the main window.
    """
    # TODO: Firing Disco2 functionality on button click
    global disco, app
    if not disco:
        raise Raise.error(
            "Disco2 plugin is not initialized",
            RuntimeError,
            currentframe=currentframe(),
        )
    btn = ttk.Button(parent, text=app.plugin_name, command=btn_clicked)
    CreateToolTip(btn, f"{app.plugin_name} plugin")
    return btn


def btn_clicked() -> None:
    """Handle button click event."""
    global disco
    if not disco:
        raise Raise.error(
            "Disco2 plugin is not initialized",
            RuntimeError,
            currentframe=currentframe(),
        )
    disco.logger.message_info = "Disco2 button clicked"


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
    """Get new entry in the game's journal.

    ### Arguments:
    * cmdr: str - The current commander.
    * is_beta: bool - If the game is currently a beta version.
    * system: Optional[str] - Current system, if known.
    * station: Optional[str] - Current station, if any.
    * entry: Dict[str, Any] - The journal event.
    * state: Dict[str, Any] - More info about the commander, their ship, and their cargo.

    ### Returns:
    * Optional[str] - Always returns None.
    """
    global disco
    if not disco:
        raise Raise.error(
            "Disco2 plugin is not initialized",
            RuntimeError,
            currentframe=currentframe(),
        )
    # Event Filter
    unwanted_event_filter: Dict[str, bool] = {
        "Docked": True,
        "DockingDenied": True,
        "DockingGranted": True,
        "DockingRequested": True,
        "Fileheader": True,
        "LoadGame": True,
        "MissionAbandoned": True,
        "MissionAccepted": True,
        "MissionCompleted": True,
        "MissionFailed": True,
        "MissionRedirected": True,
        "Missions": True,
        "ModuleBuy": True,
        "ModuleBuyRemote": True,
        "ModuleRetrieve": True,
        "ModuleRetrieveRemote": True,
        "ModuleSell": True,
        "ModuleSellRemote": True,
        "ModuleStore": True,
        "ModuleStoreRemote": True,
        "ModuleSwap": True,
        "ModuleSwapRemote": True,
        "Music": True,
        "NpcCrewPaidWage": True,
        "OutfittingBuy": True,
        "OutfittingModify": True,
        "OutfittingRepair": True,
        "OutfittingSell": True,
        "ReceiveText": True,
        "ReservoirReplenished": True,
        "SendText": True,
        "ShipLocker": True,
        "ShipLockerBuy": True,
        "ShipLockerBuyRemote": True,
        "ShipLockerRetrieve": True,
        "ShipLockerRetrieveRemote": True,
        "ShipLockerSell": True,
        "ShipLockerSellRemote": True,
        "ShipLockerStore": True,
        "ShipLockerStoreRemote": True,
        "ShipLockerSwap": True,
        "ShipLockerSwapRemote": True,
        "ShipLockerTransfer": True,
        "ShipLockerTransferRemote": True,
        "ShipyardBuy": True,
        "ShipyardNew": True,
        "ShipyardSell": True,
        "ShipyardSwap": True,
        "ShipyardTransfer": True,
        "Statistics": True,
        "RefuelAll": True,
        "Undocked": True,
    }
    if entry.get("event") in unwanted_event_filter:
        return None

    # Dispatch journal entry to Disco2
    disco.journal_dispatcher(cmdr, entry)
    return None


# #[EOF]#######################################################################
