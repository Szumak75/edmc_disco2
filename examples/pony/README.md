# Pony ORM Examples

Examples demonstrating database operations with Pony ORM concepts using `disco2.pony`.

## ⚠️ Compatibility Notice - CONFIRMED ISSUE

**disco2.pony version 0.7.19 does NOT support Python 3.11+**

Despite having PY311 flags in the code, the decompiler/translator is not fully updated for Python 3.11+ bytecode changes (new opcodes like RETURN_GENERATOR, RESUME, etc.).

**Error:** `TranslationError: for u in .0` when calling `User.select()`

**Solution:** Use the SQL-based example which demonstrates all database concepts without compatibility issues.

See [PYTHON311_COMPATIBILITY.md](PYTHON311_COMPATIBILITY.md) for detailed analysis.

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
| `sql_based_example.py` | ⭐ **RECOMMENDED** - SQL demonstration | ✅ Works with Python 3.11+ |
| `pony_orm_example.py` | Full Pony ORM examples | ⚠️ Requires Python 3.10 |
| `simple_example.py` | Simplified Pony attempt | ⚠️ Reference only |

## Quick Start

### Recommended: SQL-Based Example

```bash
# From project root
python3 examples/pony/sql_based_example.py
```

Output: Complete demonstration of all database concepts with 7 examples.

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
The `disco2/pony/` directory is **READ ONLY** (synced from external repository).  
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
- Check `disco2/pony/` exists

---

**Author:** Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>  
**Created:** 2025-10-19  
**Purpose:** Database operations demonstration
