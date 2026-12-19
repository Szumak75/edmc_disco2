# Database Models Documentation

**Source:** `disco2/models.py`

This document describes the Pony ORM entity models used in the EDMC-Disco2 plugin for storing Elite Dangerous exploration data.

## Overview

The database schema is designed to mirror Elite Dangerous journal structure and relationships, storing comprehensive exploration data including:

- Star systems and their coordinates
- System features (allegiance, security, population)
- Celestial bodies (planets, stars)
- Body physical characteristics
- Biological discoveries (genuses, species, variants)
- Surface signals (biological, geological, human)
- Codex entries

## Architecture

### Entity Definition Pattern

All entities are defined in `define_entities(db)` function which takes a Pony ORM Database instance and returns a tuple of entity classes. This pattern allows dynamic entity creation bound to a specific database instance.

```python
from disco2.pony312.orm import Database
from disco2.models import define_entities

db = Database()
entities = define_entities(db)
TSystem, TSystemFeatures, TBody, ... = entities

db.bind(provider='sqlite', filename='database.db', create_db=True)
db.generate_mapping(create_tables=True)
```

## Entity Reference

### TSystem

**Table:** `systems`

Represents a star system in Elite Dangerous.

**Primary Key:**

- `id` - Auto-incrementing integer

**Attributes:**

- `systemaddress` (int, unique, indexed) - Unique system identifier from journal
- `name` (str) - System name
- `pos_x`, `pos_y`, `pos_z` (float) - Galactic coordinates
- `bodycount` (int) - Number of bodies in system
- `nonbodycount` (int) - Number of non-body objects (rings, belts, etc.)
- `timestamp` (int) - Last update timestamp (Unix epoch)

**Relationships:**

- `features` - One-to-one with TSystemFeatures
- `bodies` - One-to-many with TBody

**Methods:**

- `update_from_event(event: Dict) -> bool` - Update from journal event
- `get_body(body_id: int) -> Optional[TBody]` - Find body by ID
- `get_systems_in_cube(point_a, point_b) -> List[TSystem]` - Find systems in 3D cube
- `get_systems_in_sphere(center_system_address, radius) -> List[TSystem]` - Find systems in 3D sphere

**Properties:**

- `star_pos` - Get coordinates as [x, y, z] list
- `scanned_body_count` - Count of discovered/scanned bodies
- `progress` - Progress string "scanned/total"

**Usage Example:**

```python
from disco2.pony312.orm import db_session

with db_session:
    system = TSystem.get(systemaddress=journal_event['SystemAddress'])
    if not system:
        system = TSystem(
            systemaddress=journal_event['SystemAddress'],
            name=journal_event['StarSystem'],
            pos_x=journal_event['StarPos'][0],
            pos_y=journal_event['StarPos'][1],
            pos_z=journal_event['StarPos'][2]
        )
    else:
        system.update_from_event(journal_event)

with db_session:
    nearby_systems = TSystem.get_systems_in_cube(
        point_a=(-50.0, -50.0, -50.0),
        point_b=(50.0, 50.0, 50.0),
    )
    for item in nearby_systems:
        print(item.name, item.star_pos)

with db_session:
    sphere_systems = TSystem.get_systems_in_sphere(
        center_system_address=10477373803,
        radius=20.0,
    )
    for item in sphere_systems:
        print(item.name, item.star_pos)
```

---

### TSystemFeatures

**Table:** `system_features`

Stores system-level features and properties.

**Primary Key:**

- `id` - Auto-incrementing integer

**Attributes:**

- `allegiance` (str, nullable) - System allegiance (Federation, Empire, etc.)
- `security` (str, nullable) - Security level (High, Medium, Low, Anarchy)
- `population` (int) - System population

**Relationships:**

- `system` - Many-to-one with TSystem

**Methods:**

- `update_from_event(event: Dict)` - Update from journal event

**Usage Example:**

```python
with db_session:
    system = TSystem.get(systemaddress=address)
    if not system.features:
        system.features = TSystemFeatures(
            system=system,
            allegiance=event.get('SystemAllegiance', ''),
            security=event.get('SystemSecurity_Localised', ''),
            population=event.get('Population', 0)
        )
    else:
        system.features.update_from_event(event)
```

