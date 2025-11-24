# TabbedForm Widget - Proposed Extensions

## Current Analysis

### Strengths
- ✅ Clean BData pattern implementation
- ✅ Proper error handling with context tracking
- ✅ Type-safe storage with List constraint
- ✅ Comprehensive test coverage (16 tests, 100% pass)
- ✅ Unicode and special character support
- ✅ Independent tab content isolation

### Limitations Identified
1. **No tab removal** - Cannot delete tabs after creation
2. **No tab reordering** - Fixed tab order after creation
3. **No tab state management** - Cannot enable/disable tabs
4. **No tab selection API** - Cannot programmatically select tab
5. **No tab callbacks** - Cannot hook into tab change events
6. **Return type inconsistency** - `add_tab()` returns tuple, could be clearer
7. **No tab title updates** - Cannot change tab title after creation
8. **Limited tab metadata** - No way to associate custom data with tabs

---

## Proposed Extensions

### 1. Tab Removal API

```python
def remove_tab(self, index: int) -> None:
    """Remove a tab by its index.
    
    ### Arguments:
    * index: int - The index of the tab to remove.
    
    ### Raises:
    * IndexError: If index is out of range.
    """
    tabs = self._get_data(key=_Keys.TABS)
    if tabs is None or not isinstance(tabs, List):
        raise Raise.error(
            f"TabbedForm internal tabs storage is None, expected List.",
            RuntimeError,
            self._c_name,
            currentframe=currentframe(),
        )
    if index < 0 or index >= len(tabs):
        raise Raise.error(
            f"TabbedForm tab index {index} out of range.",
            IndexError,
            self._c_name,
            currentframe=currentframe(),
        )
    
    # Remove from ttk.Notebook
    self.forget(index)
    
    # Remove from BData storage
    del tabs[index]
```

**Benefits:**
- Dynamic tab management
- Resource cleanup
- Conditional UI flows

**Risks:**
- Index invalidation for existing references
- Potential memory leaks if frames not destroyed

---

### 2. Tab State Management

```python
def set_tab_state(self, index: int, state: str) -> None:
    """Set the state of a tab (normal/disabled).
    
    ### Arguments:
    * index: int - The index of the tab.
    * state: str - "normal" or "disabled".
    
    ### Raises:
    * IndexError: If index is out of range.
    * ValueError: If state is invalid.
    """
    if state not in ("normal", "disabled"):
        raise Raise.error(
            f"Invalid tab state '{state}', expected 'normal' or 'disabled'.",
            ValueError,
            self._c_name,
            currentframe=currentframe(),
        )
    
    self.tab(index, state=state)

def is_tab_enabled(self, index: int) -> bool:
    """Check if a tab is enabled.
    
    ### Arguments:
    * index: int - The index of the tab.
    
    ### Returns:
    bool - True if tab is enabled, False if disabled.
    """
    state = self.tab(index, option="state")
    return state == "normal"
```

**Benefits:**
- Conditional feature access
- Wizard-style interfaces
- Progressive disclosure patterns

**Use Cases:**
- Disable "Advanced" tab until basic info completed
- Lock tabs based on user permissions
- Sequential form workflows

---

### 3. Tab Selection API

```python
def select_tab(self, index: int) -> None:
    """Programmatically select a tab by index.
    
    ### Arguments:
    * index: int - The index of the tab to select.
    
    ### Raises:
    * IndexError: If index is out of range.
    """
    if index < 0 or index >= self.get_tab_count():
        raise Raise.error(
            f"TabbedForm tab index {index} out of range.",
            IndexError,
            self._c_name,
            currentframe=currentframe(),
        )
    self.select(index)

def get_selected_tab_index(self) -> int:
    """Get the index of the currently selected tab.
    
    ### Returns:
    int - The index of the selected tab, or -1 if no tab selected.
    """
    try:
        selected = self.index(self.select())
        return selected
    except tk.TclError:
        return -1
```

**Benefits:**
- Navigation control
- Context restoration
- Guided user flows

**Use Cases:**
- Jump to error tab after validation
- Restore last viewed tab on session restore
- Automated UI testing

---

### 4. Tab Change Callbacks

