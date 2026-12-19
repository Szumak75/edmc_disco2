# Message Classes

**Source:** `disco2/comm/messages.py`
**Status:** Current implementation
**Last reviewed:** 2026-12-19

## Common contract

All messages inherit from `DiscoMessage`, which inherits from `BData`.
Construction assigns:

- `id: str` - unique message identifier;
- `timestamp: float` - creation time from `time.time()`.

Messages are routed by their concrete class. Do not put tuples, arbitrary
dictionaries or raw ORM entities directly on worker queues. A few message
classes still contain raw external payloads internally; these are migration
boundaries, not the desired final API.

## Message hierarchy

```text
DiscoMessage
├── RawJournalMessage
├── DbArchivalMessage
├── ScreenshotProcessingMessage
├── GuiUpdateMessage
├── GuiRefreshMessage
├── DbQueryMessage
├── SystemSearchMessage
├── DbResponseMessage
├── ScanMessage
├── InfoMessage
├── StatusMessage
├── LocationMessage
├── VesselMessage
├── NotesUpdateMessage
├── ProbesMessage
├── CapiDataMessage
├── CommanderDataMessage
├── FleetCarrierDataMessage
└── FleetCarrierCargoData
```

## Input and processing messages

### `RawJournalMessage`

```python
RawJournalMessage(
    cmdr: str,
    is_beta: bool,
    raw_data: Dict[str, Any],
)
```

Carries the EDMC journal entry and commander context to
`InputDispatcher`. `get_event_type()` reads the event name from the wrapped
payload. This is the primary remaining raw-dictionary boundary.

### `DbArchivalMessage`

```python
DbArchivalMessage(data: Dict[str, Any])
```

Requests persistence of one journal event. `DbProcessor` interprets the event
inside its database session. There is no `table_name` property; event routing
and entity selection are implemented by `DbProcessor`.

### `ScreenshotProcessingMessage`

```python
ScreenshotProcessingMessage(
    filename: str,
    width: int,
    height: int,
    system: str,
    body: str,
    cmdr: str,
    timestamp: str,
)
```

Contains normalized screenshot metadata for `ScreenshotProcessor`.

### `ScanMessage`

```python
ScanMessage(
    star_system: str,
    system_address: int,
    star_pos: List[float],
    scan_data: Dict[str, Any],
)
```

Carries normalized scan identity and coordinates while retaining the complete
scan payload for current processing. It is broadcast to GUI consumers and is
also accepted by `DbProcessor`.

### `VesselMessage`

```python
VesselMessage(vessel_data: VesselData)
```

Carries a normalized `VesselData` update from `VesselProcessor` to
`VesselGui`.

### `CommanderDataMessage`

```python
CommanderDataMessage(data: Dict[str, Any], is_beta: bool = False)
```

Carries a commander CAPI snapshot from `CapiDiagnosticProcessor` to
`CommanderGui`. The raw snapshot is persisted first; this message is emitted
only after successful JSONL persistence.

### `FleetCarrierDataMessage`

```python
FleetCarrierDataMessage(data: Dict[str, Any], is_beta: bool = False)
```

Carries a fleet-carrier CAPI snapshot from `CapiDiagnosticProcessor` to
`FleetCarrierGui`. The raw snapshot is persisted first; this message is emitted
only after successful JSONL persistence.

`FleetCarrierGui.cargo` exposes a typed `FleetCarrierCargoData` collection.
Each entry is a `FleetCarrierCargoItemData` object with `loc_name`,
`category_name`, `stock` and `buy_price`. The collection is replaced on every
new CAPI snapshot, while the original CAPI message remains available for
other presentation sections.

### `NotesUpdateMessage`

```python
NotesUpdateMessage(
    system_address: int,
    star_system_name: str,
    note_text: str,
    body_id: Optional[int] = None,
)
```

Requests a system- or body-note update. `None` for `body_id` means a system
note. The dispatcher forwards the message to the database and emits a
`GuiRefreshMessage`.

### `ProbesMessage`

```python
ProbesMessage(radius: float, count: int)
```

Requests persistence of probe scan information in `TProbes`.

## Output and GUI messages

### `GuiUpdateMessage`

```python
GuiUpdateMessage(widget_id: str, key: str, value: Any)
```

Generic widget update message. It is currently broadcast and consumers decide
whether the `widget_id` and `key` apply to them.

### `GuiRefreshMessage`

```python
GuiRefreshMessage(system_address: int)
```

Requests a refresh of the displayed system after a database-side update.

### `LocationMessage`

```python
LocationMessage(
    star_system: Union[CurrentStarSystem, JumpToStarSystem],
)
```

Carries typed current-location or jump-target state. `CurrentStarSystem`
represents the actual location; `JumpToStarSystem` represents a selected or
planned destination.

### `InfoMessage`

```python
InfoMessage(
    message: Union[str, tk.StringVar],
    font: Optional[Union[str, tkFont.Font]] = None,
    foreground_color: Optional[str] = None,
    background_color: Optional[str] = None,
)
```

Carries an informational GUI message and optional presentation attributes.

### `StatusMessage`

```python
StatusMessage(message: str, timeout: float = 5.0)
```

Carries a transient status-bar message.

## Database request and response messages

### `DbQueryMessage`

```python
DbQueryMessage(query_object: Any, reply_queue: Queue)
```

Carries a database query specification and a one-shot response queue.
Currently supported query specifications are dictionaries used by
`DbProcessor` for system enrichment, name search and bookmark operations, plus
legacy objects exposing `system_address`.

The unrestricted `Any` type is a known migration point. New query APIs should
introduce a dedicated query message or query DTO instead of adding more
dictionary variants.

### `SystemSearchMessage`

```python
SystemSearchMessage(
    center_position: Optional[Tuple[float, float, float]],
    radius_ly: float,
    search_all: bool,
    page: int,
    page_size: int,
    reply_queue: Queue,
)
```

Represents a validated, paginated system search. It rejects invalid numeric
values, missing coordinates for radius searches and page sizes outside
`1..500`.

### `DbResponseMessage`

```python
DbResponseMessage(
    status: str,
    data: Optional[Union[Dict, List[Dict]]] = None,
    error_msg: Optional[str] = None,
)
```

Returns materialized query data or an error. The current status values are
defined by `ResponseDbQueryStatusKeys`; callers must inspect `status` rather
than use undocumented `success`, `results` or `query_id` properties.

## CAPI diagnostic message

### `CapiDataMessage`

```python
CapiDataMessage(
    event: str,
    data: Dict[str, Any],
    is_beta: bool = False,
)
```

Carries raw CAPI data from EDMC callbacks to
`CapiDiagnosticProcessor`. This diagnostic path is separate from the journal
dispatcher.

## Message handling rules

Consumers should:

1. accept a `DiscoMessage` and branch on its concrete type;
2. read public message properties instead of internal `BData` keys;
3. never pass Pony ORM entities through a queue;
4. materialize database results before sending a response;
5. return an explicit `DbResponseMessage` for request failures;
6. avoid blocking the Tk main thread while waiting for a reply.

The long-term migration goal is to replace raw payload fields with dedicated
domain objects while keeping these message classes as the worker boundary.
