# Dispatcher Engine Documentation

**Package:** `disco2.comm`  
**Source:** `disco2/comm/dispatcher.py`  
**Purpose:** V2 message-based architecture for event routing and component communication

---

## Overview

The Dispatcher Engine is the central nervous system of EDMC-Disco2's V2 architecture. It implements a dual-threaded message routing system that decouples event producers (journal events, user actions) from consumers (processors, GUI components).

### Key Concepts

1. **Message-Based Communication** - All components communicate via typed DiscoMessage objects
2. **Dual-Thread Architecture** - InputDispatcher handles incoming events, OutputDispatcher broadcasts updates
3. **Type-Safe Routing** - Messages routed based on Python type checking (isinstance)
4. **Decoupled Design** - Producers and consumers don't know about each other
5. **Thread Safety** - Queue-based communication ensures safe multi-threading

### Architecture Diagram

```
                    ┌─────────────────────────────────────────┐
                    │          EDMC Plugin Hooks              │
                    │  (journal_entry, dashboard_entry, etc)  │
                    └──────────────────┬──────────────────────┘
                                       │
                                       ▼
                    ┌─────────────────────────────────────────┐
                    │       RawJournalMessage Creation        │
                    └──────────────────┬──────────────────────┘
                                       │
                                       ▼
┌──────────────────────────────────────────────────────────────────────┐
│                         InputDispatcher                              │
│  ┌────────────────────────────────────────────────────────────┐     │
│  │              Input Queue (DiscoMessage)                    │     │
│  └──────────────────┬─────────────────────────────────────────┘     │
│                     │                                                │
│                     ▼                                                │
│         ┌──────────────────────────┐                                │
│         │   Smart Routing Logic    │                                │
│         │  (type-based dispatch)   │                                │
│         └──────────┬───────────────┘                                │
│                    │                                                 │
│          ┌─────────┼─────────┬──────────┐                          │
│          ▼         ▼         ▼          ▼                           │
│      [DbQueue] [Screenshot] [Processor] [Output]                    │
└──────────┼─────────┼─────────┼──────────┼──────────────────────────┘
           │         │         │          │
           ▼         ▼         ▼          ▼
    ┌──────────┐ ┌──────────┐ ┌────────────┐ ┌──────────────────────┐
    │ Database │ │Screenshot│ │  Other     │ │  OutputDispatcher    │
    │Processor │ │Processor │ │ Processors │ │                      │
    └──────────┘ └──────────┘ └────────────┘ │  ┌────────────────┐  │
                                              │  │ Output Queue   │  │
                                              │  └────────┬───────┘  │
                                              │           │          │
                                              │           ▼          │
                                              │  ┌────────────────┐  │
                                              │  │   Broadcast    │  │
                                              │  │   to All GUIs  │  │
                                              │  └────────┬───────┘  │
                                              └───────────┼──────────┘
                                                          │
                         ┌────────────────────────────────┼────────┐
                         ▼                                ▼        ▼
                    ┌──────────┐                    ┌──────────┐ ┌─────────┐
                    │  GUI      │                    │  GUI     │ │  GUI    │
                    │ Widget 1  │                    │ Widget 2 │ │ Widget N│
                    └──────────┘                    └──────────┘ └─────────┘
```

---

## V2 Architecture vs V1 (Legacy)

### V1 Architecture (Deprecated)

**Old System:** EdJournalDispatcher (queue-based tuples)
- ❌ Direct tuple passing: `(cmdr, journal_entry)`
- ❌ No type safety
- ❌ Tight coupling between components
- ❌ Difficult to extend
- ❌ Manual routing logic in each consumer

**File:** `disco2/engines.py` (REMOVED in V2)

### V2 Architecture (Current)

**New System:** Dispatcher + DiscoMessage (typed objects)
- ✅ Typed messages with validation
- ✅ Automatic UUID and timestamp tracking
- ✅ Decoupled components via queues
- ✅ Smart routing based on message type
- ✅ Easy to add new message types

