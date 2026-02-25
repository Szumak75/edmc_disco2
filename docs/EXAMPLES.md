# EDMC Plugin Development Examples

**Author:** Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>  
**Created:** 2025-10-19  
**Purpose:** Practical examples for rapid plugin development

**Related Documentation:**

- [Engines Module](ENGINES.md) - Core application architecture and API reference
- [Plugin API Reference](PLUGIN_API.md) - EDMC plugin API documentation
- [Dependencies Documentation](DEPENDENCIES.md) - Complete dependency reference

---

## Table of Contents

1. [V2 Message-Based Architecture](#v2-message-based-architecture)
2. [Complete Plugin Template](#complete-plugin-template)
3. [Journal Event Examples](#journal-event-examples)
4. [UI Examples](#ui-examples)
5. [Background Worker Examples](#background-worker-examples)
6. [Testing Examples](#testing-examples)

---

## V2 Message-Based Architecture

### Overview

Disco2 v0.4+ uses a message-based architecture for event processing. All journal events are wrapped in typed `DiscoMessage` objects and routed through `Dispatcher`.

**Key Components:**

- **RawJournalMessage** - Wraps EDMC journal_entry() events
- **Dispatcher** - Routes messages to processors
- **InputDispatcher** - Handles incoming events
- **OutputDispatcher** - Broadcasts UI updates

### Basic Message Flow

```python
from disco2.comm.messages import RawJournalMessage

def journal_entry(cmdr, is_beta, system, station, entry, state):
    # 1. Wrap event in message
    msg = RawJournalMessage(
        cmdr=cmdr,
        is_beta=is_beta,
        raw_data=entry
    )

    # 2. Send to dispatcher
    disco.dispatcher.input_dispatcher.input_queue.put(msg)

    # 3. InputDispatcher routes to appropriate processor
    # 4. Processor sends updates via OutputDispatcher
    # 5. GUI components receive updates automatically
```

### Message Types Reference

```python
from disco2.comm.messages import (
    DiscoMessage,           # Base class (abstract)
    RawJournalMessage,      # Journal events
    DbArchivalMessage,      # Database writes
    ScreenshotProcessingMessage,  # Screenshot conversion
    GuiUpdateMessage,       # UI updates
    DbQueryMessage,         # Database queries
    DbResponseMessage,      # Query results
    ScanMessage,            # Scan events
    StatusMessage,          # Status bar messages
    LocationMessage,        # Location updates
)
```

**See:** [Messages Module Documentation](MESSAGES.md) for detailed API

### Required Imports

```python
# Core components
from disco2.core import App, Disco2

# Dispatcher
from disco2.comm.dispatcher import Dispatcher

# Messages
from disco2.comm.messages import (
    RawJournalMessage,
    LocationMessage,
    StatusMessage,
)

# Processors (if needed)
from disco2.modules.screenshot import ScreenshotProcessor
from disco2.modules.starsystem import StarSystemProcessor
from disco2.modules.status import StatusProcessor
```

---

## Complete Plugin Template

### Minimal Plugin

```python
# load.py - Minimal working plugin

def plugin_start3(plugin_dir: str) -> str:
    """Initialize plugin."""
    return "MyPlugin"
```

### Full-Featured Template

```python
# load.py - Complete plugin with all features
from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Dict, Any, Optional, Tuple
from queue import Queue
from threading import Thread, Event

from config import config
import myNotebook as nb
from disco2.core import App, Disco2
from disco2.comm.dispatcher import Dispatcher
from disco2.comm.messages import RawJournalMessage

# #[Global Variables]#########################################################

# Application state
app: Optional[App] = None
disco: Optional[Disco2] = None

# UI elements
status_label: Optional[tk.Label] = None
counter_label: Optional[tk.Label] = None

# Settings
setting_enabled: Optional[tk.BooleanVar] = None
setting_loglevel: Optional[tk.StringVar] = None

# Background worker
worker_thread: Optional[Thread] = None
work_queue: Queue = Queue()
stop_event: Event = Event()

# Plugin state
discovery_count: int = 0

# #[Plugin Lifecycle]#########################################################

def plugin_start3(plugin_dir: str) -> str:
    """Initialize plugin.

    ### Arguments:
    * plugin_dir: str - Plugin directory path.

    ### Returns:
    * str - Plugin name.
    """
    global app, disco, worker_thread

    # Initialize application
    app = App()
    app.plugin_dir = plugin_dir

    # Configure logging from saved settings
    log_level = config.get_str('myplugin.loglevel', default='INFO')
    app.logger_engine_config.Console.levels = log_level
    app.logger_engine_config.File.levels = log_level
    app.logger_engine_config.File.backup_count = config.get_int(
        'myplugin.logbackup', default=7
    )

    # Start application services
    app.commit()
    app.start()

    # Initialize plugin core
    disco = Disco2(server=app.logging_server)
    disco.logger.message_info = f"{app.plugin_name} v{app.plugin_version} started"

    # Start background worker
    stop_event.clear()
    worker_thread = Thread(target=worker_loop, name="MyPluginWorker", daemon=False)
    worker_thread.start()

    return app.plugin_name


def plugin_stop() -> None:
    """Cleanup on shutdown."""
    global app, disco, worker_thread

    # Log shutdown
    if disco:
        disco.logger.message_info = "Stopping plugin"

    # Stop background worker
    if worker_thread:
        stop_event.set()
        worker_thread.join(timeout=5)
        if worker_thread.is_alive():
            if disco:
                disco.logger.message_warning = "Worker thread did not stop cleanly"

    # Stop application services
    if app:
        app.stop()


# #[UI Integration]###########################################################

def plugin_app(parent: tk.Frame) -> Tuple[tk.Label, tk.Label]:
    """Create main window widgets.

    ### Arguments:
    * parent: tk.Frame - Parent frame.

    ### Returns:
    * Tuple[tk.Label, tk.Label] - Label and status.
    """
    global status_label, counter_label

    # Label (column 0)
    label = tk.Label(parent, text="Discoveries:")

    # Status (column 1)
    counter_label = tk.Label(parent, text=str(discovery_count))

    return label, counter_label


def plugin_prefs(
    parent: nb.Notebook, cmdr: str, is_beta: bool
) -> Optional[nb.Frame]:
    """Create settings tab.

    ### Arguments:
    * parent: nb.Notebook - Settings notebook.
    * cmdr: str - Commander name.
    * is_beta: bool - Beta galaxy.

    ### Returns:
    * Optional[nb.Frame] - Settings frame.
    """
    global setting_enabled, setting_loglevel

    # Load current settings
    setting_enabled = tk.BooleanVar(
        value=config.get_bool('myplugin.enabled', default=True)
    )
    setting_loglevel = tk.StringVar(
        value=config.get_str('myplugin.loglevel', default='INFO')
    )

    # Create frame
    frame = nb.Frame(parent)
    frame.columnconfigure(1, weight=1)

    row = 0

    # Enable checkbox
    nb.Checkbutton(
        frame,
        text="Enable discovery tracking",
        variable=setting_enabled
    ).grid(row=row, column=0, columnspan=2, sticky=tk.W)

    row += 1

    # Log level
    nb.Label(frame, text="Log Level:").grid(row=row, column=0, sticky=tk.W)
    nb.OptionMenu(
        frame,
        setting_loglevel,
        'DEBUG', 'INFO', 'WARNING', 'ERROR'
    ).grid(row=row, column=1, sticky=tk.W)

    return frame


def prefs_changed(cmdr: str, is_beta: bool) -> None:
    """Save settings.

    ### Arguments:
    * cmdr: str - Commander name.
    * is_beta: bool - Beta galaxy.
    """
    global setting_enabled, setting_loglevel

    # Save settings
    config.set('myplugin.enabled', setting_enabled.get())
    config.set('myplugin.loglevel', setting_loglevel.get())

    # Apply changes
    if disco:
        disco.logger.message_info = f"Settings updated: enabled={setting_enabled.get()}"


# #[Event Handlers]###########################################################

def journal_entry(
    cmdr: str,
    is_beta: bool,
    system: Optional[str],
    station: Optional[str],
    entry: Dict[str, Any],
    state: Dict[str, Any]
) -> Optional[str]:
    """Process journal event.

    ### Arguments:
    * cmdr: str - Commander name.
    * is_beta: bool - Beta galaxy.
    * system: Optional[str] - Current system.
    * station: Optional[str] - Current station.
    * entry: Dict[str, Any] - Journal event.
    * state: Dict[str, Any] - Game state.

    ### Returns:
    * Optional[str] - Error message or None.
    """
    global disco, discovery_count

    if not disco or not config.get_bool('myplugin.enabled', default=True):
        return None

    try:
        # Track discovery events
        if entry['event'] in ('CodexEntry', 'SAAScanComplete'):
            discovery_count += 1

            # Update UI
            if counter_label:
                counter_label['text'] = str(discovery_count)

            # Queue for background processing
            work_queue.put({
                'type': 'discovery',
                'cmdr': cmdr,
                'entry': entry
            })

            disco.logger.message_info = f"Discovery #{discovery_count}: {entry.get('Name', 'Unknown')}"

        # Forward to dispatcher (v2 architecture)
        msg = RawJournalMessage(cmdr=cmdr, is_beta=is_beta, raw_data=entry)
        if disco.dispatcher:
            disco.dispatcher.input_dispatcher.input_queue.put(msg)

        return None

    except Exception as e:
        if disco:
            disco.logger.message_error = f"Error processing journal: {e}"
        return f"Plugin error: {e}"


# #[Background Worker]########################################################

def worker_loop() -> None:
    """Background worker thread."""
    global disco

    if disco:
        disco.logger.message_info = "Worker thread started"

    while not stop_event.is_set():
        try:
            # Get work with timeout
            work = work_queue.get(timeout=0.5)

            # Process work
            process_work(work)

        except:
            # Timeout or empty queue
            pass

    if disco:
        disco.logger.message_info = "Worker thread stopped"


def process_work(work: Dict[str, Any]) -> None:
    """Process work item.

    ### Arguments:
    * work: Dict[str, Any] - Work item.
    """
    if not disco:
        return

    work_type = work.get('type')

    if work_type == 'discovery':
        # Simulate upload or processing
        cmdr = work.get('cmdr')
        entry = work.get('entry')

        disco.logger.message_debug = f"Processing discovery for {cmdr}"

        # Do work here (API calls, database, etc.)
        # ...


# #[EOF]######################################################################
```

---

## Journal Event Examples

### FSD Jump Tracking

```python
def journal_entry(cmdr, is_beta, system, station, entry, state) -> Optional[str]:
    """Track jumps and distance."""
    if entry['event'] == 'FSDJump':
        system_name = entry['StarSystem']
        system_address = entry['SystemAddress']
        star_pos = entry['StarPos']  # [x, y, z]
        jump_dist = entry['JumpDist']

        logger.info(f"Jumped to {system_name} (distance: {jump_dist:.2f} ly)")

        # Calculate position
        x, y, z = star_pos
        distance_from_sol = (x**2 + y**2 + z**2) ** 0.5

        logger.debug(f"Position: [{x:.2f}, {y:.2f}, {z:.2f}]")
        logger.debug(f"Distance from Sol: {distance_from_sol:.2f} ly")

        # Check if undiscovered
        if entry.get('Population', 0) == 0:
            logger.info("Uninhabited system!")

    return None
```

### Scan Detection

```python
def journal_entry(cmdr, is_beta, system, station, entry, state) -> Optional[str]:
    """Track scans."""
    if entry['event'] == 'Scan':
        body_name = entry['BodyName']
        body_id = entry['BodyID']

        # Check body type
        if 'StarType' in entry:
            # Star scan
            star_type = entry['StarType']
            star_class = entry.get('StarClass', star_type)
            logger.info(f"Scanned star: {body_name} ({star_class})")

        elif 'PlanetClass' in entry:
            # Planet scan
            planet_class = entry['PlanetClass']
            landable = entry.get('Landable', False)
            terraform = entry.get('TerraformState')

            logger.info(f"Scanned planet: {body_name} ({planet_class})")

            if landable:
                logger.info("  - Landable!")

            if terraform:
                logger.info(f"  - Terraform state: {terraform}")

            # Check for valuable bodies
            if planet_class in ['Earthlike body', 'Water world', 'Ammonia world']:
                logger.info(f"  - VALUABLE BODY: {planet_class}")

    elif entry['event'] == 'SAAScanComplete':
        # Detailed surface scan complete
        body_name = entry['BodyName']
        efficiency = entry.get('ProbesUsed', 0)

        logger.info(f"Surface scan complete: {body_name} ({efficiency} probes)")

    return None
```

### Codex Entry Tracking

```python
discoveries: Dict[str, int] = {}

def journal_entry(cmdr, is_beta, system, station, entry, state) -> Optional[str]:
    """Track Codex discoveries."""
    if entry['event'] == 'CodexEntry':
        name = entry['Name']
        name_loc = entry.get('Name_Localised', name)
        category = entry['Category']
        sub_category = entry.get('SubCategory', '')
        system_name = entry.get('System', system)

        # Track discoveries
        key = f"{category}/{sub_category}/{name}"
        discoveries[key] = discoveries.get(key, 0) + 1
        count = discoveries[key]

        logger.info(f"Codex entry: {name_loc}")
        logger.info(f"  Category: {category} / {sub_category}")
        logger.info(f"  System: {system_name}")
        logger.info(f"  Total found: {count}")

        # Check if first discovery
        if entry.get('IsNewEntry', False):
            logger.info("  *** FIRST DISCOVERY ***")

    return None
```

### Docking Handler

```python
def journal_entry(cmdr, is_beta, system, station, entry, state) -> Optional[str]:
    """Handle docking events."""
    if entry['event'] == 'Docked':
        station_name = entry['StationName']
        station_type = entry['StationType']
        market_id = entry['MarketID']

        logger.info(f"Docked at {station_name}")
        logger.info(f"  Type: {station_type}")
        logger.info(f"  Market ID: {market_id}")

        # Check station services
        services = entry.get('StationServices', [])
        if 'Refuel' in services:
            logger.debug("  - Refuel available")
        if 'Repair' in services:
            logger.debug("  - Repair available")
        if 'Market' in services:
            logger.debug("  - Market available")
        if 'BlackMarket' in services:
            logger.debug("  - Black Market available")

        # Check for fleet carrier
        if station_type == 'FleetCarrier':
            logger.info("  Fleet Carrier!")

    elif entry['event'] == 'Undocked':
        station_name = entry['StationName']
        logger.info(f"Undocked from {station_name}")

    return None
```

---

## UI Examples

### Simple Status Display

```python
status_label: Optional[tk.Label] = None

def plugin_app(parent: tk.Frame) -> Tuple[tk.Label, tk.Label]:
    global status_label

    label = tk.Label(parent, text="Status:")
    status_label = tk.Label(parent, text="Ready")

    return label, status_label

def journal_entry(...):
    global status_label

    if entry['event'] == 'FSDJump':
        if status_label:
            status_label['text'] = entry['StarSystem']
            status_label['foreground'] = "green"
```

### Frame with Multiple Widgets

```python
from theme import theme

plugin_frame: Optional[tk.Frame] = None
system_label: Optional[tk.Label] = None
jumps_label: Optional[tk.Label] = None
scans_label: Optional[tk.Label] = None

jump_count: int = 0
scan_count: int = 0

def plugin_app(parent: tk.Frame) -> tk.Frame:
    global plugin_frame, system_label, jumps_label, scans_label

    plugin_frame = tk.Frame(parent)
    plugin_frame.columnconfigure(1, weight=1)

    # Current system
    row = 0
    tk.Label(plugin_frame, text="System:").grid(row=row, column=0, sticky=tk.W)
    system_label = tk.Label(plugin_frame, text="Unknown")
    system_label.grid(row=row, column=1, sticky=tk.W)

    # Jump counter
    row += 1
    tk.Label(plugin_frame, text="Jumps:").grid(row=row, column=0, sticky=tk.W)
    jumps_label = tk.Label(plugin_frame, text=str(jump_count))
    jumps_label.grid(row=row, column=1, sticky=tk.W)

    # Scan counter
    row += 1
    tk.Label(plugin_frame, text="Scans:").grid(row=row, column=0, sticky=tk.W)
    scans_label = tk.Label(plugin_frame, text=str(scan_count))
    scans_label.grid(row=row, column=1, sticky=tk.W)

    # Apply theme
    theme.update(plugin_frame)

    return plugin_frame

def journal_entry(...):
    global jump_count, scan_count

    if entry['event'] == 'FSDJump':
        jump_count += 1
        if system_label:
            system_label['text'] = entry['StarSystem']
        if jumps_label:
            jumps_label['text'] = str(jump_count)

    elif entry['event'] == 'Scan':
        scan_count += 1
        if scans_label:
            scans_label['text'] = str(scan_count)
```

### Rotating Multi-Row Status

```python
from disco2.widgets import RotatingMultiLabel

status_rows: Optional[RotatingMultiLabel] = None

def plugin_app(parent: tk.Frame) -> RotatingMultiLabel:
    global status_rows

    status_rows = RotatingMultiLabel(parent, capacity=5)
    status_rows.config(relief=tk.GROOVE, borderwidth=2)
    status_rows.set("Ready", foreground="green")
    status_rows.set("Waiting for events...")

    return status_rows

def journal_entry(...):
    global status_rows

    if status_rows and entry['event'] == 'FSDJump':
        status_rows.set(
            f"Jump to {entry['StarSystem']}",
            foreground="cyan",
            background="black",
        )
    elif status_rows and entry['event'] == 'Docked':
        status_rows.set(
            f"Docked at {entry['StationName']}",
            foreground="yellow",
        )
```

### Button with Callback

```python
from disco2.jsktoolbox.tktool.widgets import CreateToolTip

def plugin_app(parent: tk.Frame) -> ttk.Button:
    button = ttk.Button(
        parent,
        text="Export Discoveries",
        command=on_export_click
    )

    # Add tooltip
    CreateToolTip(button, "Export discoveries to file")

    return button

def on_export_click():
    """Handle button click."""
    try:
        export_discoveries()
        plug.show_error("Export complete!")  # Shows as success message
    except Exception as e:
        plug.show_error(f"Export failed: {e}")
```

### Settings with Validation

```python
setting_apikey: Optional[tk.StringVar] = None
setting_interval: Optional[tk.IntVar] = None

def plugin_prefs(parent, cmdr, is_beta) -> nb.Frame:
    global setting_apikey, setting_interval

    # Load settings
    setting_apikey = tk.StringVar(value=config.get_str('plugin.apikey', ''))
    setting_interval = tk.IntVar(value=config.get_int('plugin.interval', 60))

    frame = nb.Frame(parent)
    frame.columnconfigure(1, weight=1)

    # API Key
    row = 0
    nb.Label(frame, text="API Key:").grid(row=row, column=0, sticky=tk.W)
    entry = nb.Entry(frame, textvariable=setting_apikey, width=40)
    entry.grid(row=row, column=1, sticky=tk.EW)

    # Interval with validation
    row += 1
    nb.Label(frame, text="Update Interval (seconds):").grid(row=row, column=0, sticky=tk.W)

    # Spinbox for numeric input
    spinbox = tk.Spinbox(
        frame,
        from_=10,
        to=3600,
        textvariable=setting_interval,
        width=10
    )
    spinbox.grid(row=row, column=1, sticky=tk.W)

    return frame

def prefs_changed(cmdr, is_beta):
    global setting_apikey, setting_interval

    # Validate and save
    apikey = setting_apikey.get().strip()
    interval = setting_interval.get()

    # Validation
    if apikey and len(apikey) < 10:
        plug.show_error("API key too short")
        return

    if interval < 10:
        plug.show_error("Interval must be at least 10 seconds")
        setting_interval.set(10)
        return

    # Save
    config.set('plugin.apikey', apikey)
    config.set('plugin.interval', interval)

    logger.info(f"Settings saved: interval={interval}s")
```

---

## Background Worker Examples

### Simple Worker with Queue

```python
from queue import Queue
from threading import Thread, Event

work_queue: Queue = Queue()
worker_thread: Optional[Thread] = None
stop_event: Event = Event()

def plugin_start3(plugin_dir: str) -> str:
    global worker_thread

    # Start worker
    stop_event.clear()
    worker_thread = Thread(target=worker, daemon=False)
    worker_thread.start()

    return "Plugin"

def worker():
    """Background worker."""
    while not stop_event.is_set():
        try:
            item = work_queue.get(timeout=0.5)
            process_item(item)
        except:
            pass

def journal_entry(...):
    # Queue work
    work_queue.put(entry)
    return None

def plugin_stop():
    global worker_thread
    stop_event.set()
    if worker_thread:
        worker_thread.join(timeout=5)
```

### Worker with Multiple Queues

```python
from queue import Queue
from threading import Thread, Event

upload_queue: Queue = Queue()
download_queue: Queue = Queue()
worker_thread: Optional[Thread] = None
stop_event: Event = Event()

def worker():
    """Multi-queue worker."""
    while not stop_event.is_set():
        # Check upload queue
        try:
            item = upload_queue.get_nowait()
            upload_item(item)
        except:
            pass

        # Check download queue
        try:
            item = download_queue.get_nowait()
            download_item(item)
        except:
            pass

        # Sleep briefly
        time.sleep(0.1)
```

### Worker with Event Generate

```python
from config import config

plugin_frame: Optional[tk.Frame] = None
result_label: Optional[tk.Label] = None

def plugin_app(parent: tk.Frame) -> tk.Frame:
    global plugin_frame, result_label

    plugin_frame = tk.Frame(parent)

    # Bind event
    plugin_frame.bind_all('<<PluginResult>>', on_result)

    result_label = tk.Label(plugin_frame, text="")
    result_label.pack()

    return plugin_frame

def on_result(event):
    """Handle result from worker (main thread)."""
    global result_label
    if result_label:
        result_label['text'] = "Upload complete!"
        result_label['foreground'] = "green"

def worker():
    """Background worker."""
    global plugin_frame

    while not stop_event.is_set():
        try:
            item = work_queue.get(timeout=0.5)

            # Process
            process_item(item)

            # Signal main thread (check shutdown!)
            if plugin_frame and not config.shutting_down:
                plugin_frame.event_generate('<<PluginResult>>', when='tail')

        except:
            pass
```

---

## Testing Examples

### Test Configuration

```python
# tests/test_config.py
import pytest
from config import config

def test_store_and_retrieve():
    """Test config storage."""
    config.set('test.value', 42)
    assert config.get_int('test.value') == 42

    config.set('test.text', 'hello')
    assert config.get_str('test.text') == 'hello'

    # Cleanup
    config.delete('test.value')
    config.delete('test.text')

def test_defaults():
    """Test default values."""
    value = config.get_int('nonexistent.key', default=99)
    assert value == 99

    text = config.get_str('nonexistent.key', default='default')
    assert text == 'default'
```

### Test Journal Processing

```python
# tests/test_journal.py
import pytest
from load import journal_entry

def test_fsd_jump():
    """Test FSD jump processing."""
    entry = {
        'event': 'FSDJump',
        'StarSystem': 'Sol',
        'SystemAddress': 10477373803,
        'StarPos': [0.0, 0.0, 0.0],
        'JumpDist': 15.5
    }

    state = {}

    result = journal_entry(
        cmdr='Test',
        is_beta=False,
        system='Sol',
        station=None,
        entry=entry,
        state=state
    )

    assert result is None  # No error

def test_scan_processing():
    """Test scan event."""
    entry = {
        'event': 'Scan',
        'BodyName': 'Sol A',
        'BodyID': 1,
        'StarType': 'G'
    }

    result = journal_entry(
        cmdr='Test',
        is_beta=False,
        system='Sol',
        station=None,
        entry=entry,
        state={}
    )

    assert result is None
```

### Test Worker Thread

```python
# tests/test_worker.py
import pytest
import time
from threading import Event
from queue import Queue

def test_worker_processing():
    """Test background worker."""
    test_queue = Queue()
    stop_event = Event()
    results = []

    def test_worker():
        while not stop_event.is_set():
            try:
                item = test_queue.get(timeout=0.1)
                results.append(item * 2)
            except:
                pass

    # Start worker
    from threading import Thread
    worker = Thread(target=test_worker)
    worker.start()

    # Send work
    test_queue.put(1)
    test_queue.put(2)
    test_queue.put(3)

    # Wait for processing
    time.sleep(0.5)

    # Stop worker
    stop_event.set()
    worker.join(timeout=1)

    # Check results
    assert results == [2, 4, 6]
```

---

## Additional Resources

- [Dependencies Documentation](DEPENDENCIES.md)
- [Plugin API Reference](PLUGIN_API.md)
- [EDMC GitHub](https://github.com/EDCD/EDMarketConnector)

---

**Document Version:** 1.0  
**Last Updated:** 2025-10-19  
**Maintained By:** Jacek 'Szumak' Kotlarski
