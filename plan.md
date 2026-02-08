# Implementation Plan - Refactoring and Version Update

## Goal
Refactor codebase to organize class members into standardized sections (Constants, Constructor, Public/Protected/Private Methods & Properties) with 80-char separators, sorted alphabetically. Update version to 0.3.12.

## Workplan
- [x] Define and apply separator standard
- [x] Refactor `disco2/core.py`
- [x] Refactor `disco2/load.py`
- [x] Refactor `disco2/dialogs.py`
- [x] Refactor `disco2/modules/status.py`
- [x] Refactor `disco2/modules/starsystem.py`
- [x] Refactor `disco2/modules/screenshot.py` (Fixed missing logic regression)
- [x] Rename internal keys to ensure encapsulation (e.g. `SSC_Keys` -> `_PCKeys`)
- [x] Update `disco2/modules/__init__.py` lazy exports
- [x] Update tests to match new key names (`tests/test_modules.py`)
- [x] Bump version to 0.3.11 in `pyproject.toml` and `disco2/__init__.py`
- [x] Configure linter (`setup.cfg`) to accept 120 char line length (for separators) and exclude external libs
- [x] Verify all tests pass
- [x] Verify linting passes
- [x] Refactor `disco2/config_panels.py`
- [x] Refactor `disco2/data.py`
- [x] Refactor `disco2/engines.py`
- [x] Verify tests pass
- [x] Bump version to 0.3.12
- [ ] Refactor `disco2/logs.py`
- [ ] Refactor `disco2/widgets.py`
- [ ] Verify tests pass
- [ ] Bump version to 0.3.13

## Notes
- `screenshot.py` logic was inadvertently removed during initial refactoring but has been restored and verified.
- `pycodestyle` config updated to max-line-length = 120.