**File:** `disco2/comm/dispatcher.py`

### Migration Path

```python
# V1 (Old - Don't use)
from disco2.engines import EdJournalDispatcher  # ❌ Doesn't exist

dispatcher = EdJournalDispatcher()
dispatcher.queue.put((cmdr, entry))  # ❌ Tuples

# V2 (Current)
from disco2.core import App, Disco2  # ✅ Correct imports
from disco2.comm.dispatcher import Dispatcher
from disco2.comm.messages import RawJournalMessage

app = App()
dispatcher = Dispatcher(app)
msg = RawJournalMessage(cmdr=cmdr, is_beta=False, raw_data=entry)
dispatcher.input_dispatcher.input_queue.put(msg)  # ✅ Typed messages
```

---

## Dispatcher Class

**Source:** `disco2/comm/dispatcher.py:307`

### Purpose

Main orchestrator class that manages InputDispatcher and OutputDispatcher lifecycles. Provides unified interface for queue registration and dispatcher control.

### Constructor

```python
Dispatcher(app: App)
```

**Parameters:**
- `app: App` - Application instance for logging and configuration

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `input_dispatcher` | `InputDispatcher` | Handles incoming messages |
| `output_dispatcher` | `OutputDispatcher` | Broadcasts to GUIs |

### Public Methods

| Method | Description |
|--------|-------------|
| `start()` | Start both dispatchers in separate threads |
| `stop()` | Gracefully stop all dispatcher threads |
| `register_db_queue(q: Queue)` | Register database processor queue |
| `register_gui_queue(q: Queue)` | Register GUI component queue |
| `register_screenshot_queue(q: Queue)` | Register screenshot processor queue |
| `send_to_output(msg: DiscoMessage)` | Bridge: send message from Input to Output |

### Usage Example

```python
from disco2.core import App
from disco2.comm.dispatcher import Dispatcher
from queue import Queue

# Initialize
app = App()
dispatcher = Dispatcher(app)

# Register queues
db_queue = Queue()
gui_queue = Queue()
screenshot_queue = Queue()

dispatcher.register_db_queue(db_queue)
dispatcher.register_gui_queue(gui_queue)
dispatcher.register_screenshot_queue(screenshot_queue)

# Start processing
dispatcher.start()

# ... plugin runs ...

# Shutdown
dispatcher.stop()
```

---

## InputDispatcher Class

**Source:** `disco2/comm/dispatcher.py:60`

### Purpose

Routes incoming messages to appropriate processors based on message type and content. Runs in dedicated thread to avoid blocking EDMC main thread.

### Key Responsibilities

1. **Route RawJournalMessage** - Parse and forward journal events
2. **Route DbQueryMessage** - Forward database queries
3. **Smart Event Filtering** - Only process relevant journal events
4. **Location Tracking** - Update current star system state
5. **Bridge to OutputDispatcher** - Send LocationMessage updates

### Constructor

```python
InputDispatcher(app: App, parent: Dispatcher)
```

**Parameters:**
- `app: App` - Application instance
- `parent: Dispatcher` - Parent dispatcher for bridging

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `input_queue` | `Queue` | Messages to process (inherited from MessageConsumerMixin) |
| `parent` | `Dispatcher` | Parent dispatcher reference |

### Public Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `process_message()` | `(msg: DiscoMessage) -> None` | Route message to handler |
| `register_db_queue()` | `(q: Queue) -> None` | Set database processor queue |
| `register_screenshot_queue()` | `(q: Queue) -> None` | Set screenshot processor queue |

### Smart Routing Logic

```python
def process_message(self, msg: DiscoMessage) -> None:
    if isinstance(msg, RawJournalMessage):
        self._handle_raw_journal(msg)
    elif isinstance(msg, DbQueryMessage):
        self._handle_db_query(msg)
    else:
        self.logger.message_warning = f"Unknown message type: {type(msg)}"
```