```python
class _Keys(object, metaclass=ReadOnlyClass):
    """Internal keys for TabbedForm widget storage."""
    LABEL: str = "__label__"
    ENTRY: str = "__entry__"
    TABS: str = "__tabs__"
    CALLBACKS: str = "__callbacks__"  # New

def __init__(self, parent: Union[tk.Frame, tk.Tk], *args: Any, **kwargs: Any) -> None:
    """Initialize the TabbedForm widget."""
    ttk.Notebook.__init__(self, parent, *args, **kwargs)
    
    self._set_data(key=_Keys.TABS, value=[], set_default_type=List)
    self._set_data(key=_Keys.CALLBACKS, value=[], set_default_type=List)
    
    # Bind tab change event
    self.bind("<<NotebookTabChanged>>", self._on_tab_changed)

def _on_tab_changed(self, event: Any) -> None:
    """Internal handler for tab change events."""
    callbacks = self._get_data(key=_Keys.CALLBACKS)
    if callbacks is None or not isinstance(callbacks, List):
        return
    
    current_index = self.get_selected_tab_index()
    
    for callback in callbacks:
        try:
            callback(current_index)
        except Exception as e:
            # Log error but don't crash UI
            pass

def on_tab_change(self, callback: callable) -> None:
    """Register a callback for tab change events.
    
    ### Arguments:
    * callback: callable - Function called with tab index when tab changes.
                          Signature: callback(index: int) -> None
    """
    callbacks = self._get_data(key=_Keys.CALLBACKS)
    if callbacks is None or not isinstance(callbacks, List):
        raise Raise.error(
            f"TabbedForm internal callbacks storage is None, expected List.",
            RuntimeError,
            self._c_name,
            currentframe=currentframe(),
        )
    callbacks.append(callback)
```

**Benefits:**
- Event-driven architecture
- Lazy loading of tab content
- Analytics tracking

**Use Cases:**
- Load data only when tab is viewed
- Validate previous tab before allowing switch
- Track user navigation patterns

---

### 5. Tab Title Updates

```python
def set_tab_title(self, index: int, title: str) -> None:
    """Update the title of an existing tab.
    
    ### Arguments:
    * index: int - The index of the tab.
    * title: str - The new title for the tab.
    
    ### Raises:
    * IndexError: If index is out of range.
    """
    if index < 0 or index >= self.get_tab_count():
        raise Raise.error(
            f"TabbedForm tab index {index} out of range.",
            IndexError,
            self._c_name,
            currentframe=currentframe(),
        )
    self.tab(index, text=title)

def get_tab_title(self, index: int) -> str:
    """Get the title of a specific tab.
    
    ### Arguments:
    * index: int - The index of the tab.
    
    ### Returns:
    str - The title of the tab.
    
    ### Raises:
    * IndexError: If index is out of range.
    """
    if index < 0 or index >= self.get_tab_count():
        raise Raise.error(
            f"TabbedForm tab index {index} out of range.",
            IndexError,
            self._c_name,
            currentframe=currentframe(),
        )
    return self.tab(index, option="text")
```

**Benefits:**
- Dynamic labeling
- Status indication
- Validation feedback

**Use Cases:**
- Add asterisk to modified tabs: "Settings*"
- Show validation status: "Personal Info ✓"
- Display counts: "Messages (5)"

---

### 6. Tab Metadata Storage

```python
class _Keys(object, metaclass=ReadOnlyClass):
    """Internal keys for TabbedForm widget storage."""
    LABEL: str = "__label__"
    ENTRY: str = "__entry__"
    TABS: str = "__tabs__"
    CALLBACKS: str = "__callbacks__"
    METADATA: str = "__metadata__"  # New

def __init__(self, parent: Union[tk.Frame, tk.Tk], *args: Any, **kwargs: Any) -> None:
    """Initialize the TabbedForm widget."""
    ttk.Notebook.__init__(self, parent, *args, **kwargs)
    
    self._set_data(key=_Keys.TABS, value=[], set_default_type=List)
    self._set_data(key=_Keys.CALLBACKS, value=[], set_default_type=List)
    self._set_data(key=_Keys.METADATA, value=[], set_default_type=List)

def add_tab(self, title: str, metadata: Optional[Dict[str, Any]] = None) -> Tuple[int, tk.Frame]:
    """Add a new tab with optional metadata.
    
    ### Arguments:
    * title: str - The title of the new tab.
    * metadata: Optional[Dict[str, Any]] - Custom data associated with tab.
    
    ### Returns:
    Tuple[int, tk.Frame] - (tab_index, content_frame)
    """
    frame = tk.Frame(self)
    tabs = self._get_data(key=_Keys.TABS)
    metadata_list = self._get_data(key=_Keys.METADATA)
    
    if tabs is None or not isinstance(tabs, List):
        raise Raise.error(
            f"TabbedForm internal tabs storage is None, expected List.",
            RuntimeError,
            self._c_name,
            currentframe=currentframe(),
        )
    
    idx: int = len(tabs)
    tabs.append(frame)
    metadata_list.append(metadata or {})
    self.add(frame, text=title)
    return idx, frame

def get_tab_metadata(self, index: int) -> Dict[str, Any]:
    """Get metadata associated with a tab.
    
    ### Arguments:
    * index: int - The index of the tab.
    
    ### Returns:
    Dict[str, Any] - The metadata dictionary for the tab.
    
    ### Raises:
    * IndexError: If index is out of range.
    """
    metadata_list = self._get_data(key=_Keys.METADATA)
    if metadata_list is None or not isinstance(metadata_list, List):
        raise Raise.error(
            f"TabbedForm internal metadata storage is None, expected List.",
            RuntimeError,
            self._c_name,
            currentframe=currentframe(),
        )
    if index < 0 or index >= len(metadata_list):
        raise Raise.error(
            f"TabbedForm tab index {index} out of range.",
            IndexError,
            self._c_name,
            currentframe=currentframe(),
        )
    return metadata_list[index]

def set_tab_metadata(self, index: int, key: str, value: Any) -> None:
    """Set a metadata value for a tab.
    
    ### Arguments:
    * index: int - The index of the tab.
    * key: str - The metadata key.
    * value: Any - The metadata value.
    """
    metadata = self.get_tab_metadata(index)
    metadata[key] = value
```

