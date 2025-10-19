# TODO - EDMC-Disco2 Plugin

**Author:**  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>  
**Created:** 2025-10-19  
**Updated:** 2025-10-19  
**Purpose:** Development roadmap and feature requests

---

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

**If you need API changes:**
1. Document requirement in [External Library Requests](#external-library-requests) section below
2. Submit feature request to library maintainer
3. Wait for upstream changes and repository sync
4. **Never modify local copies directly**

---

## Legend

- 🔴 **Critical** - High priority, blocking issues
- 🟡 **Important** - Should be done soon
- 🟢 **Nice to have** - Future enhancements
- ✅ **Done** - Completed tasks
- 🔄 **In Progress** - Currently working on
- ⏸️ **On Hold** - Waiting for dependencies

---

## Current Sprint

### 🔄 In Progress

*No items currently in progress*

---

## Backlog

### 🔴 Critical

*No critical items*

### 🟡 Important

*No important items*

### 🟢 Nice to Have

*No nice-to-have items*

---

## Feature Requests

### Plugin Features

*Add feature requests here*

---

## External Library Requests

### ⚠️ JskToolBox API Extensions

**IMPORTANT:** Never modify `disco2/jsktoolbox/` directly - changes will be overwritten!

Document API modification requests here before submitting to library maintainer.

**Template for new requests:**

```markdown
#### [Feature Name]

**Date:** YYYY-MM-DD  
**Requested by:** Name  
**Priority:** 🔴 Critical / 🟡 Important / 🟢 Nice to have

**Current limitation:**
Describe what's missing or problematic in current API

**Proposed solution:**
Describe desired API change or new feature

**Use case:**
Why is this needed? What problem does it solve?

**Workaround:**
Current workaround being used (if any)

**Example usage:**
\`\`\`python
# Desired API usage
from disco2.jsktoolbox.module import NewFeature

result = NewFeature.do_something()
\`\`\`

**Status:** 
- [ ] Documented in TODO.md
- [ ] Submitted to library maintainer
- [ ] Accepted upstream
- [ ] Merged in library
- [ ] Synced to plugin
```

#### Example Requests

*No API extension requests at this time*

---

### Pony ORM Extensions

**IMPORTANT:** Never modify `disco2/pony312/` directly - changes will be overwritten!

*No Pony ORM extension requests at this time*

---

## Completed

### ✅ Version 0.1.0 (2025-10-19)

- [x] Initial project setup
- [x] Basic plugin structure
- [x] Logging system integration
- [x] Journal dispatcher
- [x] Comprehensive documentation
  - [x] DEPENDENCIES.md - Complete dependency reference
  - [x] PLUGIN_API.md - EDMC plugin API reference
  - [x] EXAMPLES.md - Practical code examples
  - [x] docs/README.md - Documentation index
  - [x] Main README.md - Project overview
- [x] External library warnings documented
- [x] Unit tests updated and passing
  - [x] test_engines.py - 13 tests covering App, Disco2, EdJournalDispatcher
  - [x] Test coverage: ~92% for disco2/engines.py
  - [x] Integration tests for full lifecycle
- [x] Bug fixes
  - [x] Fixed BData type constraint issue in App.commit()
  - [x] Fixed plugin_dir property to return Optional[str]
  - [x] Fixed plugin_start3() to initialize app if None

---

## Known Issues

### Plugin Issues

*No known issues*

### External Library Issues

#### JskToolBox

*No known issues*

#### Pony ORM

*No known issues*

---

## Documentation Updates

### Needed

*No documentation updates needed*

### Planned

*No documentation updates planned*

---

## Testing

### Unit Tests

- [x] Test App class (initialization, properties, lifecycle)
- [x] Test Disco2 class (initialization, journal dispatcher)
- [x] Test EdJournalDispatcher class (queue, processing)
- [x] Integration tests (full lifecycle)
- [ ] Test background workers with mocked queue
- [ ] Test error handling and edge cases

### Integration Tests

- [x] Test with temporary directories
- [x] Test App → Disco2 → Dispatcher flow
- [ ] Test with live game data (manual)
- [ ] Test shutdown/cleanup (covered in unit tests)

### Performance Tests

- [ ] Test with large journal files
- [ ] Test memory usage
- [ ] Test thread safety

---

## Notes

### Development Environment

- Python 3.11+
- Poetry for dependency management
- pytest for testing
- black for code formatting
- mypy for type checking

### External Libraries Status

**disco2/jsktoolbox/** - Local copy, READ ONLY
- Source: External repository
- Sync: One-way (repo → plugin)
- Version: *Track sync version*
- Last sync: *Track sync date*
- Changes: **NEVER MODIFY DIRECTLY**
- API Requests: Document in TODO.md section above

**disco2/pony312/** - Local copy, READ ONLY
- Source: Pony ORM repository
- Sync: One-way (repo → plugin)
- Version: *Track sync version*
- Last sync: *Track sync date*
- Changes: **NEVER MODIFY DIRECTLY**
- API Requests: Document in TODO.md section above

---

## Future Considerations

### Architecture

*Future architectural considerations*

### Performance

*Performance optimization ideas*

### Features

*Long-term feature ideas*

---

**Last Updated:** 2025-10-19  
**Maintained by:** Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
