# External Libraries - READ ONLY

**Author:**  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>  
**Created:** 2025-10-19  
**Purpose:** Critical information about external library directories

---

## ⚠️ CRITICAL WARNING

The following directories in this project contain **local copies** of external libraries and **MUST NOT** be modified:

### disco2/jsktoolbox/

**Source:** JskToolBox utility library  
**Type:** External library (synchronized from repository)  
**Status:** READ ONLY  

### disco2/pony312/

**Source:** Pony ORM library  
**Type:** External library (LOCAL MODIFICATIONS)  
**Status:** ❄️ FROZEN - DO NOT SYNC

**⚠️ IMPORTANT CHANGE:**  
This library now contains **LOCAL MODIFICATIONS** for Python 3.11+ support.

**Tested and verified on:**
- ✅ Python 3.11
- ✅ Python 3.12

**Modifications:**
- `disco2/pony312/orm/core.py` - AST node attributes for `_default_genexpr_`
- `disco2/pony312/orm/sqltranslation.py` - EntityMeta isinstance fixes

**Documentation:** `examples/pony/PYTHON311_FIX.md`

**DO NOT sync from upstream** without porting these critical fixes!  

---

## Rules

### ❌ DO NOT

- **DO NOT MODIFY** - Any changes will be overwritten during sync
- **DO NOT CUSTOMIZE** - Local modifications will be lost
- **DO NOT COMMIT CHANGES** to these directories
- **DO NOT SUGGEST MODIFICATIONS** to files in these directories

### ✅ DO

- **USE AS-IS** - Import and use provided APIs only
- **DOCUMENT REQUESTS** - Add API modification requests to [TODO.md](TODO.md)
- **SUGGEST WORKAROUNDS** - Use existing API features when possible
- **SUBMIT UPSTREAM** - Request features from library maintainer

---

## If You Need API Changes

1. **Never modify local copies directly**
2. Open [TODO.md](TODO.md)
3. Navigate to "External Library Requests" section
4. Use provided template to document:
   - What you need
   - Why you need it
   - Current limitation
   - Proposed solution
   - Example usage
5. Submit feature request to library maintainer
6. Wait for upstream changes
7. Update plugin after library sync

---

## Why This Policy?

These directories are synchronized **one-way** from external repositories:

```
External Repository → Local Copy (disco2/jsktoolbox/ or disco2/pony/)
```

Any local changes will be **permanently lost** during the next sync operation.

**Sync Policy:**
- **Direction:** One-way (repository → plugin)
- **Frequency:** Periodic (manual or automated)
- **Override:** Local changes are always overwritten
- **No merge:** No conflict resolution, just replacement

---

## Affected Documentation

The following documentation files contain warnings about these directories:

- [README.md](README.md) - Main project documentation
- [docs/README.md](docs/README.md) - Documentation index
- [docs/DEPENDENCIES.md](docs/DEPENDENCIES.md) - Dependency reference
- [TODO.md](TODO.md) - Feature requests and library API extensions
- [AGENTS.md](AGENTS.md) - AI agent configuration

---

## Quick Reference

**Need to use JskToolBox?** ✅ Import and use
```python
from disco2.jsktoolbox.basetool.data import BData
from disco2.jsktoolbox.raisetool import Raise
```

**Need to modify JskToolBox?** ❌ Document in TODO.md instead
```markdown
See TODO.md → External Library Requests → JskToolBox API Extensions
```

**Need to use Pony ORM?** ✅ Import and use
```python
from disco2.pony.orm import Database, Required, Optional
```

**Need to modify Pony ORM?** ❌ Document in TODO.md instead
```markdown
See TODO.md → External Library Requests → Pony ORM Extensions
```

---

**Last Updated:** 2025-10-19  
**Maintained by:** Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
