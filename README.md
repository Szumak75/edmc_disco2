# EDMC-Disco2 Plugin

**Version:** 0.9.67
**Author:** Jacek 'Szumak' Kotlarski  
**License:** MIT

Elite Dangerous Market Connector (EDMC) plugin for tracking discoveries and exploration data.

---

## Recent Changes (v0.9.x)

**Package Refactoring:**

- `disco2/core.py` → `disco2/core/` package (`app.py`, `disco2.py`, `logs.py`)
- `disco2/data.py` → `disco2/data/` package (`config.py`, `starsystem.py`, `gfx.py`)
- `disco2/gfx_data.py` → `disco2/data/gfx.py`
- `disco2/dialogs.py` → `disco2/dialogs/` package (`form_container.py`, `main_dialog.py`)
- `disco2/widgets.py` → `disco2/widgets/` package (`labeled_entry.py`, `labeled_label.py`, `tabbed_form.py`, `rotating_label.py`, `rotating_multi_label.py`, `notes_editor.py`, `probes_dialog.py`)
- `disco2/config_panels.py` → `disco2/prefs/` package (`screenshot_config_panel.py`)
- `disco2/logs.py` → `disco2/core/logs.py`
- `disco2/models.py` → `disco2/models/` package (`system.py`, `body.py`, `signals.py`, `bio.py`, `codex.py`, `notes.py`, `probes.py`, `helpers.py`)
- All existing imports remain unchanged — each package's `__init__.py` re-exports everything
- SQLite journal_mode changed from `PERSIST` to `TRUNCATE` in `comm/db_processor.py`

---

## Features

- **Discovery Tracking** - Automatically tracks your exploration discoveries
- **Journal Processing** - Processes game journal events in real-time
- **Background Workers** - Non-blocking data processing
- **Advanced Logging** - Comprehensive logging system with multiple levels
- **Type-Safe Storage** - BData system for validated data storage

---

## Installation

1. Download the plugin
2. Extract to EDMC plugins directory:
   - **Windows:** `%LOCALAPPDATA%\EDMarketConnector\plugins\edmc_disco2\`
   - **Mac:** `~/Library/Application Support/EDMarketConnector/plugins/edmc_disco2/`
   - **Linux:** `~/.local/share/EDMarketConnector/plugins/edmc_disco2/`
3. Restart EDMC

---

## Documentation

### For Plugin Users

- [Installation Guide](#installation) - How to install and configure
- [User Manual](docs/USER_GUIDE.md) - How to use the plugin _(coming soon)_

### For Plugin Developers

Complete documentation for developing and extending the plugin:

- **[Communication Architecture](docs/COMM.md)** - Current queue and message model
  - Typed message boundary
  - Input routing and output broadcast
  - Database request-reply flow
  - Ordering and lifecycle semantics

- **[Engines Module](docs/ENGINES.md)** - Core application and dispatcher lifecycle
  - App class - Lifecycle management
  - Disco2 class - Journal controller
  - Dispatcher classes - Input and output processing
  - Logging infrastructure
  - Complete usage examples

- **[Modules Package](docs/MODULES.md)** - Specialized event processors
  - ScreenshotProcessor - Screenshot event handling
  - Modular architecture for event-specific processing
  - Queue-based communication patterns
  - Thread management and lifecycle

- **[Database Module](docs/DATABASE.md)** - Persistent storage and DB message flow
  - Database initialization and connection ownership
  - DbProcessor - Background database operations
  - Pony ORM integration
  - Schema definition and queries
  - Threading and queue architecture

- **[Messages Module](docs/MESSAGES.md)** - Current message class reference
  - Input, processing, GUI and query messages
  - Typed routing contracts
  - Remaining raw-payload migration boundaries

- **[Dependencies Documentation](docs/DEPENDENCIES.md)** - Comprehensive guide to all dependencies
  - EDMC API modules and their usage
  - Internal disco2 modules
  - JskToolBox library reference
  - Development dependencies
- **[Plugin API Reference](docs/PLUGIN_API.md)** - Fast reference for EDMC plugin API
  - Plugin lifecycle hooks
  - Configuration API
  - Journal events
  - State dictionary
  - UI integration
  - Common patterns
- **[Code Examples](docs/EXAMPLES.md)** - Practical examples for rapid development
  - Complete plugin templates
  - Journal event handlers
  - UI components
  - Background workers
  - Testing examples

---

## Quick Start for Developers

### Prerequisites

- Python 3.11+
- Poetry (for dependency management)
- EDMC 5.0.0+ installed

### Setup Development Environment

```bash
# Clone or navigate to plugin directory
cd /path/to/edmc_disco2

# Install dependencies
poetry install

