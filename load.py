# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-03-22

Purpose: EDMC plugin entry point for Disco2.

This module serves as the main entry point for the Disco2 EDMC plugin,
implementing the required EDMC plugin API functions for initialization,
configuration, journal event handling, and shutdown. Manages plugin lifecycle
and provides UI integration for EDMC settings and status display.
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
from theme import theme

from disco2.keys import EDMCEventFilter, EDKeys
from disco2.data import Configuration
from disco2.jsktoolbox.tktool.widgets import CreateToolTip


# #[Plugin global variables]###################################################
disco_settings: Configuration = Configuration()
status: Optional[tk.Label] = None
app_button: Optional[tk.Button] = None

app: App = App()
app.debug = True
disco: Optional[Disco2] = None


# #[Functions]#################################################################
def plugin_prefs(
    parent: nb.Notebook, cmdr: str, is_beta: bool
) -> Union[tk.Frame, nb.Frame]:
    """Return a TK Frame for adding to the EDMarketConnector settings dialog.

    ### Arguments:
    * parent: nb.Notebook - Root Notebook object the preferences window uses.
    * cmdr: str - The current commander.
    * is_beta: bool - If the game is currently a beta version.

    ### Returns:
    Union[tk.Frame, nb.Frame] - A TK Frame for the settings dialog.
    """
    global disco_settings
    disco_settings.my_settings = tk.IntVar(
        value=config.get_int("MyPluginSetting")
    )  # Retrieve saved value from config
    frame = nb.Frame(parent)
    nb.Label(frame, text="Hello").grid()
    nb.Label(frame, text="Commander").grid()
    nb.Checkbutton(frame, text="My Setting", variable=disco_settings.my_settings).grid()
    theme.update(frame)

    return frame


def prefs_changed(cmdr: str, is_beta: bool) -> None:
    """Save settings and refresh UI theme.

    Called when settings dialog closes. Saves plugin configuration
    and updates widget themes to match current EDMC theme selection
    (light/dark mode changes).

    ### Arguments:
    * cmdr: str - The current commander.
    * is_beta: bool - If the game is currently a beta version.
    """
    global disco_settings, app_button
    config.set(
        "MyPluginSetting", disco_settings.my_settings.get()
    )  # Store new value in config

    # Refresh theme for main window button when theme changes
    if app_button:
        theme.update(app_button)


def plugin_start3(plugin_dir: str) -> str:
    """Load and initialize the Disco2 plugin into EDMarketConnector.

    Performs complete plugin initialization including:
    - App lifecycle manager setup with logging configuration
    - Disco2 controller initialization with journal dispatcher
    - Database processor initialization
    - Background worker thread startup

    This function is called by EDMC during plugin load and must complete
    successfully for the plugin to become active.

    ### Arguments:
    * plugin_dir: str - The directory that your plugin is located in.

    ### Returns:
    str - The plugin name to be displayed in EDMC interface.
    """
    global disco, app, disco_settings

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
    disco = Disco2(app, disco_settings)
    disco.logger.message_info = "Disco2 plugin started"
    disco.logger.message_alert = "Disco2 plugin alert test"
    disco.logger.message_warning = "Disco2 plugin warning test"
    disco.logger.message_notice = "Disco2 plugin notice test"
    disco.logger.message_debug = "Disco2 plugin debug test"

    return "Test"


def plugin_stop() -> None:
    """Clean shutdown of Disco2 plugin when EDMC is closing.

    Performs orderly shutdown of all plugin components:
    - Stops journal dispatcher and database processor threads
    - Flushes pending log messages
    - Closes database connections
    - Releases all resources

    This function is called by EDMC during application shutdown.
    """
    global disco, app
    if disco:
        disco.logger.message_info = "Stopping Disco2 plugin"
        disco.stop()
    if app:
        app.stop()


def plugin_app(parent: nb.Frame) -> tk.Button:
    """Create plugin UI button for the EDMarketConnector main window.

    Creates a clickable button that provides access to plugin functionality.
    The button includes a tooltip with plugin information and is styled
    according to the current EDMC theme.

    Uses tk.Button instead of nb.Button (ttk.Button) because EDMC's theme
    system only supports tk widgets, not ttk widgets. ttk widgets use style
    system which is not compatible with theme.update() mechanism.

    ### Arguments:
    * parent: nb.Frame - The root EDMarketConnector window frame.

    ### Returns:
    tk.Button - A button widget to be added to the main window.

    ### Raises:
    * RuntimeError: If Disco2 plugin is not properly initialized.
    """
    # TODO: Firing Disco2 functionality on button click
    global disco, app, app_button
    if not disco:
        raise Raise.error(
            "Disco2 plugin is not initialized",
            RuntimeError,
            currentframe=currentframe(),
        )
    # Use tk.Button instead of nb.Button (ttk.Button) for theme compatibility
    button = tk.Button(parent, text=app.plugin_name, command=btn_clicked)
    CreateToolTip(button, f"{app.plugin_name} plugin")
    theme.update(button)
    app_button = button
    return app_button


def btn_clicked() -> None:
    """Handle plugin button click event.

    Called when the user clicks the plugin button in EDMC main window.
    Currently logs the click event for debugging purposes.

    Future implementation will open plugin UI or trigger plugin actions.

    ### Raises:
    * RuntimeError: If Disco2 plugin is not properly initialized.
    """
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
    """Process new journal event from Elite Dangerous.

    Called by EDMC whenever a new event is written to the game journal.
    Events are filtered and dispatched to background processor for
    non-blocking handling. Unwanted events (like Music, Friends) are
    filtered out before processing.

    The journal event is queued for background processing to avoid
    blocking the EDMC main thread. The actual processing happens in
    EdJournalDispatcher worker thread.

    ### Arguments:
    * cmdr: str - The current commander name.
    * is_beta: bool - True if the game is running in beta mode.
    * system: Optional[str] - Current star system name, if known.
    * station: Optional[str] - Current station name, if docked.
    * entry: Dict[str, Any] - The journal event data dictionary.
    * state: Dict[str, Any] - Current game state including commander, ship, and cargo info.

    ### Returns:
    None - This function always returns None per EDMC plugin API.

    ### Raises:
    * RuntimeError: If Disco2 plugin is not properly initialized.
    """
    global disco
    if not disco:
        raise Raise.error(
            "Disco2 plugin is not initialized",
            RuntimeError,
            currentframe=currentframe(),
        )
    # Event Filter
    if entry.get(EDKeys.EVENT) in EDMCEventFilter.unwanted_event_filter:
        return None

    # Dispatch journal entry to Disco2
    disco.journal_dispatcher(cmdr, entry)
    return None


# #[EOF]#######################################################################
