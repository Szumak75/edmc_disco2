# Database Module Documentation

**Author:** Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>  
**Created:** 2025-10-19  
**Module:** `disco2/database.py`

---

## Overview

The database module provides persistent storage infrastructure for the disco2 plugin using Pony ORM. It manages database connections, schema definition, and background database operations through two main components:

- **DatabaseManager** - Handles database initialization and connection management
- **DbProcessor** - Background thread for non-blocking database operations

---

## Architecture

### Component Relationships (V2 Architecture)

```
Disco2 (core.py)
    ↓
    └─→ Dispatcher (comm/dispatcher.py)
            ├─→ InputDispatcher
            │       ↓
            │   Routes DbArchivalMessage → db_queue
            │
            └─→ DbProcessor (comm/db_processor.py)
                    ↓
                Background Thread
                    ↓
                Database Operations (Pony ORM)
```

**Note:** EdJournalDispatcher was removed in V2 architecture. Database operations now use typed `DbArchivalMessage` and `DbQueryMessage` routed through `Dispatcher`.

### Threading Model

The database module uses a dedicated background thread (DbProcessor) to ensure database operations never block the EDMC main thread or journal processing thread. This provides:

- Non-blocking journal processing
- Thread-safe database access
- Graceful shutdown handling
- Queue-based operation batching

---

## DatabaseManager Class

### Purpose

Manages database initialization, connection setup, and schema generation.

### Signature

```python
class DatabaseManager(LoggingComponentMixin):
    def __init__(self, app: "App") -> None:
        """Initialize DatabaseManager.

        ### Arguments:
        * app: App - Application instance with logging server and configuration.
        """
```

### Usage Example

```python
from disco2.core import App
from disco2.database import DatabaseManager

app = App()
app.plugin_dir = "/path/to/plugin"
app.commit()
app.start()

db_manager = DatabaseManager(app)
db_path = db_manager.db_path  # Get database file path
```

### Properties

#### `db_path`

Get the path to the database file.

**Returns:** `str` - Full path to SQLite database file

**Example:**

```python
path = db_manager.db_path
# Returns: "/plugin/directory/data/disco2_database.db"
```

**Raises:**

- `RuntimeError` - If database path is not set or empty

---

## DbProcessor Class

### Purpose

Background worker thread that processes database operations from a queue without blocking other plugin operations. Inherits from ThBaseObject (thread lifecycle) and LoggingComponentMixin (integrated logging).

### Signature

```python
class DbProcessor(ThBaseObject, LoggingComponentMixin):
    def __init__(self, app: "App", queue: Queue) -> None:
        """Initialize DbProcessor.

        ### Arguments:
        * app: App - Application instance with logging server and configuration.
        * queue: Queue - Database operation queue for background processing.
        """
```

### Usage Example

```python
from queue import Queue
from disco2.core import App
from disco2.database import DbProcessor

app = App()
app.plugin_dir = "/path/to/plugin"
app.commit()
app.start()

# Create queue for database operations
db_queue = Queue()

# Initialize database processor
db_processor = DbProcessor(app, db_queue)

# Start background thread
db_processor.start()

# Queue database operations
db_queue.put(("Commander Name", {"event": "FSDJump", "StarSystem": "Sol"}))

# Later, during shutdown
db_processor.stop()
```

### Methods

#### `start()`

Start the database processor background thread.

**Returns:** None

**Notes:**

- Idempotent - safe to call multiple times
- Returns immediately if thread already running
- Thread runs as non-daemon (ensures clean shutdown)

#### `stop()`

Stop the database processor background thread.

**Returns:** None

**Notes:**

- Blocks until thread completes
- Includes 0.2 second grace period after join
- Safe to call even if thread not running

#### `_process_entry(cmdr, journal)` (Protected)

Process a single journal entry for database storage.

**Arguments:**

- `cmdr: str` - Commander name
- `journal: Any` - Journal event data

**Returns:** None

**Notes:**

- Override in subclasses for custom processing
- Runs in background thread (safe for blocking operations)
- Current implementation is placeholder (pass)

#### `_run()` (Protected)

Background thread run loop - processes queued database operations.

**Returns:** None

**Notes:**

- Called automatically by threading.Thread.start()
- Never call directly
- Blocks on queue.get() with 0.2 second timeout
- Checks stopped flag for clean shutdown

