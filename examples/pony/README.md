# Pony ORM Examples

Examples demonstrating database operations with Pony ORM concepts using `disco2.pony312`.

## ⚠️ Compatibility Notice - FIXED!

**✅ disco2.pony312 version 0.7.19 NOW WORKS WITH Python 3.11+**

The Python 3.11+ compatibility issues have been **FIXED** in the local copy of disco2.pony312.

**What was fixed:**
- AST node attributes for `_default_genexpr_` 
- Module aliasing issues with EntityMeta isinstance checks

**Status:** All Pony ORM features fully functional with Python 3.11+

See [PYTHON311_FIX.md](PYTHON311_FIX.md) for technical details.

## Important - Pony ORM Concept

**Direct Entity Access:** In Pony ORM, entities are accessed directly by their class name (`User`, `Data`) rather than through the database instance (`db.User`, `db.Data`). After `db.generate_mapping()`, entity classes become globally accessible within the current scope.

Example:
```python
# Define entities
class User(db.Entity):
    name = Required(str)

# After generate_mapping()
db.generate_mapping()

# Access entities DIRECTLY by class name
with db_session:
    user = User(name="Alice")  # ✅ Correct - Direct access
    # NOT: db.User(name="Alice")  # ❌ Wrong - This doesn't work
```

## Files

| File | Description | Status |
|------|-------------|--------|
| `pony_orm_example.py` | ⭐ **RECOMMENDED** - Complete Pony ORM demo | ✅ Works with Python 3.11+ |
| `oop_example.py` | 🏗️ **PROFESSIONAL** - OOP architecture pattern | ✅ Works with Python 3.11+ |
| `sql_based_example.py` | SQL demonstration | ✅ Works with Python 3.11+ |
| `simple_example.py` | Basic Pony ORM | ✅ Works with Python 3.11+ |
| `models.py` | Entity definitions for OOP example | Module for oop_example.py |
| `database_manager.py` | Database manager for OOP example | Module for oop_example.py |

## Quick Start

### Recommended: Comprehensive Pony ORM Example

```bash
# From examples/pony directory
cd examples/pony
python3 pony_orm_example.py
```

Output: Complete demonstration with 8 examples covering all major Pony ORM features.

### For Production-Style Architecture

```bash
# From examples/pony directory
cd examples/pony
python3 oop_example.py
```

Output: Object-oriented example with DatabaseManager, separate models, and clean architecture.

See [OOP_EXAMPLE.md](OOP_EXAMPLE.md) for detailed documentation.

## Database Schema

**User Table:**
- `id` - Primary key (auto-increment)
- `name` - VARCHAR(50), user name

**Data Table:**
- `id` - Primary key (auto-increment)
- `user` - Foreign key to User
- `data` - VARCHAR(200), text data

**Relationship:** 1:N (One User → Many Data entries)

## Sample Data

- **5 Users:** Alice, Bob, Charlie, Diana, Eve
- **15 Data entries:** 3 random sentences per user

## Examples Demonstrated

### Key Concept: Direct Entity Access

**This is fundamental to Pony ORM:**

In Pony ORM, after `db.generate_mapping()` is called, you access entity classes **directly by their name**, not through the database instance:

```python
# Setup
db = Database()

class User(db.Entity):
    name = Required(str)

db.generate_mapping()

# Usage - Access entities DIRECTLY
with db_session:
    # ✅ CORRECT - Direct entity access
    user = User(name="Alice")
    all_users = User.select()
    alice = User.get(name="Alice")
    
    # ❌ WRONG - Do NOT use db.User
    # user = db.User(name="Alice")  # This will NOT work!
```

**Why this matters:**
- Pony ORM entities are global after mapping
- They're accessed like regular Python classes
- Database instance (`db`) is for configuration only
- This is different from some other ORMs (like SQLAlchemy)

### 1. Basic Queries
- SELECT all records
- Find by specific value
- Count records

### 2. Relationships and Joins
- User → Data entries (forward navigation)
- Data → User owner (backward navigation)
- JOIN queries

### 3. Filtering
- WHERE clauses
- LIKE pattern matching
- Complex conditions

### 4. Updates
- UPDATE statements
- Temporary modifications
- Transaction handling

### 5. Ordering and Pagination
- ORDER BY clauses
- LIMIT and OFFSET
- Page-based data retrieval

### 6. Aggregates
- COUNT, AVG functions
- GROUP BY clauses
- Statistical queries

### 7. Complex Queries
- Multiple JOINs
- Subqueries
- DISTINCT values

## Database Location

Generated databases (excluded from git):
- `pony_sql_example.sqlite` - SQL-based example
- `pony_example.sqlite` - Pony ORM example (if run with Python 3.10)

## For Production Use

To use full Pony ORM features with Python 3.11+:

```bash
pip install pony
```

Latest Pony ORM supports modern Python versions.

## Important Notes

### ⚠️ This is Example Code
- Demonstration purposes only
- Not included in plugin functionality
- Not covered by plugin tests

### 📖 Learning Resource
- Understand database patterns
- SQL query examples
- Relationship management

### 🔒 External Library
The `disco2/pony312/` directory is **READ ONLY** (synced from external repository).  
See `EXTERNAL_LIBRARIES.md` for details.

## Additional Resources

- **Pony ORM Documentation:** https://docs.ponyorm.org/
- **SQLite Documentation:** https://sqlite.org/docs.html
- **Project Dependencies:** `../../docs/DEPENDENCIES.md`

## Troubleshooting

**"TranslationError" when running Pony ORM example:**
- You're using Python 3.11+ with Pony 0.7.19
- Solution: Use `sql_based_example.py` instead

**Database permission errors:**
- Check write permissions in `examples/pony/`
- Try running from project root

**Import errors:**
- Ensure running from project root directory
- Check `disco2/pony312/` exists

---

**Author:** Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>  
**Created:** 2025-10-19  
**Purpose:** Database operations demonstration
