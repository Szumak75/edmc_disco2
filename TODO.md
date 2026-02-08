# EDMC-Disco2 Plugin TODO

**Author:**  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
**Version:** 0.3.10
**Last Updated:** 2026-02-08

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

---

## Known Issues

*No critical issues currently tracked.*