# Run tests
poetry run pytest

# Format code
poetry run black disco2/

# Check code style
poetry run pycodestyle disco2/

# Type check
poetry run mypy disco2/
```

### Basic Plugin Structure

```python
# load.py - Entry point
from disco2 import App, Disco2

app = None
disco = None

def plugin_start3(plugin_dir: str) -> str:
    global app, disco
    app = App()
    app.plugin_dir = plugin_dir
    app.commit()
    app.start()
    disco = Disco2(server=app.logging_server)
    return "Disco2"

def plugin_stop() -> None:
    global app
    if app:
        app.stop()

def journal_entry(cmdr, is_beta, system, station, entry, state):
    global disco
    if disco:
        disco.journal_dispatcher(cmdr, entry)
    return None
```

See [EXAMPLES.md](docs/EXAMPLES.md) for complete templates and patterns.

---

## Architecture

### Core Components (v2 Message-Driven Architecture)

**Entry Point:**

- **`load.py`** - EDMC plugin entry point

**Core Application:**

- **`disco2/core/`** - Core application logic (package)
  - `app.py` - `App` — Application lifecycle manager with logging infrastructure
  - `disco2.py` - `Disco2` — Main plugin controller coordinating event processing
  - `logs.py` - `LogsBackgroundWorker` — Background logging worker

**Communication Layer:**

- **`disco2/comm/`** - Message-driven communication infrastructure
  - `dispatcher.py` - Central message routing (Dispatcher, InputDispatcher, OutputDispatcher)
  - `messages.py` - Typed message classes (DiscoMessage, DbQueryMessage, ScreenshotProcessingMessage, etc.)
  - `mixins.py` - Communication patterns (MessageProducerMixin, MessageConsumerMixin, QueryableMixin)
  - `widgets.py` - Tkinter-integrated async communication mixins
  - `db_processor.py` - Database operations processor with Pony ORM

**Processing Modules:**

- **`disco2/modules/`** - Specialized event processors
  - `frame_mixin.py` - Shared grooved inner-frame layout for module tab views
  - `screenshot.py` - Screenshot processing (ScreenshotProcessor, PicConverter)
  - `starsystem.py` - Star system data processing (StarSystemProcessor)
  - `status.py` - Status message handling
  - `vessel.py` - Vessel journal processing and vessel state GUI (VesselProcessor, VesselGui, VesselFrame)

**Data & Models:**

- **`disco2/data/`** - Data models (package)
  - `config.py` - Configuration data models
  - `starsystem.py` - StarSystemData, CurrentStarSystem, JumpToStarSystem
  - `vessel.py` - VesselData and nested ship loadout/cargo/transfer/market/locker data with reload-aware merge synchronization
  - `gfx.py` - Graphics data (formerly `gfx_data.py`)
- **`disco2/models/`** - Database entity models (package, Pony ORM)
  - `system.py`, `body.py`, `signals.py`, `bio.py`, `codex.py`, `notes.py`, `probes.py`, `helpers.py`
- **`disco2/keys.py`** - Constants and key definitions

**UI Components:**

- **`disco2/widgets/`** - Custom UI widgets (package)
  - `labeled_entry.py`, `labeled_label.py`, `notes.py`, `tabbed_form.py`, `rotating_label.py`, `rotating_multi_label.py`, `notes_editor.py`, `probes_dialog.py`
- **`disco2/prefs/`** - EDMC configuration panels (package)
  - `screenshot_config_panel.py`
- **`disco2/dialogs/`** - Application dialogs (package)
  - `form_container.py`, `main_dialog.py`

The main dialog now supports a dedicated `Vessel` tab with dynamic title updates
based on `VesselData.ship_name` and optional `VesselData.ship_ident`, showing
grouped ship overview, fitted modules, cargo inventory, and ShipLocker data.
Vessel, StarSystem, and Screenshot tab frames share a common mixin for their
outer grooved content frame while retaining module-specific layouts inside it.
The `Overview` section is pinned at the top of the tab in a static frame, while
the lower `Details` panel remains vertically scrollable and exposes collapsible
sections for cargo inventory, modules, and ShipLocker rows.
The overview values and detail rows use read-only `LabeledEntry` widgets, while
the existing collapsible details section behavior remains unchanged.
StarSystem information panel data rows use `LabeledLabel` widgets; body-list
presentation remains unchanged. Wheel scrolling in the Info panel remains
available over its content after expanding a section.
StarSystem search supports persistent system bookmarks: bookmarked systems stay
at the top of the autocomplete list with a `★` marker, and selecting a suggestion
loads it by its unique `system_address`.
The system Info panel provides adjacent bookmark and clipboard-icon actions;
copying places only the system name on the clipboard.
Planetary mining-location counts appear in body-list rows; the body's Info
panel also shows the localized signal name and count.
The `System Search` tab lists systems with unknown or incomplete scan progress,
using the current position and a default 100 ly radius. Full-database searches
are opt-in and paginated; double-clicking a result opens it in the Star System tab.
Its route optimizer reorders systems on the displayed page using database
coordinates and the current vessel's maximum jump range, then reports the
calculated route length beneath the result count.
The EDMC plugin panel displays the remaining jumps in the active route and
clears the count when the route is cleared.
StarSystem body and system notes are presented in a read-only, multiline
auto-sizing widget without a redundant `Note:` field label; note editing remains
in the existing modal dialog. The display renders basic Markdown headings,
bold and italic emphasis, inline and fenced code, and flat ordered or unordered
lists while preserving the original note text.
`ShipLocker` snapshots are preserved when a subsequent `Loadout` refresh updates
the ship state without carrying locker data.
Category rows inside the scrollable vessel details sections are visually
highlighted to separate grouped entries more clearly.
Vessel updates are delivered through the dispatcher broadcast path to
`VesselProcessor`, which then forwards typed vessel messages to the GUI layer.

**External Libraries (READ ONLY):**

- **`disco2/jsktoolbox/`** - Utility library (synchronized from external repository)
  - `basetool` - Base classes (BData, ThBaseObject)
  - `edmctool` - Elite Dangerous specific tools and logging system
  - `tktool` - Tkinter UI utilities
  - `raisetool` - Exception handling
  - `attribtool` - ReadOnlyClass metaclass
- **`disco2/pony312/`** - Pony ORM library (synchronized from external repository)

**⚠️ Warning:** `jsktoolbox/` and `pony312/` are synchronized from external repositories. Never modify these directories directly - changes will be lost on sync. Document API requests in [TODO.md](TODO.md) instead.

### Data Flow (v2 Architecture)

```
EDMC Journal Event
       ↓
