# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.9.96] - 2026-12-21

### Fixed

- Updated the fleet-carrier cargo string test to match the compact display format.

## [0.9.95] - 2026-12-20

### Changed

- Grouped fleet-carrier cargo entries by sorted `categoryname` headers and
  sorted entries by `locName`.

## [0.9.94] - 2026-12-20

### Added

- Added typed fleet-carrier cargo item and collection classes.
- Displayed the complete fleet-carrier commodity list using `locName`,
  `stock`, `buyPrice` and `categoryname`.
- Updated the collection on every fleet-carrier CAPI snapshot.

## [0.9.93] - 2026-12-20

### Changed

- Reorganized commander and fleet-carrier tabs into `Overview` and
  collapsible, scrollable `Details` panels matching the vessel presentation.

## [0.9.92] - 2026-12-19

### Added

- Added typed commander and fleet-carrier CAPI messages and dedicated GUI tabs.
- Added post-persistence CAPI fan-out to commander and fleet-carrier display
  queues.

## [0.9.91] - 2026-12-19

### Changed

- Forwarded route-optimization log records from the external `Euclid`
  `SimpleQueue` into the Disco2 logging system with preserved severity.

## [0.9.90] - 2026-12-19

### Changed

- Removed standard-library `queue.Queue` compatibility from Disco2 communication
  APIs and standardized project boundaries on QueueTool `MessageQueue`.

## [0.9.89] - 2026-12-19

### Fixed

- Corrected dispatcher registration contracts to accept both standard-library
  and QueueTool input queues.

## [0.9.88] - 2026-12-19

### Fixed

- Added explicit `None` checks for QueueTool transport queues and corrected
  QueueTool queue API typing in worker and GUI communication paths.

## [0.9.87] - 2026-12-19

### Changed

- Replaced remaining project-owned `Queue()` fixtures and examples with
  QueueTool-backed message queues.
- Documented the final QueueTool queue boundaries and the external
  `SimpleQueue` logging exception.

## [0.9.86] - 2026-12-19

### Fixed

- Fixed `MessageConsumerMixin` initialization with explicitly supplied
  QueueTool queues.

## [0.9.85] - 2026-12-19

### Fixed

- Fixed `PicConverter` initialization with the migrated QueueTool dialog
  queue.

## [0.9.84] - 2026-12-19

### Changed

- Documented completion of the internal QueueTool communication migration and
  the remaining explicit compatibility boundaries.

## [0.9.83] - 2026-12-19

### Changed

- Removed standard-library queue creation from production communication paths;
  explicit legacy queue inputs remain supported at compatibility boundaries.

## [0.9.82] - 2026-12-19

### Changed

- Migrated core GUI and processor handoff queues to QueueTool-backed queues
  with a local compatibility inspection API.

## [0.9.81] - 2026-12-19

### Changed

- Changed default processor and dispatcher input queues to QueueTool
  `MessageQueue` while retaining explicit standard-library queue compatibility.

## [0.9.80] - 2026-12-19

### Removed

- Removed the temporary raw-message transport wrapper after all migrated
  workers adopted direct typed QueueTool envelopes.

## [0.9.79] - 2026-12-19

### Added

- Migrated status and CAPI workers to direct typed QueueTool messages.

## [0.9.78] - 2026-12-19

### Added

- Migrated dispatcher, database, vessel and screenshot paths to direct
  QueueTool envelopes carrying typed Disco2 messages.

## [0.9.77] - 2026-12-19

### Added

- Made `DiscoMessage` compatible with the QueueTool `Message` contract.

## [0.9.76] - 2026-12-19

### Added

- Adopted QueueTool reply queues in new Disco2 request paths while retaining
  standard-library queue compatibility.

## [0.9.75] - 2026-12-19

### Added

- Migrated input and output dispatcher workers to the local QueueTool
  transport while preserving legacy registration interfaces.

## [0.9.74] - 2026-12-19

### Added

- Migrated `DbProcessor` queue consumption to the typed local QueueTool
  worker adapter while retaining legacy reply queues.

## [0.9.73] - 2026-12-19

### Added

- Migrated `ScreenshotProcessor` to the typed local QueueTool worker adapter.

## [0.9.72] - 2026-12-19

### Added

- Migrated `VesselProcessor` to the reusable local QueueTool worker adapter.

## [0.9.71] - 2026-12-19

### Added

- Migrated `CapiDiagnosticProcessor` to the local QueueTool compatibility
  adapter while preserving its legacy queue interface.

## [0.9.70] - 2026-12-19

### Added

- Added the first local QueueTool compatibility adapter and migrated the
  internal `StatusProcessor` worker while preserving its legacy queue interface.

## [0.9.69] - 2026-12-19