---

### TBody

**Table:** `bodies`

Represents celestial bodies (planets, stars, moons, etc.).

**Primary Key:**

- `id` - Auto-incrementing integer

**Attributes:**

- `name` (str) - Body name
- `bodyid` (int, indexed) - Body ID within system
- `parentid` (int, indexed) - Parent body ID (for orbiting bodies)

**Relationships:**

- `system` - Many-to-one with TSystem
- `features` - One-to-one with TBodyFeatures
- `signals` - One-to-one with TBodySignals
- `genuses` - One-to-one with TBodyGenuses
- `codexes` - One-to-one with TBodyCodexes

**Methods:**

- `update_from_event(event: Dict)` - Update from journal event

**Usage Example:**

```python
with db_session:
    system = TSystem.get(systemaddress=system_address)
    body = system.get_body(event['BodyID'])

    if not body:
        body = TBody(
            system=system,
            name=event['BodyName'],
            bodyid=event['BodyID'],
            parentid=0
        )

    body.update_from_event(event)
```

---

### TBodyFeatures

**Table:** `body_features`

Stores detailed physical and orbital characteristics of celestial bodies.

**Primary Key:**

- `id` - Auto-incrementing integer

**Attributes (all optional/nullable):**

**Physical Properties:**

- `body_type` (str) - Type: Star, Planet, etc.
- `star_type` (str) - Star classification (G, K, M, etc.)
- `planet_class` (str) - Planet type (Earth-like, Rocky, etc.)
- `radius` (float) - Body radius in meters
- `massem` (float) - Mass in Earth masses
- `stellarmass` (float) - Stellar mass (for stars)
- `absolutemagnitude` (float) - Absolute magnitude (for stars)
- `luminosity` (str) - Luminosity class
- `subclass` (int) - Subclass (0-9)

**Orbital Properties:**

- `distance` (float) - Distance from arrival point (LS)
- `semimajoraxis` (float) - Semi-major axis (AU)
- `eccentricity` (float) - Orbital eccentricity
- `orbitalinclination` (float) - Orbital inclination (radians)
- `orbitalperiod` (float) - Orbital period (days)
- `periapsis` (float) - Argument of periapsis (degrees)

**Surface Properties:**

- `surfacetemperature` (float) - Surface temperature (K)
- `surfacegravity` (float) - Surface gravity (m/s²)
- `surfacepressure` (float) - Surface pressure (atmospheres)
- `axialtilt` (float) - Axial tilt (radians)
- `rotationperiod` (float) - Rotation period (days)

**Atmosphere:**

- `atmosphere` (str) - Atmosphere composition
- `atmospheretype` (str) - Atmosphere type

**Other:**

- `terraformstate` (str) - Terraforming status
- `volcanism` (str) - Volcanism type
- `landable` (bool) - Whether body is landable
- `discovered` (bool) - Whether body was discovered
- `discovered_first` (bool) - First discovery
- `mapped` (bool) - Whether body was mapped
- `mapped_first` (bool) - First to map

**Relationships:**

- `body` - Many-to-one with TBody

**Methods:**

- `update_from_event(event: Dict)` - Update from journal event

---

### TSignal and TBodySignals

**Tables:** `signals`, `body_signals`

Track surface signals detected on bodies.

**TSignal Attributes:**

- `signal_type` (str) - Signal type identifier
- `type_localised` (str, nullable) - Localized type name
- `count` (int) - Number of signals

**TBodySignals Methods:**

- `update_from_event(event: Dict) -> bool` - Update signals from journal

**TBodySignals Properties:**

- `count_bio_signals` - Count of biological signals
- `count_geo_signals` - Count of geological signals
- `count_human_signals` - Count of human signals

**Usage Example:**

```python
with db_session:
    body = TBody.get(id=body_id)
    if not body.signals:
        body.signals = TBodySignals(body=body)

    body.signals.update_from_event(event)

    print(f"Biological signals: {body.signals.count_bio_signals}")
```

---

### TGenus, TGenusScan, and TBodyGenuses

**Tables:** `genuses`, `genus_scan`, `body_genuses`