### Event Filtering

InputDispatcher uses `EDMCEventFilter` to process only relevant journal events:

- ✅ **Location Events:** FSDJump, Location, CarrierJump
- ✅ **Scan Events:** Scan, FSSDiscoveryScan, FSSBodySignals
- ✅ **Screenshot Events:** Screenshot
- ❌ **Ignored:** Heartbeat, Music, FileHeader, etc.

**Filter List:** See `disco2/keys.py:EDMCEventFilter`

### Usage Example

```python
from disco2.comm.dispatcher import InputDispatcher
from disco2.comm.messages import RawJournalMessage

# Created automatically by Dispatcher
input_disp = dispatcher.input_dispatcher

# Send message
msg = RawJournalMessage(cmdr="Test", is_beta=False, raw_data={
    "event": "FSDJump",
    "StarSystem": "Sol",
    "SystemAddress": 12345
})
input_disp.input_queue.put(msg)

# InputDispatcher routes to appropriate processor
```

---

## OutputDispatcher Class

**Source:** `disco2/comm/dispatcher.py:239`

### Purpose

Broadcasts messages to all registered GUI components. Ensures UI updates are distributed to multiple windows/widgets without direct coupling.

### Key Responsibilities

1. **Broadcast LocationMessage** - System/body location updates
2. **Broadcast GuiUpdateMessage** - Widget-specific updates
3. **Broadcast ScanMessage** - Live scan feed
4. **Manage GUI Registry** - Track all GUI component queues
5. **Thread-Safe Broadcasting** - Safe concurrent access

### Constructor

```python
OutputDispatcher(app: App)
```

**Parameters:**
- `app: App` - Application instance

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `input_queue` | `Queue` | Messages to broadcast (inherited) |

### Public Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `process_message()` | `(msg: DiscoMessage) -> None` | Broadcast to all GUIs |
| `register_gui_queue()` | `(q: Queue) -> None` | Add GUI component queue |

### Broadcasting Strategy

```python
def process_message(self, msg: DiscoMessage) -> None:
    queues = self._get_data(key=_Keys.GUI_QUEUES)
    for q in queues:
        try:
            q.put(msg)  # Non-blocking broadcast
        except Exception as e:
            self.logger.message_error = f"Failed to broadcast: {e}"
```

**Note:** Current implementation broadcasts ALL messages to ALL GUIs. Future enhancement: selective routing based on `widget_id` in `GuiUpdateMessage`.

### Usage Example

```python
from disco2.comm.dispatcher import OutputDispatcher
from disco2.comm.messages import LocationMessage

# Created automatically by Dispatcher
output_disp = dispatcher.output_dispatcher

# Register GUI components
from queue import Queue
gui1_queue = Queue()
gui2_queue = Queue()

output_disp.register_gui_queue(gui1_queue)
output_disp.register_gui_queue(gui2_queue)

# Send location update
msg = LocationMessage(system="Sol", body="Earth")
output_disp.input_queue.put(msg)

# Both GUI queues receive the message
```

---

## Message Flow Patterns

### Pattern 1: Journal Event Processing

**Flow:** EDMC Hook → InputDispatcher → Processor → OutputDispatcher → GUIs

```python
# 1. EDMC calls journal_entry()
def journal_entry(cmdr, is_beta, system, station, entry, state):
    # 2. Wrap in message
    msg = RawJournalMessage(cmdr=cmdr, is_beta=is_beta, raw_data=entry)
    
    # 3. Send to InputDispatcher
    disco2_plugin.dispatcher.input_dispatcher.input_queue.put(msg)
    
    # 4. InputDispatcher processes based on event type
    #    - Location events → LocationMessage → OutputDispatcher
    #    - Scan events → ScanMessage → OutputDispatcher
    #    - Screenshot events → ScreenshotProcessingMessage → Screenshot Processor
```

### Pattern 2: Database Query (Request-Response)