### Changed

- Documented the read-only protection rules for the project `data/` directory
  containing the active SQL database and related files.

## [0.9.68] - 2026-12-19

### Added

- Added a tracked backlog for remaining communication-contract, queue-semantics
  and worker-shutdown improvements.

## [0.9.67] - 2026-12-19

### Changed

- Replaced obsolete communication documentation with a current description of typed messages, queue topology, request-reply handling and worker lifecycle.
- Documented the remaining raw-payload migration boundaries and removed references to retired dispatcher and processor APIs.

## [0.9.66] - 2026-12-17

### Fixed

- Preserved the first event timestamp when creating systems from jump events instead of storing `0` as `create_timestamp`.

## [0.9.65] - 2026-12-17

### Fixed

- Switched the Star System panel to live updates when a searched destination is reached while keeping it frozen during intermediate jumps.

## [0.9.64] - 2026-12-17

### Changed

- Configured Poetry for dependency management without package building and corrected exclusions for the bundled `pony312` library.

## [0.9.63] - 2026-12-17

### Fixed

- Fixed test logging cleanup by creating temporary log paths before use and joining logging workers before removing temporary directories.

## [0.9.62] - 2026-12-14

### Added

- Added the remaining planned jump count to the EDMC plugin panel.

## [0.9.61] - 2026-12-12

### Fixed

- Constrained route optimization using the current vessel's maximum jump range.

## [0.9.60] - 2026-12-12

### Added

- Added background route optimization for the displayed System Search page, using system coordinates from the database and reporting the calculated route length.

## [0.9.59] - 2026-12-12

### Added

- Added planetary mining-location counts to body-list rows while retaining their localized count in body Info signal details.

## [0.9.58] - 2026-12-12

### Changed

- Replaced the system-name copy button label with a clipboard pictogram.

## [0.9.57] - 2026-12-12

### Changed

- Routed the Star System Info clipboard action through the JskToolBox clipboard utility.

## [0.9.56] - 2026-12-12

### Added

- Added a Star System Info action to copy only the system name to the clipboard.

## [0.9.55] - 2026-12-12

### Added

- Added a paginated System Search tab for incomplete or unknown scan progress, with local-radius and explicit full-database search modes.

### Changed

- Aligned scanned-body counting with the route-progress and enrichment queries.

## [0.9.54] - 2026-12-12

### Added

- Added persistent system bookmarks, a toggle in the StarSystem Info panel, and pinned address-based entries in autocomplete.

### Changed

- Updated StarSystem search suggestions to include system addresses and coordinates for exact selection.

## [0.9.53] - 2026-12-12

### Changed

- Reused JskToolBox 1.3.0 mouse-wheel handling in the StarSystem Info panel and removed the duplicate application-level bindings.
- Marked the scrollregion and scoped mouse-wheel requests as resolved in the bundled JskToolBox update.

## [0.9.52] - 2026-12-12

### Added

- Added a scoped mouse-wheel binding proposal for both scrolled frame variants to `tmp/widgets.py` and documented the JskToolBox request.

## [0.9.51] - 2026-12-12

### Fixed

- Kept Info panel wheel scrolling available over dynamically rebuilt section content.

## [0.9.50] - 2026-12-12

### Fixed

- Adjusted `NotesDisplay` height for larger Markdown headings so following lines remain visible.

## [0.9.49] - 2026-12-12

### Added

- Added basic Markdown rendering to `NotesDisplay` while retaining the original note text for retrieval.

## [0.9.48] - 2026-12-12

### Fixed

- Prevented `FSDTarget` system selection from changing the last-updated timestamp of an existing system.

## [0.9.47] - 2026-12-12

### Fixed

- Applied the ORM collection iteration typing workaround to `TSystem.scanned_body_count()`.

## [0.9.46] - 2026-12-12

### Fixed

- Made the dynamically generated system body collection iterable to static type checkers in `TSystem.get_body()`.

## [0.9.45] - 2026-12-12

### Fixed

- Removed the unresolved static type reference to the dynamically generated `TBody` entity in `TSystem.get_body()`.

## [0.9.44] - 2026-12-12

### Fixed

- Corrected the optional return type annotation for `Text.count()` in `NotesDisplay`.

## [0.9.43] - 2026-12-12

### Fixed

- Fixed `NotesDisplay` height calculation so all explicit and wrapped note lines are visible.
- Matched the note presentation background to its parent widget.

## [0.9.42] - 2026-12-12

### Added

- Added `NotesDisplay`, a read-only multiline widget that auto-sizes to the wrapped note content.

### Changed

- Replaced the StarSystem system/body note rows with full-width `NotesDisplay` widgets and removed the redundant `Note:` label without changing the note editor.