**Benefits:**
- Associate arbitrary data with tabs
- Context preservation
- Enhanced functionality

**Use Cases:**
- Store validation state: `{"validated": True}`
- Store API endpoints: `{"endpoint": "/api/users"}`
- Store help text: `{"help_url": "https://..."}`

---

### 7. Improved Type Hints

```python
from typing import Callable, Dict, List, Optional, Tuple, Union, Any

def add_tab(self, title: str, metadata: Optional[Dict[str, Any]] = None) -> Tuple[int, tk.Frame]:
    """Add a new tab to the notebook.
    
    ### Arguments:
    * title: str - The title of the new tab.
    * metadata: Optional[Dict[str, Any]] - Custom metadata for the tab.
    
    ### Returns:
    Tuple[int, tk.Frame] - (tab_index, content_frame)
    """
    # Implementation

def on_tab_change(self, callback: Callable[[int], None]) -> None:
    """Register a callback for tab change events.
    
    ### Arguments:
    * callback: Callable[[int], None] - Function called with tab index.
    """
    # Implementation
```

**Benefits:**
- Better IDE autocomplete
- Static type checking
- Self-documenting code

---

## Priority Recommendations

### High Priority (Immediate Value)
1. **Tab Selection API** - Essential for navigation control
2. **Tab State Management** - Common UI pattern (wizards, permissions)
3. **Tab Title Updates** - Dynamic feedback and status indication

### Medium Priority (Enhanced Functionality)
4. **Tab Change Callbacks** - Event-driven architecture support
5. **Tab Removal API** - Dynamic tab management

### Low Priority (Nice to Have)
6. **Tab Metadata Storage** - Advanced use cases
7. **Improved Type Hints** - Better developer experience

---

## Implementation Strategy

### Phase 1: Core Extensions (v1.1)
- Add tab selection API
- Add tab state management
- Add tab title update methods
- Update tests for new functionality

### Phase 2: Event System (v1.2)
- Implement callback system
- Add tab removal API
- Enhanced error handling

### Phase 3: Advanced Features (v2.0)
- Metadata storage system
- Tab reordering API
- Performance optimizations

---

## Testing Strategy

For each extension, add comprehensive tests:

```python
def test_remove_tab_valid_index(self) -> None:
    """Test removing a tab by valid index."""
    tabbed = TabbedForm(self.root)
    tabbed.add_tab("Tab 1")
    tabbed.add_tab("Tab 2")
    tabbed.add_tab("Tab 3")
    
    tabbed.remove_tab(1)
    
    self.assertEqual(tabbed.get_tab_count(), 2)
    self.assertEqual(tabbed.get_tab_titles(), ["Tab 1", "Tab 3"])

def test_set_tab_state_disabled(self) -> None:
    """Test disabling a tab."""
    tabbed = TabbedForm(self.root)
    idx, frame = tabbed.add_tab("Settings")
    
    tabbed.set_tab_state(idx, "disabled")
    
    self.assertFalse(tabbed.is_tab_enabled(idx))

def test_tab_change_callback_fired(self) -> None:
    """Test tab change callback is invoked."""
    tabbed = TabbedForm(self.root)
    tabbed.add_tab("Tab 1")
    tabbed.add_tab("Tab 2")
    
    callback_fired = []
    
    def callback(index: int) -> None:
        callback_fired.append(index)
    
    tabbed.on_tab_change(callback)
    tabbed.select_tab(1)
    
    self.assertIn(1, callback_fired)
```

---

## Backward Compatibility

All proposed extensions maintain backward compatibility:

- Existing API unchanged
- New methods are additive
- Default behaviors preserved
- Optional parameters for new features

---

## Documentation Updates Required

1. Update class docstring with new features
2. Add usage examples for each extension
3. Update TESTING.md with new test patterns
4. Create migration guide for users

---

## Conclusion

The TabbedForm widget has a solid foundation with proper BData usage and comprehensive test coverage. The proposed extensions would transform it from a basic tab container into a fully-featured tabbed interface component suitable for complex applications.

**Recommended Next Steps:**
1. Review priorities with team/users
2. Implement Phase 1 extensions (high priority)
3. Update tests and documentation
4. Validate with real-world use cases
5. Iterate based on feedback
