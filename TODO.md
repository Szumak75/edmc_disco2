# EDMC-Disco2 Plugin TODO

**Author:**  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
**Version:** 0.3.11
**Last Updated:** 2026-12-12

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

### JskToolBox: Guard VerticalScrolledFrame when content fits

- **Location:** `jsktoolbox/tktool/widgets.py` (`VerticalScrolledTkFrame`, `VerticalScrolledTtkFrame`)
- **Problem:** Mouse-wheel handlers call `Canvas.yview_scroll()` even when the interior is shorter than the canvas viewport. Tk permits a negative canvas origin in this case, shifting the content down; shrinking content after scrolling can also leave it at a stale offset.
- **Requested change:** Recompute the scrollregion from the embedded interior bounds, skip wheel scrolling when those bounds do not exceed the viewport height, and reset the view to the top when content fits. Apply the same behavior to both Tk and ttk variants.
- **Proposal:** `tmp/widgets.py` contains a local copy with the proposed changes; external library source remains unchanged.

### JskToolBox: Scope mouse-wheel bindings to each scrolled frame

- **Location:** `jsktoolbox/tktool/widgets.py` (`VerticalScrolledTkFrame`, `VerticalScrolledTtkFrame`)
- **Problem:** Both variants use `bind_all()` when the pointer enters the canvas and `unbind_all()` when it leaves. This can remove unrelated wheel bindings, and rebuilding expandable content can leave scrolling inactive until the pointer re-enters the canvas.
- **Requested change:** Replace global wheel binding/unbinding with a unique per-frame bindtag applied to the canvas and its descendants. Refresh tags for dynamically added content and keep the handler scoped to its own canvas.
- **Proposal:** `tmp/widgets.py` contains the proposed scoped bindings for both variants, together with the existing short-content scrolling fix; external library source remains unchanged.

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

Current state: `search_star_system()` in `StarSystemGui` is a placeholder. The `_query_system_name_search`
query returns a list of matching names (up to 15) for autocomplete. When the user triggers a full search,
the following scenarios must be handled:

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

- [ ] **Extend `_query_system_name_search` return format**
  Return `system_address` and galactic coordinates alongside each name:
  ```python
  {"systems": [{"name": str, "system_address": int, "coords": [x, y, z]}, ...]}
  ```
  This is the prerequisite for all items below.

- [ ] **Autocomplete disambiguation label**
  When the query returns multiple records with identical names, display entries with
  coordinates appended, e.g. `"Sol [0.00 / 0.00 / 0.00]"`, so the user can distinguish
  them directly in the dropdown. Unique names keep the plain label.

- [ ] **Track `system_address` on selection, not name**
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

## Known Issues

*No critical issues currently tracked.*