## [0.9.41] - 2026-12-12

### Changed

- Replaced StarSystem info panel key-value label rows with `LabeledLabel` while preserving optional action buttons and tooltip targets.

## [0.9.40] - 2026-12-12

### Added

- Added a proposed fix for short-content scrolling in `tmp/widgets.py` and documented the JskToolBox request in `TODO.md`.

## [0.9.39] - 2026-12-12

### Changed

- Extracted the shared grooved inner-frame layout into `ModuleFrameMixin` and applied it to Vessel, StarSystem, and Screenshot tab frames.

## [0.9.38] - 2026-12-12

### Added

- Added `LabeledLabel`, a composite two-label widget for read-only presentation with shared `get()` and `set()` APIs.
- Exported `LabeledLabel` from the `disco2.widgets` package.

## [0.9.37] - 2026-12-12

### Added

- Added read-only presentation mode, optional label width and expandable entry layout to `LabeledEntry`.

### Changed

- Replaced the vessel overview `StringVar` and label rows with read-only `LabeledEntry` widgets.
- Replaced vessel details label-and-frame rows with read-only `LabeledEntry` widgets while preserving collapsible sections.

## [0.9.36] - 2026-04-03

### Added

- Added `ItemNameHelper` class to `disco2/modules/vessel.py` with static formatting helpers for module slot names, item names and item values.
- Added `format_item_value()` method that strips known module prefixes (`int_`, `htp_`) and delegates formatting to `format_slot_name()`.

### Changed

- Replaced power-law regression in `TProbes.estimate_count_for_radius()` with a nearest-neighbour lookup; always returns a count value observed in the database, eliminating incorrect in-between values at small radii.
- Refactored `_build_extra_data` from `VesselFrame` into the `VesselDataHelper` class in `disco2/data/vessel.py`.
- Applied `ItemNameHelper.format_slot_name()` and `format_item_name()` throughout `VesselFrame` to replace raw string fallbacks.

### Fixed

- Fixed `format_slot_name()` regex ordering so CamelCase boundaries and letter/digit transitions are detected before `.title()` converts the string to lowercase.

## [0.9.35] - 2026-04-03

### Changed

- Highlighted grouped category rows inside the scrollable `Vessel` details sections using raised frames to improve readability.
- Updated README to document the emphasized category rows in the vessel details panel.

## [0.9.34] - 2026-04-03

### Fixed

- Preserved existing `ShipLocker` items when a subsequent `Loadout` full refresh updates ship state without locker payload data.
- Added a regression test covering the `ShipLocker` followed by `Loadout` event sequence.
- Updated README to document that locker snapshots survive later loadout refreshes.

## [0.9.33] - 2026-04-03

### Fixed

- Fixed `VesselFrame` initialization by preserving the existing optional type constraint for the details scrolled panel stored in `BData`.
- Added a regression test covering `VesselGui.create_frame()` so the vessel tab can be opened without a Tkinter initialization error.

## [0.9.32] - 2026-04-03

### Changed

- Reworked the `Vessel` tab details area into a scrollable `Details` panel with collapsed-by-default expandable sections for cargo inventory, modules, and ShipLocker rows.
- Replaced multiline text blocks in the vessel details area with generated row frames and label-based formatting aligned with the `StarSystem` info-panel pattern.
- Updated README to document the collapsible vessel details layout.

## [0.9.31] - 2026-04-03

### Changed

- Moved the `Vessel` tab `Overview` section into a static full-width `LabelFrame` and kept the lower detail sections in the scrollable area.
- Updated README to document the pinned `Overview` layout in the vessel tab.

## [0.9.30] - 2026-04-01

### Fixed

- Registered `VesselProcessor.input_queue` in `OutputDispatcher` so vessel journal broadcasts reach the vessel pipeline and update the GUI tab.

## [0.9.29] - 2026-04-01

### Added

- Added `VesselMessage` and `disco2/modules/vessel.py` with `VesselProcessor`, `VesselGui`, and `VesselFrame` for vessel-specific GUI updates.

### Changed

- Integrated an optional `Vessel` tab into `Disco2MainDialog` with dynamic tab titles based on `ship_name` and `ship_ident`.
- Initialized and stopped `VesselProcessor` in `Disco2` without registering it in `Dispatcher` yet.
- Updated README to document the new vessel module and vessel tab behavior.

## [0.9.18] - 2026-03-28

### Added

