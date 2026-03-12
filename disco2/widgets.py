# -*- coding: utf-8 -*-
"""
widgets.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-11-24

Purpose: Custom Tkinter widgets for Disco2 plugin UI.

Provides specialized widgets including labeled entry fields (LabeledEntry),
tabbed form containers (TabbedForm), rotating status labels (RotatingLabel),
multi-row rotating labels (RotatingMultiLabel) for displaying dynamic text
with per-row styling, and a modal notes editor dialog (NotesEditorDialog).
All widgets integrate with EDMC's theme system for consistent appearance.
"""

# #[MODULES]###################################################################
from inspect import currentframe
import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk
from typing import Callable, Dict, List, Optional, Tuple, Union, Any

from disco2.jsktoolbox.raisetool import Raise

# Optional EDMC imports (not available during testing)
try:
    import myNotebook as nb
    from theme import theme
except ImportError:
    # Mock for testing environment
    nb = None  # type: ignore
    theme = None  # type: ignore

from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.tktool import TkBase
from disco2.jsktoolbox.tktool import Pack
from disco2.jsktoolbox.attribtool import ReadOnlyClass


# #[CLASSES]###################################################################
class _Keys(object, metaclass=ReadOnlyClass):
    """Internal keys for widget storage."""

    LABEL: str = "__label__"
    ENTRY: str = "__entry__"
    TABS: str = "__tabs__"
    CALLBACKS: str = "__callbacks__"
    METADATA: str = "__metadata__"
    HISTORY: str = "__history__"
    CAPACITY: str = "__capacity__"
    DIRECTION: str = "__direction__"
    DISPLAY_LABEL: str = "__display_label__"
    STRING_VAR: str = "__string_var__"
    ROW_LABELS: str = "__row_labels__"


