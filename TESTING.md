# Testing Summary - EDMC-Disco2

**Last Updated:** 2026-02-15  
**Test Framework:** pytest + unittest  
**Coverage Tool:** pytest-cov

---

## Temporary Logging

Tests that create an `App` instance use a shared helper to create the temporary
`logs` directory and log file before starting the logging server. Test teardown
flushes and joins the logging server before removing the `/tmp` test directory.

---

## ✅ Test Status

### Current Test Suite

- **Total Tests:** 139 (includes jsktoolbox tests)
- **Project Tests:** 141 (disco2 specific)
- **Passing:** 100%
- **Code Coverage:** 
  - **Project modules:** ~60-90% (varies by module)
  - **comm/messages:** 75%
  - **models:** 90%
  - **widgets:** 91%
  - **modules/status:** 91%

### Test Files

1. **tests/test_comm_messages.py** - Communication message tests (10 tests)
   - TestDiscoMessage
   - TestDbQueryMessage
   - TestDbResponseMessage
   - TestScreenshotProcessingMessage

2. **tests/test_core_integration.py** - Core integration tests (13 tests)
   - Core application lifecycle
   - Component integration

3. **tests/test_models.py** - Database models tests (13 tests)
   - Pony ORM entity tests
   - Model relationships

4. **tests/test_modules.py** - Module processor tests (12 tests)
   - Screenshot processor
   - Star system processor
   - Status handling

5. **tests/test_rotating_label.py** - RotatingLabel widget (42 tests)
   - UI component behavior

6. **tests/test_tabbed_form.py** - TabbedForm widget (42 tests)
   - Tabbed UI component

7. **tests/test_widgets.py** - General widgets (14 tests)
   - Custom UI widgets

---

## 📊 Coverage Report

```
Key Project Modules Coverage:

disco2/comm/messages.py                  75%   - Message infrastructure
disco2/models.py                         90%   - Database models
disco2/widgets.py                        91%   - UI widgets
disco2/modules/status.py                 91%   - Status module
disco2/comm/dispatcher.py                81%   - Message dispatcher
disco2/data.py                           71%   - Data models
disco2/modules/starsystem.py             70%   - Star system processor
disco2/core.py                           64%   - Core application
disco2/comm/mixins.py                    62%   - Communication mixins
disco2/modules/screenshot.py             51%   - Screenshot processor

Lower Coverage (needs improvement):
disco2/comm/db_processor.py              28%   - Database processor
disco2/dialogs.py                        28%   - Application dialogs
disco2/config_panels.py                   0%   - Configuration panels (GUI)
disco2/comm/widgets.py                    0%   - Tkinter mixins (GUI)
disco2/logs.py                            0%   - Logging utilities
```

**Note:** 
- External libraries (`disco2/jsktoolbox/` and `disco2/pony312/`) are excluded from coverage as they are READ ONLY copies
- GUI components (config_panels, dialogs, comm/widgets) have 0-28% coverage due to tkinter testing complexity
- Focus on testing business logic and message-driven architecture

---

## 🎯 Test Coverage

### ✅ Well Covered (>70%)

- Message infrastructure (DiscoMessage hierarchy)
- Database models (Pony ORM entities)
- UI widgets (TabbedForm, RotatingLabel, custom widgets)
- Status module
- Message dispatcher and routing
- Data models
- Core application lifecycle

### ⚠️ Partially Covered (30-70%)

- Star system processor
- Core application advanced features
- Communication mixins
- Screenshot processor

### ❌ Needs Improvement (<30%)

- Database processor (complex Pony ORM operations)
- Application dialogs (GUI testing complexity)
- Configuration panels (GUI testing complexity)
- Tkinter communication mixins (async GUI testing)
- Logging utilities

### 🚫 Not Covered (Intentional)

- UI components requiring full tkinter environment
- Live EDMC integration (requires EDMC runtime)
- External libraries (READ ONLY - not testable)

---

## 🚀 Running Tests

```bash
# Run all tests
poetry run pytest

# Run with verbose output
poetry run pytest -v

# Run with coverage
poetry run pytest --cov=disco2 --cov-report=term-missing

# Run specific test file
poetry run pytest tests/test_engines.py

# Run specific test class
poetry run pytest tests/test_engines.py::TestApp

# Run specific test
poetry run pytest tests/test_engines.py::TestApp::test_app_initialization
```

---

## 📝 Test Examples

### Testing Message Classes

```python
def test_screenshot_message_initialization(self):
    """Test ScreenshotProcessingMessage creation."""
    msg = ScreenshotProcessingMessage(
        timestamp="2026-02-15T12:00:00Z",
        filename="test.bmp",
        width=1920,
        height=1080,
        system="Sol",
        body="Earth",
        cmdr="Test Commander"
    )
    
    self.assertEqual(msg.filename, "test.bmp")
    self.assertEqual(msg.system, "Sol")
    self.assertIsInstance(msg, DiscoMessage)
```

### Testing Database Models

```python
@db_session
def test_star_system_creation(self):
    """Test creating a StarSystem entity."""
    system = StarSystem(
        name="Sol",
        address=10477373803,
        x=0.0,
        y=0.0,
        z=0.0
    )
    commit()
    
    found = StarSystem.get(name="Sol")
    self.assertIsNotNone(found)
    self.assertEqual(found.address, 10477373803)
```

### Testing Processors

```python
def test_screenshot_processor_message_handling(self):
    """Test ScreenshotProcessor processes messages."""
    processor = ScreenshotProcessor(app=self.app, queue=self.queue)
    
    msg = ScreenshotProcessingMessage(
        timestamp="2026-02-15T12:00:00Z",
        filename="test.bmp",
        width=1920,
        height=1080,
        system="Sol",
        body="Earth",
        cmdr="Test"
    )
    
    # Test message processing
    processor.process_message(msg)
```

---

## 🔧 Bug Fixes During Testing

### Fixed Issues

1. **BData Type Constraint Error**
   - **Issue:** Attempted to overwrite type from `Optional[LoggingServer]` to `LoggingServer`
   - **Fix:** Removed `set_default_type` parameter in `commit()` method
   - **File:** `disco2/engines.py:106`

2. **plugin_dir Returns Empty String**
   - **Issue:** Property returned `""` instead of `None` when not set
   - **Fix:** Changed return type to `Optional[str]` and removed empty string conversion
   - **File:** `disco2/engines.py:237`

3. **App Global Variable None in Tests**
   - **Issue:** Tests set `load.app = None` but `plugin_start3()` expected initialized app
   - **Fix:** Added initialization check in `plugin_start3()`
   - **File:** `load.py:82`

---

## 📋 Test Checklist

### Before Commit

- [x] All tests passing
- [x] Coverage > 80% for new code
- [x] No warnings or errors
- [x] Code formatted with black
- [x] Type hints added

### Before Release

- [x] All unit tests passing
- [x] Integration tests passing
- [ ] Manual testing in EDMC
- [ ] Performance tests
- [ ] Documentation updated

---

## 🎓 Test Best Practices

1. **Use temporary directories** - Don't pollute filesystem
2. **Clean up in tearDown** - Always remove test artifacts
3. **One assertion per test** - Focus on single functionality
4. **Descriptive names** - `test_app_creates_logging_server_on_commit`
5. **Mock external dependencies** - Isolate unit under test
6. **Test edge cases** - Not just happy paths

---

## 📚 Additional Resources

- [tests/README.md](tests/README.md) - Complete test documentation
- [pytest Documentation](https://docs.pytest.org/)
- [unittest Documentation](https://docs.python.org/3/library/unittest.html)

---

**Maintained by:** Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
