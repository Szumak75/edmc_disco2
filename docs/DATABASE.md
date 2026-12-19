# Database Communication

**Sources:** `disco2/comm/db_processor.py`, `disco2/models/`
**Status:** Current implementation
**Last reviewed:** 2026-12-19

## Role of `DbProcessor`

`DbProcessor` is the single background owner of the plugin's Pony ORM
operations. It is initialized with:

```python
DbProcessor(app: App, db_path: str)
```

Its input queue is created by `MessageConsumerMixin` and registered with
`InputDispatcher` by `Disco2`.

The processor accepts these message types:

| Message | Operation |
| --- | --- |
| `DbArchivalMessage` | Persist a journal event |
| `DbQueryMessage` | Execute an enrichment, name-search, bookmark or legacy query |
| `SystemSearchMessage` | Execute a validated paginated system search |
| `NotesUpdateMessage` | Save a system or body note |
| `ProbesMessage` | Save probe-count data |
| `ScanMessage` | Process scan data |

Unknown message types are logged and ignored.

## Database ownership and sessions

The database is initialized during `DbProcessor` construction. Entities are
defined and mapped there, and SQLite is configured with `TRUNCATE` journal
mode. Database work is performed in the processor thread and inside
`db_session` blocks.

Pony ORM entities must remain inside the worker/session boundary. Query
handlers convert results to dictionaries or other materialized values before
placing them on a `DbResponseMessage` reply queue. This prevents lazy-loading
access after the session has ended and avoids passing ORM state between
threads.

## Write path

```text
RawJournalMessage
        |
        v
InputDispatcher
        |
        v
DbArchivalMessage(data=...)
        |
        v
DbProcessor.input_queue
        |
        v
db_session -> entity update -> commit
```

`InputDispatcher` selects journal events using the event filters from
`disco2.keys`. The archival message currently contains the source event
dictionary. The next communication-layer migration should replace this
payload with event-specific archival message classes.

`NotesUpdateMessage`, `ProbesMessage` and `ScanMessage` bypass the generic
archival wrapper and are handled directly by dedicated methods.

## Query path

```text
caller
  |
  +--> DbQueryMessage(query_object, reply_queue)
  |          |
  |          v
  |    InputDispatcher -> DbProcessor
  |                          |
  |                          v
  |                    DbResponseMessage
  |                          |
  +--------------------------+
```

Current dictionary query types include:

- `system_enrichment`;
- `system_enrichment_full`;
- `system_name_search`;
- `system_bookmark_toggle`.

There is also a compatibility path for objects exposing
`system_address`. New query functionality should use dedicated typed query
messages instead of extending the unrestricted dictionary protocol.

`SystemSearchMessage` is already a typed query message. It validates its
search center, radius and pagination before it reaches the database worker.

## Thread and shutdown behavior

`start()` creates `DbProcessorThread`. Its loop waits for messages with a
timeout and continues processing until the stop condition is set and the
queue is empty. `stop()` joins the worker and then disconnects the database.

The DB queue is FIFO and provides serialization, but it does not provide
priorities, retries or transaction acknowledgements to producers. A database
response timeout is a caller concern.

## Current limitations and migration targets

- `DbArchivalMessage.data` is still `Dict[str, Any]`.
- `DbQueryMessage.query_object` is still `Any`.
- Query result data is still represented by dictionaries and lists.
- There is no correlation field in `DbResponseMessage`; the reply queue
  provides request association.
- A query can be dropped if the DB queue is not registered, so callers must
  have a defined failure path.

These are communication-model migration points, not reasons to bypass the
message boundary. The preferred change is to add a new message class with a
closed payload contract and migrate one event/query family at a time.