class LabeledEntry(tk.Frame, TkBase, BData):
    """A labeled entry widget combining a label and an entry field.

    This widget demonstrates proper use of the BData mixin pattern for
    type-safe widget storage. The class uses ReadOnlyClass keys for
    internal widget references, providing immutable key definitions
    following JskToolBox best practices.

    ### Architecture:
    * Inherits from tk.Frame, TkBase, and BData
    * Uses _Keys with ReadOnlyClass metaclass for immutable key definitions
    * Stores widgets in BData with type constraints via set_default_type
    * Provides property-based access to internal widgets

    ### BData Pattern:
    Widget instances are stored using _set_data() with type registration:
    ```python
    self._set_data(key=_Keys.LABEL, value=label, set_default_type=tk.Label)
    ```

    Property accessors retrieve widgets without re-registering types:
    ```python
    @property
    def label(self) -> tk.Label:
        return self._get_data(key=_Keys.LABEL)  # type: ignore
    ```

    ### Usage Example:
    ```python
    widget = LabeledEntry(parent, label_text="Username:", entry_width=25)
    widget.set("john_doe")
    value = widget.get()  # Returns: "john_doe"

    # Direct widget access via properties
    widget.label.config(fg="blue")
    widget.entry.config(state="disabled")
    ```
    """

    # #[CONSTRUCTOR]#######################################################################
    def __init__(
        self,
        parent: Union[tk.Frame, tk.Tk],
        label_text: str,
        entry_width: int = 20,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize the LabeledEntry widget.

        Creates a composite widget containing a label and an entry field,
        properly laid out and stored in BData for type-safe access.

        ### Arguments:
        * parent: Union[tk.Frame, tk.Tk] - The parent widget.
        * label_text: str - The text for the label.
        * entry_width: int - The width of the entry field (default is 20).
        * args, **kwargs: Additional arguments passed to tk.Frame.
        """
        # Initialize Frame first
        tk.Frame.__init__(self, parent, *args, **kwargs)

        # Create label widget and store in BData
        label = tk.Label(self, text=label_text)
        self._set_data(key=_Keys.LABEL, value=label, set_default_type=tk.Label)

        # Create entry widget and store in BData
        entry = tk.Entry(self, width=entry_width)
        self._set_data(key=_Keys.ENTRY, value=entry, set_default_type=tk.Entry)

        # Layout widgets
        label.pack(side=Pack.Side.LEFT, padx=(0, 5))
        entry.pack(side=Pack.Side.LEFT)

    # #[PUBLIC METHODS]####################################################################
    def get(self) -> str:
        """Get the current text from the entry field.

        ### Returns:
        str - The text in the entry field.
        """
        return self.entry.get()

    def set(self, text: str) -> None:
        """Set the text of the entry field.

        ### Arguments:
        * text: str - The text to set in the entry field.
        """
        self.entry.delete(0, tk.END)
        self.entry.insert(0, text)

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def entry(self) -> tk.Entry:
        """Return the entry widget.

        ### Returns:
        tk.Entry - The entry widget instance.
        """
        value: Optional[tk.Entry] = self._get_data(key=_Keys.ENTRY)
        if value is None:
            raise Raise.error(
                "Internal 'entry' widget is unexpectedly None.",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return value

    @property
    def label(self) -> tk.Label:
        """Return the label widget.

        ### Returns:
        tk.Label - The label widget instance.
        """
        value: Optional[tk.Label] = self._get_data(key=_Keys.LABEL)
        if value is None:
            raise Raise.error(
                "Internal 'label' widget is unexpectedly None.",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return value


class TabbedForm(ttk.Notebook, TkBase, BData):
    """A tabbed form widget using ttk.Notebook for multi-page interfaces.

    This widget provides a tabbed interface for organizing multiple sections
    of a form within a single container. Each tab contains an independent
    tk.Frame for placing widgets. The class demonstrates proper BData usage
    for maintaining type-safe storage of tab references.

    ### Architecture:
    * Inherits from ttk.Notebook, TkBase, and BData
    * Uses BData to store list of tab frames with type constraint
    * Provides comprehensive API for tab management
    * Supports Unicode and special characters in tab titles
    * Independent tab content frames with isolated widget hierarchies

    ### BData Pattern:
    Tab frames are stored in a List using BData with type registration:
    ```python
    self._set_data(key=_Keys.TABS, value=[], set_default_type=List)
    tabs = self._get_data(key=_Keys.TABS)
    tabs.append(frame)
    ```

    The List type constraint ensures type safety while allowing dynamic
    tab additions. Each tab frame is a tk.Frame instance stored at its
    index position in the list.

    ### Error Handling:
    * IndexError raised for invalid tab indices (negative or >= count)
    * RuntimeError raised if internal BData storage is corrupted
    * All errors use Raise.error() with proper context tracking

    ### Usage Example:
    ```python
    # Create tabbed interface
    tabbed_form = TabbedForm(parent)

    # Method 1: Add tabs with auto-created frames
    idx1, frame1 = tabbed_form.add_tab("Personal Info")
    idx2, frame2 = tabbed_form.add_tab("Settings")

    # Populate tab 1
    tk.Label(frame1, text="Name:").pack()
    tk.Entry(frame1).pack()

    # Populate tab 2
    tk.Checkbutton(frame2, text="Enable feature").pack()
    tk.Button(frame2, text="Apply").pack()

    # Method 2: Add tab with pre-configured frame
    custom_frame = tk.Frame(tabbed_form)
    tk.Label(custom_frame, text="Pre-built content").pack()
    tk.Button(custom_frame, text="Action").pack()
    idx3, frame3 = tabbed_form.add_tab("Custom", frame=custom_frame)

    # Query tab information
    count = tabbed_form.get_tab_count()  # Returns: 3
    titles = tabbed_form.get_tab_titles()  # Returns: ["Personal Info", "Settings", "Custom"]

    # Access tab by index
    settings_frame = tabbed_form.get_tab_frame(idx2)
    ```

    ### Thread Safety:
    Not thread-safe. All operations should be performed from the main
    Tkinter thread. Use TkBase._f_name and _c_name for debugging.
    """

    # #[CONSTRUCTOR]#######################################################################
    def __init__(
        self, parent: Union[tk.Frame, tk.Tk, tk.Misc], *args: Any, **kwargs: Any
    ) -> None:
        """Initialize the TabbedForm widget.

        Creates a ttk.Notebook for organizing tabs.

        ### Arguments:
        * parent: Union[tk.Frame, tk.Tk] - The parent widget.
        * args, **kwargs: Additional arguments passed to ttk.Notebook.
        """
        # Initialize Notebook first
        ttk.Notebook.__init__(self, parent, *args, **kwargs)

        self._set_data(key=_Keys.TABS, value=[], set_default_type=List)
        self._set_data(key=_Keys.CALLBACKS, value=[], set_default_type=List)
        self._set_data(key=_Keys.METADATA, value=[], set_default_type=List)

        # Bind tab change event
        self.bind("<<NotebookTabChanged>>", self._on_tab_changed)

    # #[PUBLIC METHODS]####################################################################
    def add_tab(
        self,
        title: str,
        metadata: Optional[Dict[str, Any]] = None,
        frame: Optional[Union[tk.Frame, ttk.Frame]] = None,
    ) -> Tuple[int, Union[tk.Frame, ttk.Frame]]:
        """Add a new tab to the notebook.

        ### Arguments:
        * title: str - The title of the new tab.
        * metadata: Optional[Dict[str, Any]] - Custom metadata for the tab. Defaults to None (empty dict).
        * frame: Optional[Union[tk.Frame, ttk.Frame]] - Existing frame to use as tab content.
          If None, creates new frame. Defaults to None.

        ### Returns:
        Tuple[int, Union[tk.Frame, ttk.Frame]] - (tab_index, content_frame)

        ### Raises:
        * RuntimeError: If internal tabs or metadata storage is corrupted.

        ### Usage:
        ```python
        # Create tab with new frame (default behavior)
        idx1, frame1 = tabbed_form.add_tab("Settings")

        # Create tab with existing pre-configured frame
        custom_frame = tk.Frame(tabbed_form)
        tk.Label(custom_frame, text="Pre-configured content").pack()
        idx2, frame2 = tabbed_form.add_tab("Custom", frame=custom_frame)

        # Create tab with nb.Frame (themed ttk.Frame)
        nb_frame = nb.Frame(tabbed_form)
        nb.Label(nb_frame, text="Themed content").pack()
        idx3, frame3 = tabbed_form.add_tab("Themed", frame=nb_frame)
        ```
        """
        # Use provided frame or create new one
        if frame is None:
            frame = tk.Frame(self)

        tabs = self._get_data(key=_Keys.TABS)
        metadata_list = self._get_data(key=_Keys.METADATA)
        if tabs is None:
            raise Raise.error(
                f"TabbedForm internal tabs storage is None, expected List.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        if metadata_list is None:
            raise Raise.error(
                f"TabbedForm internal metadata storage is None, expected List.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        idx: int = len(tabs)
        tabs.append(frame)
        metadata_list.append(metadata or {})
        self.add(frame, text=title)
        return idx, frame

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

    def get_tab_count(self) -> int:
        """Get the number of tabs in the notebook.

        ### Returns:
        int - The number of tabs.
        """
        tabs = self._get_data(key=_Keys.TABS)
        if tabs is None:
            raise Raise.error(
                f"TabbedForm internal tabs storage is None, expected List.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return len(tabs)

    def get_tab_frame(self, index: int) -> tk.Frame:
        """Retrieve the content frame of a tab by its index.

        ### Arguments:
        * index: int - The index of the tab.

        ### Returns:
        tk.Frame - The content frame of the specified tab.
        """
        tabs = self._get_data(key=_Keys.TABS)
        if tabs is None:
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
        return tabs[index]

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
        if metadata_list is None:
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

    def get_tab_titles(self) -> List[str]:
        """Get the titles of all tabs in the notebook.

        ### Returns:
        List[str] - The list of tab titles.
        """
        titles: List[str] = []
        for idx in range(self.get_tab_count()):
            titles.append(self.tab(idx, option="text"))
        return titles

    def is_tab_enabled(self, index: int) -> bool:
        """Check if a tab is enabled.

        ### Arguments:
        * index: int - The index of the tab.

        ### Returns:
        bool - True if tab is enabled, False if disabled.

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
        state = self.tab(index, option="state")
        return state == "normal"

    def on_tab_change(self, callback: Callable[[int], None]) -> None:
        """Register a callback for tab change events.

        ### Arguments:
        * callback: Callable[[int], None] - Function called with tab index when tab changes.
        """
        callbacks = self._get_data(key=_Keys.CALLBACKS)
        if callbacks is None:
            raise Raise.error(
                f"TabbedForm internal callbacks storage is None, expected List.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        callbacks.append(callback)

    def remove_tab(self, index: int) -> None:
        """Remove a tab by its index.

        ### Arguments:
        * index: int - The index of the tab to remove.

        ### Raises:
        * IndexError: If index is out of range.
        """
        tabs = self._get_data(key=_Keys.TABS)
        metadata_list = self._get_data(key=_Keys.METADATA)
        if tabs is None:
            raise Raise.error(
                f"TabbedForm internal tabs storage is None, expected List.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        if metadata_list is None:
            raise Raise.error(
                f"TabbedForm internal metadata storage is None, expected List.",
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
        del metadata_list[index]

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

    def set_tab_metadata(self, index: int, key: str, value: Any) -> None:
        """Set a metadata value for a tab.

        ### Arguments:
        * index: int - The index of the tab.
        * key: str - The metadata key.
        * value: Any - The metadata value.

        ### Raises:
        * IndexError: If index is out of range.
        """
        metadata = self.get_tab_metadata(index)
        metadata[key] = value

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
        if index < 0 or index >= self.get_tab_count():
            raise Raise.error(
                f"TabbedForm tab index {index} out of range.",
                IndexError,
                self._c_name,
                currentframe=currentframe(),
            )
        self.tab(index, state=state)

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

    # #[PROTECTED METHODS]#################################################################
    def _on_tab_changed(self, event: Any) -> None:
        """Internal handler for tab change events.

        ### Arguments:
        * event: Any - The Tkinter event object.
        """
        callbacks = self._get_data(key=_Keys.CALLBACKS)
        if callbacks is None:
            return

        current_index = self.get_selected_tab_index()

        for callback in callbacks:
            try:
                callback(current_index)
            except Exception:
                # Log error but don't crash UI
                pass


class RotatingLabel(tk.Frame, TkBase, BData):
    """A label widget that displays rotating string history with configurable direction.

    This widget maintains a history of strings and displays them in a Label,
    with new strings causing the display to rotate according to the configured
    direction. Supports both direct string assignment and tk.StringVar binding.

    ### Architecture:
    * Inherits from tk.Frame, TkBase, and BData
    * Uses BData for type-safe storage of history, capacity, and display state
    * Supports FIFO (newest first) and LIFO (oldest first) rotation modes
    * Dynamic capacity adjustment with automatic history trimming
    * tk.StringVar integration for reactive updates

    ### BData Pattern:
    Internal state stored using BData with type constraints:
    ```python
    self._set_data(key=_Keys.HISTORY, value=[], set_default_type=List)
    self._set_data(key=_Keys.CAPACITY, value=capacity, set_default_type=int)
    self._set_data(key=_Keys.DIRECTION, value=direction, set_default_type=str)
    ```

    ### Rotation Directions:
    * "newest_first" (FIFO): New strings appear at the beginning, oldest removed from end
    * "oldest_first" (LIFO): New strings appear at the end, newest removed from beginning

    ### Usage Example:
    ```python
    # Basic usage with string
    rotating = RotatingLabel(parent, capacity=5, direction="newest_first")
    rotating.set("First message")
    rotating.set("Second message")
    rotating.pack()

    # Using StringVar for reactive updates
    var = tk.StringVar()
    rotating = RotatingLabel(parent, capacity=3, textvariable=var)
    var.set("Auto-update message")

    # Dynamic capacity adjustment
    rotating.capacity = 10  # Increase history size

    # Change rotation direction
    rotating.direction = "oldest_first"

    # Get current history
    history = rotating.get_history()  # Returns: ["First message", "Second message"]
    ```

    ### Thread Safety:
    Not thread-safe. All operations should be performed from the main
    Tkinter thread.
    """

    # #[CONSTANTS]#########################################################################
    class Direction(object, metaclass=ReadOnlyClass):
        """Rotation direction constants."""

        NEWEST_FIRST: str = "newest_first"  # FIFO - new items at start
        OLDEST_FIRST: str = "oldest_first"  # LIFO - new items at end

    # #[CONSTRUCTOR]#######################################################################
    def __init__(
        self,
        parent: Union[tk.Frame, tk.Tk, tk.Widget, tk.Toplevel],
        capacity: int = 5,
        direction: str = Direction.NEWEST_FIRST,
        textvariable: Optional[tk.StringVar] = None,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize the RotatingLabel widget.

        Creates a label that displays rotating string history with configurable
        capacity and rotation direction.

        ### Arguments:
        * parent: Union[tk.Frame, tk.Tk] - The parent widget.
        * capacity: int - Maximum number of strings to remember (default: 5).
        * direction: str - Rotation direction: "newest_first" or "oldest_first" (default: "newest_first").
        * textvariable: Optional[tk.StringVar] - StringVar for automatic updates (default: None).
        * args, **kwargs: Additional arguments passed to tk.Frame.

        ### Raises:
        * ValueError: If capacity < 1 or invalid direction.
        """
        # Validate parameters
        if capacity < 1:
            raise Raise.error(
                f"Capacity must be at least 1, got {capacity}.",
                ValueError,
                self._c_name,
                currentframe=currentframe(),
            )
        if direction not in (self.Direction.NEWEST_FIRST, self.Direction.OLDEST_FIRST):
            raise Raise.error(
                f"Invalid direction '{direction}', expected 'newest_first' or 'oldest_first'.",
                ValueError,
                self._c_name,
                currentframe=currentframe(),
            )

        # Initialize Frame first
        tk.Frame.__init__(self, parent, *args, **kwargs)

        # Initialize BData storage
        self._set_data(key=_Keys.HISTORY, value=[], set_default_type=List)
        self._set_data(key=_Keys.CAPACITY, value=capacity, set_default_type=int)
        self._set_data(key=_Keys.DIRECTION, value=direction, set_default_type=str)

        # Create display label
        label = tk.Label(self, text="")
        self._set_data(key=_Keys.DISPLAY_LABEL, value=label, set_default_type=tk.Label)
        label.pack(fill=tk.BOTH, expand=True)

        # Setup StringVar binding if provided
        if textvariable:
            self._set_data(
                key=_Keys.STRING_VAR, value=textvariable, set_default_type=tk.StringVar
            )
            # Add trace callback for automatic updates
            textvariable.trace_add("write", self._on_stringvar_changed)
        else:
            self._set_data(
                key=_Keys.STRING_VAR,
                value=None,
                set_default_type=Optional[tk.StringVar],
            )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def capacity(self) -> int:
        """Get the current capacity (maximum history size).

        ### Returns:
        int - The current capacity value.
        """
        value: Optional[int] = self._get_data(key=_Keys.CAPACITY)
        if value is None:
            raise Raise.error(
                "Internal 'capacity' value is unexpectedly None.",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return value

    @capacity.setter
    def capacity(self, value: int) -> None:
        """Set the capacity and trim history if needed.

        ### Arguments:
        * value: int - New capacity value (must be >= 1).

        ### Raises:
        * ValueError: If value < 1.
        """
        if value < 1:
            raise Raise.error(
                f"Capacity must be at least 1, got {value}.",
                ValueError,
                self._c_name,
                currentframe=currentframe(),
            )

        self._set_data(key=_Keys.CAPACITY, value=value)
        self._trim_history()
        self._update_display()

    @property
    def direction(self) -> str:
        """Get the current rotation direction.

        ### Returns:
        str - Current direction: "newest_first" or "oldest_first".
        """
        value: Optional[str] = self._get_data(key=_Keys.DIRECTION)
        if value is None:
            raise Raise.error(
                "Internal 'direction' value is unexpectedly None.",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return value

    @direction.setter
    def direction(self, value: str) -> None:
        """Set the rotation direction.

        ### Arguments:
        * value: str - Direction: "newest_first" or "oldest_first".

        ### Raises:
        * ValueError: If invalid direction value.
        """
        if value not in (self.Direction.NEWEST_FIRST, self.Direction.OLDEST_FIRST):
            raise Raise.error(
                f"Invalid direction '{value}', expected 'newest_first' or 'oldest_first'.",
                ValueError,
                self._c_name,
                currentframe=currentframe(),
            )

        self._set_data(key=_Keys.DIRECTION, value=value)
        # Note: Changing direction doesn't reorder existing history,
        # only affects future additions

    @property
    def label(self) -> tk.Label:
        """Get the internal display label widget.

        ### Returns:
        tk.Label - The label widget displaying the history.
        """
        value: Optional[tk.Label] = self._get_data(key=_Keys.DISPLAY_LABEL)
        if value is None:
            raise Raise.error(
                "Internal 'label' widget is unexpectedly None.",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return value


    # #[PUBLIC METHODS]####################################################################
    def clear(self) -> None:
        """Clear all history and update display."""
        history = self._get_data(key=_Keys.HISTORY)

        if history is None:
            raise Raise.error(
                f"RotatingLabel internal history storage is None, expected List.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )

        history.clear()
        self._update_display()

    def get_current_text(self) -> str:
        """Get the current display text.

        ### Returns:
        str - The text currently displayed in the label.
        """
        label = self._get_data(key=_Keys.DISPLAY_LABEL)

        if label is None:
            raise Raise.error(
                f"RotatingLabel internal label storage is None, expected tk.Label.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )

        return label.cget("text")

    def get_history(self) -> List[str]:
        """Get a copy of the current history.

        ### Returns:
        List[str] - Copy of the history list.
        """
        history = self._get_data(key=_Keys.HISTORY)

        if history is None:
            raise Raise.error(
                f"RotatingLabel internal history storage is None, expected List.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )

        return history.copy()

    def set(self, value: Union[str, tk.StringVar]) -> None:
        """Add a new string to the history and update display.

        ### Arguments:
        * value: Union[str, tk.StringVar] - String to add or StringVar containing string.
        """
        # Extract string value
        if isinstance(value, tk.StringVar):
            text = value.get()
        else:
            text = str(value)

        if not text:  # Skip empty strings
            return

        history = self._get_data(key=_Keys.HISTORY)
        capacity = self._get_data(key=_Keys.CAPACITY)
        direction = self._get_data(key=_Keys.DIRECTION)

        if history is None:
            raise Raise.error(
                f"RotatingLabel internal history storage is None, expected List.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )

        # Add string according to direction
        if direction == self.Direction.NEWEST_FIRST:
            # Add at beginning
            history.insert(0, text)
        else:  # OLDEST_FIRST
            # Add at end
            history.append(text)

        # Trim to capacity
        self._trim_history()

        # Update display
        self._update_display()

    # #[PROTECTED METHODS]#################################################################
    def _on_stringvar_changed(self, *args: Any) -> None:
        """Internal callback for StringVar changes.

        ### Arguments:
        * args: Any - Tkinter trace callback arguments (unused).
        """
        string_var = self._get_data(key=_Keys.STRING_VAR)
        if string_var and isinstance(string_var, tk.StringVar):
            value = string_var.get()
            if value:  # Only add non-empty strings
                self.set(value)

    def _trim_history(self) -> None:
        """Trim history to fit current capacity."""
        history = self._get_data(key=_Keys.HISTORY)
        capacity = self._get_data(key=_Keys.CAPACITY)
        direction = self._get_data(key=_Keys.DIRECTION)

        if history is None:
            raise Raise.error(
                f"RotatingLabel internal history storage is None, expected List.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        if capacity is None:
            raise Raise.error(
                f"RotatingLabel internal capacity storage is None, expected int.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )

        if len(history) > capacity:
            if direction == self.Direction.NEWEST_FIRST:
                # Keep newest items (from beginning)
                history[:] = history[:capacity]
            else:  # OLDEST_FIRST
                # Keep oldest items (from end)
                history[:] = history[-capacity:]

    def _update_display(self) -> None:
        """Update the display label with current history content."""
        history = self._get_data(key=_Keys.HISTORY)
        label = self._get_data(key=_Keys.DISPLAY_LABEL)

        if history is None:
            raise Raise.error(
                f"RotatingLabel internal history storage is None, expected List.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )

        if label is None:
            raise Raise.error(
                f"RotatingLabel internal label storage is None, expected tk.Label.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )

        # Join history with newlines for display
        display_text = "\n".join(history) if history else ""
        label.config(text=display_text)

class RotatingMultiLabel(tk.Frame, TkBase, BData):
    """A label container that shows each history entry on its own Label.

    This widget stores a history of strings similarly to RotatingLabel, but
    renders each entry on a separate tk.Label to allow per-row styling.
    Each call to set() can provide optional font and color settings specific
    to the added row.
    """

    # #[CONSTANTS]#########################################################################
    class Direction(object, metaclass=ReadOnlyClass):
        """Rotation direction constants."""

        NEWEST_FIRST: str = "newest_first"  # FIFO - new items at start
        OLDEST_FIRST: str = "oldest_first"  # LIFO - new items at end

    # #[CONSTRUCTOR]#######################################################################
    def __init__(
        self,
        parent: Union[tk.Frame, tk.Tk, tk.Widget, tk.Toplevel],
        capacity: int = 5,
        direction: str = Direction.NEWEST_FIRST,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize the RotatingMultiLabel widget.

        ### Arguments:
        * parent: Union[tk.Frame, tk.Tk] - The parent widget.
        * capacity: int - Maximum number of strings to remember (default: 5).
        * direction: str - Rotation direction: "newest_first" or "oldest_first" (default: "newest_first").
        * args, **kwargs: Additional arguments passed to tk.Frame.

        ### Raises:
        * ValueError: If capacity < 1 or invalid direction.
        """
        if capacity < 1:
            raise Raise.error(
                f"Capacity must be at least 1, got {capacity}.",
                ValueError,
                self._c_name,
                currentframe=currentframe(),
            )
        if direction not in (self.Direction.NEWEST_FIRST, self.Direction.OLDEST_FIRST):
            raise Raise.error(
                f"Invalid direction '{direction}', expected 'newest_first' or 'oldest_first'.",
                ValueError,
                self._c_name,
                currentframe=currentframe(),
            )

        tk.Frame.__init__(self, parent, *args, **kwargs)

        self._set_data(key=_Keys.HISTORY, value=[], set_default_type=List)
        self._set_data(key=_Keys.CAPACITY, value=capacity, set_default_type=int)
        self._set_data(key=_Keys.DIRECTION, value=direction, set_default_type=str)
        self._set_data(key=_Keys.ROW_LABELS, value=[], set_default_type=List)

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def capacity(self) -> int:
        """Get the current capacity (maximum history size).

        ### Returns:
        int - The current capacity value.
        """
        value: Optional[int] = self._get_data(key=_Keys.CAPACITY)
        if value is None:
            raise Raise.error(
                "Internal 'capacity' value is unexpectedly None.",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return value

    @capacity.setter
    def capacity(self, value: int) -> None:
        """Set the capacity and trim history if needed.

        ### Arguments:
        * value: int - New capacity value (must be >= 1).

        ### Raises:
        * ValueError: If value < 1.
        """
        if value < 1:
            raise Raise.error(
                f"Capacity must be at least 1, got {value}.",
                ValueError,
                self._c_name,
                currentframe=currentframe(),
            )
        self._set_data(key=_Keys.CAPACITY, value=value)
        self._trim_history()
        self._update_display()

    @property
    def direction(self) -> str:
        """Get the current rotation direction.

        ### Returns:
        str - Current direction: "newest_first" or "oldest_first".
        """
        value: Optional[str] = self._get_data(key=_Keys.DIRECTION)
        if value is None:
            raise Raise.error(
                "Internal 'direction' value is unexpectedly None.",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return value

    @direction.setter
    def direction(self, value: str) -> None:
        """Set the rotation direction.

        ### Arguments:
        * value: str - Direction: "newest_first" or "oldest_first".

        ### Raises:
        * ValueError: If invalid direction value.
        """
        if value not in (self.Direction.NEWEST_FIRST, self.Direction.OLDEST_FIRST):
            raise Raise.error(
                f"Invalid direction '{value}', expected 'newest_first' or 'oldest_first'.",
                ValueError,
                self._c_name,
                currentframe=currentframe(),
            )
        self._set_data(key=_Keys.DIRECTION, value=value)

    # #[PROTECTED PROPERTIES]##############################################################
    # (no content)

    # #[PRIVATE PROPERTIES]################################################################
    # (no content)

    # #[PUBLIC METHODS]####################################################################
    def clear(self) -> None:
        """Clear all history and update display."""
        history = self._get_data(key=_Keys.HISTORY)
        if history is None:
            raise Raise.error(
                "RotatingMultiLabel internal history storage is None, expected List.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        history.clear()
        self._update_display()

    def get_history(self) -> List[str]:
        """Get a copy of the current history texts.

        ### Returns:
        List[str] - Copy of the history list.
        """
        history = self._get_data(key=_Keys.HISTORY)
        if history is None:
            raise Raise.error(
                "RotatingMultiLabel internal history storage is None, expected List.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return [item.get("text", "") for item in history]

    def set(
        self,
        value: Union[str, tk.StringVar],
        font: Optional[Union[str, tkfont.Font]] = None,
        foreground: Optional[str] = None,
        background: Optional[str] = None,
    ) -> None:
        """Add a new string to the history and update display.

        ### Arguments:
        * value: Union[str, tk.StringVar] - String to add or StringVar containing string.
        * font: Optional[Union[str, tkfont.Font]] - Font for this row only.
        * foreground: Optional[str] - Text color for this row only.
        * background: Optional[str] - Background color for this row only.
        """
        if isinstance(value, tk.StringVar):
            text = value.get()
        else:
            text = str(value)

        if not text:
            return

        history = self._get_data(key=_Keys.HISTORY)
        direction = self._get_data(key=_Keys.DIRECTION)

        if history is None:
            raise Raise.error(
                "RotatingMultiLabel internal history storage is None, expected List.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )

        item: Dict[str, Any] = {
            "text": text,
            "font": font,
            "foreground": foreground,
            "background": background,
        }

        if direction == self.Direction.NEWEST_FIRST:
            history.insert(0, item)
        else:
            history.append(item)

        self._trim_history()
        self._update_display()

    # #[PROTECTED METHODS]#################################################################
    def _build_label(self, item: Dict[str, Any]) -> tk.Label:
        """Create a label for a single history item.

        ### Arguments:
        * item: Dict[str, Any] - History item with text and optional style.

        ### Returns:
        tk.Label - Configured label widget.
        """
        label = tk.Label(self, text=item.get("text", ""))
        if item.get("font") is not None:
            label.config(font=item["font"])
        if item.get("foreground") is not None:
            label.config(fg=item["foreground"])
        if item.get("background") is not None:
            label.config(bg=item["background"])
        label.pack(fill=tk.X, anchor=tk.W)
        return label

    def _trim_history(self) -> None:
        """Trim history to fit current capacity."""
        history = self._get_data(key=_Keys.HISTORY)
        capacity = self._get_data(key=_Keys.CAPACITY)
        direction = self._get_data(key=_Keys.DIRECTION)

        if history is None:
            raise Raise.error(
                "RotatingMultiLabel internal history storage is None, expected List.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        if capacity is None:
            raise Raise.error(
                "RotatingMultiLabel internal capacity storage is None, expected int.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )

        if len(history) > capacity:
            if direction == self.Direction.NEWEST_FIRST:
                history[:] = history[:capacity]
            else:
                history[:] = history[-capacity:]

    def _update_display(self) -> None:
        """Update labels to reflect current history."""
        history = self._get_data(key=_Keys.HISTORY)
        labels = self._get_data(key=_Keys.ROW_LABELS)

        if history is None:
            raise Raise.error(
                "RotatingMultiLabel internal history storage is None, expected List.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        if labels is None:
            raise Raise.error(
                "RotatingMultiLabel internal labels storage is None, expected List.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )

        for label in labels:
            label.destroy()
        labels.clear()

        for item in history:
            labels.append(self._build_label(item))

    # #[PRIVATE METHODS]###################################################################
    # (no content)

    # #[STATIC/CLASS METHODS]##############################################################
    # (no content)


class NotesEditorDialog(tk.Toplevel, TkBase, BData):
    """Modal dialog for editing multi-line text notes.

    Opens as a blocking modal window. Provides a multi-line text editor
    inside a GROOVE-relief frame with OK and Cancel buttons below.
    Use the ``text`` property to pre-load and retrieve the edited text.
    Check ``confirmed`` after ``wait_window()`` returns to determine the result.

    ### BData Pattern:
    Internal state stored using BData with type constraints:
    * _Keys.CONFIRMED (bool) - whether OK was clicked
    * _Keys.TEXT_WIDGET (tk.Text) - the multi-line editor widget
    """

    class _Keys(object, metaclass=ReadOnlyClass):
        """Internal storage keys for NotesEditorDialog."""

        CONFIRMED: str = "__confirmed__"
        TEXT_VALUE: str = "__text_value__"
        TEXT_WIDGET: str = "__text_widget__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(
        self,
        parent: Union[tk.Frame, tk.Tk, tk.Widget, tk.Toplevel],
        title: str = "Edit Note",
    ) -> None:
        """Initialize NotesEditorDialog.

        Creates the modal window with a GROOVE-framed text editor and
        OK/Cancel buttons. Calls ``grab_set()`` to enforce modality.

        ### Arguments:
        * parent: Union[tk.Frame, tk.Tk, tk.Widget, tk.Toplevel] - Parent widget.
        * title: str - Window title. Defaults to 'Edit Note'.
        """
        tk.Toplevel.__init__(self, parent)
        self.title(title)
        self.resizable(True, True)
        self._set_data(key=self._Keys.CONFIRMED, value=False, set_default_type=bool)
        self._set_data(key=self._Keys.TEXT_VALUE, value="", set_default_type=str)

        # Frame with GROOVE relief
        frame = tk.Frame(self, relief=tk.GROOVE, borderwidth=2)
        frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Scrollable text editor
        text_widget = tk.Text(frame, wrap=tk.WORD, width=60, height=15)
        scrollbar = tk.Scrollbar(frame, command=text_widget.yview)
        text_widget.config(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        text_widget.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self._set_data(
            key=self._Keys.TEXT_WIDGET, value=text_widget, set_default_type=tk.Text
        )

        # Buttons
        btn_frame = tk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=5, pady=(0, 5))
        tk.Button(btn_frame, text="OK", command=self.__ok_cb).pack(
            side=tk.RIGHT, padx=5
        )
        tk.Button(btn_frame, text="Cancel", command=self.__cancel_cb).pack(
            side=tk.RIGHT, padx=5
        )

        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", self.__cancel_cb)

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def confirmed(self) -> bool:
        """Check whether the user confirmed the dialog with OK.

        ### Returns:
        bool - True if OK was clicked, False if Cancel or window was closed.
        """
        value: Optional[bool] = self._get_data(key=self._Keys.CONFIRMED)
        return bool(value)

    @property
    def text(self) -> str:
        """Get the confirmed text content (valid after dialog closes).

        ### Returns:
        str - The saved text value stripped of trailing whitespace.
        """
        value: Optional[str] = self._get_data(key=self._Keys.TEXT_VALUE)
        if value is None:
            return ""
        return value

    @text.setter
    def text(self, value: str) -> None:
        """Set the text content of the editor.

        ### Arguments:
        * value: str - The text to load into the editor.
        """
        self._set_data(key=self._Keys.TEXT_VALUE, value=value)
        widget: Optional[tk.Text] = self._get_data(key=self._Keys.TEXT_WIDGET)
        if widget is not None:
            widget.delete("1.0", tk.END)
            widget.insert("1.0", value)

    # #[PRIVATE METHODS]###################################################################
    def __cancel_cb(self) -> None:
        """Handle Cancel button or window-close event."""
        self._set_data(key=self._Keys.CONFIRMED, value=False)
        self.destroy()

    def __ok_cb(self) -> None:
        """Handle OK button click."""
        widget: Optional[tk.Text] = self._get_data(key=self._Keys.TEXT_WIDGET)
        if widget is not None:
            self._set_data(
                key=self._Keys.TEXT_VALUE, value=widget.get("1.0", tk.END).strip()
            )
        self._set_data(key=self._Keys.CONFIRMED, value=True)
        self.destroy()

    # #[STATIC/CLASS METHODS]##############################################################
    # (no content)


class ProbesDialog(tk.Toplevel, TkBase, BData):
    """Modal dialog for configuring FSS probe parameters.

    Displays the system scan radius as a read-only label and lets the user
    adjust the probe count with arrow buttons. All values are preserved in
    BData so they remain readable after the dialog is destroyed.

    ### BData Pattern:
    * _Keys.CONFIRMED (bool) - whether OK was clicked
    * _Keys.COUNT (int) - current probe count value
    * _Keys.RADIUS (float) - radius value (read-only display)
    * _Keys.COUNT_LABEL (tk.Label) - label showing current count
    """

    class _Keys(object, metaclass=ReadOnlyClass):
        """Internal storage keys for ProbesDialog."""

        CONFIRMED: str = "__confirmed__"
        COUNT: str = "__count__"
        COUNT_LABEL: str = "__count_label__"
        RADIUS: str = "__radius__"

    _COUNT_MIN: int = 0
    _COUNT_MAX: int = 100
    _COUNT_DEFAULT: int = 6

    # #[CONSTRUCTOR]#######################################################################
    def __init__(
        self,
        parent: Union[tk.Frame, tk.Tk, tk.Widget, tk.Toplevel],
        title: str = "Probes",
    ) -> None:
        """Initialize ProbesDialog.

        ### Arguments:
        * parent: Union[tk.Frame, tk.Tk, tk.Widget, tk.Toplevel] - Parent widget.
        * title: str - Window title. Defaults to 'Probes'.
        """
        tk.Toplevel.__init__(self, parent)
        self.title(title)
        self.resizable(False, False)
        self._set_data(key=self._Keys.CONFIRMED, value=False, set_default_type=bool)
        self._set_data(
            key=self._Keys.COUNT,
            value=self._COUNT_DEFAULT,
            set_default_type=int,
        )
        self._set_data(key=self._Keys.RADIUS, value=0.0, set_default_type=float)

        # Frame with GROOVE relief
        frame = tk.Frame(self, relief=tk.GROOVE, borderwidth=2)
        frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Radius label
        radius_label = tk.Label(frame, text="Radius: 0.0", anchor=tk.W)
        radius_label.pack(fill=tk.X, padx=8, pady=(8, 4))
        self._set_data(
            key=self._Keys.RADIUS,
            value=0.0,
            set_default_type=float,
        )
        # Store radius_label reference to update it when radius is set
        self._set_data(
            key="__radius_label__", value=radius_label, set_default_type=tk.Label
        )

        # Probe count row: "Probes: " [<] {count} [>]
        count_row = tk.Frame(frame)
        count_row.pack(fill=tk.X, padx=8, pady=(4, 8))

        tk.Label(count_row, text="Probes: ").pack(side=tk.LEFT)
        tk.Button(count_row, text="<", width=2, command=self.__decrement).pack(
            side=tk.LEFT, padx=2
        )
        count_label = tk.Label(count_row, text=str(self._COUNT_DEFAULT), width=4)
        count_label.pack(side=tk.LEFT)
        tk.Button(count_row, text=">", width=2, command=self.__increment).pack(
            side=tk.LEFT, padx=2
        )
        self._set_data(
            key=self._Keys.COUNT_LABEL, value=count_label, set_default_type=tk.Label
        )

        # Buttons
        btn_frame = tk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=5, pady=(0, 5))
        tk.Button(btn_frame, text="OK", command=self.__ok_cb).pack(
            side=tk.RIGHT, padx=5
        )
        tk.Button(btn_frame, text="Cancel", command=self.__cancel_cb).pack(
            side=tk.RIGHT, padx=5
        )

        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", self.__cancel_cb)

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def confirmed(self) -> bool:
        """Check whether the user confirmed the dialog with OK.

        ### Returns:
        bool - True if OK was clicked, False otherwise.
        """
        value: Optional[bool] = self._get_data(key=self._Keys.CONFIRMED)
        return bool(value)

    @property
    def count(self) -> int:
        """Get the current probe count.

        ### Returns:
        int - Probe count in range 0–100.
        """
        value: Optional[int] = self._get_data(key=self._Keys.COUNT)
        if value is None:
            return self._COUNT_DEFAULT
        return value

    @count.setter
    def count(self, value: int) -> None:
        """Set the probe count and update the display label.

        ### Arguments:
        * value: int - Probe count; clamped to 0–100.
        """
        clamped: int = max(self._COUNT_MIN, min(self._COUNT_MAX, value))
        self._set_data(key=self._Keys.COUNT, value=clamped)
        label: Optional[tk.Label] = self._get_data(key=self._Keys.COUNT_LABEL)
        if label is not None:
            label.config(text=str(clamped))

    @property
    def radius(self) -> float:
        """Get the radius value.

        ### Returns:
        float - The scan radius.
        """
        value: Optional[float] = self._get_data(key=self._Keys.RADIUS)
        if value is None:
            return 0.0
        return value

    @radius.setter
    def radius(self, value: float) -> None:
        """Set the radius value and update the display label.

        ### Arguments:
        * value: float - The scan radius to display.
        """
        self._set_data(key=self._Keys.RADIUS, value=value)
        label: Optional[tk.Label] = self._get_data(key="__radius_label__")
        if label is not None:
            label.config(text=f"Radius: {value}")

    # #[PRIVATE METHODS]###################################################################
    def __cancel_cb(self) -> None:
        """Handle Cancel button or window-close event."""
        self._set_data(key=self._Keys.CONFIRMED, value=False)
        self.destroy()

    def __decrement(self) -> None:
        """Decrease probe count by one (minimum 0)."""
        self.count = self.count - 1

    def __increment(self) -> None:
        """Increase probe count by one (maximum 100)."""
        self.count = self.count + 1

    def __ok_cb(self) -> None:
        """Handle OK button click."""
        self._set_data(key=self._Keys.CONFIRMED, value=True)
        self.destroy()

    # #[STATIC/CLASS METHODS]##############################################################
    # (no content)


# #[EOF]#######################################################################
