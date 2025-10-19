# EDMC-Disco2 Plugin Dependencies Documentation

**Author:**  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>  
**Created:** 2025-10-19  
**Purpose:** Comprehensive documentation of plugin dependencies and architecture

---

## Table of Contents

1. [Overview](#overview)
2. [External Dependencies](#external-dependencies)
3. [EDMC API Dependencies](#edmc-api-dependencies)
4. [Internal Dependencies](#internal-dependencies)
5. [Development Dependencies](#development-dependencies)
6. [Dependency Graph](#dependency-graph)
7. [Best Practices](#best-practices)
8. [Quick Reference](#quick-reference)
9. [Troubleshooting](#troubleshooting)

---

## Overview

The `edmc_disco2` plugin is designed for Elite Dangerous Market Connector (EDMC) to track discoveries and exploration data. It integrates with EDMC's plugin system and uses custom tooling from the `jsktoolbox` library.

**Key Architecture Components:**
- **Plugin Entry Point:** `load.py` - Main interface with EDMC
- **Core Engine:** `disco2/engines.py` - Application logic and journal processing
- **Logging System:** `disco2/jsktoolbox/edmctool/logs2.py` - Advanced logging infrastructure
- **Data Management:** `disco2/jsktoolbox/basetool/data.py` - Type-safe data storage (BData)

### ⚠️ External Libraries - READ ONLY

**CRITICAL:** The following directories contain **local copies** of external libraries:

- **`disco2/jsktoolbox/`** - JskToolBox utility library
- **`disco2/pony312/`** - Pony ORM library

**These directories are READ-ONLY:**
- ❌ **DO NOT MODIFY** - Changes will be overwritten from repository
- ❌ **DO NOT CUSTOMIZE** - Local modifications will be lost on sync
- ✅ **USE AS-IS** - Import and use provided APIs only

**If you need modifications or API extensions:**
1. Document the requirement in [TODO.md](../TODO.md)
2. Submit feature request to library maintainer
3. Wait for upstream changes
4. Never modify local copies directly

---

## External Dependencies

### EDMC Host Application

**Location:** `../../EDMarketConnector/`  
**Required Version:** 5.0.0+  
**Python Version:** 3.11+

The plugin relies on EDMC's plugin API and must be placed in EDMC's plugins directory:
- **Windows:** `%LOCALAPPDATA%\EDMarketConnector\plugins\edmc_disco2\`
- **Mac:** `~/Library/Application Support/EDMarketConnector/plugins/edmc_disco2/`
- **Linux:** `~/.local/share/EDMarketConnector/plugins/edmc_disco2/`

### Python Standard Library Modules

The following standard library modules are used:

```python
# Core modules
import sys
import os
import pathlib
import logging
import threading
import time
from typing import Dict, Any, Optional, Union, Tuple, List
from queue import Queue
from inspect import currentframe

# GUI modules (via EDMC)
import tkinter as tk
from tkinter import ttk
```

**Note:** All standard library dependencies are guaranteed to be available in EDMC's Python environment.

---

## EDMC API Dependencies

### Core EDMC Modules

The plugin uses the following EDMC modules (all are officially supported for plugin use):

#### 1. `config` Module

**Purpose:** Configuration management and application metadata  
**Import:** `from config import config, appname, applongname, appcmdname, appversion, copyright`

**Available API:**

```python
# Configuration access
config.get_str(key: str, default: str = "") -> str
config.get_int(key: str, default: int = 0) -> int
config.get_bool(key: str, default: bool = False) -> bool
config.get_list(key: str, default: list = []) -> list
config.set(key: str, value: Any) -> None
config.delete(key: str) -> None

# Application state
config.shutting_down: bool  # Property, not function!

# Metadata
appname: str              # "EDMarketConnector"
applongname: str          # Full application name
appcmdname: str           # "EDMC"
appversion() -> Version   # semantic_version.Version object
copyright: str            # Copyright notice
```

**Plugin Usage Example:**

```python
from config import config

# Store plugin settings (use unique prefix!)
config.set('disco2.loglevel', 'INFO')
config.set('disco2.logbackupcount', 7)
config.set('disco2.logmaxfilesize', 128 * 1024)

# Retrieve plugin settings
log_level = config.get_str('disco2.loglevel', default='INFO')
backup_count = config.get_int('disco2.logbackupcount', default=7)
enabled = config.get_bool('disco2.enabled', default=True)

# Check shutdown state
if not config.shutting_down:
    # Safe to generate events
    pass
```

**Important Notes:**
- Always use a unique prefix for plugin settings (e.g., `disco2.*`)
- `config.shutting_down` is a **property**, not a function - do NOT call it with `()`
- Settings persist between EDMC restarts

---

#### 2. `l10n` Module

**Purpose:** Localization and number formatting  
**Import:** `import l10n` and `import functools`

**Available API:**

```python
# Plugin localization setup
import l10n
import functools

plugin_tl = functools.partial(l10n.translations.tl, context=__file__)

# Usage in code
label_text = plugin_tl("Discovery")
button_text = plugin_tl("Scan System")

# Number formatting
from l10n import Locale
number_str = Locale.string_from_number(42000.5, 2)  # "42,000.50" (locale-aware)
number = Locale.number_from_string("42,000.50")     # 42000.5
```

**Translation Files:**
- Location: `L10n/<language_code>.strings`
- Format: macOS/iOS `.strings` format (UTF-8)
- Generate template: Run `l10n.py` in plugin folder

---

#### 3. `theme` Module

**Purpose:** UI theming to match EDMC appearance  
**Import:** `from theme import theme`

**Available API:**

```python
from theme import theme

# Update widget colors to match current theme
frame = tk.Frame(parent)
label = tk.Label(frame, text="Status")
theme.update(frame)  # Applies theme to frame and children

# Access theme colors directly
fg_color = theme.foreground
bg_color = theme.background
```

---

#### 4. `myNotebook` Module

**Purpose:** Notebook widgets for settings dialog  
**Import:** `import myNotebook as nb`

**Available API:**

```python
import myNotebook as nb

# Create settings frame
def plugin_prefs(parent: nb.Notebook, cmdr: str, is_beta: bool) -> nb.Frame:
    frame = nb.Frame(parent)
    
    # Add widgets
    nb.Label(frame, text="Settings:").grid(row=0, column=0, sticky=tk.W)
    nb.Checkbutton(frame, text="Enable feature", variable=my_var).grid(row=1, column=0)
    nb.Entry(frame, textvariable=my_entry_var).grid(row=2, column=0)
    
    return frame
```

---

#### 5. `monitor` Module

**Purpose:** Game state monitoring  
**Import:** `from monitor import monitor`

**Available API:**

```python
from monitor import monitor

# Check if game is running
if monitor.game_running():
    # Game is active
    pass

# Check if in Live galaxy (not Legacy/Beta)
if monitor.is_live_galaxy():
    # Player is in Live galaxy
    pass
```

**Important:** `game_running()` is a **function** - must be called with `()`

---

#### 6. `companion` Module (CAPI)

**Purpose:** Frontier CAPI data types  
**Import:** `from companion import CAPIData, SERVER_LIVE, SERVER_LEGACY, SERVER_BETA`

**Available API:**

```python
from companion import CAPIData, SERVER_LIVE, SERVER_LEGACY, SERVER_BETA

def cmdr_data(data: CAPIData, is_beta: bool) -> None:
    # Access CAPI data
    commander_name = data['commander']['name']
    
    # Check data source
    if data.source_host == SERVER_LIVE:
        # Live galaxy data
        pass
    elif data.source_host == SERVER_BETA:
        # Beta galaxy data
        pass
    elif data.source_host == SERVER_LEGACY:
        # Legacy galaxy data
        pass
    
    # Request commander name (may differ if CAPI was slow)
    original_cmdr = data.request_cmdr
```

---

#### 7. `edmc_data` Module

**Purpose:** Static game data and constants  
**Import:** `import edmc_data`

**Available Constants:**

```python
import edmc_data

# Status.json flags (dashboard_entry)
if entry['Flags'] & edmc_data.FlagsHardpointsDeployed:
    # Hardpoints deployed
    pass

if entry['Flags'] & edmc_data.FlagsDocked:
    # Docked at station
    pass

if entry['Flags'] & edmc_data.FlagsLandingGearDown:
    # Landing gear deployed
    pass

# Other useful constants
DEBUG_WEBSERVER_HOST = edmc_data.DEBUG_WEBSERVER_HOST
DEBUG_WEBSERVER_PORT = edmc_data.DEBUG_WEBSERVER_PORT
```

---

#### 8. `plug` Module

**Purpose:** Plugin error reporting  
**Import:** `import plug`

**Available API:**

```python
import plug

# Show error in EDMC status bar
plug.show_error("Discovery data upload failed")

# Error will:
# - Display in status bar (briefly, shared with other plugins)
# - Play error sound (if not muted)
# - Appear in EDMC log
```

---

#### 9. `ttkHyperlinkLabel` Module

**Purpose:** Clickable hyperlink labels  
**Import:** `from ttkHyperlinkLabel import HyperlinkLabel`

**Available API:**

```python
from ttkHyperlinkLabel import HyperlinkLabel

# Create clickable link
link = HyperlinkLabel(
    parent,
    text="View on EDSM",
    url="https://www.edsm.net/",
    underline=True
)
link.grid(row=0, column=0)
```

---

### EDMC Plugin Lifecycle Hooks

For complete documentation of plugin hooks, see [PLUGIN_API.md](PLUGIN_API.md).

#### Required Functions

**`plugin_start3(plugin_dir: str) -> str`** - Initialize plugin  
**Returns:** Internal plugin name

#### Optional Functions

**`plugin_stop() -> None`** - Cleanup on shutdown  
**`plugin_app(parent: tk.Frame) -> Widget`** - Add UI to main window  
**`plugin_prefs(parent, cmdr, is_beta) -> Frame`** - Settings tab  
**`prefs_changed(cmdr, is_beta) -> None`** - Save settings  
**`journal_entry(...) -> Optional[str]`** - Process journal events  
**`dashboard_entry(...) -> Optional[str]`** - Process Status.json  
**`cmdr_data(data, is_beta) -> Optional[str]`** - Process CAPI data

---

## Internal Dependencies

### Disco2 Core Modules

#### 1. `disco2/__init__.py`

**Purpose:** Package initialization and lazy loading

**Exports:**

```python
from disco2 import App, Disco2, EdJournalDispatcher

# Plugin metadata
from disco2 import (
    __author__,
    __author_email__,
    __plugin_name__,
    __version_info__,
    __version_string__
)
```

---

#### 2. `disco2/engines.py`

**Purpose:** Core application and journal processing logic

**Documentation:** See [ENGINES.md](ENGINES.md) for complete reference

**Key Classes:**

##### `App` Class

Application lifecycle manager providing logging infrastructure and plugin configuration.

```python
from disco2 import App

app = App()

# Configuration
app.plugin_dir = "/path/to/plugin"
app.debug = True

# Configure logging engines
app.logger_engine_config.Console.levels = "INFO"
app.logger_engine_config.File.levels = "DEBUG"
app.logger_engine_config.File.backup_count = 7
app.logger_engine_config.File.max_file_size = 128 * 1024

# Initialize and start services
app.commit()  # Create logging server
app.start()   # Start background threads

# Access plugin metadata
log_server = app.logging_server
plugin_name = app.plugin_name
plugin_version = app.plugin_version
plugin_dir = app.plugin_dir

# Cleanup on shutdown
app.stop()
```

**Key Properties:**
- `logging_server` - Active LoggingServer instance
- `logger_engine_config` - LoggerEngineConfig for configuration
- `debug` - Debug mode flag
- `plugin_name` - Plugin name from metadata
- `plugin_version` - Plugin version string
- `plugin_author` - Author name
- `plugin_author_email` - Author email
- `plugin_dir` - Plugin directory path

**Lifecycle:** Initialize → Configure → Commit → Start → Stop

---

##### `Disco2` Class

Main plugin controller coordinating journal event processing.

```python
from disco2 import Disco2

disco = Disco2(server=app.logging_server)

# Logging (via LoggingComponentMixin)
disco.logger.message_info = "Plugin started"
disco.logger.message_debug = f"Processing event: {event_type}"
disco.logger.message_warning = "Unusual condition detected"
disco.logger.message_error = "Error occurred during processing"

# Dispatch journal events to background worker
disco.journal_dispatcher(cmdr="CMDR Name", journal=journal_entry)
```

**Features:**
- Automatic logger attachment via LoggingComponentMixin
- Non-blocking journal event dispatching
- Background worker management

---

##### `EdJournalDispatcher` Class

Background journal event processor with queue-based event handling.

```python
from disco2 import EdJournalDispatcher

# Create dispatcher (automatically created by Disco2)
dispatcher = EdJournalDispatcher(server=app.logging_server)

# Queue journal events (done by Disco2.journal_dispatcher)
dispatcher.queue.put(("CMDR Name", journal_entry))

# Override processing logic in subclass
class CustomDispatcher(EdJournalDispatcher):
    def _process_entry(self, cmdr: str, journal: Dict[str, Any]) -> None:
        """Custom event processing."""
        event_type = journal.get('event')
        self.logger.message_info = f"Processing {event_type} for {cmdr}"
        # Add custom logic here
```

**Features:**
- Thread-based background processing (ThBaseObject)
- Queue-based event handling
- Automatic logger attachment
- Extensible via _process_entry() override

**Note:** EdJournalDispatcher is managed by Disco2. Direct instantiation not typically needed.

---

#### 3. `disco2/logs.py`

**Purpose:** Background worker example

**Key Classes:**

```python
from disco2.logs import LogsBackgroundWorker

worker = LogsBackgroundWorker(
    server=app.logging_server,
    worker_id=1,
    interval=0.5,
    debug=True
)

worker.start()  # Start background thread
worker.stop()   # Stop and wait for completion
```

---

### JskToolBox Library

Custom utility library included with the plugin.

**⚠️ CRITICAL - READ ONLY LIBRARY:**

The `disco2/jsktoolbox/` directory contains a **local copy** of an external library:
- ❌ **DO NOT MODIFY** - All changes will be overwritten during repository sync
- ❌ **DO NOT CUSTOMIZE** - Local modifications will be lost
- ✅ **USE AS-IS** - Import and use provided APIs only

**If you need API modifications or extensions:**
1. Document the requirement in [../TODO.md](../TODO.md) under "JskToolBox API Extensions"
2. Submit feature request to library maintainer
3. Wait for upstream changes
4. Never modify local copy directly

**Library Source:** External repository (synchronized periodically)  
**Sync Policy:** One-way sync (repository → plugin)  
**Modification Policy:** Upstream only

---

#### Core Modules

##### 1. `jsktoolbox.basetool.data` - BData

Type-safe dictionary storage with constraint validation.

```python
from disco2.jsktoolbox.basetool.data import BData

class MyClass(BData):
    def __init__(self):
        # Register type in setter
        self._set_data("counter", 0, set_default_type=int)
        self._set_data("name", "default", set_default_type=str)
        self._set_data("optional", None, set_default_type=Optional[str])
    
    @property
    def counter(self) -> int:
        # Getter doesn't use set_default_type
        return self._get_data("counter", default_value=0)
    
    @counter.setter
    def counter(self, value: int) -> None:
        # Type is already registered, validates against it
        self._set_data("counter", value)
    
    # Complex types
    def set_config(self, config: Dict[str, int]) -> None:
        self._set_data("config", config, set_default_type=Dict[str, int])
    
    def set_items(self, items: List[str]) -> None:
        self._set_data("items", items, set_default_type=List[str])

# Usage
obj = MyClass()
obj.counter = 42  # OK
obj.counter = "text"  # Raises TypeError

# Additional methods
value_copy = obj._copy_data("counter")  # Deep copy
obj._delete_data("counter")  # Remove value and type constraint
obj._clear_data("counter")  # Remove value, keep type constraint
```

**Rules:**
1. Register types in setters with `set_default_type`
2. Getters don't use `set_default_type` (deprecated)
3. Type once set is immutable (requires `_delete_data` to change)
4. `set_default_type=None` preserves existing type
5. Supports `Optional[T]`, `Dict[K, V]`, `List[T]`, `Union`, nesting

---

##### 2. `jsktoolbox.attribtool` - ReadOnlyClass

Immutable keys metaclass.

```python
from disco2.jsktoolbox.attribtool import ReadOnlyClass

# Pattern 1: Inside class (class scope)
class MyClass(BData):
    class _Keys(object, metaclass=ReadOnlyClass):
        DATA: str = "data"
        CONFIG: str = "config"

# Pattern 2: Module level (shared in module)
class _Keys(object, metaclass=ReadOnlyClass):
    SHARED_KEY: str = "shared"

# Pattern 3: Public (project-wide)
class ProjectKeys(object, metaclass=ReadOnlyClass):
    APP_NAME: str = "app_name"
    VERSION: str = "version"

# Usage
class MyClass(BData):
    class _Keys(object, metaclass=ReadOnlyClass):
        COUNTER: str = "counter"
    
    def __init__(self):
        self._set_data(self._Keys.COUNTER, 0, set_default_type=int)
```

---

##### 3. `jsktoolbox.raisetool` - Raise

Exception raising with context.

```python
from inspect import currentframe
from disco2.jsktoolbox.raisetool import Raise

# CORRECT: Use 'raise' keyword
raise Raise.error(
    "Invalid value provided",
    ValueError,
    class_name=self._c_name,
    currentframe=currentframe()
)

# WRONG: Does nothing!
Raise.error("Invalid value", ValueError)  # Exception created but not raised
```

**Important:** `Raise.error()` creates an exception but doesn't raise it - always use `raise` keyword.

---

##### 4. `jsktoolbox.basetool.threads` - ThBaseObject

Base class for threading.

```python
from threading import Thread
from disco2.jsktoolbox.basetool.threads import ThBaseObject

# CORRECT: Use ThBaseObject instead of inheriting Thread directly
class Worker(ThBaseObject, Thread):
    def __init__(self):
        Thread.__init__(self, name="WorkerThread", daemon=False)
        self._stop_event = threading.Event()
    
    def run(self):
        while not self._stop_event.is_set():
            # Work
            time.sleep(0.1)
    
    def stop(self):
        self._stop_event.set()

# WRONG: Direct Thread inheritance
class Worker(Thread):  # Missing ThBaseObject
    pass
```

---

##### 5. `jsktoolbox.edmctool.logs2` - Logging System

Advanced logging infrastructure.

```python
from disco2.jsktoolbox.edmctool.logs2 import (
    LoggingServer,
    LoggingComponentMixin,
    LoggerEngineConfig
)

# 1. Configure logging
config = LoggerEngineConfig()
config.Console.levels = "INFO WARNING ERROR"
config.File.levels = "DEBUG INFO WARNING ERROR"
config.File.backup_count = 7
config.File.max_file_size = 128 * 1024  # 128 KB

# 2. Create server
server = LoggingServer(
    plugin_name="Disco2",
    log_file=Path("/path/to/log.log"),
    config=config,
    debug=True
)

# 3. Start server
server.start()

# 4. Create component with logging
class MyComponent(LoggingComponentMixin):
    def __init__(self, server: LoggingServer):
        self.attach_logger(server, name="MyComponent")
    
    def do_work(self):
        self.logger.message_info = "Working..."
        self.logger.message_debug = "Details..."
        self.logger.message_warning = "Be careful!"
        self.logger.message_error = "Something failed!"

# 5. Cleanup
server.stop()
```

**Log Levels:**
- `DEBUG` - Detailed diagnostic information
- `INFO` - General information messages
- `NOTICE` - Normal but significant condition
- `WARNING` - Warning messages
- `ERROR` - Error conditions
- `CRITICAL` - Critical conditions
- `ALERT` - Action must be taken immediately
- `EMERGENCY` - System is unusable

---

##### 6. `jsktoolbox.tktool` - Tkinter Utilities

UI helper widgets.

```python
from disco2.jsktoolbox.tktool.widgets import (
    CreateToolTip,
    VerticalScrolledTkFrame,
    StatusBarTkFrame
)

# Tooltip
button = tk.Button(parent, text="Click")
CreateToolTip(button, "This button does something")

# Scrolled frame
scrolled = VerticalScrolledTkFrame(parent)
scrolled.pack(fill=tk.BOTH, expand=True)

# Add widgets to scrolled.interior
label = tk.Label(scrolled.interior, text="Content")
label.pack()

# Status bar
status_bar = StatusBarTkFrame(parent)
status_bar.pack(side=tk.BOTTOM, fill=tk.X)
status_bar.set("Ready")
```

---

##### 7. `jsktoolbox.edmctool.ed_keys` - Elite Dangerous Keys

Journal event field constants.

```python
from disco2.jsktoolbox.edmctool.ed_keys import EDKeys

# Journal event names
if entry['event'] == EDKeys.FSD_JUMP:
    system = entry[EDKeys.STAR_SYSTEM]
    star_pos = entry[EDKeys.STAR_POS]

# Common fields
system_name = entry[EDKeys.STAR_SYSTEM]
system_address = entry[EDKeys.SYSTEM_ADDRESS]
timestamp = entry[EDKeys.TIMESTAMP]
```

---

##### 8. `jsktoolbox.systemtool` - System Utilities

File and path operations.

```python
from disco2.jsktoolbox.systemtool import PathChecker, Path

# Check/create directory
checker = PathChecker("/path/to/dir/")
if not checker.exists:
    if checker.create():
        print("Directory created")
    else:
        print("Failed to create directory")

# Path operations
log_path = Path("/path/to/file.log")
```

---

## Development Dependencies

### Testing and Code Quality

```toml
[tool.poetry.group.dev.dependencies]
black = "^24.8.0"        # Code formatter
pytest = "^8.4.2"         # Testing framework
pycodestyle = "^2.14.0"   # Style checker
mypy = "^1.18.2"          # Type checker
isort = "^7.0.0"          # Import sorter
pytest-cov = "^7.0.0"     # Coverage reporting
```

### Running Tests

```bash
# Run all tests
poetry run pytest

# Run with coverage
poetry run pytest --cov=disco2

# Run specific test
poetry run pytest tests/test_engines.py

# Style check
poetry run pycodestyle disco2/

# Type check
poetry run mypy disco2/

# Format code
poetry run black disco2/
```

---

## Dependency Graph

```
edmc_disco2 (Plugin)
├── EDMC Host Application
│   ├── config (configuration)
│   ├── l10n (localization)
│   ├── theme (UI theming)
│   ├── myNotebook (settings UI)
│   ├── monitor (game state)
│   ├── companion (CAPI)
│   ├── edmc_data (constants)
│   ├── plug (error reporting)
│   └── ttkHyperlinkLabel (UI widgets)
│
├── Python 3.11+ Standard Library
│   ├── tkinter (GUI)
│   ├── threading (concurrency)
│   ├── logging (basic logging)
│   ├── pathlib (paths)
│   ├── typing (type hints)
│   └── queue (thread communication)
│
├── disco2 (Core Plugin)
│   ├── __init__.py (exports)
│   ├── engines.py (App, Disco2, EdJournalDispatcher)
│   ├── data.py (data structures)
│   └── logs.py (background workers)
│
└── disco2.jsktoolbox (Utility Library)
    ├── basetool
    │   ├── data (BData - type-safe storage)
    │   └── threads (ThBaseObject - threading base)
    ├── attribtool (ReadOnlyClass - immutable keys)
    ├── raisetool (Raise - exception handling)
    ├── edmctool
    │   ├── logs2 (LoggingServer, LoggingComponentMixin)
    │   ├── ed_keys (EDKeys - journal constants)
    │   └── edsm_keys (EdsmKeys - EDSM constants)
    ├── tktool
    │   └── widgets (UI helpers)
    └── systemtool (PathChecker, file operations)
```

---

## Best Practices

### 1. Configuration Management

```python
# ✓ GOOD: Use unique prefix
config.set('disco2.enabled', True)
config.set('disco2.loglevel', 'INFO')

# ✗ BAD: Generic keys (may conflict)
config.set('enabled', True)
config.set('loglevel', 'INFO')
```

### 2. Threading

```python
# ✓ GOOD: Check shutdown before generating events
if not config.shutting_down:
    parent.event_generate('<<PluginUpdate>>', when='tail')

# ✗ BAD: Generating events during shutdown (causes hang)
parent.event_generate('<<PluginUpdate>>', when='tail')
```

### 3. Error Handling

```python
# ✓ GOOD: Return error string from callbacks
def journal_entry(...) -> Optional[str]:
    try:
        process_data()
        return None
    except Exception as e:
        return f"Error: {e}"

# ✓ GOOD: Use plug.show_error for async errors
def worker_thread():
    try:
        upload_data()
    except Exception as e:
        plug.show_error(f"Upload failed: {e}")
```

### 4. Type Safety with BData

```python
# ✓ GOOD: Register type in setter
def __init__(self):
    self._set_data("counter", 0, set_default_type=int)

@property
def counter(self) -> int:
    return self._get_data("counter", default_value=0)

@counter.setter
def counter(self, value: int) -> None:
    self._set_data("counter", value)  # Type already registered
```

### 5. Logging

```python
# ✓ GOOD: Use LoggingComponentMixin
class MyClass(LoggingComponentMixin):
    def __init__(self, server: LoggingServer):
        self.attach_logger(server, name="MyClass")
    
    def do_work(self):
        self.logger.message_info = "Working"

# ✗ BAD: Direct print statements
def do_work(self):
    print("Working")  # Not captured in logs properly
```

---

## Quick Reference

### Plugin Entry Point Template

```python
# load.py
from typing import Optional, Dict, Any
import tkinter as tk
from config import config
import myNotebook as nb
from disco2 import App, Disco2

app: Optional[App] = None
disco: Optional[Disco2] = None

def plugin_start3(plugin_dir: str) -> str:
    global app, disco
    
    # Initialize
    app = App()
    app.plugin_dir = plugin_dir
    app.logger_engine_config.Console.levels = config.get_str('disco2.loglevel', 'INFO')
    app.logger_engine_config.File.backup_count = config.get_int('disco2.logbackup', 7)
    
    app.commit()
    app.start()
    
    disco = Disco2(server=app.logging_server)
    disco.logger.message_info = "Plugin started"
    
    return app.plugin_name

def plugin_stop() -> None:
    global app, disco
    if disco:
        disco.logger.message_info = "Stopping plugin"
    if app:
        app.stop()

def plugin_app(parent: tk.Frame) -> tk.Widget:
    button = tk.Button(parent, text="Disco2")
    return button

def journal_entry(
    cmdr: str,
    is_beta: bool,
    system: Optional[str],
    station: Optional[str],
    entry: Dict[str, Any],
    state: Dict[str, Any]
) -> Optional[str]:
    global disco
    if disco:
        disco.journal_dispatcher(cmdr, entry)
    return None
```

---

## Troubleshooting

### Common Issues

**Issue:** "Plugin not loading"
- Check `plugin_start3()` function exists and returns string
- Check for syntax errors in `load.py`
- Check EDMC log: `%TEMP%\EDMarketConnector.log`

**Issue:** "Module not found"
- EDMC packages limited stdlib modules
- Package module with plugin or request addition
- Check `PLUGINS.md` for available imports

**Issue:** "Application hangs on shutdown"
- Check for `event_generate()` during shutdown
- Always check `config.shutting_down` before generating events
- Ensure threads are properly stopped in `plugin_stop()`

**Issue:** "TypeError from BData"
- Type registered with wrong value
- Type mismatch on assignment
- Use `_delete_data()` to clear type constraint

**Issue:** "Logger not working"
- Check `LoggingServer` started with `server.start()`
- Check `attach_logger()` called with correct server
- Check log level configuration allows message level

---

## Additional Resources

- [EDMC Plugin Documentation](https://github.com/EDCD/EDMarketConnector/blob/main/PLUGINS.md)
- [Elite Dangerous Journal Documentation](https://forums.frontier.co.uk/showthread.php/401661)
- [Plugin API Reference](PLUGIN_API.md)
- [Project Repository](../README.md)

---

**Document Version:** 1.0  
**Last Updated:** 2025-10-19  
**Maintained By:** Jacek 'Szumak' Kotlarski
