# Core and Dispatcher

**Sources:** `disco2/core/app.py`, `disco2/core/disco2.py`,
`disco2/comm/dispatcher.py`
**Status:** Current implementation
**Last reviewed:** 2026-12-19

## `App`

`App` owns application-level configuration and logging services. It also
stores the dispatcher reference used by components that need to submit
messages.

The EDMC entry point initializes the application in this order:

1. set the plugin directory and logging configuration;
2. call `app.commit()`;
3. call `app.start()`;
4. construct `Disco2`.

## `Disco2`

`Disco2` is the plugin controller. During construction it creates:

- `Dispatcher`;
- `DbProcessor`;
- `ScreenshotProcessor`;
- `VesselProcessor`;
- `StatusProcessor`;
- `CapiDiagnosticProcessor`;
- dedicated output queues for star-system GUI, system search and the main
  dialog.

It registers those queues with the dispatcher, starts the workers and starts
the `Disco2` output listener.

`journal_dispatcher(cmdr, journal)` is the non-blocking entry point used by
`load.py`. `capi_dispatcher(event, data, is_beta)` is a separate path for CAPI
diagnostic messages.

## Dispatcher

`Dispatcher` is a facade over two worker loops:

### `InputDispatcher`

Consumes the main input queue and handles:

- `RawJournalMessage`;
- `DbQueryMessage`;
- `SystemSearchMessage`;
- `NotesUpdateMessage`;
- `ProbesMessage`.

For journal messages it performs filtering and fan-out. Depending on the
event, it creates `DbArchivalMessage`, `ScreenshotProcessingMessage`,
`ScanMessage`, `LocationMessage`, `InfoMessage`, `StatusMessage`,
`GuiRefreshMessage` or forwards a raw journal message to the output stream.

### `OutputDispatcher`

Consumes its output queue and broadcasts each message to every registered GUI
consumer queue. It does not select a target queue based on message content.
Consumer workers perform class-based filtering.

## Queue registration

`Disco2` registers queues through:

```python
dispatcher.register_db_queue(queue)
dispatcher.register_screenshot_queue(queue)
dispatcher.register_gui_queue(queue)
```

The registration API stores queue references; it does not create worker
objects or provide delivery guarantees.

## Ordering

The input dispatcher processes its own queue sequentially. It can enqueue
related messages to multiple destination queues, but those queues are
processed independently. FIFO therefore applies per queue, not globally.

For example, a scan can be placed on the DB queue and on the output queue
without guaranteeing that the DB update finishes before a GUI consumer
handles the output message.

## Shutdown

`Dispatcher.stop()` signals and joins the input and output dispatcher
threads. `Disco2.stop()` then stops the output listener and the registered
processors, ending with `DbProcessor` and its database connection.

Polling timeouts make shutdown responsive, but dispatcher queues are not
durable and are not all drained during shutdown.

## Threading rules

- EDMC callbacks only enqueue messages.
- Database access belongs to `DbProcessor`.
- ORM entities must not cross the DB worker boundary.
- Tk widgets must be updated on the Tk event-loop thread.
- Blocking request-reply waits belong in worker threads or use Tk polling.
- Every queue consumer must handle messages it does not own without
  modifying them.