Track biological discoveries and scanning progress.

**TGenus Attributes:**

- `genus` (str) - Genus identifier
- `genus_localised` (str) - Localized genus name

**TGenusScan Attributes:**

- `species` (str) - Species identifier
- `species_localised` (str) - Localized species name
- `variant` (str) - Variant identifier (if applicable)
- `variant_localised` (str) - Localized variant name
- `count` (int) - Number of samples collected
- `done` (bool) - Whether analysis is complete

**TBodyGenuses Methods:**

- `update_from_event(event: Dict) -> bool` - Update from journal event

**Usage Example:**

```python
with db_session:
    body = TBody.get(id=body_id)
    if not body.genuses:
        body.genuses = TBodyGenuses(body=body)

    # Update from ScanOrganic event
    body.genuses.update_from_event(scan_organic_event)

    # Check progress
    for genus in body.genuses.genuses:
        print(f"Genus: {genus.genus_localised}")
        for scan in genus.scans:
            print(f"  Species: {scan.species_localised}, "
                  f"Samples: {scan.count}/3, Done: {scan.done}")
```

---

### TCodex and TBodyCodexes

**Tables:** `codex`, `body_codexes`

Store codex discoveries.

**TCodex Attributes:**

- `name` (str) - Codex entry identifier
- `name_localised` (str) - Localized name
- `category` (str) - Category identifier
- `category_localised` (str) - Localized category
- `subcategory` (str) - Subcategory identifier
- `subcategory_localised` (str) - Localized subcategory
- `latitude` (float, nullable) - Discovery latitude
- `longitude` (float, nullable) - Discovery longitude

**TBodyCodexes Methods:**

- `update_from_event(event: Dict) -> bool` - Update from journal event

**Usage Example:**

```python
with db_session:
    body = TBody.get(id=body_id)
    if not body.codexes:
        body.codexes = TBodyCodexes(body=body)

    # Update from CodexEntry event
    body.codexes.update_from_event(codex_event)
```

---

## Database Workflow

### 1. Initialize Database

```python
from disco2.pony312.orm import Database
from disco2.models import define_entities

db = Database()
entities = define_entities(db)

db.bind(provider='sqlite', filename='disco2.db', create_db=True)
db.generate_mapping(create_tables=True)
```

### 2. Process FSDJump Event

```python
from disco2.pony312.orm import db_session
from disco2.jsktoolbox.edmctool.ed_keys import EDKeys

with db_session:
    # Get or create system
    system = TSystem.get(systemaddress=event[EDKeys.SYSTEM_ADDRESS])

    if not system:
        system = TSystem(
            systemaddress=event[EDKeys.SYSTEM_ADDRESS],
            name=event[EDKeys.STAR_SYSTEM],
            pos_x=event[EDKeys.STAR_POS][0],
            pos_y=event[EDKeys.STAR_POS][1],
            pos_z=event[EDKeys.STAR_POS][2]
        )

    system.update_from_event(event)

    # Update system features
    if not system.features:
        system.features = TSystemFeatures(system=system)
    system.features.update_from_event(event)
```

### 3. Process Scan Event

```python
with db_session:
    system = TSystem.get(systemaddress=current_system_address)
    body = system.get_body(event[EDKeys.BODY_ID])

    if not body:
        body = TBody(
            system=system,
            bodyid=event[EDKeys.BODY_ID],
            name=event[EDKeys.BODY_NAME]
        )

    body.update_from_event(event)

    # Update body features
    if not body.features:
        body.features = TBodyFeatures(body=body)
    body.features.update_from_event(event)

    # Update signals if present
    if EDKeys.SIGNALS in event:
        if not body.signals:
            body.signals = TBodySignals(body=body)
        body.signals.update_from_event(event)

    # Update genuses if present
    if EDKeys.GENUSES in event:
        if not body.genuses:
            body.genuses = TBodyGenuses(body=body)
        body.genuses.update_from_event(event)
```

### 4. Process ScanOrganic Event

```python
with db_session:
    system = TSystem.get(systemaddress=current_system_address)
    body = system.get_body(event[EDKeys.BODY_ID])

    if body and body.genuses:
        body.genuses.update_from_event(event)
```

