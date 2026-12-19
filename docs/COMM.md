# Communication Architecture

**Source:** `disco2/comm/`
**Status:** Current implementation
**Last reviewed:** 2026-12-19

## Purpose

EDMC-Disco2 uses typed message objects and thread-safe QueueTool
`MessageQueue` instances to separate EDMC callbacks, background processors,
database access and GUI consumers. The communication layer is implemented in:

- `disco2/comm/messages.py` - message classes;
- `disco2/comm/dispatcher.py` - input routing and output broadcasting;
- `disco2/comm/mixins.py` - producer, consumer and request-reply helpers;
- `disco2/comm/widgets.py` - Tkinter polling helpers;
- `disco2/comm/db_processor.py` - serialized database worker.

The target direction is to pass only dedicated `DiscoMessage` subclasses
between workers. The current boundary is transitional: journal and CAPI
messages still contain the original payload as `Dict[str, Any]`, but that
payload is wrapped and routed through a typed message object.

Raw CAPI data has two explicit paths. `CapiDataMessage` is consumed by
`CapiDiagnosticProcessor` for JSONL persistence. After the write succeeds, the
processor emits `CommanderDataMessage` or `FleetCarrierDataMessage` to the
dedicated GUI queue. The GUI modules never consume the raw CAPI message.
Both GUI modules use the same two-level presentation contract as `VesselFrame`:
an `Overview` panel for the operational summary and a scrollable `Details`
panel with collapsible sections for the remaining snapshot data.

## Message model

`DiscoMessage` is a `BData`-based base class. It assigns every message a
unique string `id` and a creation `timestamp`. Concrete messages expose
typed properties and are selected by the receiving worker with
`isinstance()`.

Messages are not dataclasses and the communication layer does not treat them
as immutable values. The documented contract is that a producer constructs a
message once and a consumer reads its public properties.

The current message catalogue is documented in [MESSAGES.md](MESSAGES.md).

## Main data path

```text
EDMC journal_entry()
        |
        v
Disco2.journal_dispatcher()
        |
        v
InputDispatcher.input_queue
        |
        +--> DbArchivalMessage ------> DbProcessor.input_queue
        +--> ScreenshotProcessingMessage -> ScreenshotProcessor.input_queue
        +--> RawJournalMessage ------> VesselProcessor.input_queue
        +--> Scan/Location/Info/Status/Refresh
        |       |
        |       v
        |   OutputDispatcher.input_queue
        |       |
        |       +--> StarSystemGui queue
        |       +--> SystemSearchGui queue
        |       +--> MainDialog output/info queues
        |       +--> VesselProcessor queue
        |       +--> StatusProcessor queue
```

CAPI snapshots follow a direct processor-to-GUI path:

```text
EDMC capi callback
        |
        v
CapiDataMessage -> CapiDiagnosticProcessor -> JSONL file
                                      |
                                      +--> CommanderDataMessage
                                      |       -> CommanderGui queue
                                      |
                                      +--> FleetCarrierDataMessage
                                              -> FleetCarrierGui queue
        |
        +--> NotesUpdateMessage/ProbesMessage -> DbProcessor.input_queue
```

`InputDispatcher` owns the first routing decision. For a journal event it
may create multiple message objects, which is intentional fan-out. Each
destination has its own queue.

`OutputDispatcher` is a broadcast dispatcher, not a keyed router. Every
registered consumer queue receives every output message. Consumers filter
messages by class in their `process_message()` method.

## Request-reply path

Database queries use a one-shot reply queue:

1. A caller creates a `MessageQueue`.
2. It constructs `DbQueryMessage(query_object, reply_queue)`.
3. The message is sent to `InputDispatcher.input_queue`.
4. `InputDispatcher` forwards it to `DbProcessor.input_queue`.
5. `DbProcessor` executes the query inside `db_session`.
6. The processor places a `DbResponseMessage` on the supplied reply queue.