**Flow:** Component → InputDispatcher → Database Processor → Reply Queue

```python
from disco2.comm.messages import DbQueryMessage, DbResponseMessage
from queue import Queue

# 1. Create reply queue
reply_queue = Queue()

# 2. Create query message
query = DbQueryMessage(
    query_object={"find_system": "Sol"},
    reply_queue=reply_queue
)

# 3. Send to InputDispatcher
dispatcher.input_dispatcher.input_queue.put(query)

# 4. Database processor sends response
response: DbResponseMessage = reply_queue.get(timeout=5.0)
```

### Pattern 3: GUI Update Broadcast

**Flow:** Processor → OutputDispatcher → All GUIs

```python
from disco2.comm.messages import GuiUpdateMessage

# 1. Create update message
msg = GuiUpdateMessage(
    widget_id="status_label",
    key="text",
    value="Current System: Sol"
)

# 2. Send to OutputDispatcher
dispatcher.output_dispatcher.input_queue.put(msg)

# 3. All registered GUI queues receive message
# 4. Each GUI widget checks widget_id and updates accordingly
```

### Pattern 4: Location Update Propagation

**Flow:** InputDispatcher → OutputDispatcher → All GUIs (automatic)

```python
# 1. FSDJump event received
msg = RawJournalMessage(cmdr="Test", is_beta=False, raw_data={
    "event": "FSDJump",
    "StarSystem": "Alpha Centauri",
    "SystemAddress": 98765
})

# 2. InputDispatcher._handle_raw_journal() processes
#    - Updates internal CurrentStarSystem state
#    - Creates LocationMessage

# 3. InputDispatcher.send_to_output() bridges to OutputDispatcher

# 4. OutputDispatcher broadcasts to all GUIs automatically
```

---

## Integration with Core Components

### Integration with App and Disco2

**File:** `disco2/core/` (package)

```python
from disco2.core import App, Disco2

# App provides logging and configuration
app = App()

# Disco2 creates and manages Dispatcher
disco2 = Disco2(app)

# Dispatcher lifecycle managed by Disco2
# - Created in Disco2.__init__()
# - Started in Disco2.plugin_start()
# - Stopped in Disco2.plugin_stop()
```

**Disco2 Responsibilities:**
- Create Dispatcher instance
- Register all processor queues
- Register all GUI component queues
- Start/stop dispatcher on plugin lifecycle events

### Integration with Processors

**Processors consume messages from registered queues:**

```python
# Database Processor
class DatabaseProcessor(MessageConsumerMixin):
    def __init__(self, dispatcher: Dispatcher):
        self._init_consumer()
        dispatcher.register_db_queue(self.input_queue)
    
    def process_message(self, msg: DiscoMessage):
        if isinstance(msg, DbArchivalMessage):
            # Store in database
            pass
        elif isinstance(msg, DbQueryMessage):
            # Query database, send response
            pass

# Screenshot Processor
class ScreenshotProcessor(MessageConsumerMixin):
    def __init__(self, dispatcher: Dispatcher):
        self._init_consumer()
        dispatcher.register_screenshot_queue(self.input_queue)
    
    def process_message(self, msg: DiscoMessage):
        if isinstance(msg, ScreenshotProcessingMessage):
            # Convert screenshot
            pass
```

### Integration with GUI Components

**GUI Widgets consume broadcasts from OutputDispatcher:**

```python
from disco2.comm.widgets import TkQueryableMixin

class MyWidget(TkQueryableMixin):
    def __init__(self, dispatcher: Dispatcher):
        self._init_consumer()
        dispatcher.register_gui_queue(self.input_queue)
    
    def process_message(self, msg: DiscoMessage):
        if isinstance(msg, LocationMessage):
            # Update location label
            self.system_label.config(text=msg.system)
        elif isinstance(msg, GuiUpdateMessage):
            if msg.widget_id == "my_widget":
                # Widget-specific update
                pass
```

---

## Thread Safety

