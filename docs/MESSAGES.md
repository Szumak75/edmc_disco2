# Messages Module Documentation

**Package:** `disco2.comm`  
**Source:** `disco2/comm/messages.py`  
**Purpose:** Message classes for inter-component communication in v2 architecture

---

## Overview

The `disco2.comm.messages` module provides a comprehensive message-based communication system for the EDMC-Disco2 plugin. All messages inherit from the `DiscoMessage` base class and use type-safe `BData` storage for properties.

### Design Principles

1. **Type Safety** - All messages use BData with type constraints
2. **Unique Identification** - Every message has a UUID
3. **Timestamping** - All messages track creation time
4. **Immutability** - Message properties are set at construction
5. **Inheritance** - All messages extend DiscoMessage base class

### Message Hierarchy

```
DiscoMessage (Base)
    ├── RawJournalMessage - Raw journal events from EDMC
    ├── DbArchivalMessage - Database write operations
    ├── ScreenshotProcessingMessage - Screenshot conversion requests
    ├── GuiUpdateMessage - UI widget updates
    ├── DbQueryMessage - Database query requests
    ├── DbResponseMessage - Database query results
    ├── ScanMessage - Live scan feed data
    ├── StatusMessage - Status bar updates
    └── LocationMessage - Star system location updates
```

---

## DiscoMessage (Base Class)

**Source:** `disco2/comm/messages.py:72`

### Purpose

Base class for all Disco2 system messages. Provides automatic UUID generation and timestamping for message tracking and debugging.

### Class Structure

```python
class DiscoMessage(BData):
    """Base class for all Disco2 system messages."""
```

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `id` | `str` | Unique UUID identifier (auto-generated) |
| `timestamp` | `float` | Creation timestamp (auto-generated) |

### Usage

```python
from disco2.comm.messages import DiscoMessage

# DiscoMessage is abstract - use derived classes
msg = RawJournalMessage(cmdr="CMDR Name", is_beta=False, raw_data={...})

# Access base properties
print(f"Message ID: {msg.id}")
print(f"Created at: {msg.timestamp}")
```

---

## RawJournalMessage

**Source:** `disco2/comm/messages.py:117`

### Purpose

Carries raw journal event data from EDMC's `journal_entry()` hook to the dispatcher for processing and routing.

### Constructor

```python
RawJournalMessage(cmdr: str, is_beta: bool, raw_data: Dict[str, Any])
```

**Parameters:**
- `cmdr: str` - Commander name
- `is_beta: bool` - Beta universe flag
- `raw_data: Dict[str, Any]` - Complete journal entry dictionary

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `cmdr` | `str` | Commander name |
| `is_beta` | `bool` | Beta universe flag |
| `raw_data` | `Dict[str, Any]` | Raw journal entry |

### Methods

- `get_event_type() -> str` - Helper to extract event type from raw_data

### Usage Example

```python
from disco2.comm.messages import RawJournalMessage

# In plugin_start() or journal_entry() hook
def journal_entry(cmdr, is_beta, system, station, entry, state):
    # Create message
    msg = RawJournalMessage(
        cmdr=cmdr,
        is_beta=is_beta,
        raw_data=entry
    )
    
    # Send to dispatcher
    dispatcher.input_queue.put(msg)
    
    # Access properties
    event_type = msg.get_event_type()  # e.g., "FSDJump"
    print(f"{msg.cmdr} triggered {event_type}")
```

---

## DbArchivalMessage

**Source:** `disco2/comm/messages.py:198`

### Purpose

Requests database write operations for storing processed data. Used by processors to persist journal event data asynchronously.

### Constructor

```python
DbArchivalMessage(table_name: str, data: Dict[str, Any])
```

**Parameters:**
- `table_name: str` - Database table/entity name
- `data: Dict[str, Any]` - Data to write

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `table_name` | `str` | Target database table |
| `data` | `Dict[str, Any]` | Data to persist |

### Usage Example

```python
from disco2.comm.messages import DbArchivalMessage

# Archive scan data
msg = DbArchivalMessage(
    table_name="scans",
    data={
        "system_address": 12345678,
        "body_id": 1,
        "scan_type": "Detailed",
        "timestamp": "2026-02-13T21:00:00Z"
    }
)

# Send to database processor
db_queue.put(msg)
```

---

## ScreenshotProcessingMessage

**Source:** `disco2/comm/messages.py:230`

### Purpose

Requests screenshot file processing (conversion, organization). Sent from ScreenshotProcessor to PicConverter service.

### Constructor

```python
ScreenshotProcessingMessage(
    filename: str,
    system: str,
    body: Optional[str] = None,
    cmdr: Optional[str] = None
)
```

**Parameters:**
- `filename: str` - Screenshot filename
- `system: str` - Star system name
- `body: Optional[str]` - Celestial body name
- `cmdr: Optional[str]` - Commander name

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `filename` | `str` | Screenshot filename |
| `system` | `str` | Star system name |
| `body` | `Optional[str]` | Body name (if near body) |
| `cmdr` | `Optional[str]` | Commander name |