### Properties

#### `__database_dispatch_queue` (Private)

Get or set the database operation queue.

**Getter Returns:** `Queue` - The database operation queue

**Setter Arguments:**

- `value: Queue` - Database operation queue

**Raises:**

- `RuntimeError` - Queue not properly initialized
- `ValueError` - Invalid queue value or type

---

## Pony ORM Integration

### Module Aliasing

The database module sets up Pony ORM module aliasing to use the local pony312 copy:

```python
import disco2.pony312
sys.modules["pony"] = disco2.pony312
sys.modules["pony.orm"] = disco2.pony312.orm
sys.modules["pony.orm.dbproviders"] = disco2.pony312.orm.dbproviders
```

This allows standard Pony ORM imports to work with the local copy:

```python
from pony.orm import Database, Required, Set, db_session
# Actually imports from disco2.pony312.orm
```

### Available Pony ORM Imports

```python
from disco2.pony312.orm.core import (
    Database,      # Database connection manager
    PrimaryKey,    # Primary key constraint
    Required,      # Required attribute
    Set,           # One-to-many relationship
    db_session,    # Database session decorator/context manager
    select,        # Query function
    avg,           # Aggregate function
    sql_debug,     # SQL debugging toggle
)
```

### Database Schema Example

```python
from disco2.pony312.orm import Database, Required, Optional, Set, PrimaryKey

db = Database()

class System(db.Entity):
    """Star system entity."""
    _table_ = "systems"

    id = PrimaryKey(int, auto=True)
    name = Required(str, unique=True)
    x = Required(float)
    y = Required(float)
    z = Required(float)
    discoveries = Set('Discovery')

class Discovery(db.Entity):
    """Discovery tracking entity."""
    _table_ = "discoveries"

    id = PrimaryKey(int, auto=True)
    system = Required(System)
    body_name = Required(str)
    body_type = Required(str)
    commander = Required(str)
    timestamp = Required(str)

# Bind to database file
db.bind(provider='sqlite', filename='disco2_database.db', create_db=True)
db.generate_mapping(create_tables=True)
```

### Codex Discovery Models

The database includes two specialized entities for Elite Dangerous Codex discoveries:

#### TSystemCodex

**Purpose:** Stores system-level Codex discoveries (biological, geological, and other notable findings).

**Table:** `system_codex`

**Key Fields:**

- `entry_id` (Required, indexed) - Unique Codex entry identifier
- `name` (Required) - Codex entry name
- `name_localised` (Optional) - Localized name
- `category` (Optional) - Discovery category (e.g., "Biology", "Geology")
- `category_localised` (Optional) - Localized category
- `sub_category` (Optional) - Subcategory (e.g., specific organism type)
- `voucher_amount` (Required, default=0) - Credit reward value
- `is_new_entry` (Required, default=False) - First discovery flag
- `latitude`, `longitude` (Optional) - Discovery location coordinates
- `region` (Optional) - Galactic region
- `nearest_destination` (Optional) - Nearby landmark

**Relationships:**

- `system` (Required) - Many-to-one relationship with `TSystem`

**Example:**

```python
from disco2.models import TSystemCodex

with db_session:
    codex = TSystemCodex(
        entry_id=1234567,
        name="$Codex_Ent_Bacterial_Genus_Name;",
        name_localised="Bacterium Aurasus",
        category="Biology",
        voucher_amount=500000,
        is_new_entry=True,
        system=current_system
    )
```

#### TBodyCodex

**Purpose:** Stores body-level Codex discoveries (tied to specific planetary bodies).

**Table:** `body_codex`

**Key Fields:**

- `entry_id` (Required, indexed) - Unique Codex entry identifier
- `name` (Required) - Codex entry name
- `name_localised` (Optional) - Localized name
- `category` (Optional) - Discovery category
- `sub_category` (Optional) - Subcategory
- `voucher_amount` (Required, default=0) - Credit reward
- `is_new_entry` (Required, default=False) - First discovery flag
- `latitude`, `longitude` (Optional) - Surface coordinates
- `region` (Optional) - Galactic region

**Relationships:**

- `body` (Required) - Many-to-one relationship with `TBody`

**Example:**

