# Pony ORM Compatibility - Python 3.11

## ✅ STATUS: FIXED and TESTED

**disco2.pony312 v0.7.19 NOW WORKS with Python 3.11+**

**Tested and verified on:**
- ✅ Python 3.11
- ✅ Python 3.12

This document is kept for historical reference. For fix details, see [PYTHON311_FIX.md](PYTHON311_FIX.md).

---

## Original Problem (RESOLVED)

disco2.pony312 (version 0.7.19) originally did NOT support Python 3.11+ despite having PY311 flags in the code.

### Error (Fixed)

```
pony.orm.asttranslation.TranslationError: for u in .0
```

### Root Causes (Fixed)

1. **AST Node Attributes**: `_default_genexpr_` was missing `external` and `src` attributes
2. **Module Aliasing**: EntityMeta isinstance checks failed due to sys.modules aliasing

## What Works Now

- `User.select()` ✅
- `User.select()[:]` ✅
- `User.select(lambda ...)` ✅  
- `select(u for u in User)` ✅
- All generator-based queries ✅
- Relationships ✅
- Filtering ✅
- Ordering ✅
- Aggregations ✅

## Solution Applied

Two fixes in local disco2.pony312 copy:
1. Added AST node attributes in `disco2/pony312/orm/core.py`
2. Fixed EntityMeta isinstance checks in `disco2/pony312/orm/sqltranslation.py`

See [PYTHON311_FIX.md](PYTHON311_FIX.md) for implementation details.

---

**Fixed:** 2025-10-19  
**Python:** 3.11.14  
**disco2.pony312:** 0.7.19 (with local fixes)