journal_entry() in load.py
       ↓
Disco2.journal_dispatcher()
       ↓
InputDispatcher (message routing)
       ↓
       ├→ ScreenshotProcessor (background thread)
       │       ↓
       │  ScreenshotProcessingMessage
       │       ↓
       │  PicConverter (runtime processor)
       │
       ├→ StarSystemProcessor (background thread)
       │       ↓
       │  Process star system events
       │
       └→ DbProcessor (database operations)
               ↓
          Pony ORM → SQLite Database
```

**Key Patterns:**

- **Message-Based:** Typed messages (DiscoMessage hierarchy) for all inter-component communication
- **Queue-Driven:** Thread-safe queues for asynchronous processing
- **Processor Pattern:** Background worker threads consuming messages from queues
- **Mixin Architecture:** Reusable communication behaviors (Producer, Consumer, Queryable)

---

## Configuration

Plugin settings are stored in EDMC config with `disco2.*` prefix:

```python
# Example settings
config.set('disco2.loglevel', 'INFO')
config.set('disco2.logbackupcount', 7)
config.set('disco2.enabled', True)
```

---

## Logging

Logs are stored in `logs/Disco2.log` within the plugin directory.

**Log Levels:**

- `DEBUG` - Detailed diagnostic information
- `INFO` - General information messages
- `WARNING` - Warning messages
- `ERROR` - Error conditions

**Example:**

```python
disco.logger.message_info = "Plugin started"
disco.logger.message_debug = "Processing event"
disco.logger.message_warning = "Unusual condition"
disco.logger.message_error = "Error occurred"
```

---

## Testing

```bash
# Run all tests
poetry run pytest

# Run with coverage
poetry run pytest --cov=disco2

# Run specific test file
poetry run pytest tests/test_engines.py
poetry run pytest tests/test_rotating_multi_label.py

# Run with verbose output
poetry run pytest -v
```

---

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linters
5. Submit a pull request

**Code Style:**

- Follow PEP 8
- Use `black` for formatting
- Add docstrings (English)
- Include type hints
- Write tests for new features

---

## License

MIT License - see [LICENSE](LICENSE) file for details.

---

## Links

- [EDMC GitHub](https://github.com/EDCD/EDMarketConnector)
- [EDMC Plugin Guide](https://github.com/EDCD/EDMarketConnector/blob/main/PLUGINS.md)
- [Elite Dangerous Journal Documentation](https://forums.frontier.co.uk/showthread.php/401661)

---

## Changelog

### Version 0.1.0 (2025-10-19)

- Initial release
- Basic discovery tracking
- Journal event processing
- Background worker system
- Advanced logging system
- Comprehensive documentation

---

**Maintained by:** Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