- `CapiDiagnosticProcessor` in `disco2/modules/capi.py` — background thread that logs raw CAPI data as JSON lines to `/tmp/edmc_disco2_fc_data.jsonl` and `/tmp/edmc_disco2_cmdr_data.jsonl`.
- `CapiDataMessage` in `disco2/comm/messages.py` — message type carrying CAPI event identifier, data payload and beta flag.
- `EDCapiEventNames` in `disco2/keys.py` — constants `FC_DATA` and `CMDR_DATA` for CAPI event identification.
- `capi_dispatcher()` method in `Disco2` class for non-blocking dispatch of CAPI data to the diagnostic processor.

### Changed

- `capi_fleetcarrier()` and `cmdr_data()` in `load.py` — replaced placeholder `print()` calls with `disco.capi_dispatcher()` forwarding data to the new diagnostic processor.

### Added

- Add frame property to ScreenshotConfigPanel

## [0.9.28] - 2026-04-01

### Added

- Added `ShipLocker` support in `VesselData` with full reload of `.items` snapshots built from `Items`, `Components`, `Consumables`, and `Data`.

### Changed

- Updated README to describe locker-aware vessel synchronization.

## [0.9.27] - 2026-04-01

### Changed

- Added reload-aware merge flags to `VesselData` so `Loadout` can replace the full object and `Cargo` with `Inventory` can replace only `.inventory`.
- Updated `VesselData.update_from_event()` to ignore `Cargo` records that only report aggregate `Count` without inventory contents.
- Updated README to describe reload-aware vessel synchronization.

## [0.9.26] - 2026-04-01

### Changed

- Refactored `VesselData` delta events (`CargoTransfer`, `MarketSell`, `MarketBuy`) to build signed `.inventory` deltas instead of mutating current state directly.
- Added `VesselData.update_from_vessel()` for merging partial ship data into a full vessel snapshot.
- Updated inventory merge behavior to preserve negative values when partial records are applied.
- Updated README to describe merge-based vessel synchronization.

## [0.9.25] - 2026-04-01

### Changed

- Extended `VesselData` to process `MarketBuy` by incrementing matching `.inventory` entries.
- Reused a shared inventory increment path for `toship` transfers and market buy events.
- Updated README to describe market buy inventory synchronization.

## [0.9.24] - 2026-04-01

### Changed

- Extended `VesselData` to process `MarketSell` by decrementing matching `.inventory` entries.
- Reused a shared inventory decrement path for `tocarrier` transfers and market sale events.
- Updated README to describe market-driven inventory synchronization.

## [0.9.23] - 2026-04-01

### Changed

- Extended `VesselData` cargo transfer handling to process `Direction="tocarrier"` by decrementing `.inventory` and removing empty entries.
- Updated README to describe vessel transfer-based inventory synchronization.

## [0.9.22] - 2026-04-01

### Added

- Added `TransfersData` and `VesselData.transfers` for `CargoTransfer` journal records.

### Changed

- Extended `VesselData.update_from_event()` to apply `CargoTransfer` entries with `Direction="toship"` as incremental updates to `.inventory`.
- Updated README to describe vessel cargo transfer support.

## [0.9.21] - 2026-04-01

### Added

- Added `InventoryData` and `VesselData.inventory` support for `Cargo` journal records.

### Changed

- Extended `VesselData.update_from_event()` to handle both `Loadout` and `Cargo` events.
- Updated README to describe vessel cargo support.

## [0.9.20] - 2026-04-01

### Added

- Added `VesselData` with nested `FuelCapacityData`, `ModulesData`, `EngineeringData`, and `ModifiersData` to map `Loadout` journal records.
- Added unit tests covering nested ship loadout parsing and non-`Loadout` event handling.

### Changed

- Updated `disco2.data` exports and README to include the new vessel data model.

## [0.9.19] - 2026-04-01

### Changed

- Renamed the canonical `StarSystem` data class to `StarSystemData` and refactored internal type usage to follow the new name.
- Kept `StarSystem` as a backward-compatible alias in `disco2.data` to preserve the public API for existing imports.
- Updated README and inline module documentation for the renamed star system data model.

### Fixed

- Added a regression test covering the `StarSystem` to `StarSystemData` compatibility alias.

## [0.9.15] - 2026-03-18

### Added

- Refactor tooltip creation in StarSystemGui
- Add timestamp formatting to InfoMessageParser for event messages

## [0.9.14] - 2026-03-18

### Added

- Refactor timestamp handling with DateTimeHelper

## [0.9.12] - 2026-03-18

### Added

- Update label anchor alignment in RotatingMultiLabel widget

## [0.9.11] - 2026-03-18

### Added

- Refactor UI setup methods for consistency
- Move internal keys to respective mixin classes for better encapsulation
- Refactor DB response handling to use ResponseDbQueryStatusKeys for improved consistency
- Introduce ResponseDbQueryStatusKeys for consistent DB response status handling in StarSystemGui
- Introduce ResponseStatusKeys for improved DB response handling in StarSystemGui

