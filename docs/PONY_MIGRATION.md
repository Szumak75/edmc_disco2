# TStarSystem Migration from SQLAlchemy to Pony ORM

## Overview

This document describes the adaptation of `TStarSystem` entity from SQLAlchemy to Pony ORM, highlighting key differences and best practices.

## Key Changes

### 1. Primary Key for Large Integers

**Issue:** Elite Dangerous SystemAddress values exceed 32-bit integer range (2,147,483,647).

**SQLAlchemy:**
```python
systemaddress = Column(BigInteger, primary_key=True)
```

**Pony ORM:**
```python
systemaddress = PrimaryKey(int, size=64)  # BIGINT in database
```

**Note:** The `size=64` parameter is **required** for 64-bit integers (BIGINT).

### 2. Property Decorators

**Properties are fully supported** in Pony ORM and can be used in queries:

```python
@property
def starpos(self) -> Tuple[float, float, float]:
    """Get star position as tuple."""
    return (self.pos_x, self.pos_y, self.pos_z)

@property
def total_bodies(self) -> int:
    """Computed property - works in queries."""
    return self.bodycount + self.nonbodycount
```

**Usage in queries:**
```python
# Properties work in Pony ORM queries
systems = select(s for s in TStarSystem if s.total_bodies > 40)[:]
```

### 3. Property Setters

**NOT RECOMMENDED:** Pony ORM doesn't support `@property.setter` decorators well.

**Instead, use regular methods:**

```python
# ✗ SQLAlchemy style - NOT supported in Pony
@starpos.setter
def starpos(self, value: Tuple[float, float, float]) -> None:
    self.pos_x, self.pos_y, self.pos_z = value

# ✓ Pony ORM style - use regular method
def set_starpos(self, x: float, y: float, z: float) -> None:
    """Set star position coordinates."""
    self.pos_x = x
    self.pos_y = y
    self.pos_z = z
```

### 4. Event Parser Method

**Renamed and improved:**

**SQLAlchemy version:**
```python
def event_parser(self, event: dict) -> bool:
    """Used .get() with fallbacks to existing values."""
    self.name = str(event.get(EDKeys.STAR_SYSTEM, self.name))
```

**Pony ORM version:**
```python
def update_from_event(self, event: dict) -> bool:
    """Better name, check key existence first."""
    try:
        if EDKeys.STAR_SYSTEM in event:
            self.name = str(event[EDKeys.STAR_SYSTEM])
        # ... more fields
        return True
    except (ValueError, TypeError, KeyError, IndexError):
        return False
```

**Improvements:**
- Better method name (`update_from_event` vs `event_parser`)
- Checks key existence before accessing
- More explicit exception handling
- Avoids unnecessary assignments

### 5. Default Values

**Pony ORM supports default values:**

```python
bodycount = Required(int, default=0)
nonbodycount = Required(int, default=0)
```

**Benefits:**
- No need to provide values during creation
- Database-level defaults
- Cleaner code

### 6. Relationship Queries

**Different syntax for filtering through relationships:**

**SQLAlchemy:**
```python
# Using any() in query
systems = session.query(TStarSystem).filter(
    TStarSystem.features.any(feature="Permit Required")
).all()
```

**Pony ORM:**
```python
# Use generator-style iteration
systems = select(
    s for s in TStarSystem 
    for f in s.features 
    if f.feature == "Permit Required"
)[:]
```

**Note:** Pony ORM can't decompile Python's `any()` builtin - use generator syntax instead.

## Complete Entity Definition

```python
class TStarSystem(db.Entity):
    """StarSystem entity representing a star system in Elite Dangerous."""

    _table_ = "TStarSystem"
    
    # Primary key - BIGINT for large values
    systemaddress = PrimaryKey(int, size=64)
    
    # Required fields with defaults
    name = Required(str)
    pos_x = Required(float)
    pos_y = Required(float)
    pos_z = Required(float)
    bodycount = Required(int, default=0)
    nonbodycount = Required(int, default=0)
    
    # Relationships
    features = Set("TStarSystemFeature")
    bodies = Set("TBody")

    def update_from_event(self, event: dict) -> bool:
        """Update from Elite Dangerous journal event."""
        try:
            if EDKeys.STAR_SYSTEM in event:
                self.name = str(event[EDKeys.STAR_SYSTEM])
            
            if EDKeys.STAR_POS in event:
                star_pos = event[EDKeys.STAR_POS]
                self.pos_x = float(star_pos[0])
                self.pos_y = float(star_pos[1])
                self.pos_z = float(star_pos[2])
            
            if EDKeys.BODY_COUNT in event:
                self.bodycount = int(event[EDKeys.BODY_COUNT])
            
            if EDKeys.NON_BODY_COUNT in event:
                self.nonbodycount = int(event[EDKeys.NON_BODY_COUNT])
            
            return True
        except (ValueError, TypeError, KeyError, IndexError):
            return False

    @property
    def starpos(self) -> Tuple[float, float, float]:
        """Get star position as tuple."""
        return (self.pos_x, self.pos_y, self.pos_z)

    def set_starpos(self, x: float, y: float, z: float) -> None:
        """Set star position coordinates."""
        self.pos_x = x
        self.pos_y = y
        self.pos_z = z

    @property
    def total_bodies(self) -> int:
        """Get total count of all bodies."""
        return self.bodycount + self.nonbodycount

    def __repr__(self) -> str:
        """String representation."""
        return f"<TStarSystem #{self.systemaddress}: {self.name}>"
```

## Usage Examples

See `examples/pony/starsystem_usage.py` for complete working examples covering:

1. **Creating systems** - Basic entity creation
2. **Updating from events** - Processing journal events
3. **Querying systems** - Various query patterns
4. **Working with features** - Relationship queries
5. **Setting positions** - Using helper methods
6. **Property queries** - Using computed properties in queries

## Best Practices

### ✓ DO

- Use `size=64` for BIGINT integers
- Use `@property` for computed read-only values
- Use regular methods for setters
- Check key existence before accessing dict values
- Use generator syntax for relationship filtering
- Add default values where appropriate

### ✗ DON'T

- Don't use `@property.setter` decorators
- Don't use Python's `any()` in Pony queries
- Don't use `.get()` with self-referencing defaults
- Don't assume 32-bit int is enough for SystemAddress

## Migration Checklist

- [ ] Replace `BigInteger` with `PrimaryKey(int, size=64)`
- [ ] Convert `@property.setter` to regular methods
- [ ] Update relationship queries to use generator syntax
- [ ] Add default values where appropriate
- [ ] Rename methods for clarity (e.g., `event_parser` → `update_from_event`)
- [ ] Update exception handling
- [ ] Test with real SystemAddress values (>2B)
- [ ] Verify computed properties work in queries

## Testing

Run the example script:

```bash
python examples/pony/starsystem_usage.py
```

Expected output:
- All 6 examples should complete successfully
- No errors or warnings
- Systems created with large SystemAddress values
- Properties working in queries
- Relationship filtering working correctly

## Additional Resources

- `disco2/models.py` - Complete entity definitions
- `examples/pony/starsystem_usage.py` - Working examples
- `disco2/pony312/orm/tests/test_hybrid_methods_and_properties.py` - Pony ORM property tests