```python
from disco2.models import TBodyCodex

with db_session:
    codex = TBodyCodex(
        entry_id=7654321,
        name="$Codex_Ent_Fungoid_Genus_Name;",
        name_localised="Fungoida Setisis",
        category="Biology",
        voucher_amount=1000000,
        is_new_entry=False,
        latitude=45.6789,
        longitude=-12.3456,
        body=current_body
    )
```

**Note:** Both Codex entities are automatically populated from `SAASignalsFound` and `CodexEntry` journal events. See [Database Models Documentation](DATABASE_MODELS.md) for complete field references.

---

### Database Operations Example

```python
from disco2.pony312.orm import db_session, select

@db_session
def add_discovery(cmdr: str, system_name: str, body_name: str):
    """Add a new discovery to database."""
    system = System.get(name=system_name)
    if not system:
        system = System(name=system_name, x=0, y=0, z=0)

    discovery = Discovery(
        system=system,
        body_name=body_name,
        body_type="Star",
        commander=cmdr,
        timestamp="2025-10-19T12:00:00Z"
    )

@db_session
def get_commander_discoveries(cmdr: str):
    """Get all discoveries for a commander."""
    return select(d for d in Discovery if d.commander == cmdr)[:]

@db_session
def count_system_discoveries(system_name: str):
    """Count discoveries in a system."""
    system = System.get(name=system_name)
    return system.discoveries.count() if system else 0
```

---

## Integration with Disco2

### Initialization in Disco2 Class (V2)

```python
from disco2.core import App, Disco2
from disco2.comm.dispatcher import Dispatcher
from disco2.comm.db_processor import DbProcessor
from queue import Queue

class Disco2:
    def __init__(self, app: App) -> None:
        # Initialize dispatcher
        self.dispatcher = Dispatcher(app)

        # Create database processor with queue
        db_queue = Queue()
        self.db_processor = DbProcessor(app, db_queue)

        # Register database queue with dispatcher
        self.dispatcher.register_db_queue(db_queue)

        # Start components
        self.db_processor.start()
        self.dispatcher.start()
```

### Queue Flow (V2 Architecture)

1. Journal entry arrives at plugin's `journal_entry()` hook
2. Create `RawJournalMessage` and send to `InputDispatcher`:
   ```python
   msg = RawJournalMessage(cmdr=cmdr, is_beta=is_beta, raw_data=entry)
   dispatcher.input_dispatcher.input_queue.put(msg)
   ```
3. `InputDispatcher` processes event and creates `DbArchivalMessage`
4. Message routed to registered `db_queue`
5. `DbProcessor` receives message from queue in background thread
6. `DbProcessor` extracts data and executes database operations with Pony ORM

**Migration Note:** EdJournalDispatcher was replaced by Dispatcher + typed messages in V2. Database operations now use `DbArchivalMessage` and `DbQueryMessage`.

---

## Configuration

### Database Path

Default location: `{plugin_dir}/data/disco2_database.db`

Automatically created in `DatabaseManager.__init__()`:

```python
db_path = f"{app.plugin_dir}/data/disco2_database.db"
```

### Queue Configuration

Default queue is unlimited size `Queue()`. For production, consider:

```python
from queue import Queue

# Limited queue (blocks when full)
db_queue = Queue(maxsize=1000)

# Priority queue (process important events first)
from queue import PriorityQueue
db_queue = PriorityQueue()
```

---

## Error Handling

### Database Initialization Errors

```python
try:
    db_manager = DatabaseManager(app)
except RuntimeError as e:
    logger.message_error = f"Database initialization failed: {e}"
```

### Queue Operation Errors

```python
try:
    db_processor = DbProcessor(app, queue)
    db_processor.start()
except (RuntimeError, ValueError) as e:
    logger.message_error = f"Database processor error: {e}"
```

### Database Operation Errors

```python
@db_session
def safe_database_operation():
    try:
        # Database operations here
        pass
    except Exception as e:
        logger.message_error = f"Database operation failed: {e}"
        raise
```

---

## Best Practices

### Thread Safety

**DO:**

- Use `@db_session` decorator for all database operations
- Process database operations in DbProcessor thread
- Use queue for cross-thread communication

**DON'T:**

- Access database directly from EDMC main thread
- Share database connections between threads
- Block journal processing with database operations

### Queue Management

**DO:**

- Monitor queue size for performance issues
- Implement queue size limits for memory management
- Handle queue.Empty exceptions gracefully