### Changed

- Refactor internal storage keys in various widgets to use nested classes
- Refactor internal key management in dispatcher and message classes
- Refactor key management in Disco2 and Configuration classes

## [0.9.7] - 2026-03-14

### Changed

- Version bump.

## [0.9.6] - 2026-03-14

### Added

- Enhance SQLite journal_mode settings with detailed documentation and set default to TRUNCATE

### Changed

- Update README and documentation for version 0.9.6, including package refactoring and SQLite journal_mode change
- Refactor example modules: remove old examplemp.py, add new example.py and examplemp.py
- Add RotatingLabel, RotatingMultiLabel, and TabbedForm widgets
- Add detailed game event logs for March 13, 2026, including materials, ranks, progress, reputation, engineer progress, and statistics

## [0.9.1] - 2026-03-13

### Added

- Implement probe estimation functionality and update version to 0.9.1
- Add Probes functionality including message handling and GUI integration

## [0.8.4] - 2026-03-12

### Added

- Implement notes functionality for bodies and systems
- Add placeholder comments for notes in StarSystemGui and StarSystemFrame

## [0.8.1] - 2026-03-12

### Added

- Add notes entities for bodies and systems
- Add ExampleGui and ExampleProcessor modules for enhanced GUI functionality

### Fixed

- Specify type for current_star_system in StarSystemGui

## [0.8.0] - 2026-03-11

### Added

- Refactor StarSystemProcessor handling

## [0.7.39] - 2026-03-11

### Added

- Update documentation across multiple files
- Add promotion event for exobiologist in events.md
- Add event handling for approach and leave body in InfoMessageParser and update event filters
- Add vessel event handling for liftoff and touchdown in InfoMessageParser

## [0.7.38] - 2026-03-04

### Added

- Refactor ScanMessage and App methods

## [0.7.37] - 2026-03-04

### Added

- Enhance star system selection handling

## [0.7.35] - 2026-03-04

### Added

- Update related files for consistency

## [0.7.34] - 2026-03-04

### Added

- Refactor message parsing logic with new StatusMessageParser

### Fixed

- Correct conditional logic in InputDispatcher for event type handling

## [0.7.33] - 2026-03-04

### Added

- For release
- Add InfoMessageParser class for parsing EDMC event messages
- Implement jump event filter and update star system creation logic in DbProcessor

### Changed

- Update InfoMessageParser to use static method for parsing and improve event handling logic

### Fixed

- Add index to body_count field in star system entity definition

## [0.7.32] - 2026-02-28

### Added

- Implement methods for querying systems in 3D cube and sphere

## [0.7.29] - 2026-02-28

### Added

- Enhance DbProcessor query methods for case-insensitivity

## [0.7.28] - 2026-02-28

### Added

- Enhance info panel behavior with collapsible sections

### Changed

- Simplify TkBase mixin by removing unused attributes and consolidating property definitions
- Refactor Tkinter widget classes to improve attribute management and encapsulation

## [0.7.27] - 2026-02-28

### Added

- Set SQLite journal mode to PERSIST
- Update status message handling and refactor queues in dispatcher
- Add status message handling for docking events in dispatcher
- Update event handling to replace SCAN with CARRIER_LOCATION and add mapping indicator in StarSystemGui
- Update StarSystemGui to differentiate between star and body types in info panel
- Enhance event handling in dispatcher and data models for carrier jumps

### Fixed

- Correct typo in PowerPlay and update default system name in dispatcher

## [0.7.25] - 2026-02-26

### Added

- Add materials toggle functionality in StarSystemGui
- Add date_formatter function and integrate it into StarSystemGui for timestamp formatting

## [0.7.24] - 2026-02-25

### Added

- Add InfoMessage handling for various event types in dispatcher

## [0.7.23] - 2026-02-25

### Added

- Add InfoMessage class for GUI informational updates

## [0.7.22] - 2026-02-25

### Added

- Replace RotatingLabel with RotatingMultiLabel in Disco2MainDialog

## [0.7.20] - 2026-02-25

### Added

- Add RotatingMultiLabel widget, and enhance tests for rotating labels
- Enhance LabeledEntry and RotatingLabel to raise errors for None values in widget retrieval
- Add RotatingLabel widget and integrate it into Disco2MainDialog for dynamic status updates
- Add FSSSignalDiscovered events and FSSDiscoveryScan data to signals.txt

## [0.7.17] - 2026-02-24

### Added

- Enhance DbProcessor to track scanned bodies
- Extend InputDispatcher to handle FSS_DISCOVERY_SCAN events and add string representation for StarSystem
- Clean up unused imports across multiple modules
- Add string representation for debugging in message classes
- Add string representation for ScanMessage and comment out debug logging in StarSystemGui
- Enhance DbProcessor to include was_mapped logic and prevent overwriting discovery status

