# EDMC-Disco2 Plugin TODO

**Author:**  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
**Version:** 0.9.68
**Last Updated:** 2026-12-19

## ⚠️ CRITICAL NOTICE - External Libraries

### READ ONLY Directories

The following directories contain **local copies** of external libraries and **MUST NOT** be modified:

- **`disco2/jsktoolbox/`** - JskToolBox utility library
- **`disco2/pony312/`** - Pony ORM library

**These directories are synchronized from external repositories:**
- ❌ **DO NOT MODIFY** - All local changes will be overwritten during sync
- ❌ **DO NOT CUSTOMIZE** - Modifications will be lost
- ❌ **DO NOT COMMIT CHANGES** to these directories
- ✅ **USE AS-IS** - Import and use provided APIs only

---

## External Library Requests

### Resolved JskToolBox Requests

- [x] Guarded `VerticalScrolledTkFrame` and `VerticalScrolledTtkFrame` against scrolling when content fits and reset the view when content shrinks.
- [x] Replaced global mouse-wheel bindings with per-frame bindtags and refresh them for dynamically added content.
- **Resolved in:** bundled JskToolBox 1.3.0.

---

## Current Tasks

### Documentation & Code Quality
- [x] Update `TODO.md` to reflect current project state
- [x] Review and update `modules.status` docstrings
- [x] Review and update `modules.screenshot` docstrings
- [x] Review and update `dialogs.py` docstrings and typing
- [x] Add `StatusProcessor` to `core.Disco2` lifecycle
- [x] Implement lazy loading for `modules` package exports
- [x] Review and update `modules.starsystem` docstrings (already mostly good, but worth a final pass)

### Testing
- [x] Verify test coverage for new modules (`modules/status.py`, `modules/screenshot.py`, `modules/starsystem.py`)
- [x] Add tests for `PicConverter` logic

### Future Features
- [ ] Fleet Carrier data processing (placeholder exists in `load.py`)
- [ ] Commander Data processing (placeholder exists in `load.py`)

#### Star System Search – Duplicate Name Handling

In Elite Dangerous, system names are **not unique** — documented cases exist (e.g. on EDSM) where
multiple physically distinct systems share the same name. The only guaranteed unique identifier is
`system_address` (64-bit integer from the journal).

Current state: autocomplete now returns system addresses and coordinates, and selected
suggestions load by address. Saved system bookmarks are pinned above matching systems.
Manually entered duplicate names still use the existing first-match behavior and need
disambiguation:

**Proposed solutions (in order of priority):**

- [ ] **Disambiguation list** — when a name search returns more than one distinct `system_address`,
  present the user with a list of all matches. Each entry should display:
  - System name
  - Galactic coordinates `(x, y, z)` — visible difference even when names are identical
  - `system_address` — authoritative unique identifier, shown as reference
  - `star_class` — additional differentiator (e.g. "G", "K", "M")
  - Body count (if available) — further context

- [ ] **Extend `_query_system_name_search`** — change from prefix/autocomplete query to an exact-name
  lookup returning full `TSystem` rows (name, system_address, pos_x, pos_y, pos_z, star_class,
  body_count) when the user confirms their input via `ss_button`. Return type: `List[Dict]`.

- [ ] **Disambiguation dialog** — for the case of multiple results, implement a small modal or
  inline panel (e.g. a `Listbox` inside the info panel) allowing the user to select the intended
  system. On selection, proceed with `system_address`-based data loading.

- [ ] **Single-result fast path** — when exactly one system matches the entered name, skip
  disambiguation and load immediately using `system_address`.

- [ ] **No-result feedback** — when the name is not found in the local DB, display a status message
  informing the user (e.g. via `StatusMessage`).

- [ ] **Coordinate-based deduplication hint** — for advanced users, consider showing a proximity
  indicator (distance from current system) to help identify the intended duplicate when coordinates
  differ significantly.

#### Star System Search – Non-Unique Name Handling