**DON'T:**

- Put large objects in queue (serialize first)
- Block on queue operations in main thread
- Ignore queue.Full exceptions

### Database Design

**DO:**

- Use proper indexes for frequently queried fields
- Implement cascade deletes for relationships
- Validate data before database insertion
- Use transactions for related operations

**DON'T:**

- Store large binary data in database (use file references)
- Create circular references in schema
- Ignore unique constraints
- Skip backup strategy

---

## Performance Considerations

### Queue Processing

- Default timeout: 0.2 seconds per queue.get()
- Allows ~5 empty checks per second
- Adjust timeout for your use case

### Database Operations

- SQLite limitations: Single writer, multiple readers
- DbProcessor sets `PRAGMA journal_mode = TRUNCATE` on each SQLite connection
  - Journal file is truncated to zero after each successful commit (reused, not deleted), reducing I/O overhead vs DELETE mode.
- Use batch inserts for better performance
- Consider periodic VACUUM for database maintenance
- Monitor database file size growth

### Memory Usage

- Queue size affects memory consumption
- Database connections have overhead
- Consider implementing queue size monitoring

---

## Testing

### Unit Test Example

```python
import unittest
from queue import Queue
from disco2.core import App
from disco2.database import DbProcessor

class TestDbProcessor(unittest.TestCase):
    def setUp(self):
        self.app = App()
        self.app.plugin_dir = "/tmp/test"
        self.app.commit()
        self.app.start()
        self.queue = Queue()
        self.processor = DbProcessor(self.app, self.queue)

    def tearDown(self):
        if self.processor:
            self.processor.stop()
        if self.app:
            self.app.stop()

    def test_start_stop(self):
        self.processor.start()
        self.assertTrue(self.processor._thread.is_alive())
        self.processor.stop()
        self.assertFalse(self.processor._thread.is_alive())

    def test_queue_processing(self):
        self.processor.start()
        self.queue.put(("TestCmdr", {"event": "Test"}))
        # Add assertions based on expected behavior
        self.processor.stop()
```

---

## Future Enhancements

### DbProcessor Shutdown Behavior

`DbProcessor.stop()` calls `db.disconnect()` after the worker thread joins, ensuring all pending data is flushed to disk before application exit.

All write handlers (`_handle_notes_update`, `_handle_probes`, `_handle_archival`) call explicit `commit()` within their `db_session` blocks to ensure immediate persistence.

---

### Planned Features

- Schema migration support
- Database backup automation
- Query result caching
- Performance metrics collection
- Batch operation support
- Database optimization utilities

### Extension Points

Override `_process_entry()` for custom processing:

```python
class CustomDbProcessor(DbProcessor):
    @db_session
    def _process_entry(self, cmdr: str, journal: Any) -> None:
        """Custom database processing logic."""
        event = journal.get('event')

        if event == 'FSDJump':
            self._process_jump(cmdr, journal)
        elif event == 'Scan':
            self._process_scan(cmdr, journal)

    def _process_jump(self, cmdr: str, journal: Any):
        """Process FSD jump event."""
        # Custom logic here
        pass

    def _process_scan(self, cmdr: str, journal: Any):
        """Process scan event."""
        # Custom logic here
        pass
```

---

## Troubleshooting

### Common Issues

**Issue:** Database locked errors
**Solution:** Ensure only one DbProcessor instance, use @db_session decorator

**Issue:** Queue fills up indefinitely
**Solution:** Implement maxsize limit, monitor processing rate

**Issue:** Thread doesn't stop cleanly
**Solution:** Check stopped flag usage, verify queue timeout

**Issue:** Database file corruption
**Solution:** Implement proper shutdown, use transactions, regular backups

---

## See Also

- [Engines Module Documentation](ENGINES.md) - Dispatcher architecture (V2)
- [Messages Module Documentation](MESSAGES.md) - DbArchivalMessage, DbQueryMessage
- [Core Module Documentation](../README.md#architecture) - Application architecture
- [Pony ORM Documentation](https://docs.ponyorm.org/) - ORM reference
- [Python Queue Documentation](https://docs.python.org/3/library/queue.html) - Queue patterns

---

**Last Updated:** 2026-02-13  
**Version:** 2.0 (V2 Architecture)  
**Status:** ✅ Updated for V2