## [0.7.16] - 2026-02-23

### Added

- Enhance was_discovered logic to prevent overwriting discovery status in DbProcessor

## [0.7.15] - 2026-02-23

### Added

- Implement ScanMessage debouncing in StarSystemGui
- Sort factions by influence and rename parent_name variable for clarity in StarSystemGui
- Refactor was_discovered logic in DbProcessor for clarity and correctness
- Add SAA_SCAN_COMPLETE event to body signals event filter in EDMCEventFilter
- Implement tracking for first mapping of celestial bodies in DbProcessor
- Simplify logger message assignments in DbProcessor for clarity
- Update DbProcessor to track first discovery of features

## [0.7.14] - 2026-02-23

### Added

- Enhance autocomplete functionality in StarSystemFrame
- Add Enter key binding to trigger button click in StarSystemFrame

## [0.7.13] - 2026-02-22

### Added

- Add functionality to display current star system in StarSystemGui

## [0.7.12] - 2026-02-22

### Added

- Enhance Belt Cluster body handling in StarSystemGui

## [0.7.11] - 2026-02-22

### Added

- Enhance biological and geological signal display in StarSystemGui

## [0.7.9] - 2026-02-22

### Added

- Add codex entries display in StarSystemGui

### Changed

- Add new star graphics in 16x16 PNG format

## [0.7.5] - 2026-02-22

### Added

- Enhance body handling in DbProcessor and StarSystemGui
- Add ScanMessage support for live updates in StarSystemProcessor and StarSystemGui

## [0.7.2] - 2026-02-22

### Added

- Enhance star system message handling with ScanMessage support
- Enhance type hinting for star system processing and UI components

## [0.7.1] - 2026-02-22

### Added

- Enhance star system depth calculation logic

## [0.7.0] - 2026-02-22

### Added

- Enhance star system panel with sorting and filtering

### Changed

- Improve code readability by reorganizing import statements and simplifying warning messages

## [0.6.9] - 2026-02-22

### Added

- Enhance star system search functionality with improved query handling
- Enhance star system search functionality with duplicate name handling and new data structures

## [0.6.8] - 2026-02-22

### Added

- Implement autocomplete functionality for star system search

## [0.6.7] - 2026-02-22

### Added

- Enhance models with indexed name field

## [0.6.6] - 2026-02-22

### Added

- Enhance StarSystemGui with new search functionality and control updates

## [0.6.5] - 2026-02-21

### Added

- Enhance StarSystem data handling with new info panel
- Add data dictionary to StarSystem and enhance StarSystemGui with display update methods
- Enhance StarSystemGui with new panel creation methods and dynamic frame configuration
- Enhance StarSystemGui with new UI components and improved message handling

## [0.6.4] - 2026-02-18

### Added

- Refactor status message handling with mixins

## [0.6.3] - 2026-02-17

### Added

- Enhance system enrichment query in DbProcessor
- Update AGENTS.md to include project versioning guidelines and correct repository links
- Enhance StarSystemGui with worker thread management and database enrichment for star system data
- Update AGENTS.md to clarify git push policy and modify core.py and starsystem.py for improved dispatcher handling and message processing
- Update Disco2MainDialog to use Optional type for PicConverter retrieval

### Changed

- Add git push restriction to AGENTS.md
- Implement feature X to enhance user experience and optimize performance

## [0.5.1] - 2026-02-15

### Added

- Enhance ScreenshotProcessingMessage to include width and height, and update ScreenshotProcessor for new message handling
- Refactor StarSystemProcessor to integrate MessageConsumerMixin and streamline event handling
- Enhance ScanMessage handling and improve star system enrichment logic
- Update label configuration to handle empty star system names in Disco2 class
- Add type hints for prefix and suffix variables in Disco2 class
- Add BARY_CENTRE key definition for event processing

## [0.5.0] - 2026-02-14

### Added

- Enhance database enrichment functionality
- Implement V2 message-based architecture for event processing

## [0.4.7] - 2026-02-13

### Added

- Enhance StarSystem properties and logging service initialization
- Enhance StarSystem data handling with body count and scanned body count properties; update dispatcher logic for event handling
- Add fuel scoopable check to StarSystem and update UI labels accordingly
- Enhance location handling with LocationMessage and update dispatcher logic

### Changed

- Scan_type update
- Tests update

## [0.4.4] - 2026-02-10

### Added

- Update related files

## [0.4.3] - 2026-02-10

### Added

- Update related files

## [0.4.2] - 2026-02-10

### Added

