# Modules Package Documentation

**Package:** `disco2.modules`  
**Purpose:** Specialized event processor modules for handling specific journal event types

---

## Overview

The `disco2.modules` package contains specialized processor classes that handle specific types of Elite Dangerous journal events. Each processor runs in its own background thread and communicates via queues for non-blocking event handling.

### Architecture

```
EdJournalDispatcher (engines.py)
        │
        ├─► screenshot_dispatch_queue ──► ScreenshotProcessor
        │                                         │
        │                                         └─► Processes Screenshot events
        │
        └─► [Future: other specialized queues]
```

**Key Design Principles:**

1. **Modular Processing** - Each event type has its own dedicated processor
2. **Queue-Based Communication** - Non-blocking event distribution
3. **Thread Isolation** - Each processor runs in separate thread
4. **Lazy Initialization** - Processors created only when needed

---

## ScreenshotProcessor

**Source:** `disco2/modules/screenshot.py`

### Purpose

Handles Screenshot journal events from Elite Dangerous, processing metadata about captured screenshots including location, system information, and coordinates.

### Screenshot Event Format

Elite Dangerous generates Screenshot events with the following structure:

```json
{
  "timestamp": "2026-01-31T11:48:16Z",
  "event": "Screenshot",
  "Filename": "\\ED_Pictures\\Screenshot_0000.bmp",
  "Width": 1920,
  "Height": 1080,
  "System": "Synuefe CX-Z b46-2",
  "Body": "Caleson City",
  "Latitude": -2.525547,
  "Longitude": -51.486774,
  "Heading": 0
}
```

**Optional Fields:**
- `Altitude` - Present when screenshot taken on planet surface
- `Body` - Present when near a celestial body or station

### Class Structure

```python
class ScreenshotProcessor(ThBaseObject, LoggingComponentMixin):
    """Processor for handling Screenshot journal events."""
```

**Inheritance:**
- `ThBaseObject` - Provides thread control and stopped flag
- `LoggingComponentMixin` - Provides logger attachment and access

### Initialization

```python
from disco2.modules import ScreenshotProcessor
from queue import Queue

# Create processor with app reference and event queue
processor = ScreenshotProcessor(app=app, queue=screenshot_queue)

# Start background thread
processor.start()

# Later: Stop processor
processor.stop()
```

**Constructor Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `app` | `App` | Main application instance for logging and config |
| `queue` | `Queue` | Queue receiving screenshot events from dispatcher |

### Methods

#### `start() -> None`

Starts the background processor thread.

**Behavior:**
- Creates daemon thread running `_run()` method
- Thread name: "ScreenshotProcessorThread"
- Does nothing if thread already running

**Example:**
```python
processor = ScreenshotProcessor(app, queue)
processor.start()
# Thread now polling queue for events
```

---

#### `stop() -> None`

Gracefully stops the processor thread.

**Behavior:**
- Sets stopped flag (from ThBaseObject)
- Waits for thread to complete (join)
- Adds 0.2s delay for cleanup

**Example:**
```python
processor.stop()
# Thread stopped, queue processing halted
```

---

#### `_run() -> None` (Internal)

Main event loop running in background thread.

**Behavior:**
- Polls queue with 0.2s timeout
- Processes each event via `_process_entry()`
- Continues until `stopped` flag set
- Handles `queue.Empty` gracefully

**Not called directly** - invoked by `threading.Thread.start()`

---

#### `_process_entry(cmdr: str, journal: Dict[str, Any]) -> None` (Internal)

Processes a single screenshot event.

**Parameters:**
- `cmdr: str` - Commander name associated with event
- `journal: Dict[str, Any]` - Screenshot event data

**Current Implementation:**
Logs event data (placeholder for actual processing logic).

**Future Enhancements:**
- Database storage of screenshot metadata
- Location tracking and mapping
- Screenshot file organization
- Integration with exploration tracking

---

### Properties

#### `__event_dispatch_queue` (Private)

**Getter:**
```python
@property
def __event_dispatch_queue(self) -> Queue:
    """Get event dispatch queue."""
```

Returns the queue containing screenshot events. Raises `RuntimeError` if queue not properly initialized.

**Setter:**
```python
@__event_dispatch_queue.setter
def __event_dispatch_queue(self, value: Queue) -> None:
    """Set event dispatch queue."""
```

Validates and stores queue reference. Raises `ValueError` if queue invalid.

---

## Integration with EdJournalDispatcher

### Event Routing

**Source:** `disco2/engines.py`

The `EdJournalDispatcher` routes Screenshot events to the ScreenshotProcessor:

```python
# In EdJournalDispatcher._process_entry()
if event_name == "Screenshot":
    self.screenshot_dispatch_queue.put((cmdr, journal))
    return
```

### Queue Creation

```python
# In Disco2.__init__() via EdJournalDispatcher
self._set_data(
    key=_Keys.SCREENSHOT_QUEUE,
    value=Queue(),
    set_default_type=Queue,
)
```

### Processor Lifecycle

```python
# In Disco2.__init__()
processor = ScreenshotProcessor(app, dispatcher.screenshot_dispatch_queue)

# In Disco2.start()
processor.start()

# In Disco2.stop()
processor.stop()
```

---

## Usage Examples

### Basic Setup