In Elite Dangerous, system names are **not guaranteed to be unique** (documented cases exist
on EDSM). The only fully reliable identifier is `system_address` (64-bit integer). The
following improvements are needed before `search_star_system` is considered complete:

- [x] **Extend `_query_system_name_search` return format**
  Return `system_address` and galactic coordinates alongside each name:
  ```python
  {"systems": [{"name": str, "system_address": int, "coords": [x, y, z]}, ...]}
  ```
  This is the prerequisite for all items below.

- [x] **Autocomplete disambiguation label**
  Duplicate names receive their unique `system_address` in the dropdown label; unique
  names keep the plain label. Selected entries resolve by address.

- [x] **Track `system_address` on selection, not name**
  Bind a `<<ComboboxSelected>>` callback that stores the selected `system_address` in
  `BData` (new `_Keys.SELECTED_SYSTEM_ADDRESS`). `search_star_system` should receive
  `system_address` (if available from selection) rather than a bare name string.
  Fall back to name-based search only when the user typed manually without selecting
  from the dropdown.

- [ ] **Disambiguation dialog on ambiguous name search**
  If `search_star_system` is invoked with a plain name that resolves to more than one
  `TSystem` record (user typed manually and bypassed autocomplete), open a modal dialog
  listing all matches with name, galactic coordinates, and `system_address`. The user
  selects the intended system and the dialog returns `system_address` for the actual
  data query.

- [ ] **Count-based warning in autocomplete**
  When building the suggestion list, include a `count` field per name group. If
  `count > 1`, mark the entry visually (e.g. trailing `*` or tooltip) to warn the
  user that multiple systems share this name, even before they select one.

---

#### Inter-thread Communication and Message Contracts

The current implementation uses typed `Messages` for the main routing paths, but
several message classes still carry generic payloads. The following items are
required to complete the migration toward explicit, worker-specific contracts:

- [ ] **Replace `RawJournalMessage.raw_data`**
  Introduce typed journal event messages or a validated event envelope so workers
  do not inspect an untyped `Dict[str, Any]` payload.

- [ ] **Replace generic database archival payloads**
  Split `DbArchivalMessage.data` into dedicated messages or domain objects for
  each archival data family, with validation at message construction time.

- [ ] **Replace generic scan and CAPI payloads**
  Define typed contracts for `ScanMessage.scan_data` and
  `CapiDataMessage.data`, including explicit handling of incomplete or rejected
  external data.

- [ ] **Replace `DbQueryMessage.query_object: Any`**
  Define dedicated query message classes per supported query operation and
  typed response data for each operation. Preserve request-reply behavior while
  removing worker-side `Any` dispatch.

- [ ] **Define response and error contracts**
  Replace loosely structured response data where possible with typed response
  messages. Document which failures are represented in the response, which are
  logged, and which are propagated to the caller.

- [ ] **Document and test ordering guarantees**
  Preserve FIFO ordering within one queue and explicitly define whether any
  cross-queue ordering is required. Add focused tests for fan-out behavior and
  ordering assumptions.

- [ ] **Complete shutdown semantics**
  Ensure every producer and consumer has a documented shutdown sequence, drains
  or deliberately discards pending messages according to policy, and cannot
  leave request callers blocked during worker termination.

- [ ] **Define backpressure and failure policy**
  Decide whether queues remain unbounded. If bounded queues, retries,
  acknowledgements, priorities, or dead-letter handling are introduced, specify
  ownership, observability, and behavior during shutdown.

- [ ] **Add message contract tests**
  Verify constructor validation, accepted field types, routing filters,
  request-reply correlation, and malformed-message handling for every public
  message class.

## Known Issues

- The migration from generic payloads to dedicated domain messages is incomplete;
  the remaining boundaries are listed above.
- Queue behavior is currently best-effort: queues are unbounded, there is no
  retry or acknowledgement mechanism, and cross-queue global ordering is not
  guaranteed.
- Some worker shutdown paths do not provide the same drain guarantees as
  `DbProcessor`; this needs to be made explicit and covered by tests.
