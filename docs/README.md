# EDMC-Disco2 Documentation Index

**Author:**  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>  
**Created:** 2025-10-19  
**Version:** 1.0

---

## Documentation Structure

This directory contains comprehensive documentation for the EDMC-Disco2 plugin development.

---

## Core Documentation

### For Developers

1. **[DEPENDENCIES.md](DEPENDENCIES.md)** - Complete dependencies reference
   - **External Dependencies** - EDMC API, Python stdlib
   - **EDMC Modules** - config, l10n, theme, monitor, companion, etc.
   - **Internal Dependencies** - disco2 core modules
   - **JskToolBox Library** - BData, ReadOnlyClass, Raise, logging
   - **Development Tools** - pytest, black, mypy, etc.
   - **Dependency Graph** - Visual overview
   - **Best Practices** - Common patterns and pitfalls
   - **Troubleshooting** - Common issues and solutions

2. **[PLUGIN_API.md](PLUGIN_API.md)** - Fast EDMC plugin API reference
   - **Plugin Lifecycle** - plugin_start3(), plugin_stop()
   - **Configuration API** - Reading/writing config
   - **Journal Events** - journal_entry(), dashboard_entry()
   - **State Dictionary** - Complete state fields reference
   - **UI Integration** - plugin_app(), plugin_prefs()
   - **Error Handling** - Error reporting patterns
   - **Common Patterns** - Worker threads, event generation

3. **[EXAMPLES.md](EXAMPLES.md)** - Practical code examples
   - **Complete Templates** - Minimal and full-featured plugins
   - **Journal Processing** - FSD jumps, scans, codex, docking
   - **UI Examples** - Status displays, buttons, settings
   - **Background Workers** - Queue patterns, event generation
   - **Testing Examples** - Unit tests for plugins

4. **[ENGINES.md](ENGINES.md)** - Core application architecture
   - **App Class** - Application lifecycle management
   - **Disco2 Class** - Main plugin controller
   - **EdJournalDispatcher** - Background journal processor
   - **Logging Infrastructure** - Advanced logging system
   - **Complete Usage Examples** - Integration patterns

5. **[DATABASE.md](DATABASE.md)** - Database module documentation
   - **DatabaseManager** - Database initialization and connection
   - **DbProcessor** - Background database operations
   - **Pony ORM Integration** - Schema definition and queries
   - **Queue-based Architecture** - Non-blocking database access
   - **Complete Examples** - Schema, operations, testing

6. **[MESSAGES.md](MESSAGES.md)** - Messages module documentation
   - **StatusMessage** - UI status updates
   - **CurrentStarSystemMessage** - Current system data
   - **JumpToStarSystemMessage** - Jump target data
   - **Type-safe Communication** - Inter-component messaging

---

## Quick Navigation

### Getting Started

**New to EDMC plugin development?** Start here:

1. Read [PLUGIN_API.md](PLUGIN_API.md) - Learn the basics
2. Browse [EXAMPLES.md](EXAMPLES.md) - See working code
3. Check [DEPENDENCIES.md](DEPENDENCIES.md) - Understand dependencies

