# EDMC-Disco2 Plugin

**Version:** 0.4.4  
**Author:** Jacek 'Szumak' Kotlarski  
**License:** MIT

Elite Dangerous Market Connector (EDMC) plugin for tracking discoveries and exploration data.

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
- [User Manual](docs/USER_GUIDE.md) - How to use the plugin *(coming soon)*

### For Plugin Developers

Complete documentation for developing and extending the plugin:

- **[Engines Module](docs/ENGINES.md)** - Core application architecture
  - App class - Lifecycle management
  - Disco2 class - Journal controller
  - EdJournalDispatcher class - Background processing
  - Logging infrastructure
  - Complete usage examples

- **[Modules Package](docs/MODULES.md)** - Specialized event processors
  - ScreenshotProcessor - Screenshot event handling
  - Modular architecture for event-specific processing
  - Queue-based communication patterns
  - Thread management and lifecycle

- **[Database Module](docs/DATABASE.md)** - Persistent storage infrastructure
  - DatabaseManager - Connection and initialization
  - DbProcessor - Background database operations
  - Pony ORM integration
  - Schema definition and queries
  - Threading and queue architecture

- **[Messages Module](docs/MESSAGES.md)** - Messaging infrastructure
  - StatusMessage - UI status updates
  - CurrentStarSystemMessage - Current system tracking
  - JumpToStarSystemMessage - Jump target tracking
  - Type-safe communication patterns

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

### Core Components

- **`load.py`** - EDMC plugin entry point
- **`disco2/core.py`** - Core application logic
  - `App` - Application lifecycle manager with logging infrastructure
  - `Disco2` - Main plugin controller coordinating journal processing
- **`disco2/engines.py`** - Background processing engine
  - `EdJournalDispatcher` - Background journal event processor
- **`disco2/database.py`** - Database management
  - `DatabaseManager` - Database connection and initialization
  - `DbProcessor` - Background database operations processor
- **`disco2/messages.py`** - Messaging system
  - `StatusMessage` - Status updates
  - `CurrentStarSystemMessage` - Star system data
- **`disco2/data.py`** - Data models (reserved for future use)
- **`disco2/logs.py`** - Example background worker with logging
- **`disco2/jsktoolbox/`** - Utility library (**READ ONLY** - external copy)
  - `basetool` - Base classes (BData, ThBaseObject)
  - `edmctool` - Elite Dangerous specific tools and logging system
  - `tktool` - Tkinter UI utilities
  - `raisetool` - Exception handling
  - `attribtool` - ReadOnlyClass metaclass
- **`disco2/pony312/`** - Pony ORM library (**READ ONLY** - external copy)

**⚠️ Warning:** `jsktoolbox/` and `pony/` are synchronized from external repositories. Never modify these directories directly - changes will be lost on sync. Document API requests in [TODO.md](TODO.md) instead.

### Data Flow

```
EDMC → journal_entry() → Disco2.journal_dispatcher() → EdJournalDispatcher.queue
                                                                ↓
                                                        Background Worker
                                                                ↓
                                                    _process_entry(cmdr, journal)
                                                                ↓
                                              DatabaseProcessor.queue.put()
                                                                ↓
                                                        DbProcessor Thread
                                                                ↓
                                                    Store in Database (Pony ORM)
```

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
