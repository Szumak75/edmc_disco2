# EDMC Plugin API Reference

**Author:**  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>  
**Created:** 2025-10-19  
**Purpose:** Complete EDMC Plugin API reference for fast development

---

## Table of Contents

1. [Plugin Lifecycle](#plugin-lifecycle)
2. [Configuration API](#configuration-api)
3. [Journal Events](#journal-events)
4. [State Dictionary](#state-dictionary)
5. [UI Integration](#ui-integration)
6. [Error Handling](#error-handling)
7. [Common Patterns](#common-patterns)

---

## Plugin Lifecycle

### Required: plugin_start3()

```python
def plugin_start3(plugin_dir: str) -> str:
    """Initialize plugin when EDMC starts.
    
    Called once when EDMC loads the plugin. Use this to:
    - Initialize data structures
    - Set up background threads
    - Load configuration
    - Register services
    
    ### Arguments:
    * plugin_dir: str - Absolute path to plugin directory.
    
    ### Returns:
    * str - Internal plugin name (shown in logs and UI).
    
    ### Example:
    ```python
    def plugin_start3(plugin_dir: str) -> str:
        global app, disco
        app = App()
        app.plugin_dir = plugin_dir
        app.commit()
        app.start()
        disco = Disco2(server=app.logging_server)
        return "Disco2"
    ```
    """
    pass
```

---

### Optional: plugin_stop()

```python
def plugin_stop() -> None:
    """Cleanup when EDMC closes.
    
    Called when EDMC is shutting down. Use this to:
    - Stop background threads (REQUIRED if you have any)
    - Close network connections
    - Save pending data
    - Release resources
    
    ### Important:
    - MUST stop all threads created by plugin
    - Use `thread.join(timeout=5)` to wait for thread completion
    - Do NOT generate tkinter events (app is shutting down)
    
    ### Example:
    ```python
    def plugin_stop() -> None:
        global worker_thread, app
        
        # Stop threads
        if worker_thread:
            worker_thread.stop()
            worker_thread.join(timeout=5)
        
        # Cleanup services
        if app:
            app.stop()
    ```
    """
    pass
```

---

## Configuration API

### Reading Configuration

```python
from config import config

# String values
log_level = config.get_str('disco2.loglevel', default='INFO')
api_key = config.get_str('disco2.apikey', default='')

# Integer values
backup_count = config.get_int('disco2.logbackup', default=7)
max_size = config.get_int('disco2.maxsize', default=1024)

# Boolean values
enabled = config.get_bool('disco2.enabled', default=True)
debug = config.get_bool('disco2.debug', default=False)

# List values
systems = config.get_list('disco2.systems', default=[])
```

### Writing Configuration

```python
from config import config

# Store values (use unique prefix!)
config.set('disco2.loglevel', 'DEBUG')
config.set('disco2.enabled', True)
config.set('disco2.systems', ['Sol', 'Colonia'])

# Delete values
config.delete('disco2.apikey')
```

### Checking Shutdown State

```python
from config import config

# CORRECT: Property access (no parentheses!)
if config.shutting_down:
    # App is shutting down
    return

if not config.shutting_down:
    # Safe to generate events
    parent.event_generate('<<Update>>', when='tail')

# WRONG: Function call
if config.shutting_down():  # Always True!
    pass
```

**Critical:** `config.shutting_down` is a **property**, not a function. Do NOT add `()`.

---

## Journal Events

### journal_entry()

```python
def journal_entry(
    cmdr: str,
    is_beta: bool,
    system: Optional[str],
    station: Optional[str],
    entry: Dict[str, Any],
    state: Dict[str, Any]
) -> Optional[str]:
    """Process journal event.
    
    Called for each new journal entry EXCEPT when in CQC/Arena.
    
    ### Arguments:
    * cmdr: str - Current commander name
    * is_beta: bool - True if Beta galaxy
    * system: Optional[str] - Current system name (may be None)
    * station: Optional[str] - Current station name (may be None)
    * entry: Dict[str, Any] - Journal event data
    * state: Dict[str, Any] - Cumulative game state
    
    ### Returns:
    * Optional[str] - Error message to show in status bar, or None
    
    ### Common Events:
    ```python
    if entry['event'] == 'FSDJump':
        system_name = entry['StarSystem']
        star_pos = entry['StarPos']  # [x, y, z]
        system_address = entry['SystemAddress']
    
    elif entry['event'] == 'Scan':
        body_name = entry['BodyName']
        body_type = entry.get('PlanetClass') or entry.get('StarType')
    
    elif entry['event'] == 'Docked':
        station_name = entry['StationName']
        station_type = entry['StationType']
        market_id = entry['MarketID']
    
    elif entry['event'] == 'Location':
        # Startup event or login
        system_name = entry['StarSystem']
        docked = entry.get('Docked', False)
    
    elif entry['event'] == 'CodexEntry':
        # Discovery scanned
        name = entry['Name']
        category = entry['Category']
        sub_category = entry['SubCategory']
    ```
    
    ### Threading:
    - Runs in MAIN thread
    - Do NOT block for long operations
    - Use worker thread + Queue for slow tasks
    - Use event_generate() to update UI from worker
    
    ### Error Handling:
    ```python
    def journal_entry(...) -> Optional[str]:
        try:
            process_event(entry)
            return None
        except Exception as e:
            logger.error(f"Failed to process {entry['event']}: {e}")
            return f"Discovery error: {e}"
    ```
    """
    pass
```

### journal_entry_cqc()

```python
def journal_entry_cqc(
    cmdr: str,
    is_beta: bool,
    entry: Dict[str, Any],
    state: Dict[str, Any]
) -> Optional[str]:
    """Process journal event when in CQC/Arena.
    
    Called instead of journal_entry() when player is in Arena (CQC).
    
    ### Arguments:
    * cmdr: str - Commander name
    * is_beta: bool - Beta galaxy
    * entry: Dict[str, Any] - Journal event
    * state: Dict[str, Any] - Game state (limited in CQC)
    
    ### Returns:
    * Optional[str] - Error message or None
    
    ### Example:
    ```python
    def journal_entry_cqc(cmdr, is_beta, entry, state) -> Optional[str]:
        if entry['event'] == 'Location':
            # Map CQC systems to arena names
            cqc_maps = {
                'Bleae Aewsy GA-Y d1-14': 'Asteria Point',
                'Eta Cephei': 'Cluster Compound',
            }
            arena = cqc_maps.get(entry['StarSystem'], 'Unknown')
            logger.info(f'CQC map: {arena}')
        return None
    ```
    """
    pass
```

### dashboard_entry()

```python
import edmc_data

def dashboard_entry(
    cmdr: str,
    is_beta: bool,
    entry: Dict[str, Any]
) -> Optional[str]:
    """Process Status.json updates.
    
    Called when Status.json changes (~1/second in flight).
    
    ### Arguments:
    * cmdr: str - Commander name
    * is_beta: bool - Beta galaxy
    * entry: Dict[str, Any] - Status.json data
    
    ### Returns:
    * Optional[str] - Error message or None
    
    ### Status Flags:
    ```python
    # Check single flag
    if entry['Flags'] & edmc_data.FlagsSupercruise:
        # In supercruise
        pass
    
    if entry['Flags'] & edmc_data.FlagsDocked:
        # Docked at station
        pass
    
    if entry['Flags'] & edmc_data.FlagsLanded:
        # Landed on surface
        pass
    
    if entry['Flags'] & edmc_data.FlagsHardpointsDeployed:
        # Hardpoints deployed
        pass
    
    if entry['Flags'] & edmc_data.FlagsInSRV:
        # In SRV
        pass
    
    if entry['Flags'] & edmc_data.FlagsOnFoot:
        # On foot (Odyssey)
        pass
    ```
    
    ### Position Data:
    ```python
    # Planetary coordinates
    lat = entry.get('Latitude')
    lon = entry.get('Longitude')
    altitude = entry.get('Altitude')
    
    # Heading
    heading = entry.get('Heading')  # 0-359 degrees
    
    # Body name
    body_name = entry.get('BodyName')
    ```
    
    ### Fuel:
    ```python
    fuel_main = entry.get('Fuel', {}).get('FuelMain', 0)
    fuel_reservoir = entry.get('Fuel', {}).get('FuelReservoir', 0)
    ```
    
    ### Pips:
    ```python
    pips = entry.get('Pips', [0, 0, 0])
    sys_pips = pips[0]  # Systems
    eng_pips = pips[1]  # Engines
    wep_pips = pips[2]  # Weapons
    ```
    """
    pass
```

---

## State Dictionary

The `state` dictionary accumulates game data from journal events.

### Commander Data

```python
# Identity
state['FID']              # str - Frontier ID
state['Captain']          # Optional[str] - Multicrew captain name

# Credits
state['Credits']          # int - Credit balance
state['Loan']             # Optional[int] - Outstanding loan

# Ranks (Dict[str, Tuple[int, int]])
state['Rank']['Combat']           # (rank, progress)
state['Rank']['Trade']            # (rank, progress)
state['Rank']['Explore']          # (rank, progress)
state['Rank']['Empire']           # (rank, progress)
state['Rank']['Federation']       # (rank, progress)
state['Rank']['CQC']              # (rank, progress)

# Powerplay
state['Powerplay']['Power']       # str - Power name
state['Powerplay']['Rank']        # int - Powerplay rank
state['Powerplay']['Merits']      # int - Merit points
```

### Ship Data

```python
# Ship identity
state['ShipID']           # int - Frontier ship ID
state['ShipType']         # str - Ship type (internal name)
state['ShipName']         # str - User-set name
state['ShipIdent']        # str - User-set ID

# Ship values
state['HullValue']        # int - Hull value
state['ModulesValue']     # int - Modules value
state['Rebuy']            # int - Rebuy cost

# Ship stats
state['UnladenMass']      # float - Mass without cargo
state['CargoCapacity']    # int - Max cargo
state['MaxJumpRange']     # float - Unladen jump range
state['FuelCapacity']     # Dict[str, float] - Main & Reserve

# Modules
state['Modules']          # Dict - Fitted modules
state['ModuleInfo']       # Dict - ModulesInfo.json data
```

### Location Data

```python
# System
state['SystemName']       # Optional[str] - Current system
state['SystemAddress']    # Optional[int] - System ID64
state['SystemPopulation'] # Optional[int] - Population
state['StarPos']          # Optional[Tuple[float, float, float]] - [x, y, z]

# Station
state['StationName']      # Optional[str] - Station name
state['MarketID']         # Optional[int] - Market ID
state['StationType']      # Optional[str] - Station type
state['IsDocked']         # bool - Docked in own ship

# Body
state['Body']             # Optional[str] - Body name
state['BodyID']           # Optional[int] - Body ID
state['BodyType']         # Optional[str] - Body type

# Status
state['OnFoot']           # bool - On foot (Odyssey)
state['Taxi']             # Optional[bool] - In taxi
state['Dropship']         # Optional[bool] - In dropship
```

### Inventory Data

```python
# Cargo
state['Cargo']            # Dict[str, int] - Cargo totals
state['CargoJSON']        # Dict - Raw Cargo.json

# Materials
state['Raw']              # Dict[str, int] - Raw materials
state['Manufactured']     # Dict[str, int] - Manufactured
state['Encoded']          # Dict[str, int] - Encoded data

# Odyssey MicroResources
state['Component']        # Dict - Component items
state['Item']             # Dict - Items
state['Consumable']       # Dict - Consumables
state['Data']             # Dict - Data items
state['BackPack']         # Dict - Backpack contents
state['BackpackJSON']     # Dict - Raw Backpack.json
state['ShipLockerJSON']   # Dict - Raw ShipLocker.json

# Odyssey Suits
state['SuitCurrent']      # Dict - Current suit data
state['Suits']            # Dict - All owned suits
state['SuitLoadoutCurrent']  # Dict - Current loadout
state['SuitLoadouts']     # Dict - All loadouts
```

### Navigation

```python
# Route
state['NavRoute']         # Dict - Plotted route from NavRoute.json
                          # Contains 'Route' array with systems

# Game version
state['GameLanguage']     # str - Game language
state['GameVersion']      # str - Game version
state['GameBuild']        # str - Build number
state['Horizons']         # bool - Horizons enabled
state['Odyssey']          # bool - Odyssey enabled
```

### Important Notes

1. **Multicrew:** Many fields forced to `None` when in remote multicrew
2. **Body data caveats:** May be station/FC when docked; binary orbit issues
3. **CargoJSON:** Not populated at login (use `Cargo` event instead)
4. **NavRoute:** Persists after cancel (no clear event available)

---

## UI Integration

### plugin_app() - Main Window

```python
def plugin_app(parent: tk.Frame) -> Union[tk.Widget, Tuple[tk.Widget, tk.Widget]]:
    """Add widget(s) to EDMC main window.
    
    ### Arguments:
    * parent: tk.Frame - EDMC main window frame
    
    ### Returns:
    * Single widget - Spans 2 columns
    * Tuple[widget, widget] - Column 0 and column 1
    * None - Just initialization, no UI
    
    ### Single Widget:
    ```python
    def plugin_app(parent: tk.Frame) -> ttk.Button:
        button = ttk.Button(parent, text="Discoveries", command=on_click)
        return button  # Spans both columns
    ```
    
    ### Two Widgets:
    ```python
    def plugin_app(parent: tk.Frame) -> Tuple[tk.Label, tk.Label]:
        label = tk.Label(parent, text="Discoveries:")
        status = tk.Label(parent, text="0")
        return label, status  # label in col 0, status in col 1
    ```
    
    ### Frame with Multiple Widgets:
    ```python
    def plugin_app(parent: tk.Frame) -> tk.Frame:
        frame = tk.Frame(parent)
        
        # Add widgets to frame
        row = 0
        tk.Label(frame, text="System:").grid(row=row, column=0)
        system_label = tk.Label(frame, text="")
        system_label.grid(row=row, column=1)
        
        row += 1
        tk.Label(frame, text="Discoveries:").grid(row=row, column=0)
        disco_label = tk.Label(frame, text="0")
        disco_label.grid(row=row, column=1)
        
        return frame
    ```
    
    ### Dynamic Updates:
    ```python
    global status_label
    
    def plugin_app(parent: tk.Frame) -> tk.Frame:
        global status_label
        frame = tk.Frame(parent)
        status_label = tk.Label(frame, text="Ready")
        status_label.pack()
        return frame
    
    def some_function():
        global status_label
        status_label['text'] = "Updated!"
        status_label['foreground'] = "green"
    ```
    
    ### Apply Theme:
    ```python
    from theme import theme
    
    def plugin_app(parent: tk.Frame) -> tk.Frame:
        frame = tk.Frame(parent)
        # ... add widgets ...
        theme.update(frame)  # Apply theme to frame and children
        return frame
    ```
    
    ### Important:
    - NEVER manipulate UI from worker threads
    - Use event_generate() to signal main thread
    - Return None if no UI needed (init only)
    """
    pass
```

### plugin_prefs() - Settings Tab

```python
import myNotebook as nb
from config import config

# Global variables for settings
my_enabled: Optional[tk.BooleanVar] = None
my_loglevel: Optional[tk.StringVar] = None

def plugin_prefs(
    parent: nb.Notebook,
    cmdr: str,
    is_beta: bool
) -> Optional[tk.Frame]:
    """Create settings tab.
    
    ### Arguments:
    * parent: nb.Notebook - Settings notebook
    * cmdr: str - Current commander
    * is_beta: bool - Beta galaxy
    
    ### Returns:
    * Optional[tk.Frame] - Settings frame, or None on error
    
    ### Example:
    ```python
    import myNotebook as nb
    from config import config
    
    my_enabled: Optional[tk.BooleanVar] = None
    my_apikey: Optional[tk.StringVar] = None
    
    def plugin_prefs(parent: nb.Notebook, cmdr: str, is_beta: bool) -> nb.Frame:
        global my_enabled, my_apikey
        
        # Load current settings
        my_enabled = tk.BooleanVar(value=config.get_bool('disco2.enabled', True))
        my_apikey = tk.StringVar(value=config.get_str('disco2.apikey', ''))
        
        # Create frame
        frame = nb.Frame(parent)
        frame.columnconfigure(1, weight=1)
        
        # Checkbox
        nb.Checkbutton(
            frame,
            text="Enable discoveries tracking",
            variable=my_enabled
        ).grid(row=0, column=0, columnspan=2, sticky=tk.W)
        
        # Text entry
        nb.Label(frame, text="API Key:").grid(row=1, column=0, sticky=tk.W)
        nb.Entry(frame, textvariable=my_apikey, width=40).grid(row=1, column=1, sticky=tk.EW)
        
        # Dropdown
        log_level = tk.StringVar(value=config.get_str('disco2.loglevel', 'INFO'))
        nb.Label(frame, text="Log Level:").grid(row=2, column=0, sticky=tk.W)
        nb.OptionMenu(
            frame,
            log_level,
            'DEBUG', 'INFO', 'WARNING', 'ERROR'
        ).grid(row=2, column=1, sticky=tk.W)
        
        return frame
    ```
    """
    pass
```

### prefs_changed() - Save Settings

```python
def prefs_changed(cmdr: str, is_beta: bool) -> None:
    """Save settings when dialog closes.
    
    ### Arguments:
    * cmdr: str - Current commander
    * is_beta: bool - Beta galaxy
    
    ### Example:
    ```python
    def prefs_changed(cmdr: str, is_beta: bool) -> None:
        global my_enabled, my_apikey
        
        # Save to config
        config.set('disco2.enabled', my_enabled.get())
        config.set('disco2.apikey', my_apikey.get())
        
        # Apply changes immediately
        if my_enabled.get():
            start_tracking()
        else:
            stop_tracking()
    ```
    
    ### Important:
    - Called when user clicks "OK" on settings
    - Update any UI elements in main window
    - Refresh localizations if language changed
    """
    pass
```

---

## Error Handling

### Return Error from Callbacks

```python
def journal_entry(...) -> Optional[str]:
    """Return error string to show in status bar."""
    try:
        process_event(entry)
        return None  # Success
    except ValueError as e:
        return f"Invalid data: {e}"
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return "Discovery processing failed"
```

### Async Error Reporting

```python
import plug

def worker_thread():
    """Background thread for slow operations."""
    try:
        upload_data()
    except requests.Timeout:
        plug.show_error("Upload timeout")
    except Exception as e:
        plug.show_error(f"Upload failed: {e}")
```

### Using plug.show_error()

```python
import plug

# Show error in status bar
plug.show_error("Failed to connect to EDSM")

# Effect:
# - Shows briefly in status bar (shared with other plugins)
# - Plays error sound (if not muted)
# - Appears in EDMC log file
```

---

## Common Patterns

### Worker Thread Pattern

```python
from queue import Queue
from threading import Thread, Event

work_queue: Queue = Queue()
worker_thread: Optional[Thread] = None
stop_event: Event = Event()

def plugin_start3(plugin_dir: str) -> str:
    global worker_thread, stop_event
    
    # Start worker thread
    stop_event.clear()
    worker_thread = Thread(target=worker_loop, daemon=False)
    worker_thread.start()
    
    return "MyPlugin"

def worker_loop():
    """Background worker processing."""
    while not stop_event.is_set():
        try:
            # Get work with timeout
            item = work_queue.get(timeout=0.5)
            process_item(item)
        except:
            pass  # Timeout, check stop_event

def journal_entry(...):
    """Queue work from main thread."""
    work_queue.put(entry)
    return None

def plugin_stop():
    """Stop worker thread."""
    global worker_thread, stop_event
    
    # Signal stop
    stop_event.set()
    
    # Wait for completion
    if worker_thread:
        worker_thread.join(timeout=5)
```

### Event Generate Pattern

```python
import tkinter as tk
from config import config

frame: Optional[tk.Frame] = None

def plugin_app(parent: tk.Frame) -> tk.Frame:
    global frame
    frame = tk.Frame(parent)
    
    # Register event handler
    frame.bind_all('<<PluginUpdate>>', on_update)
    
    label = tk.Label(frame, text="")
    label.pack()
    
    return frame

def on_update(event):
    """Handle custom event (main thread)."""
    # Update UI safely
    label['text'] = "Updated!"

def worker_thread():
    """Background thread."""
    global frame
    
    result = slow_operation()
    
    # Signal main thread (only if not shutting down!)
    if frame and not config.shutting_down:
        frame.event_generate('<<PluginUpdate>>', when='tail')
```

### Configuration Pattern

```python
from config import config

# Settings with unique prefix
PLUGIN_PREFIX = 'disco2'

def get_setting(key: str, default=None):
    """Get plugin setting."""
    full_key = f'{PLUGIN_PREFIX}.{key}'
    
    if isinstance(default, bool):
        return config.get_bool(full_key, default)
    elif isinstance(default, int):
        return config.get_int(full_key, default)
    elif isinstance(default, list):
        return config.get_list(full_key, default)
    else:
        return config.get_str(full_key, default or '')

def set_setting(key: str, value):
    """Set plugin setting."""
    full_key = f'{PLUGIN_PREFIX}.{key}'
    config.set(full_key, value)

# Usage
enabled = get_setting('enabled', True)
log_level = get_setting('loglevel', 'INFO')
systems = get_setting('systems', [])

set_setting('enabled', False)
```

### Journal Event Filter

```python
# Events to track
TRACKED_EVENTS = {
    'FSDJump',
    'Scan',
    'CodexEntry',
    'SAAScanComplete',
}

def journal_entry(...) -> Optional[str]:
    """Process only tracked events."""
    event_type = entry['event']
    
    # Quick filter
    if event_type not in TRACKED_EVENTS:
        return None
    
    # Process event
    if event_type == 'FSDJump':
        handle_jump(entry)
    elif event_type == 'Scan':
        handle_scan(entry)
    elif event_type == 'CodexEntry':
        handle_codex(entry)
    
    return None
```

### Localization Pattern

```python
import l10n
import functools

# Setup (top of file)
plugin_tl = functools.partial(l10n.translations.tl, context=__file__)

# Usage
def plugin_app(parent):
    label = tk.Label(parent, text=plugin_tl("Discoveries"))
    button = tk.Button(parent, text=plugin_tl("Scan"), command=scan)
    return label, button

def prefs_changed(cmdr, is_beta):
    """Refresh translations if language changed."""
    label['text'] = plugin_tl("Discoveries")
    button['text'] = plugin_tl("Scan")
```

---

## Additional Resources

- [Dependencies Documentation](DEPENDENCIES.md)
- [EDMC Plugin Guide](https://github.com/EDCD/EDMarketConnector/blob/main/PLUGINS.md)
- [Elite Dangerous Journal](https://forums.frontier.co.uk/showthread.php/401661)

---

**Document Version:** 1.0  
**Last Updated:** 2025-10-19  
**Maintained By:** Jacek 'Szumak' Kotlarski
