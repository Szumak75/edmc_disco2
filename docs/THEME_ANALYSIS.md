# EDMC Theme System Analysis

**Author:**  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>  
**Created:** 2024-11-24  
**Purpose:** Analysis of EDMC theme system and widget compatibility

---

## Problem Description

Plugin button created with `myNotebook.Button` (ttk.Button) does not update colors when user changes theme (light ↔ dark) in EDMC settings, despite calling `theme.update()` in both `plugin_app()` and `prefs_changed()`.

---

## Root Cause Analysis

### EDMC Widget Architecture

EDMC uses **mixed widget approach** due to ttk limitations:
- **tk widgets** - Direct color attributes (`foreground`, `background`, `activeforeground`)
- **ttk widgets** - Style-based theming (cannot set colors directly)

### `myNotebook.Button` Implementation

```python
# From EDMarketConnector/myNotebook.py (lines 145-149)
class Button(ttk.Button):
    def __init__(self, master: ttk.Frame | None = None, **kw):
        if sys.platform == 'win32':
            ttk.Button.__init__(self, master, style='nb.TButton', **kw)
        else:
            ttk.Button.__init__(self, master, **kw)
```

**Key fact:** `myNotebook.Button` **inherits from `ttk.Button`**, not `tk.Button`.

### Theme System Limitations

From `theme.py` analysis (lines 330-408):

```python
def _update_widget(self, widget: tk.Widget | tk.BitmapImage) -> None:
    # ...
    elif 'activeforeground' in widget.keys():
        # e.g. tk.Button, tk.Label, tk.Menu
        if 'fg' not in attribs:
            widget['foreground'] = self.current['foreground']
            widget['activeforeground'] = self.current['activeforeground']
    # ...
```

**Critical limitation:** 
- `theme.update()` checks for `'activeforeground'` attribute
- **ttk widgets DON'T have this attribute** - they use style system
- Therefore, `theme.update()` **silently ignores ttk widgets**

---

## Widget Compatibility Matrix

| Widget Type | Theme Support | Dynamic Updates | Recommended |
|-------------|--------------|-----------------|-------------|
| `tk.Button` | ✅ Full | ✅ Yes | **YES** |
| `tk.Label` | ✅ Full | ✅ Yes | **YES** |
| `ttk.Button` | ❌ None | ❌ No | NO |
| `ttk.Label` | ⚠️ Partial | ⚠️ Limited | NO |
| `nb.Button` (ttk.Button) | ❌ None | ❌ No | NO |
| `nb.Label` (tk.Label) | ✅ Full | ✅ Yes | **YES** |
| `nb.ColoredButton` (deprecated) | ✅ Full | ✅ Yes | Use `tk.Button` |

---

## Solution

### Recommended Approach

**Use `tk.Button` instead of `nb.Button`:**

```python
# ❌ WRONG - ttk widget, theme won't work
app_button = nb.Button(parent, text=app.plugin_name, command=btn_clicked)

# ✅ CORRECT - tk widget, theme works
app_button = tk.Button(parent, text=app.plugin_name, command=btn_clicked)
```

### Complete Implementation

```python
# Global variable
app_button: Optional[tk.Button] = None

def plugin_app(parent: nb.Frame) -> tk.Button:
    """Create plugin UI button with theme support."""
    global app_button
    
    # Use tk.Button for theme compatibility
    button = tk.Button(parent, text=app.plugin_name, command=btn_clicked)
    CreateToolTip(button, f"{app.plugin_name} plugin")
    theme.update(button)  # Register and apply initial theme
    app_button = button
    return app_button

def prefs_changed(cmdr: str, is_beta: bool) -> None:
    """Save settings and refresh theme."""
    global app_button
    
    # Save settings
    config.set("MyPluginSetting", disco_settings.my_settings.get())
    
    # Refresh theme when changed
    if app_button:
        theme.update(app_button)
```

---

## Technical Details

### Why ttk Widgets Don't Work

1. **ttk uses style system:**
   ```python
   # ttk.Button doesn't have these attributes:
   widget['foreground']  # ❌ Doesn't exist
   widget['activeforeground']  # ❌ Doesn't exist
   
   # ttk uses styles instead:
   style = ttk.Style()
   style.configure('TButton', foreground='red')
   ```

2. **theme.update() expects tk attributes:**
   ```python
   # From theme.py - checks for 'activeforeground'
   if 'activeforeground' in widget.keys():
       widget['foreground'] = self.current['foreground']
       widget['activeforeground'] = self.current['activeforeground']
   ```

3. **ttk widgets fail the check silently:**
   - No `'activeforeground'` → condition False
   - Widget skipped, no error raised
   - Colors never updated

### EDMC Design Philosophy

From `theme.py` docstring:
> "Because of various ttk limitations this app is an unholy mix of Tk and ttk widgets.
> So can't use ttk's theme support. So have to change colors manually."

**Conclusion:** EDMC intentionally uses tk widgets for themeable UI elements.

---

## Best Practices for Plugin Developers

### DO ✅

- Use `tk.Button`, `tk.Label` for themeable widgets
- Use `nb.Label` (wraps `tk.Label` with fixes)
- Call `theme.update(widget)` in `plugin_app()`
- Call `theme.update(widget)` in `prefs_changed()`
- Store widget references in global variables

### DON'T ❌

- Don't use `ttk.Button`, `ttk.Label` expecting theme support
- Don't use `nb.Button` (it's `ttk.Button`)
- Don't set colors manually (except for special highlighting)
- Don't assume ttk widgets will theme automatically

### Widget Selection Guide

**For buttons:**
```python
# Main window buttons
button = tk.Button(parent, text="...", command=...)

# Settings dialog buttons  
button = tk.Button(parent, text="...")
```

**For labels:**
```python
# Use nb.Label (includes platform fixes)
label = nb.Label(parent, text="...")

# Or tk.Label directly
label = tk.Label(parent, text="...")
```

**For entries:**
```python
# Use nb.EntryMenu (includes context menu)
entry = nb.EntryMenu(parent, textvariable=...)
```

**For frames:**
```python
# Use nb.Frame (includes platform fixes)
frame = nb.Frame(parent)
```

---

## References

- **Source:** `EDMarketConnector/theme.py` - Theme system implementation
- **Source:** `EDMarketConnector/myNotebook.py` - Custom widget wrappers
- **Documentation:** [EDMC PLUGINS.md](https://github.com/EDCD/EDMarketConnector/blob/main/PLUGINS.md)

---

## Changelog

### 2024-11-24
- Initial analysis
- Identified ttk.Button incompatibility with theme system
- Documented solution: use tk.Button instead
- Created widget compatibility matrix

---

**Document Version:** 1.0  
**Last Updated:** 2024-11-24  
**Maintained By:** Jacek 'Szumak' Kotlarski
