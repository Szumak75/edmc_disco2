# Migration to Pony ORM - Summary

**Date:** 2025-10-21  
**Author:** Jacek 'Szumak' Kotlarski

## Overview

This document summarizes the migration from SQLAlchemy to Pony ORM for the EDMC-Disco2 plugin database models.

## Changes Made

### 1. New Models Implementation

**File:** `disco2/models.py`

Complete reimplementation of database models using Pony ORM, based on the structure from the older project (`tmp2/` directory).

**Entities Implemented:**

- **TSystem** - Star system entity (replaces old TStarSystem)
- **TSystemFeatures** - System features (allegiance, security, population)
- **TBody** - Celestial bodies (planets, stars, moons)
- **TBodyFeatures** - Detailed body physical and orbital properties
- **TSignal** - Individual signal types on bodies
- **TBodySignals** - Aggregated signals for a body
- **TGenus** - Biological genus classification
- **TGenusScan** - Biological scan progress tracking
- **TBodyGenuses** - Aggregated biological genera for a body
- **TCodex** - Codex discoveries
- **TBodyCodexes** - Aggregated codex entries for a body

### 2. Key Features

#### Dynamic Entity Definition

Entities are defined using `define_entities(db)` function pattern:

```python
from disco2.pony312.orm import Database
from disco2.models import define_entities

db = Database()
entities = define_entities(db)
TSystem, TSystemFeatures, TBody, ... = entities

db.bind(provider='sqlite', filename='database.db', create_db=True)
db.generate_mapping(create_tables=True)
```

#### Event-Driven Updates

All entities include `update_from_event(event: Dict)` methods for parsing Elite Dangerous journal events:

```python
from disco2.pony312.orm import db_session

with db_session:
    system = TSystem.get(systemaddress=event['SystemAddress'])
    if system:
        system.update_from_event(event)
```

#### Computed Properties

Models include computed properties for convenience:

- `TSystem.star_pos` - Returns coordinates as list
- `TSystem.total_bodies` - Total body count
- `TSystem.scanned_body_count` - Count of discovered bodies
- `TSystem.progress` - Progress string "scanned/total"
- `TBodySignals.count_bio_signals` - Biological signal count
- `TBodySignals.count_geo_signals` - Geological signal count
- `TBodySignals.count_human_signals` - Human signal count

### 3. Documentation

**New Files:**

- `docs/DATABASE_MODELS.md` - Complete database models documentation
  - Entity reference with all attributes
  - Relationships and methods
  - Usage examples
  - Migration notes from SQLAlchemy
  - Best practices and performance tips

- `tests/test_models.py` - Comprehensive unit tests
  - 13 test cases covering all major functionality
  - Tests for entity creation, updates, relationships
  - Tests for computed properties
  - All tests passing ✓

### 4. Comparison: SQLAlchemy vs Pony ORM

#### Structural Differences

| Aspect | SQLAlchemy | Pony ORM |
|--------|------------|----------|
| Base Class | `DeclarativeBase` | `db.Entity` |
| Relationships | `relationship()` + `ForeignKey()` | `Required()`, `Set()`, `OptionalField()` |
| Properties | `@hybrid_property` | `@property` |
| Sessions | `Session()` context | `@db_session` decorator |
| Queries | `.query()` methods | `select()` generator expressions |

#### Functional Equivalence

✓ **Preserved Functionality:**
- System and body tracking
- Physical and orbital properties
- Discovery and mapping status
- Signal detection and counting
- Biological genus scanning with progress
- Codex entry tracking
- Event parsing from journal

✓ **Table Names Preserved:**
- Migration-friendly table naming maintained
- Data compatibility with potential older databases

#### Code Simplification

**Before (SQLAlchemy):**
```python
from sqlalchemy import Float, Integer, String
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import Mapped, mapped_column

class TSystem(DiscoBase):
    __tablename__ = "systems"
    
    id: Mapped[int] = mapped_column(primary_key=True, nullable=False, autoincrement=True)
    name: Mapped[str] = mapped_column(String, nullable=False, default="")
    pos_x: Mapped[float] = mapped_column(Float(precision=5), nullable=False)
    
    @hybrid_property
    def star_pos(self) -> List[float]:
        return [self.pos_x, self.pos_y, self.pos_z]
```

**After (Pony ORM):**
```python
class TSystem(db.Entity):
    _table_ = "systems"
    
    id = PrimaryKey(int, auto=True)
    name = Required(str)
    pos_x = Required(float)
    
    @property
    def star_pos(self) -> List[float]:
        return [self.pos_x, self.pos_y, self.pos_z]
```

### 5. Testing Results

All unit tests pass successfully:

```
tests/test_models.py::TestDatabaseModels
  ✓ test_timestamp_formatter_int
  ✓ test_timestamp_formatter_string
  ✓ test_create_system
  ✓ test_system_update_from_event
  ✓ test_system_features
  ✓ test_create_body
  ✓ test_system_get_body
  ✓ test_body_features
  ✓ test_body_signals
  ✓ test_body_genuses
  ✓ test_body_codexes
  ✓ test_star_pos_property
  ✓ test_scanned_body_count

13 passed in 0.05s
```

## Benefits of Pony ORM Migration

1. **Simpler Syntax** - More Pythonic, less boilerplate
2. **Better Type Support** - Native support for complex types
3. **Query Optimization** - Automatic query optimization
4. **Generator Expressions** - Natural Python syntax for queries
5. **Smaller Memory Footprint** - More efficient than SQLAlchemy
6. **Better Performance** - Faster for most operations

## Migration Path

### For New Projects

Simply use the new `define_entities()` function:

```python
from disco2.pony312.orm import Database
from disco2.models import define_entities

db = Database()
entities = define_entities(db)
# Start using entities immediately
```

### For Existing Databases

The table structure is compatible, but migration may require:

1. Export existing data
2. Create new schema with Pony ORM
3. Import data using `db_session` context
4. Verify data integrity

## Next Steps

### Database Integration

The models are integrated through `disco2/comm/db_processor.py`:

1. Keep entity registration aligned with `DbProcessor._init_db()`
2. Implement or extend typed `DiscoMessage` handlers in `DbProcessor`
3. Add transaction handling with `@db_session`
4. Implement journal event routing

### Recommended Workflow

```python
# In DbProcessor._process_entry()
from disco2.pony312.orm import db_session
from disco2.jsktoolbox.edmctool.ed_keys import EDKeys

@db_session
def _process_entry(self, cmdr: str, journal: Dict) -> None:
    event_type = journal.get(EDKeys.EVENT)
    
    if event_type == EDKeys.FSD_JUMP:
        self._process_fsd_jump(journal)
    elif event_type == EDKeys.SCAN:
        self._process_scan(journal)
    elif event_type == EDKeys.SCAN_ORGANIC:
        self._process_scan_organic(journal)
    # ... etc
```

## References

- **New Models:** `disco2/models.py`
- **Documentation:** `docs/DATABASE_MODELS.md`
- **Tests:** `tests/test_models.py`
- **Old Models:** `tmp2/*.py` (reference only)
- **Pony ORM Docs:** https://docs.ponyorm.org/

## Conclusion

The migration to Pony ORM provides a cleaner, more maintainable codebase while preserving all functionality from the SQLAlchemy implementation. The new models are fully tested and ready for integration with the database processing pipeline.

All 11 entity types are implemented with complete event parsing support, computed properties, and comprehensive documentation. The codebase is now ready for the next phase of development.