```python
from disco2.core import App
from disco2.modules import ScreenshotProcessor
from queue import Queue

# Initialize app
app = App()
app.plugin_dir = "/path/to/plugin"
app.commit()
app.start()

# Create queue and processor
screenshot_queue = Queue()
processor = ScreenshotProcessor(app, screenshot_queue)
processor.start()

# Queue events (normally done by EdJournalDispatcher)
screenshot_event = {
    "timestamp": "2026-02-07T10:00:00Z",
    "event": "Screenshot",
    "Filename": "\\ED_Pictures\\Screenshot_0001.bmp",
    "Width": 1920,
    "Height": 1080,
    "System": "Sol",
    "Body": "Earth"
}
screenshot_queue.put(("CMDR Name", screenshot_event))

# Later: Stop processor
processor.stop()
app.stop()
```

### Custom Processing Logic

To implement custom processing, extend the `_process_entry()` method:

```python
class CustomScreenshotProcessor(ScreenshotProcessor):
    
    def _process_entry(self, cmdr: str, journal: Dict[str, Any]) -> None:
        """Process screenshot with custom logic."""
        # Extract data
        system = journal.get("System")
        body = journal.get("Body")
        filename = journal.get("Filename")
        
        # Custom processing
        self.logger.message_info = f"Screenshot in {system}/{body}: {filename}"
        
        # Store in database, organize files, etc.
        self._store_to_database(cmdr, journal)
        self._organize_screenshot_file(filename, system, body)
```

---

## Thread Safety

### Queue Operations

All queue operations are thread-safe by default (Python's `queue.Queue` is thread-safe).

### Logger Access

The `LoggingComponentMixin` provides thread-safe logger access:

```python
self.logger.message_info = "Processing screenshot"
self.logger.message_debug = f"Event data: {journal}"
```

### BData Storage

Data storage via `_set_data()` and `_get_data()` is thread-safe (uses internal locks).

---

## Error Handling

### Queue Validation

```python
@property
def __event_dispatch_queue(self) -> Queue:
    queue = self._get_data(key=_Keys.EVENT_QUEUE)
    if not queue or not isinstance(queue, Queue):
        raise Raise.error(
            "Event dispatch queue not properly initialized",
            RuntimeError,
            self._c_name,
            currentframe(),
        )
    return queue
```

### Empty Queue Handling

```python
try:
    cmdr, journal = self.__event_dispatch_queue.get(timeout=0.2)
except queue.Empty:
    continue  # Normal - no events in queue
```

---

## Future Processors

The modular architecture supports adding new processors for other event types:

### Potential Additions

```python
# disco2/modules/exploration.py
class ExplorationProcessor(ThBaseObject, LoggingComponentMixin):
    """Processes FSSDiscoveryScan, Scan, and mapping events."""
    
# disco2/modules/combat.py
class CombatProcessor(ThBaseObject, LoggingComponentMixin):
    """Processes combat-related events."""

# disco2/modules/trading.py
class TradingProcessor(ThBaseObject, LoggingComponentMixin):
    """Processes market and commodity events."""
```

### Adding a New Processor

1. **Create processor class** in `disco2/modules/your_processor.py`
2. **Inherit from** `ThBaseObject` and `LoggingComponentMixin`
3. **Implement** `start()`, `stop()`, `_run()`, `_process_entry()`
4. **Add to** `disco2/modules/__init__.py`:
   ```python
   from disco2.modules.your_processor import YourProcessor
   __all__ = ["ScreenshotProcessor", "YourProcessor"]
   ```
5. **Create queue** in `EdJournalDispatcher.__init__()`
6. **Route events** in `EdJournalDispatcher._process_entry()`
7. **Manage lifecycle** in `Disco2` class

---

## Related Documentation

- **[Engines Module](ENGINES.md)** - EdJournalDispatcher and event routing
- **[Database Module](DATABASE.md)** - Persistent storage for processed events
- **[Plugin API](PLUGIN_API.md)** - EDMC journal event structure
- **[Examples](EXAMPLES.md)** - Code examples for custom processors

---

## Best Practices

### 1. Non-Blocking Operations

Process events quickly to avoid queue buildup:

```python
def _process_entry(self, cmdr: str, journal: Dict[str, Any]) -> None:
    # ✓ Good: Quick validation and queuing
    if self._is_valid(journal):
        self._database_queue.put(journal)
    
    # ✗ Bad: Long-running operation blocks thread
    # self._download_screenshot_from_frontier()
```

### 2. Error Recovery

Handle exceptions gracefully:

```python
def _run(self) -> None:
    while not self.stopped:
        try:
            cmdr, journal = self.__event_dispatch_queue.get(timeout=0.2)
            self._process_entry(cmdr, journal)
        except queue.Empty:
            continue
        except Exception as e:
            self.logger.message_error = f"Processing error: {e}"
            # Continue processing next events
```

### 3. Resource Cleanup

Always stop processors during shutdown:

```python
class Disco2:
    def stop(self) -> None:
        """Stop all processors."""
        if self._screenshot_processor:
            self._screenshot_processor.stop()
        if self._journal_dispatcher:
            self._journal_dispatcher.stop()
```

---

**Last Updated:** 2026-02-07  
**Author:** Jacek 'Szumak' Kotlarski