### Usage Example

```python
from disco2.comm.messages import ScreenshotProcessingMessage

# Process screenshot
msg = ScreenshotProcessingMessage(
    filename="Screenshot_0123.bmp",
    system="Sol",
    body="Earth",
    cmdr="CMDR Example"
)

# Send to PicConverter
pic_converter.queue.put(msg)
```

---

## GuiUpdateMessage

**Source:** `disco2/comm/messages.py:340`

### Purpose

Broadcasts UI widget updates to all registered GUI components. Used for updating labels, status displays, and other UI elements.

### Constructor

```python
GuiUpdateMessage(widget_id: str, key: str, value: Any)
```

**Parameters:**
- `widget_id: str` - Target widget identifier
- `key: str` - Update key/field name
- `value: Any` - New value

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `widget_id` | `str` | Widget identifier |
| `key` | `str` | Field to update |
| `value` | `Any` | New value |

### Usage Example

```python
from disco2.comm.messages import GuiUpdateMessage

# Update system label
msg = GuiUpdateMessage(
    widget_id="system_label",
    key="text",
    value="Current System: Sol"
)

# Broadcast to all GUI components
output_dispatcher.broadcast(msg)
```

---

## DbQueryMessage

**Source:** `disco2/comm/messages.py:405`

### Purpose

Requests database query operations with asynchronous response. Includes reply queue for receiving results.

### Constructor

```python
DbQueryMessage(query_object: Any, reply_queue: Queue)
```

**Parameters:**
- `query_object: Any` - Query DTO/specification
- `reply_queue: Queue` - Queue for response delivery

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `query_object` | `Any` | Query specification |
| `reply_queue` | `Queue` | Response queue |

### Usage Example

```python
from disco2.comm.messages import DbQueryMessage, DbResponseMessage
from queue import Queue

# Create reply queue
reply_queue = Queue()

# Send query
msg = DbQueryMessage(
    query_object={"system_address": 12345678},
    reply_queue=reply_queue
)
db_processor.input_queue.put(msg)

# Wait for response
response: DbResponseMessage = reply_queue.get(timeout=5.0)
if response.success:
    print(f"Found {len(response.results)} results")
```

---

## DbResponseMessage

**Source:** `disco2/comm/messages.py:449`

### Purpose

Returns database query results. Sent as reply to DbQueryMessage with success status and result data.

### Constructor

```python
DbResponseMessage(
    query_id: str,
    success: bool,
    results: Optional[List[Any]] = None,
    error: Optional[str] = None
)
```

**Parameters:**
- `query_id: str` - Original query message ID
- `success: bool` - Query success flag
- `results: Optional[List[Any]]` - Query results (if successful)
- `error: Optional[str]` - Error message (if failed)

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `query_id` | `str` | Original query ID |
| `success` | `bool` | Success flag |
| `results` | `Optional[List[Any]]` | Result data |
| `error` | `Optional[str]` | Error message |

### Usage Example

```python
from disco2.comm.messages import DbResponseMessage

# Success response
response = DbResponseMessage(
    query_id="abc-123",
    success=True,
    results=[{"system": "Sol", "bodies": 9}]
)

# Error response
error_response = DbResponseMessage(
    query_id="abc-123",
    success=False,
    error="Database connection failed"
)
```

---

## ScanMessage

**Source:** `disco2/comm/messages.py:516`

### Purpose

Carries scan event data for live feed display. Used for real-time exploration tracking and notifications.

### Constructor

```python
ScanMessage(
    scan_type: str,
    body_name: str,
    system_name: str,
    data: Dict[str, Any]
)
```

**Parameters:**
- `scan_type: str` - Type of scan ("Basic", "Detailed", "AutoScan")
- `body_name: str` - Scanned body name
- `system_name: str` - Star system name
- `data: Dict[str, Any]` - Complete scan data

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `scan_type` | `str` | Scan type |
| `body_name` | `str` | Body name |
| `system_name` | `str` | System name |
| `data` | `Dict[str, Any]` | Scan data |

### Usage Example

```python
from disco2.comm.messages import ScanMessage

# Report detailed scan
msg = ScanMessage(
    scan_type="Detailed",
    body_name="Earth",
    system_name="Sol",
    data={
        "TerraformState": "Terraformed",
        "Atmosphere": "Nitrogen",
        "Gravity": 1.0
    }
)

# Send to GUI feed
gui_queue.put(msg)
```

---

## StatusMessage

**Source:** `disco2/comm/messages.py:613`

### Purpose

Displays temporary status messages in the plugin's status bar. Used for user notifications and operation feedback.

### Constructor

```python
StatusMessage(message: str, timeout: float = 3.0)
```

**Parameters:**
- `message: str` - Status text to display
- `timeout: float` - Display duration in seconds (default: 3.0)

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `message` | `str` | Status text |
| `timeout` | `float` | Display duration (seconds) |

### Usage Example

```python
from disco2.comm.messages import StatusMessage

# Short notification
msg = StatusMessage("Screenshot processed", timeout=2.0)

# Longer message
msg = StatusMessage("Database synchronization complete", timeout=5.0)

# Send through Dispatcher output queue (broadcast)
dispatcher.output_dispatcher.input_queue.put(msg)
```