### Queue-Based Communication

All inter-component communication uses Python's `queue.Queue`, which is **thread-safe**:

```python
# Producer (any thread)
dispatcher.input_dispatcher.input_queue.put(msg)

# Consumer (dispatcher thread)
msg = self.input_queue.get(timeout=0.2)
```

### Thread Lifecycle

```python
# Start
def start(self):
    # InputDispatcher thread
    t_in = threading.Thread(
        target=self.input_dispatcher._run,
        name="InputDispatcherThread",
        daemon=False  # Graceful shutdown required
    )
    t_in.start()
    
    # OutputDispatcher thread
    t_out = threading.Thread(
        target=self.output_dispatcher._run,
        name="OutputDispatcherThread",
        daemon=False
    )
    t_out.start()

# Stop
def stop(self):
    # Signal threads to stop
    self.input_dispatcher._stop_event.set()
    self.output_dispatcher._stop_event.set()
    
    # Wait for completion
    t_in.join()
    t_out.join()
```

### Best Practices

1. **Never block in message handlers** - Process quickly or spawn worker
2. **Use timeouts on queue.get()** - Avoid infinite waits
3. **Handle exceptions gracefully** - Log errors, don't crash threads
4. **Clean shutdown** - Always call `dispatcher.stop()` on plugin_stop()

---

## Performance Considerations

### Message Processing Overhead

**InputDispatcher:**
- Queue polling: 0.2s timeout (low CPU usage)
- Type checking: O(1) isinstance() calls
- Event filtering: Dictionary lookup (fast)

**OutputDispatcher:**
- Broadcast to N GUIs: O(N) per message
- Non-blocking queue.put() (fast)

### Optimization Opportunities

1. **Selective Broadcasting** - Route GuiUpdateMessage by widget_id
2. **Message Batching** - Accumulate and send multiple updates
3. **Priority Queues** - Critical messages processed first
4. **Async I/O** - For database and file operations

### Current Limitations

- All GUIs receive all broadcasts (no selective routing yet)
- Synchronous message processing (no async/await)
- No message persistence (messages lost on crash)

---

## Debugging and Monitoring

### Logging

All dispatchers use `LoggingComponentMixin`:

```python
self.logger.message_info = "Dispatcher started"
self.logger.message_warning = f"Unknown message type: {type(msg)}"
self.logger.message_error = f"Error processing: {e}"
```

**Log Location:** See `disco2/core/logs.py` for configuration

### Message Tracking

Every message has UUID and timestamp:

```python
msg = RawJournalMessage(cmdr="Test", is_beta=False, raw_data={...})
print(f"Message ID: {msg.id}")  # UUID
print(f"Created: {msg.timestamp}")  # Unix timestamp
```

**Use Case:** Trace message flow through system, debug routing issues

### Common Issues

| Problem | Cause | Solution |
|---------|-------|----------|
| Messages not received | Queue not registered | Call `register_*_queue()` |
| Dispatcher hangs | No stop signal | Call `dispatcher.stop()` |
| GUI not updating | Queue not polled | Use `TkQueryableMixin` |
| Unknown message warning | Wrong message type | Check isinstance() logic |

---

## Examples

### Example 1: Full System Setup

```python
from disco2.core import App, Disco2
from disco2.comm.dispatcher import Dispatcher
from disco2.comm.messages import RawJournalMessage
from queue import Queue

# 1. Initialize
app = App()
dispatcher = Dispatcher(app)

# 2. Create processors
db_queue = Queue()
screenshot_queue = Queue()

# 3. Register queues
dispatcher.register_db_queue(db_queue)
dispatcher.register_screenshot_queue(screenshot_queue)

# 4. Start dispatcher
dispatcher.start()

# 5. Simulate journal event
msg = RawJournalMessage(
    cmdr="Test Commander",
    is_beta=False,
    raw_data={
        "event": "FSDJump",
        "StarSystem": "Sol",
        "SystemAddress": 12345
    }
)
dispatcher.input_dispatcher.input_queue.put(msg)

# 6. Shutdown
dispatcher.stop()
```

