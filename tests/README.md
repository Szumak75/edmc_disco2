# EDMC-Disco2 Tests

**Author:**  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
**Created:** 2025-10-19
**Purpose:** Test suite documentation

---

## Overview

This directory contains unit tests for the EDMC-Disco2 plugin. Tests are written using `pytest` and `unittest`.

---

## Test Files

### test_core_integration.py

Tests for core application and dispatcher components.

**Test Classes:**

- **`TestApp`** - Tests for App class
  - Initialization
  - Properties (plugin_dir, debug)
  - Lifecycle (commit, start, stop)
  - Logging server creation

- **`TestDisco2`** - Tests for Disco2 class
  - Initialization with logging server
  - Journal dispatcher functionality
  - Multiple entry handling

- **`TestDispatcher`** - Tests for Dispatcher and InputDispatcher
  - Initialization
  - Queue operations
  - Message routing
  - Run loop

- **`TestIntegration`** - Integration tests
  - Full plugin lifecycle
  - Complete workflow tests

---

## Running Tests

### Run All Tests

```bash
poetry run pytest
```

### Run With Coverage

```bash
poetry run pytest --cov=disco2 --cov-report=term-missing
```

### Run Specific Test File

```bash
poetry run pytest tests/test_engines.py
```

### Run Specific Test Class

```bash
poetry run pytest tests/test_engines.py::TestApp
```

### Run Specific Test Method

```bash
poetry run pytest tests/test_engines.py::TestApp::test_app_initialization
```

### Run With Verbose Output

```bash
poetry run pytest -v
```

### Run With Short Traceback

```bash
poetry run pytest --tb=short
```

---

## Test Coverage

Current coverage focuses on:

- ✅ App class initialization and lifecycle
- ✅ Disco2 class initialization
- ✅ Dispatcher and message queue operations
- ✅ Integration between components
- ⚠️  External libraries (jsktoolbox, pony) not covered - READ ONLY

**Note:** External libraries (`disco2/jsktoolbox/` and `disco2/pony312/`) are not tested as they are READ ONLY copies from external repositories.

---

## Writing New Tests

### Test Structure

```python
# tests/test_example.py
import unittest
import tempfile
import shutil
from pathlib import Path

from disco2.core import App
from disco2.comm.dispatcher import Dispatcher

class TestExample(unittest.TestCase):
    """Tests for Example class."""

    def setUp(self) -> None:
        """Set up test fixtures."""
        # Create temporary directory
        self.temp_dir = tempfile.mkdtemp()
        
        # Setup test data
        pass

    def tearDown(self) -> None:
        """Clean up test fixtures."""
        # Remove temporary directory
        if hasattr(self, 'temp_dir') and Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)

    def test_example_functionality(self) -> None:
        """Test specific functionality."""
        # Arrange
        # ... setup code
        
        # Act
        # ... call code under test
        
        # Assert
        self.assertEqual(result, expected)
```

### Best Practices

1. **Use descriptive test names** - `test_app_creates_logging_server_on_commit`
2. **One assertion per test** - Focus on single functionality
3. **Use setUp/tearDown** - Clean fixtures before/after each test
4. **Test edge cases** - Not just happy paths
5. **Mock external dependencies** - Isolate unit under test
6. **Use temporary directories** - Don't pollute filesystem

### Test Fixtures

```python
def setUp(self) -> None:
    """Set up test fixtures."""
    # Create temporary directory for plugin
    self.temp_dir = tempfile.mkdtemp()
    self.plugin_dir = str(Path(self.temp_dir) / "test_plugin")
    Path(self.plugin_dir).mkdir(exist_ok=True)
    
    # Initialize app
    self.app = App()
    self.app.plugin_dir = self.plugin_dir
    self.app.commit()
    self.app.start()
```

### Testing Async Code

```python
from unittest.mock import patch, PropertyMock

def test_dispatcher_run_loop(self) -> None:
    """Test dispatcher run loop."""
    dispatcher = Dispatcher(app=self.app)
    
    # Add test entry
    dispatcher.journal_dispatcher("TestCmdr", {"event": "Test"})
    
    # Mock stopped property to control loop
    with patch.object(type(dispatcher), "stopped", new_callable=PropertyMock) as mock_stopped:
        # First False (run once), then True (stop)
        mock_stopped.side_effect = [False, True]
        
        # Run the input worker loop
        dispatcher.input_dispatcher._run()
```

---

## Continuous Integration

Tests should be run:

1. **Before every commit** - `poetry run pytest`
2. **In CI/CD pipeline** - Automated on push
3. **Before releases** - Full test suite + coverage

---

## Test Coverage Goals

- **Target:** 80% coverage for non-external code
- **Current:** Coverage is reported by the configured pytest coverage command
- **Excluded:** `disco2/jsktoolbox/` and `disco2/pony312/` (external libraries)

---

## Troubleshooting

### Tests Failing After Changes

1. Check if API changed - update tests accordingly
2. Verify fixtures are properly cleaned up
3. Check for race conditions in async tests
4. Ensure temporary directories are used

### Coverage Not Showing

```bash
# Install coverage plugin
poetry add --group dev pytest-cov

# Run with coverage
poetry run pytest --cov=disco2
```

### Import Errors

```bash
# Ensure project is in PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Or use pytest.ini / pyproject.toml configuration
```

---

## Additional Resources

- [pytest Documentation](https://docs.pytest.org/)
- [unittest Documentation](https://docs.python.org/3/library/unittest.html)
- [Project Documentation](../docs/README.md)

---

**Last Updated:** 2025-10-19  
**Maintained by:** Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
