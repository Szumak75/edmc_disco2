# Processing Modules

**Source:** `disco2/modules/`
**Status:** Current implementation
**Last reviewed:** 2026-12-19

Processing modules are workers connected to the communication layer by
`Queue` instances. They do not receive tuples or direct journal callbacks.
They receive message objects and decide whether to handle them by concrete
message type.

## Module topology

```text
Dispatcher
   |
   +--> ScreenshotProcessor.input_queue
   +--> DbProcessor.input_queue
   +--> OutputDispatcher broadcast queues
             |
             +--> StarSystemGui
             +--> SystemSearchGui
             +--> VesselProcessor
             +--> StatusProcessor
             +--> MainDialog listeners
```

## Screenshot processing

`ScreenshotProcessor(app, queue=None)` consumes
`ScreenshotProcessingMessage` objects. `InputDispatcher` creates these
messages from journal `Screenshot` events and sends them to the registered
processor queue.

The processor normalizes the message to the internal PicConverter dialog
queue. It does not receive `(cmdr, journal)` tuples.

`PicConverter` is a separate runtime service that watches and converts image
files. It reports status through the output/status communication path.

## Vessel processing

`VesselProcessor(app, queue=None)` is registered as an
`OutputDispatcher` consumer. It receives broadcast `RawJournalMessage`
objects, converts supported events to `VesselData`, and emits
`VesselMessage` objects to its dialog queue.

`VesselGui` consumes those `VesselMessage` objects in its own worker and
updates the vessel view.

## Star-system GUI

`StarSystemGui(app, dialog_queue)` consumes broadcast `LocationMessage`,
`ScanMessage` and `GuiRefreshMessage` objects. Its worker:

- changes the displayed current system;
- keeps a searched system visible while travelling;
- requests database enrichment through `DbQueryMessage`;
- refreshes the current system after scans or note updates;
- debounces bursts of scan messages for the same system.

The GUI worker performs blocking database waits outside the Tk main thread.
Actual Tk widget changes must be scheduled or performed by the GUI event-loop
thread.

## System search GUI

`SystemSearchGui` consumes location messages from a dedicated registered
queue. Search requests are represented by `SystemSearchMessage` and returned
through its one-shot reply queue. The search worker schedules final UI
callbacks with Tk's `after()` mechanism.

## Status and information

`StatusProcessor` consumes broadcast `StatusMessage` objects and forwards
them to the main dialog's status channel. `InfoMessage` objects are consumed
by the main dialog information listener.

Both processors receive the whole broadcast stream and filter by message
class.

## CAPI diagnostics

`CapiDiagnosticProcessor` has its own queue and lifecycle. `Disco2.capi_dispatcher()`
wraps EDMC CAPI callbacks in `CapiDataMessage` and sends them directly to this
processor. CAPI data does not pass through the journal `InputDispatcher`.

## Worker contract

A queue-based worker should:

1. expose an input `Queue`;
2. receive `DiscoMessage` objects;
3. branch on concrete message type;
4. keep ORM entities and Tk widgets in their owning thread;
5. handle `queue.Empty` as normal polling behavior;
6. log processing failures and continue where safe;
7. stop through its event and join its worker thread.

The preferred future direction is to replace the raw payload inside
`RawJournalMessage`, `DbArchivalMessage` and `ScanMessage` with dedicated
domain objects. The processor topology should remain unchanged while those
payload contracts become stricter.
