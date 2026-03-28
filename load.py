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

# #[MODULES]###########################################################################
from inspect import currentframe
import tkinter as tk
from tkinter import ttk
from typing import Dict, Optional, Union, Any

from config import config
from companion import CAPIData, SERVER_LIVE, SERVER_LEGACY, SERVER_BETA

from disco2.core import App
from disco2.core import Disco2
from disco2.jsktoolbox.raisetool import Raise
import myNotebook as nb
from theme import theme

from disco2.keys import EDMCEventFilter, EDKeys, EDCapiEventNames
from disco2.data import Configuration
from disco2.jsktoolbox.tktool.widgets import CreateToolTip
from disco2.widgets import TabbedForm
from disco2.prefs import ScreenshotConfigPanel


# #[PLUGIN GLOBAL VARIABLES]###########################################################
disco_settings: Configuration = Configuration()
status: Optional[tk.Label] = None
app_button: Optional[tk.Button] = None
screenshot_config_panel: Optional[ScreenshotConfigPanel] = None

app: App = App()
app.debug = True
disco: Optional[Disco2] = None


# #[FUNCTIONS]#########################################################################
def capi_fleetcarrier(data) -> None:
    """Process Fleet Carrier API data.

    Called by EDMC when Fleet Carrier data is available. Wraps the data
    with an event identifier and forwards it to the CAPI diagnostic processor
    for logging to /tmp/edmc_disco2_fc_data.jsonl.

    ### Arguments:
    * data: Dict[str, Any] - The Fleet Carrier API data.

    ### Returns:
    None
    """
    if config.get_int("capi_fleetcarrier") == 0:
        return

    if disco:
        disco.capi_dispatcher(
            event=EDCapiEventNames.FC_DATA,
            data=dict(data),
            is_beta=data.source_host == SERVER_BETA,
        )


def cmdr_data(data, is_beta) -> None:
    """Process Commander Data API information.

    Called by EDMC when Commander Data API information is available. Wraps
    the data with an event identifier and forwards it to the CAPI diagnostic
    processor for logging to /tmp/edmc_disco2_cmdr_data.jsonl.

    ### Arguments:
    * data: Dict[str, Any] - The Commander Data API information.
    * is_beta: bool - True if the game is running in beta mode.

    ### Returns:
    None
    """
    if disco:
        disco.capi_dispatcher(
            event=EDCapiEventNames.CMDR_DATA,
            data=dict(data),
            is_beta=bool(is_beta),
        )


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
    Dispatcher worker thread.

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


def plugin_app(parent: nb.Frame) -> tk.Frame:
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
    global disco, disco_settings

    # Store master reference for lazy dialog initialization
    # Disco2 is already initialized in plugin_start3(), here we just store the master
    if disco:
        disco.set_master_widget(parent.winfo_toplevel())
        disco.logger.message_debug = "Master window reference stored"
    else:
        raise Raise.error(
            "Disco2 plugin is not initialized",
            RuntimeError,
            currentframe=currentframe(),
        )

    frame: tk.Frame = disco.edmc_plugin_app(parent)
    return frame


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
    global disco_settings, screenshot_config_panel

    frame = nb.Frame(parent)

    # Configure grid weights for expansion
    frame.columnconfigure(0, weight=1)
    frame.rowconfigure(0, weight=1)

    # Create TabbedForm with grid layout
    tabbed_frame = TabbedForm(frame)
    tabbed_frame.grid(row=0, column=0, sticky=tk.NSEW)

    # Tab: Screenshot Converter (standalone config panel)
    screenshot_config_panel = ScreenshotConfigPanel(tabbed_frame)
    idx, _ = tabbed_frame.add_tab(
        "Screenshot Converter", frame=screenshot_config_panel.frame
    )

    theme.update(frame)

    return frame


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

    # Load window geometry from EDMC config
    # Use -1 as sentinel value for "not set"
    window_x = config.get_int(key=f"{app.plugin_name}.window_x", default=-1)
    window_y = config.get_int(key=f"{app.plugin_name}.window_y", default=-1)
    window_width = config.get_int(key=f"{app.plugin_name}.window_width", default=-1)
    window_height = config.get_int(key=f"{app.plugin_name}.window_height", default=-1)

    # Set to Configuration only if valid (not -1)
    disco_settings.window_x = window_x if window_x != -1 else None
    disco_settings.window_y = window_y if window_y != -1 else None
    disco_settings.window_width = window_width if window_width != -1 else None
    disco_settings.window_height = window_height if window_height != -1 else None

    # Initialize Disco2 early (without master - master will be set in plugin_app)
    # This ensures all background threads (Dispatcher, DbProcessor, ScreenshotProcessor)
    # are running from plugin start, not just when user clicks the button
    if disco is None:
        disco = Disco2(app, disco_settings, master=None)
        disco.logger.message_info = "Disco2 initialized (background threads started)"

    return app.plugin_name


def plugin_stop() -> None:
    """Clean shutdown of Disco2 plugin when EDMC is closing.

    Performs orderly shutdown of all plugin components:
    - Saves window geometry to EDMC config
    - Stops journal dispatcher and database processor threads
    - Flushes pending log messages
    - Closes database connections
    - Releases all resources

    This function is called by EDMC during application shutdown.
    """
    global disco, app, disco_settings

    # Save window geometry to EDMC config
    if disco_settings:
        if disco_settings.window_x is not None:
            config.set(f"{app.plugin_name}.window_x", disco_settings.window_x)
        if disco_settings.window_y is not None:
            config.set(f"{app.plugin_name}.window_y", disco_settings.window_y)
        if disco_settings.window_width is not None:
            config.set(f"{app.plugin_name}.window_width", disco_settings.window_width)
        if disco_settings.window_height is not None:
            config.set(f"{app.plugin_name}.window_height", disco_settings.window_height)

    if disco:
        disco.logger.message_info = "Stopping Disco2 plugin"
        disco.stop()
    if app:
        app.stop()


def prefs_changed(cmdr: str, is_beta: bool) -> None:
    """Save settings and refresh UI theme.

    Called when settings dialog closes. Saves plugin configuration
    and updates widget themes to match current EDMC theme selection
    (light/dark mode changes).

    ### Arguments:
    * cmdr: str - The current commander.
    * is_beta: bool - If the game is currently a beta version.
    """
    global disco_settings, app_button, disco, screenshot_config_panel

    # Save Screenshot Converter configuration
    if screenshot_config_panel:
        screenshot_config_panel.save()

    # Refresh PicConverter configuration and GUI if exists
    if disco:
        disco.refresh_screenshot_converter()

    # Refresh theme for main window button when theme changes
    if app_button:
        theme.update(app_button)


# #[EOF]#######################################################################