**⚠️ IMPORTANT:** Before modifying code, read about [External Libraries](#external-libraries---read-only) below.

### Building Features

**Adding specific functionality?** Jump to:

- **Journal Events** → [PLUGIN_API.md#journal-events](PLUGIN_API.md#journal-events)
- **UI Components** → [EXAMPLES.md#ui-examples](EXAMPLES.md#ui-examples)
- **Background Tasks** → [EXAMPLES.md#background-worker-examples](EXAMPLES.md#background-worker-examples)
- **Configuration** → [PLUGIN_API.md#configuration-api](PLUGIN_API.md#configuration-api)
- **Logging** → [ENGINES.md#logging-system](ENGINES.md#logging-system)
- **Database** → [DATABASE.md](DATABASE.md)

### Troubleshooting

**Having issues?** Check:

- **Common Problems** → [DEPENDENCIES.md#troubleshooting](DEPENDENCIES.md#troubleshooting)
- **Best Practices** → [DEPENDENCIES.md#best-practices](DEPENDENCIES.md#best-practices)
- **Error Handling** → [PLUGIN_API.md#error-handling](PLUGIN_API.md#error-handling)

---

## Document Descriptions

### DEPENDENCIES.md

Comprehensive guide to all dependencies used in the plugin.

**Covers:**
- EDMC API modules with complete method signatures
- Python standard library modules
- Internal disco2 architecture
- JskToolBox utility library
- Development dependencies (pytest, black, etc.)
- Dependency graph visualization
- Configuration best practices
- Common pitfalls and solutions

**Best for:**
- Understanding project architecture
- Learning available APIs
- Finding utility functions
- Setting up development environment

**Length:** ~600 lines | **Reading time:** 30-45 minutes

---

### PLUGIN_API.md

Fast reference for EDMC plugin API.

**Covers:**
- Plugin lifecycle hooks (start, stop, app, prefs)
- Configuration API (get/set config values)
- Journal event processing
- State dictionary complete reference
- Dashboard (Status.json) processing
- CAPI data handling
- UI integration patterns
- Error reporting

**Best for:**
- Quick API lookups
- Understanding callback signatures
- Finding event field names
- Learning common patterns

**Length:** ~550 lines | **Reading time:** 20-30 minutes

---

### ENGINES.md

Core application architecture documentation.

**Covers:**
- App class - Application lifecycle management
- Disco2 class - Main plugin controller
- EdJournalDispatcher - Background journal processor
- Logging system integration
- Complete usage examples
- Integration patterns

**Best for:**
- Understanding plugin architecture
- Learning lifecycle management
- Implementing background workers
- Setting up logging infrastructure

**Length:** ~780 lines | **Reading time:** 30-40 minutes

---

### DATABASE.md

Database module documentation.

**Covers:**
- DatabaseManager class - Connection management
- DbProcessor class - Background operations
- Pony ORM integration and examples
- Queue-based architecture
- Schema definition patterns
- Testing database code
- Performance considerations

**Best for:**
- Implementing persistent storage
- Understanding database architecture
- Learning Pony ORM patterns
- Background database operations

**Length:** ~620 lines | **Reading time:** 25-35 minutes

---

### EXAMPLES.md

Practical working code examples.

**Covers:**
- Complete plugin templates (minimal & full-featured)
- Journal event handlers (jumps, scans, codex, docking)
- UI components (labels, buttons, frames, settings)
- Background worker patterns
- Configuration management
- Testing examples

**Best for:**
- Copy-paste starting points
- Learning by example
- Testing patterns
- Common use cases

**Length:** ~550 lines | **Reading time:** 30 minutes (but mostly code to copy)

---

## Using This Documentation

### For First-Time Plugin Developers

**Recommended Reading Order:**

1. **Quick Start** (15 min)
   - Read [PLUGIN_API.md - Plugin Lifecycle](PLUGIN_API.md#plugin-lifecycle)
   - Copy [EXAMPLES.md - Minimal Plugin](EXAMPLES.md#minimal-plugin)
   - Test it works

2. **Add Features** (1-2 hours)
   - Pick feature from [EXAMPLES.md](EXAMPLES.md)
   - Copy relevant code
   - Customize for your needs
   - Test

3. **Deep Dive** (as needed)
   - Read [DEPENDENCIES.md](DEPENDENCIES.md) for APIs
   - Check [Best Practices](DEPENDENCIES.md#best-practices)
   - Review [Troubleshooting](DEPENDENCIES.md#troubleshooting)

### For Experienced Developers

**Use as Reference:**

- Keep [PLUGIN_API.md](PLUGIN_API.md) open while coding
- Search [DEPENDENCIES.md](DEPENDENCIES.md) for specific APIs
- Copy patterns from [EXAMPLES.md](EXAMPLES.md)

**Key Sections:**

- [State Dictionary](PLUGIN_API.md#state-dictionary) - All available game data
- [BData Usage](DEPENDENCIES.md#1-jsktoolboxbasetooldata---bdata) - Type-safe storage
- [Logging System](ENGINES.md#logging-system) - Advanced logging
- [Worker Patterns](EXAMPLES.md#background-worker-examples) - Threading examples
- [Database Operations](DATABASE.md#database-operations-example) - Persistent storage

---

## External Libraries - READ ONLY

### ⚠️ CRITICAL WARNING

The following directories contain **local copies** of external libraries:

- **`disco2/jsktoolbox/`** - JskToolBox utility library
- **`disco2/pony312/`** - Pony ORM library

**These directories MUST NOT be modified:**

❌ **DO NOT MODIFY** - Changes will be overwritten from repository  
❌ **DO NOT CUSTOMIZE** - Local modifications will be lost on sync  
❌ **DO NOT COMMIT CHANGES** to these directories  
✅ **USE AS-IS** - Import and use provided APIs only

**If you need API changes or extensions:**
1. Document requirement in [TODO.md](../TODO.md) under "External Library Requests"
2. Use provided template to describe needed changes
3. Submit feature request to library maintainer
4. Wait for upstream changes
5. **Never modify local copies directly**

**Why?** These directories are synchronized one-way from external repositories. Any local changes will be lost during the next sync.

---

## Additional Resources

### External Documentation

- **[EDMC Plugin Guide](https://github.com/EDCD/EDMarketConnector/blob/main/PLUGINS.md)** - Official EDMC plugin documentation
- **[Elite Dangerous Journal](https://forums.frontier.co.uk/showthread.php/401661)** - Official journal format documentation
- **[EDSM API](https://www.edsm.net/en/api)** - EDSM API documentation
- **[Inara API](https://inara.cz/inara-api/)** - Inara API documentation

### Project Files

- **[README.md](../README.md)** - Project overview and quick start
- **[TODO.md](../TODO.md)** - Development roadmap
- **[AGENTS.md](../AGENTS.md)** - AI agent configuration

---

## Document Status

| Document | Version | Last Updated | Status |
|----------|---------|--------------|--------|
| README.md (this) | 1.0 | 2025-10-19 | ✅ Complete |
| DEPENDENCIES.md | 1.0 | 2025-10-19 | ✅ Complete |
| PLUGIN_API.md | 1.0 | 2025-10-19 | ✅ Complete |
| EXAMPLES.md | 1.0 | 2025-10-19 | ✅ Complete |
| ENGINES.md | 1.0 | 2025-10-19 | ✅ Complete |
| DATABASE.md | 1.0 | 2025-10-19 | ✅ Complete |
| MESSAGES.md | 1.0 | 2026-02-09 | ✅ Complete |

---

## Contributing to Documentation

### Updating Documents

1. Keep examples working and tested
2. Update version numbers in headers
3. Add to changelog section
4. Test all code examples
5. Check all internal links work

### Style Guidelines

- **Language:** English for all documentation
- **Code:** Include complete, working examples
- **Format:** Markdown with proper headers
- **Length:** Keep sections focused and scannable
- **Links:** Use relative links for internal docs

### Feedback

Found an error or have suggestions? Please:
1. Open an issue on GitHub
2. Or contact: szumak@virthost.pl

---

## Quick Reference Card

### Most Used APIs

```python
# Configuration
from config import config
config.get_str('key', default='')
config.set('key', 'value')

# Logging
disco.logger.message_info = "Message"

# Journal
def journal_entry(cmdr, is_beta, system, station, entry, state):
    if entry['event'] == 'FSDJump':
        system_name = entry['StarSystem']
    return None

# UI
def plugin_app(parent):
    button = tk.Button(parent, text="Click")
    return button

# State
system_name = state['SystemName']
star_pos = state['StarPos']
ship_type = state['ShipType']
```

---

**Maintained by:** Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>  
**Documentation Version:** 1.0  
**Last Updated:** 2025-10-19