`SystemSearchMessage` uses the same direct reply-queue pattern with strongly
typed search and pagination fields. `TkQueryableMixin` provides polling with
`widget.after()`; `QueryableMixin.query_database()` is blocking and must not
be called from the Tk main thread.

Query results are materialized before the response is sent. Pony ORM entities
must not cross the worker boundary because relation access may require the
originating session.

## Thread ownership

| Component | Input queue | Processing context |
| --- | --- | --- |
| `InputDispatcher` | Main dispatcher queue | `InputDispatcherThread` |
| `OutputDispatcher` | Output dispatcher queue | `OutputDispatcherThread` |
| `DbProcessor` | Registered DB queue | `DbProcessorThread` |
| `ScreenshotProcessor` | Registered screenshot queue | `ScreenshotProcessorThread` |
| `VesselProcessor` | Registered broadcast queue | `VesselProcessor-Thread` |
| `StatusProcessor` | Registered broadcast queue | Status worker |
| `StarSystemGui` | Dedicated GUI queue | Star-system worker |
| `SystemSearchGui` | Dedicated location/output queue | System-search worker |
| `CapiDiagnosticProcessor` | Dedicated CAPI queue | CAPI worker |
| `CommanderGui` | Dedicated commander snapshot queue | Commander GUI worker |
| `FleetCarrierGui` | Dedicated fleet-carrier snapshot queue | Fleet-carrier GUI worker |

Tk widgets must be updated from the Tk event loop. Worker code should pass
messages or schedule callbacks rather than directly manipulating widgets.

## Ordering and delivery semantics

- `MessageQueue` preserves FIFO order only within one queue.
- Fan-out does not provide a global ordering across destination queues.
- There is no acknowledgement, retry, priority or persistence mechanism.
- Application-created communication queues are unbounded `MessageQueue`
  instances. `DiscoMessageQueue` adds legacy inspection helpers required by
  existing Disco2 callers.
- Output broadcast can deliver messages to consumers that do not use them.
- Consumers are responsible for filtering, debouncing and handling stale
  messages.

Consequently, a GUI message and a database write created from the same journal
event may be processed at different times. Code must not infer completion of
one queue from observation of another queue.

## Lifecycle

`Disco2` creates and registers all queues, starts processors, then starts the
dispatcher and its output listener. Shutdown signals the dispatcher first,
stops the output listener and then stops the auxiliary processors and the
database worker.

The database worker drains pending input while stopping. The dispatchers and
most auxiliary workers use stop events and polling timeouts, so callers must
not assume that every message still present in a dispatcher or broadcast queue
will be processed during shutdown.

## Design direction

The intended next stage is to replace payload-bearing fields such as
`raw_data`, `data` and unrestricted `query_object` with domain-specific
message payload classes. The migration should preserve the existing routing
boundary while moving validation and event interpretation out of workers that
currently inspect dictionaries.

## QueueTool migration status

The internal communication model now uses QueueTool `MessageQueue`,
`Envelope` and `MessageWorker` throughout the application-created lifecycle.
`DiscoMessage` derives from QueueTool `Message`, and migrated workers place
typed domain messages directly in envelopes. The temporary transport wrapper
has been removed.

`disco2/comm/queuetool_adapter.py` contains only Disco2-specific composition:
`DiscoMessageQueue` supplies legacy inspection helpers such as `qsize()` and
`get_nowait()`, while the worker and bridge classes adapt existing lifecycle
callbacks to QueueTool workers.

Worker startup paths explicitly validate that their transport queues are
initialized before constructing workers. QueueTool polling uses its
`get(timeout=...)` API rather than standard-library-only `get_nowait()` or
`block` arguments.

All Disco2 communication APIs now require QueueTool `MessageQueue`; the
standard-library `queue.Queue` is no longer accepted at project boundaries.
The route-optimization logging queue in `SystemSearchGui` uses a standard-library
`SimpleQueue` only because the external `Euclid` API requires that interface.
After optimization, its `Log` records are forwarded with their original
severity to the Disco2 logging system; the queue is not a Disco2 message
channel.