**Note:** Default timeout changed from 10 seconds to 3.0 seconds in v2 architecture.

---

## LocationMessage

**Source:** `disco2/comm/messages.py:664`

### Purpose

Broadcasts current location updates (star system, body) to all GUI components. Used for synchronized location display.

### Constructor

```python
LocationMessage(
    system: str,
    body: Optional[str] = None,
    station: Optional[str] = None
)
```

**Parameters:**
- `system: str` - Star system name
- `body: Optional[str]` - Current body name
- `station: Optional[str]` - Docked station name

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `system` | `str` | System name |
| `body` | `Optional[str]` | Body name |
| `station` | `Optional[str]` | Station name |

### Usage Example

```python
from disco2.comm.messages import LocationMessage

# FSD jump to new system
msg = LocationMessage(system="Alpha Centauri")

# Approach body
msg = LocationMessage(system="Alpha Centauri", body="Proxima b")

# Dock at station
msg = LocationMessage(
    system="Alpha Centauri",
    body="Proxima b",
    station="Hutton Orbital"
)

# Broadcast to all GUI
output_dispatcher.broadcast(msg)
```

---

## Message Flow Examples

### Example 1: Journal Event Processing

```python
from disco2.comm.messages import RawJournalMessage

# 1. EDMC calls journal_entry()
def journal_entry(cmdr, is_beta, system, station, entry, state):
    # 2. Wrap in message
    msg = RawJournalMessage(
        cmdr=cmdr,
        is_beta=is_beta,
        raw_data=entry
    )
    
    # 3. Send to InputDispatcher
    dispatcher.input_queue.put(msg)
    
    # 4. InputDispatcher routes based on event type
    # 5. Appropriate processor handles message
```

### Example 2: Async Database Query

```python
from disco2.comm.messages import DbQueryMessage, DbResponseMessage
from queue import Queue

# 1. Create reply queue
reply_queue = Queue()

# 2. Send query
query = DbQueryMessage(
    query_object={"find_system": "Sol"},
    reply_queue=reply_queue
)
db_processor.input_queue.put(query)

# 3. Wait for response
try:
    response: DbResponseMessage = reply_queue.get(timeout=5.0)
    if response.success:
        for result in response.results:
            print(f"Found: {result}")
    else:
        print(f"Query failed: {response.error}")
except queue.Empty:
    print("Query timeout")
```

### Example 3: GUI Update Broadcast

```python
from disco2.comm.messages import GuiUpdateMessage, LocationMessage

# Update specific widget
widget_msg = GuiUpdateMessage(
    widget_id="jump_label",
    key="text",
    value="Next: Colonia"
)

# Broadcast location change
location_msg = LocationMessage(system="Colonia")

# Both sent through OutputDispatcher
output_dispatcher.broadcast(widget_msg)
output_dispatcher.broadcast(location_msg)

# All registered GUI components receive updates
```

---

## Best Practices

### 1. Always Use Correct Message Type

```python
# ✓ Good: Use specific message type
msg = RawJournalMessage(cmdr="Test", is_beta=False, raw_data={...})

# ✗ Bad: Don't use DiscoMessage directly
msg = DiscoMessage()  # Abstract base class
```

### 2. Handle Optional Fields

```python
msg = LocationMessage(system="Sol")

# ✓ Good: Check for None
if msg.body:
    print(f"Near {msg.body}")

# ✗ Bad: Assume fields are set
print(f"Near {msg.body}")  # May be None
```

### 3. Use Type Hints

```python
from disco2.comm.messages import RawJournalMessage

# ✓ Good: Type hints for clarity
def process_message(msg: RawJournalMessage) -> None:
    event = msg.get_event_type()
    # Type checker knows msg is RawJournalMessage
```

### 4. Timeout Handling

```python
from queue import Empty

try:
    response = reply_queue.get(timeout=5.0)
except Empty:
    # Handle timeout gracefully
    logger.warning("Query timeout after 5 seconds")
```

---

## Related Documentation

- **[Dispatcher Module](ENGINES.md)** - Message routing and distribution
- **[Modules Package](MODULES.md)** - Processor classes using messages
- **[Database Module](DATABASE.md)** - DbQueryMessage/DbResponseMessage usage
- **[Communication Architecture](COMM.md)** - V2 message-based design

---

## Migration from V1

### Old Pattern (V1)
```python
# Direct queue with tuples
screenshot_queue.put((cmdr, journal_entry))
```

### New Pattern (V2)
```python
# Typed messages
msg = RawJournalMessage(cmdr=cmdr, is_beta=False, raw_data=journal_entry)
dispatcher.input_queue.put(msg)
```

**Benefits:**
- Type safety with BData validation
- Unique IDs for message tracking
- Timestamps for debugging
- Standardized properties across all messages

---

**Last Updated:** 2026-02-13  
**Author:** Jacek 'Szumak' Kotlarski  
**Version:** v2 Message Architecture
