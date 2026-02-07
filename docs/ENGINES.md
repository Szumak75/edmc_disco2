# Disco2 Engines Module

**Source:** `disco2/engines.py`  
**Author:** Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>  
**Created:** 2025-03-22  
**Updated:** 2025-10-19

**Purpose:** Core application engine providing lifecycle management, logging infrastructure, and journal event processing for the Disco2 EDMC plugin.

---

## Table of Contents

1. [Overview](#overview)
2. [Module Architecture](#module-architecture)
3. [App Class](#app-class)
4. [Disco2 Class](#disco2-class)
5. [EdJournalDispatcher Class](#edjournaldispatcher-class)
6. [Usage Examples](#usage-examples)
7. [Integration with EDMC](#integration-with-edmc)

---

## Overview

The `disco2.engines` module provides the core application infrastructure for the Disco2 EDMC plugin. It implements a three-tier architecture:

1. **Application Layer** (`App`) - Manages plugin lifecycle, configuration, and services
2. **Controller Layer** (`Disco2`) - Coordinates journal event processing
3. **Worker Layer** (`EdJournalDispatcher`) - Background processing of journal events

The module integrates with the advanced logging system from `jsktoolbox.edmctool.logs2` to provide comprehensive logging capabilities with configurable outputs (console, file, queue-based message passing).

### Key Features

- **Lifecycle Management** - Handles plugin initialization, startup, and shutdown
- **Advanced Logging** - Queue-based logging server with multiple engines
- **Background Processing** - Non-blocking journal event processing via worker threads
- **Type-Safe Storage** - Uses BData for validated data storage with complex type support
- **Logging Components** - Mixin-based logger attachment for all components

---

## Module Architecture

```
┌─────────────────────────────────────────────┐
│              EDMC Plugin API                │
│         (load.py entry point)               │
└──────────────┬──────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────┐
│              App (Lifecycle)                │
│  ┌─────────────────────────────────────┐   │
│  │   LoggingServer (Background)        │   │
│  │  ┌───────────────────────────────┐  │   │
│  │  │ Console Engine │ File Engine  │  │   │
│  │  └───────────────────────────────┘  │   │
│  └─────────────────────────────────────┘   │
└──────────────┬──────────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────────┐
│      Disco2 (Journal Controller)            │
│  ┌─────────────────────────────────────┐   │
│  │   EdJournalDispatcher (Worker)      │   │
│  │  ┌───────────────────────────────┐  │   │
│  │  │        Event Queue            │  │   │
│  │  │  ┌─────────────────────────┐  │  │   │
│  │  │  │ Process Entry Handler   │  │  │   │
│  │  │  └──────────┬──────────────┘  │  │   │
│  │  └─────────────┼──────────────────┘  │   │
│  └────────────────┼─────────────────────┘   │
│                   │                          │
│                   ├─► screenshot_queue       │
│                   │   └─► ScreenshotProcessor│
│                   │                          │
│                   └─► database_queue         │
│                       └─► DbProcessor        │
└─────────────────────────────────────────────┘
```

### Component Responsibilities

- **App** - Initializes logging, manages plugin directory, provides configuration
- **LoggingServer** - Background thread handling all logging operations
- **Disco2** - Entry point for journal events, manages dispatcher
- **EdJournalDispatcher** - Queues and processes journal events, routes to specialized processors
- **ScreenshotProcessor** - Handles Screenshot events in dedicated thread (see [Modules](MODULES.md))
- **DbProcessor** - Background database operations

---

## App Class

The `App` class manages the plugin lifecycle and provides core services to other components.

### Class Definition

```python
class App(BData):
    """Disco2 application class.
    
    Manages plugin lifecycle, logging infrastructure, and configuration.
    Inherits from BData for type-safe data storage.
    """
```

### Initialization

```python
def __init__(self) -> None:
    """Initialize App object.
    
    Sets up default values for plugin directory, logging server,
    and logger engine configuration. Does not start services.
    """
```

**Initial State:**
- Plugin directory: `/tmp` (must be set before commit)
- Logging server: `None` (created during commit)
- Logger engine config: Default `LoggerEngineConfig()`

### Methods

#### commit()

```python
def commit(self) -> None:
    """Commit App initialization.
    
    Performs late initialization:
    - Creates logs directory if needed
    - Initializes LoggingServer with configuration
    - Prepares logging infrastructure
    
    Must be called after setting plugin_dir and before start().
    
    ### Raises:
    * IOError: Cannot create logs directory
    """
```

**Side Effects:**
- Creates `{plugin_dir}/logs/` directory
- Instantiates `LoggingServer` object
- Configures logging engines from `logger_engine_config`

#### start()

```python
def start(self) -> None:
    """Start application services.
    
    Starts the background logging server thread and allows
    other components to begin logging operations.
    
    Must be called after commit().
    """
```

**Side Effects:**
- Starts `LoggingServer` background thread
- Waits 0.2 seconds for server initialization
- Logging becomes available to all components

#### stop()

```python
def stop(self) -> None:
    """Stop application services.
    
    Cleanly shuts down the logging server, ensuring all
    pending log messages are processed before exit.
    
    Should be called from plugin_stop() in EDMC.
    """
```

**Side Effects:**
- Stops `LoggingServer` background thread
- Flushes pending log messages
- Sets logging server to `None`

### Properties

#### logging_server (read-only)

```python
@property
def logging_server(self) -> LoggingServer:
    """Get logging server.
    
    ### Returns:
    * LoggingServer - The active logging server instance.
    
    ### Raises:
    * RuntimeError: Logging server not properly initialized
    """
```

**Usage:** Pass to components that need logging capability.

#### logger_engine_config (read-only)

```python
@property
def logger_engine_config(self) -> LoggerEngineConfig:
    """Get logger engine config.
    
    ### Returns:
    * LoggerEngineConfig - The logger engine configuration object.
    
    ### Raises:
    * RuntimeError: Logger engine config not properly initialized
    """
```

**Usage:** Configure logging levels, file rotation, and output formats before calling `commit()`.

#### debug (read-write)

```python
@property
def debug(self) -> bool:
    """Get debug mode.
    
    ### Returns:
    * bool - The debug mode status (False if not set).
    """

@debug.setter
def debug(self, value: bool) -> None:
    """Set debug mode.
    
    ### Arguments:
    * value: bool - The debug mode to enable/disable.
    
    ### Raises:
    * ValueError: Invalid debug mode value (must be bool)
    """
```

**Usage:** Enable debug mode for verbose logging during development.

#### plugin_name (read-only)

```python
@property
def plugin_name(self) -> str:
    """Get plugin name.
    
    ### Returns:
    * str - The plugin name from module metadata.
    """
```

#### plugin_version (read-only)

```python
@property
def plugin_version(self) -> str:
    """Get plugin version.
    
    ### Returns:
    * str - The plugin version from module metadata.
    """
```

#### plugin_author (read-only)

```python
@property
def plugin_author(self) -> str:
    """Get plugin author.
    
    ### Returns:
    * str - The plugin author from module metadata.
    """
```

#### plugin_author_email (read-only)

```python
@property
def plugin_author_email(self) -> str:
    """Get plugin author email.
    
    ### Returns:
    * str - The plugin author email from module metadata.
    """
```

#### plugin_dir (read-write)

```python
@property
def plugin_dir(self) -> str:
    """Get plugin directory.
    
    ### Returns:
    * str - The absolute path to plugin directory.
    
    ### Raises:
    * RuntimeError: Plugin directory not properly initialized
    """

@plugin_dir.setter
def plugin_dir(self, value: str) -> None:
    """Set plugin directory.
    
    ### Arguments:
    * value: str - The absolute path to plugin directory.
    
    ### Raises:
    * ValueError: Invalid plugin directory (None, empty, or not string)
    """
```

**Usage:** Must be set from `plugin_start3(plugin_dir)` before calling `commit()`.

---

## Disco2 Class

The `Disco2` class serves as the main controller for journal event processing.

### Class Definition

```python
class Disco2(LoggingComponentMixin):
    """Disco2 main class.
    
    Coordinates journal event processing by dispatching events
    to background worker for non-blocking operation.
    
    Inherits LoggingComponentMixin for logger attachment.
    """
```

### Initialization

```python
def __init__(self, server: LoggingServer) -> None:
    """Initialize Disco2 object.
    
    ### Arguments:
    * server: LoggingServer - Active logging server for logger attachment.
    
    Creates internal EdJournalDispatcher for background processing.
    """
```

**Initialization Steps:**
1. Attaches logger with component name
2. Creates `EdJournalDispatcher` instance
3. Stores dispatcher in BData storage

### Methods

#### journal_dispatcher()

```python
def journal_dispatcher(self, cmdr: str, journal: Dict[str, Any]) -> None:
    """Dispatch journal events to background processor.
    
    Non-blocking method that queues journal events for
    processing by EdJournalDispatcher worker thread.
    
    ### Arguments:
    * cmdr: str - The current commander name.
    * journal: Dict[str, Any] - The journal event data.
    
    Call this method from EDMC's journal_entry() callback.
    """
```

**Thread Safety:** Safe to call from EDMC main thread. Events are queued for background processing.

### Protected Properties

#### _journal_dispatcher (read-only)

```python
@property
def _journal_dispatcher(self) -> EdJournalDispatcher:
    """Get journal dispatcher instance.
    
    ### Returns:
    * EdJournalDispatcher - The journal dispatcher worker.
    
    ### Raises:
    * RuntimeError: Journal dispatcher not properly initialized
    """
```

**Note:** This is a protected property (single underscore) accessible within the class and subclasses.

---

## EdJournalDispatcher Class

The `EdJournalDispatcher` class processes journal events in a background thread.

### Class Definition

```python
class EdJournalDispatcher(ThBaseObject, LoggingComponentMixin):
    """ED Journal dispatcher class.
    
    Background worker thread that processes queued journal events.
    
    Inherits:
    - ThBaseObject: Provides thread control (_stopped, stopped)
    - LoggingComponentMixin: Provides logger attachment
    """
```

### Initialization

```python
def __init__(self, server: LoggingServer) -> None:
    """Initialize EDJournalDispatcher object.
    
    ### Arguments:
    * server: LoggingServer - Active logging server for logger attachment.
    
    Creates journal event queue and attaches logger.
    """
```

**Initialization Steps:**
1. Attaches logger with component name
2. Creates `Queue` for journal events

### Properties

#### queue (read-only)

```python
@property
def queue(self) -> Queue:
    """Get journal dispatcher queue.
    
    ### Returns:
    * Queue - The journal event queue for dispatching events.
    
    ### Raises:
    * RuntimeError: Journal dispatcher queue not properly initialized
    
    Queue items are tuples: (cmdr: str, journal: Dict[str, Any])
    """
```

**Implementation:** The property validates queue existence and type before returning, ensuring safe access.

### Methods

#### _process_entry()

```python
def _process_entry(self, cmdr: str, journal: Dict[str, Any]) -> None:
    """Process single journal entry.
    
    ### Arguments:
    * cmdr: str - The current commander name.
    * journal: Dict[str, Any] - The journal event data.
    
    Routes events to specialized processors based on event type.
    Currently routes Screenshot events to ScreenshotProcessor via
    screenshot_dispatch_queue. Other events go to database_dispatch_queue.
    """
```

**Event Routing:**

```python
event_name = journal.get("event")

# Screenshot events → ScreenshotProcessor
if event_name == "Screenshot":
    self.screenshot_dispatch_queue.put((cmdr, journal))
    return

# All other events → DbProcessor
self.database_dispatch_queue.put((cmdr, journal))
```

See [Modules Documentation](MODULES.md) for details on specialized processors.

#### run()

```python
def run(self) -> None:
    """Run loop for background thread.
    
    Continuously processes queued journal events until
    thread is stopped via stopped flag.
    
    Blocks on queue.get() with 0.2 second timeout to allow
    periodic check of stopped flag.
    """
```

**Thread Behavior:**
- Runs in background thread
- Blocks on empty queue (0.2s timeout)
- Checks `self.stopped` flag each iteration
- Exits cleanly when stopped

---

## Usage Examples

### Complete Plugin Integration

```python
# load.py - EDMC plugin entry point
from typing import Dict, Any, Optional
from disco2.engines import App, Disco2
from config import config

# Global instances
app: Optional[App] = None
disco: Optional[Disco2] = None

def plugin_start3(plugin_dir: str) -> str:
    """Initialize plugin.
    
    ### Arguments:
    * plugin_dir: str - Plugin directory path.
    
    ### Returns:
    * str - Plugin name for EDMC.
    """
    global app, disco
    
    # Initialize application
    app = App()
    app.plugin_dir = plugin_dir
    
    # Configure logging from saved settings
    log_level = config.get_str('disco2.loglevel', default='INFO')
    app.logger_engine_config.Console.levels = log_level
    app.logger_engine_config.File.levels = log_level
    app.logger_engine_config.File.backup_count = config.get_int(
        'disco2.logbackup', default=7
    )
    
    # Commit configuration and start services
    app.commit()
    app.start()
    
    # Initialize main controller
    disco = Disco2(server=app.logging_server)
    disco.logger.message_info = f"Plugin {app.plugin_name} v{app.plugin_version} started"
    
    return app.plugin_name

def plugin_stop() -> None:
    """Cleanup on plugin shutdown."""
    global app, disco
    
    if disco:
        disco.logger.message_info = "Plugin stopping"
    
    if app:
        app.stop()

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
    * cmdr: str - Commander name
    * is_beta: bool - Beta galaxy
    * system: Optional[str] - Current system
    * station: Optional[str] - Current station
    * entry: Dict[str, Any] - Journal event
    * state: Dict[str, Any] - Game state
    
    ### Returns:
    * Optional[str] - Error message or None
    """
    global disco
    
    if disco:
        disco.journal_dispatcher(cmdr, entry)
    
    return None
```

### Custom Journal Processing

Extend `EdJournalDispatcher` to implement custom processing:

```python
from disco2.engines import EdJournalDispatcher
from disco2.jsktoolbox.edmctool.logs2 import LoggingServer
from typing import Dict, Any

class CustomDispatcher(EdJournalDispatcher):
    """Custom journal event processor."""
    
    def _process_entry(self, cmdr: str, journal: Dict[str, Any]) -> None:
        """Process journal entry with custom logic.
        
        ### Arguments:
        * cmdr: str - Current commander
        * journal: Dict[str, Any] - Journal event
        """
        event_type = journal.get('event', 'Unknown')
        
        # Log all events
        self.logger.message_debug = f"Processing {event_type} for {cmdr}"
        
        # Handle specific events
        if event_type == 'FSDJump':
            self._handle_jump(cmdr, journal)
        elif event_type == 'Scan':
            self._handle_scan(cmdr, journal)
        elif event_type == 'CodexEntry':
            self._handle_codex(cmdr, journal)
    
    def _handle_jump(self, cmdr: str, journal: Dict[str, Any]) -> None:
        """Handle FSD jump event."""
        system = journal.get('StarSystem', 'Unknown')
        self.logger.message_info = f"{cmdr} jumped to {system}"
    
    def _handle_scan(self, cmdr: str, journal: Dict[str, Any]) -> None:
        """Handle scan event."""
        body = journal.get('BodyName', 'Unknown')
        self.logger.message_info = f"{cmdr} scanned {body}"
    
    def _handle_codex(self, cmdr: str, journal: Dict[str, Any]) -> None:
        """Handle codex entry."""
        name = journal.get('Name', 'Unknown')
        self.logger.message_info = f"{cmdr} discovered {name}"

# Use custom dispatcher
from disco2.engines import Disco2 as BaseDisco2

class CustomDisco2(BaseDisco2):
    """Disco2 with custom dispatcher."""
    
    def __init__(self, server: LoggingServer) -> None:
        """Initialize with custom dispatcher."""
        # Attach logger
        self.attach_logger(server=server, name=self._c_name)
        
        # Create custom dispatcher
        from disco2.engines import _Keys
        self._set_data(
            key=_Keys.EJD,
            value=CustomDispatcher(server),
            set_default_type=CustomDispatcher,
        )

# In load.py
disco = CustomDisco2(server=app.logging_server)
```

### Configuring Logging

```python
from disco2.engines import App
from config import config

app = App()
app.plugin_dir = plugin_dir

# Configure console logging
app.logger_engine_config.Console.enabled = True
app.logger_engine_config.Console.levels = 'DEBUG'  # DEBUG, INFO, WARNING, ERROR

# Configure file logging
app.logger_engine_config.File.enabled = True
app.logger_engine_config.File.levels = 'INFO'
app.logger_engine_config.File.max_file_size = 256 * 1024  # 256 KB
app.logger_engine_config.File.backup_count = 10  # Keep 10 old logs

# Commit and start
app.commit()
app.start()
```

### Debug Mode

```python
from disco2.engines import App
from config import config

app = App()
app.plugin_dir = plugin_dir

# Enable debug mode
debug_enabled = config.get_bool('disco2.debug', default=False)
app.debug = debug_enabled

if app.debug:
    app.logger_engine_config.Console.levels = 'DEBUG'
    app.logger_engine_config.File.levels = 'DEBUG'

app.commit()
app.start()
```

---

## Integration with EDMC

### Plugin Lifecycle Integration

The engines module integrates with EDMC's plugin API through the following lifecycle:

```
1. EDMC loads plugin
   ↓
2. plugin_start3() called
   ↓
3. App() created and configured
   ↓
4. app.commit() - Initialize logging
   ↓
5. app.start() - Start services
   ↓
6. Disco2() created with logging server
   ↓
7. Plugin ready for journal events
   ↓
8. journal_entry() → disco.journal_dispatcher()
   ↓
9. Events queued for background processing
   ↓
10. EdJournalDispatcher processes in background
   ↓
11. plugin_stop() called on shutdown
   ↓
12. app.stop() - Clean shutdown
```

### Required EDMC Callbacks

```python
# load.py

def plugin_start3(plugin_dir: str) -> str:
    """REQUIRED: Initialize plugin."""
    # Setup App and Disco2
    pass

def plugin_stop() -> None:
    """RECOMMENDED: Clean shutdown."""
    # Call app.stop()
    pass

def journal_entry(cmdr, is_beta, system, station, entry, state):
    """OPTIONAL: Process journal events."""
    # Call disco.journal_dispatcher()
    pass
```

### Thread Safety Considerations

- **Main Thread:** `plugin_start3()`, `journal_entry()`, UI operations
- **Background Thread:** `LoggingServer.run()`, `EdJournalDispatcher.run()`
- **Thread-Safe Operations:**
  - `disco.journal_dispatcher()` - Queues events safely
  - `logger.message_*` - Queue-based logging
  - BData operations - Internal locks

**Best Practices:**
- Never block main thread with slow operations
- Use queues for cross-thread communication
- Always stop background threads in `plugin_stop()`
- Check `config.shutting_down` before UI updates

---

## See Also

- **[Plugin API Reference](PLUGIN_API.md)** - EDMC plugin API documentation
- **[Dependencies Documentation](DEPENDENCIES.md)** - Complete dependency reference
- **[Code Examples](EXAMPLES.md)** - More practical examples
- **[JskToolBox Documentation](../disco2/jsktoolbox/README.md)** - Utility library reference

---

**Document Version:** 1.0  
**Last Updated:** 2025-10-19  
**Maintained By:** Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