- Update related files
- Implement message-driven architecture with standardized message classes and mixins
- Add communication mixins and GUI wrappers for message-driven architecture v2
- Add initial architecture document for Message-Driven Architecture and communication patterns
- Introduce messaging module with StatusMessage, CurrentStarSystemMessage, and JumpToStarSystemMessage classes for inter-component communication

### Changed

- Rename EdJournalDispatcher to Dispatcher for consistency across the codebase

## [0.3.19] - 2026-02-09

### Added

- Add Disco2 message event filter for improved event handling

## [0.3.14] - 2026-02-08

### Added

- Introduce StatusMessage class for standardized inter-component communication and update version to 0.3.14

## [0.3.13] - 2026-02-08

### Changed

- Refactor codebase for standardized organization of class members with section separators, update internal keys for encapsulation, and enhance test cases. Bump version to 0.3.13.
- Refactor code structure for improved readability and maintainability

## [0.3.10] - 2026-02-08

### Added

- Update status handling in Disco2MainDialog
- Enhance documentation with error handling details in various modules and classes
- Implement show, hide, and close methods for Disco2MainDialog to manage dialog visibility and geometry
- Add status client and dialog queues to App for loose coupling in StatusProcessor

## [0.3.8] - 2026-02-08

### Added

- Add StatusProcessor to lifecycle, and implement lazy loading for modules
- Remove unnecessary status client queue validation in StatusClientMixin
- Update .gitignore to exclude .bak files, mark testing tasks as complete in TODO.md, and add unit tests for status and screenshot modules
- Update TODO.md and enhance docstrings in dialogs and screenshot modules for clarity

## [0.3.7] - 2026-02-08

### Added

- Refactor StarSystemFrame initialization, and add Status message processing module

## [0.3.6] - 2026-02-08

### Added

- Refactor entity attributes for consistency
- Implement star system management with StarSystemProcessor and GUI components
- Add root attribute to test classes for Tkinter widget initialization

## [0.2.9] - 2026-02-07

### Added

- Add type hints for improved code clarity
- Add type hints for optional values in ScanOrganic class and tooltips for buttons in PicConverterFrame
- Update window geometry handling and configuration management
- Add starsystem module for managing star system data and UI components

## [0.2.1] - 2026-02-07

### Added

- Remove unused test tab from dialogs

## [0.2.0] - 2026-02-07

### Added

- Update versioning guidelines and increment project version to 0.2.0
- Implement screenshot processing and status updates in PicConverter
- Add VerticalScrolledTtkFrame to enhance status display in PicConverterFrame
- Implement PicConverter with GUI integration and worker thread for screenshot processing
- Enhance ScreenshotProcessor with data handling and timestamp conversion methods
- Refactor logging and configuration handling in Disco2 plugin, add standalone ScreenshotConfigPanel
- Add PicConverter for screenshot format conversion and integrate into plugin preferences
- Implement ScreenshotProcessor for handling screenshot journal events and update related modules
- Refactor Disco2 initialization to accept master widget reference and update dialog creation logic
- Implement main dialog for Disco2 plugin with tabbed interface and status bar
- Add placeholder functions for processing Fleet Carrier and Commander Data API information
- Rename EDMC plugin panel methods for consistency and clarity
- Implement EDMC plugin panel with button and tooltip in Disco2
- Add LabeledEntry widget and corresponding unit tests for functionality
- Update plugin button implementation for theme compatibility using tk.Button
- Refactor configuration handling and improve plugin initialization in Disco2
- Integrate disco_settings into Disco2 initialization in plugin_start3
- Introduce Configuration data structure and integrate into plugin settings
- Update theme integration in plugin preferences and application button
- Add database operation queuing for journal events in EdJournalDispatcher
- Implement StarSystem data structure and update handling in DbManagerStarSystem and JournalImporter
- Enhance logging for body genus creation in DbManagerStarSystem
- Add species attribute to ScanOrganic and update logging for body scans
- Implement ScanOrganic data handling in JournalImporter and update keys for organic scans
- Update JournalImporter to use star_system_signals_update for signal entries
- Update JournalImporter to handle star system body signals events
- Update logging format in JournalImporter for better readability
- Enhance star system updates to handle ScanBaryCentre events in journal importer
- Update jump and scan event filter to include carrier jump events
- Add carrier jump events to EDMC event filter
- Update journal importer to handle carrier jump events and enhance star system updates
- Add TBodyFeatures entity for detailed celestial body characteristics and update relationships in existing entities
- Enhance star system and celestial body models with additional attributes and relationships
- Add new entity classes and properties for celestial body attributes in database models
- Update star system event handling to include body count and FSS discovery scan processing
- Implement star system event update logic in JournalImporter and enhance database management for star systems
- Add star class as optional field in star system entity definition and initialize database manager for star system in DbProcessor
- Add EDScanTypes and EDScanOrganicTypes classes with definitions for scan types and organic scan types. Enhance KeysExtractor with new command line options for extracting scan types from JSON input.
- Add logbackupcount and logmaxfilesize to cSpell words for improved spell checking
- Update key definitions and improve formatting in keys extractor
- Enhance KeysExtractor with command line options for key extraction
- Update event filter to use EDMCEventFilter and add tools.txt for processing commands
- Refactor event filtering and add EDMCKeys for better maintainability
- Add "RefuelAll" to unwanted event filter in journal entry processing
- Add "Undocked" to cSpell words in settings.json
- Add unwanted event filter to journal entry processing in load.py
- Enhance database management with Disco2Entities and entity definitions
- Implement TStarSystem and related entities with example usage in Pony ORM
- Add models for TStarSystem and TStarSystemFeature with entity definitions and timestamp formatting
- Add database module with DatabaseManager and DbProcessor, enhance README and documentation
- Implement database processing capabilities with DbProcessor and integrate it into Disco2
- Add comprehensive OOP Pony ORM example with DatabaseManager, entity definitions, and detailed documentation
- Refactor Disco2 and EdJournalDispatcher to use App instance, add DatabaseManager and DbProcessor classes
- Implement Pony ORM compatibility with Python 3.11+
- Add comprehensive Pony ORM examples including SQL-based and simplified demonstrations
- Implement start/stop methods in App class for managing application services; enhance LogsBackgroundWorker integration
- Implement LogsBackgroundWorker class for background logging; add start/stop methods and logging messages
- Update logging path in App class to include plugin name; enhance log organization
- Enhance logging configuration and initialization; add debug mode support
- Integrate App class and logging server; refactor imports and initialization
- Add comprehensive project configuration template for AI agents in Python and Shell