### Example 2: Custom Processor

```python
from disco2.comm.mixins import MessageConsumerMixin
from disco2.comm.messages import DiscoMessage, ScanMessage
import threading

class CustomProcessor(MessageConsumerMixin):
    def __init__(self, dispatcher):
        self._init_consumer()
        
        # Register with dispatcher
        dispatcher.register_db_queue(self.input_queue)
        
        # Start processing thread
        self.thread = threading.Thread(target=self._run, daemon=False)
        self.thread.start()
    
    def process_message(self, msg: DiscoMessage):
        if isinstance(msg, ScanMessage):
            print(f"Scan detected: {msg.body_name} in {msg.system_name}")
    
    def _run(self):
        while not self.stopped:
            try:
                msg = self.input_queue.get(timeout=0.2)
                self.process_message(msg)
            except queue.Empty:
                continue

# Usage
processor = CustomProcessor(dispatcher)
```

### Example 3: GUI Component Registration

```python
from disco2.comm.widgets import TkQueryableMixin
from disco2.comm.messages import LocationMessage
import tkinter as tk

class LocationLabel(tk.Label, TkQueryableMixin):
    def __init__(self, parent, dispatcher):
        tk.Label.__init__(self, parent, text="System: Unknown")
        self._init_consumer()
        
        # Register with OutputDispatcher
        dispatcher.register_gui_queue(self.input_queue)
        
        # Start Tkinter polling
        self._query_queue()
    
    def process_message(self, msg):
        if isinstance(msg, LocationMessage):
            self.config(text=f"System: {msg.system}")

# Usage
root = tk.Tk()
label = LocationLabel(root, dispatcher)
root.mainloop()
```

---

## Related Documentation

- **[Messages Module](MESSAGES.md)** - All message types and usage
- **[Modules Package](MODULES.md)** - Processor implementations
- **[Communication Mixins](COMM.md)** - MessageConsumerMixin, MessageProducerMixin
- **[Plugin API](PLUGIN_API.md)** - Integration with EDMC hooks

---

## API Reference

### Dispatcher Class API

```python
class Dispatcher(BData, LoggingComponentMixin):
    def __init__(self, app: App) -> None: ...
    
    # Properties
    @property
    def input_dispatcher(self) -> InputDispatcher: ...
    @property
    def output_dispatcher(self) -> OutputDispatcher: ...
    
    # Methods
    def start(self) -> None: ...
    def stop(self) -> None: ...
    def register_db_queue(self, q: Queue) -> None: ...
    def register_gui_queue(self, q: Queue) -> None: ...
    def register_screenshot_queue(self, q: Queue) -> None: ...
    def send_to_output(self, msg: DiscoMessage) -> None: ...
```

### InputDispatcher Class API

```python
class InputDispatcher(ThBaseObject, MessageConsumerMixin, LoggingComponentMixin):
    def __init__(self, app: App, parent: Dispatcher) -> None: ...
    
    # Properties
    @property
    def parent(self) -> Dispatcher: ...
    
    # Methods
    def process_message(self, msg: DiscoMessage) -> None: ...
    def register_db_queue(self, q: Queue) -> None: ...
    def register_screenshot_queue(self, q: Queue) -> None: ...
```

### OutputDispatcher Class API

```python
class OutputDispatcher(ThBaseObject, MessageConsumerMixin, LoggingComponentMixin):
    def __init__(self, app: App) -> None: ...
    
    # Methods
    def process_message(self, msg: DiscoMessage) -> None: ...
    def register_gui_queue(self, q: Queue) -> None: ...
```

---

**Last Updated:** 2026-02-13  
**Author:** Jacek 'Szumak' Kotlarski  
**Version:** V2 Architecture (Dispatcher-based)  
**Replaces:** EdJournalDispatcher (V1, removed)
