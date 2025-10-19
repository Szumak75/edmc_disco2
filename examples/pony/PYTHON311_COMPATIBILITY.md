# Pony ORM Compatibility Analysis - Python 3.11

## Problem

disco2.pony (version 0.7.19) **does NOT support Python 3.11+** despite having PY311 flags in the code.

## Root Cause

The error occurs in the SQL translator when processing generator expressions:

```
pony.orm.asttranslation.TranslationError: for u in .0
```

### Stack Trace

```python
File "disco2/pony/orm/core.py", line 4371, in _select_all
    return Query(entity._default_iter_name_, entity._default_genexpr_, {}, { '.0' : entity })

File "disco2/pony/orm/sqltranslation.py", line 341, in init
    throw(TranslationError, 'for %s in %s' % (name, ast2src(generator.iter)))
```

### Technical Details

1. **Python 3.11 bytecode changes**: New opcodes (RETURN_GENERATOR, RESUME, etc.)
2. **Decompiler issues**: While PY311 flags exist, the decompiler doesn't fully handle new bytecode
3. **Generator variable `.0`**: The hidden iterator variable causes translation errors

## What Works

- Database connection ✅
- Entity definition ✅
- Data insertion (without queries) ✅
- Raw SQL queries ✅

## What Fails

- `User.select()` ❌
- `User.select()[:]` ❌
- `User.select(lambda ...)` ❌
- `select(u for u in User)` ❌
- Any generator-based query ❌

## Workarounds

### 1. Use Python 3.10 or earlier

```bash
python3.10 examples/pony/pony_orm_example.py
```

### 2. Use raw SQL (Recommended for Python 3.11+)

```bash
python3 examples/pony/sql_based_example.py
```

This demonstrates all ORM concepts using direct SQL.

### 3. Install newer Pony ORM

```bash
pip install pony
```

The PyPI version may have better Python 3.11+ support.

## Test Results

### Python 3.11.14

```
❌ User.select() - TranslationError: for u in .0
❌ User.select()[:] - TranslationError: for u in .0  
❌ User.get(name='X') - Works only if no select() is called first
✅ User(name='X') - Create works
✅ Raw SQL via db.select() - Works
```

## Conclusion

**disco2.pony 0.7.19 is NOT compatible with Python 3.11+**

The PY311/PY312 flags in the code indicate partial support attempt, but the 
decompiler/translator is not fully updated for Python 3.11+ bytecode changes.

## Recommendation

For Python 3.11+ environments:
1. Use the SQL-based example (`sql_based_example.py`)
2. Or install official Pony ORM from PyPI
3. Or use Python 3.10 for full disco2.pony functionality

---

**Tested:** 2025-10-19  
**Python:** 3.11.14  
**disco2.pony:** 0.7.19