### Changed

- Add RotatingLabel and TabbedForm widgets with comprehensive demos and tests
- Improve type hinting and clean up unused methods in DbManagerStarSystem
- Remove unused database model files and refactor event handling in JournalImporter for body signals, codexes, and genus scans.
- Add faction data and conflicts to o.json
- Update type hints and improve code structure in database, keys, models, journal_importer, and keys_extractor modules
- Enhance docstrings for clarity and consistency across core, database, engines, keys, logs, models, and load modules
- Rename entity definition functions and update database manager for star system integration
- Update purpose descriptions in keys.py and keys_extractor.py for clarity and consistency
- Refactor event filtering to use EDEventNames for improved clarity and maintainability. Update journal entry handling to utilize EDKeys for event retrieval. Enhance keys extractor by cleaning up unnecessary imports.
- Add keys extraction tool and key definitions file
- Add database models for body features, codex, genuses, signals, systems, and system features
- Rename queue attributes in EdJournalDispatcher and update related references
- Update imports in Disco2 and DatabaseManager to use core module, adjust tests for app initialization
- Move App and Disco2 classes to core module and update imports
- Enhance Disco2 Plugin: Logging, Documentation, and ORM Examples
- Add comprehensive documentation and tests for EDMC-Disco2 plugin
- Refactor and enhance docstrings across multiple modules
- Clean up start/stop methods in App class; remove commented-out code and improve type hints
- Refactor module imports and enhance logging functionality; add lazy loading for engines
- Refactor logging and networking modules for improved performance and lazy loading
- Add testing framework and initial tests for engines module
- Refactor and enhance documentation for Tkinter widgets; add new threaded logs processor and network utility module
- Refactor command line argument methods and add deprecation warnings; enhance clipboard handling in Qt
- Add TODO documentation for logging subsystem enhancements
- Add configuration documentation for disco2 plugin
- Add EdJournalDispatcher class with queue management
- Example journal logs
- Add pony ORM to project
- Refactor docstrings in load.py to remove unnecessary line breaks
- Add initial data.py file with header and purpose section
- Add type annotations for author and version variables; introduce plugin name
- Refactor Disco2 class to inherit from BLogProcessor and BLogClient; add constructor for initialization
- Refactor docstring formatting in journal_dispatcher method of Disco2 class
- Remove unnecessary blank line in journal_entry function in load.py
- Add Disco2 engine class and integrate journal dispatcher in load.py
- Add initial plugin structure and journal importer script
- Add initial module structure and base classes for jsktoolbox
- Add initial project files, including images and configuration
- Initial commit

### Fixed

- Remove unnecessary config.save() call in prefs_changed function
- Update body_id check in DbManagerStarSystem to use event data
- Correct variable names for star system and body attributes in database models
- Correct wording in comment for plugin directory initialization in App class