### 5. Process CodexEntry Event

```python
with db_session:
    system = TSystem.get(systemaddress=current_system_address)
    body = system.get_body(event[EDKeys.BODY_ID])

    if body:
        if not body.codexes:
            body.codexes = TBodyCodexes(body=body)
        body.codexes.update_from_event(event)
```

---

## Migration from SQLAlchemy

The new Pony ORM models replace the previous SQLAlchemy implementation with these key differences:

### Structural Changes

1. **Entity Definition:**
   - SQLAlchemy: Classes inherit from DeclarativeBase
   - Pony ORM: Entities defined in `define_entities()` function

2. **Relationships:**
   - SQLAlchemy: Uses `relationship()` and `ForeignKey()`
   - Pony ORM: Uses `Required()`, `Set()`, and `OptionalField()`

3. **Properties:**
   - SQLAlchemy: Used `@hybrid_property` for computed properties
   - Pony ORM: Uses standard `@property` decorator

4. **Event Parsing:**
   - Both versions maintain `update_from_event()` methods
   - Pony ORM version uses simpler attribute assignment

### Functional Equivalence

All functionality from the SQLAlchemy version is preserved:

- ✓ System and body tracking
- ✓ Physical and orbital properties
- ✓ Discovery and mapping status
- ✓ Signal detection
- ✓ Biological genus scanning
- ✓ Codex entries
- ✓ Event parsing from journal

### Table Naming

Table names are preserved for data compatibility:

| Entity          | Table Name      |
| --------------- | --------------- |
| TSystem         | systems         |
| TSystemFeatures | system_features |
| TBody           | bodies          |
| TBodyFeatures   | body_features   |
| TSignal         | signals         |
| TBodySignals    | body_signals    |
| TGenus          | genuses         |
| TGenusScan      | genus_scan      |
| TBodyGenuses    | body_genuses    |
| TCodex          | codex           |
| TBodyCodexes    | body_codexes    |

---

## Best Practices

### Always Use db_session

```python
from disco2.pony312.orm import db_session

# Correct
with db_session:
    system = TSystem.get(systemaddress=123)

# Also correct for decorators
@db_session
def process_event(event):
    system = TSystem.get(systemaddress=event['SystemAddress'])
```

### Check Existence Before Creating

```python
with db_session:
    system = TSystem.get(systemaddress=address)
    if not system:
        system = TSystem(systemaddress=address, ...)
```

### Update Related Entities

```python
with db_session:
    body = TBody.get(id=body_id)

    # Always check and create related entities
    if not body.features:
        body.features = TBodyFeatures(body=body)

    body.features.update_from_event(event)
```

### Use Properties for Computed Values

```python
# Good
progress = system.progress  # Returns "5/10"
bio_count = body.signals.count_bio_signals

# Avoid manual calculation
# Bad: bio_count = sum(s.count for s in body.signals.signals if s.type_localised == "Biological")
```

---

## Error Handling

```python
from disco2.pony312.orm import db_session, TransactionIntegrityError

with db_session:
    try:
        system = TSystem(systemaddress=address, ...)
    except TransactionIntegrityError:
        # System already exists
        system = TSystem.get(systemaddress=address)
        system.update_from_event(event)
```

---

## Performance Tips

1. **Batch Operations:** Process multiple events in single `db_session` context
2. **Selective Loading:** Use `load()` to control eager loading
3. **Query Optimization:** Use `select()` for complex queries
4. **Indexing:** Primary keys and `bodyid`/`parentid` are indexed for fast lookups

```python
from disco2.pony312.orm import db_session, select

# Efficient query
with db_session:
    # Get all systems in range
    systems = select(
        s for s in TSystem
        if s.pos_x > x1 and s.pos_x < x2
    )[:]
```

---

## See Also

- [Pony ORM Documentation](https://docs.ponyorm.org/)
- [Elite Dangerous Journal Documentation](https://elite-journal.readthedocs.io/)
- `disco2/comm/db_processor.py` - Database management and queued operations
- `disco2/jsktoolbox/edmctool/ed_keys.py` - Journal event key constants
