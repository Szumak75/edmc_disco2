# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-11-24

Purpose: TabbedForm widget – a ttk.Notebook-based multi-tab container for Disco2 UI.
"""

# #[MODULES]###################################################################
from inspect import currentframe
import tkinter as tk
from tkinter import ttk
from typing import Any, Callable, Dict, List, Optional, Tuple, Union

from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.tktool import TkBase

# Optional EDMC imports (not available during testing)
try:
    import myNotebook as nb
except ImportError:
    nb = None  # type: ignore


# #[CLASSES]###################################################################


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

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for TabbedForm storage."""

        CALLBACKS: str = "__callbacks__"
        METADATA: str = "__metadata__"
        TABS: str = "__tabs__"

    # #[CONSTRUCTOR]###############################################################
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

        self._set_data(key=self.__Keys.TABS, value=[], set_default_type=List)
        self._set_data(key=self.__Keys.CALLBACKS, value=[], set_default_type=List)
        self._set_data(key=self.__Keys.METADATA, value=[], set_default_type=List)

        # Bind tab change event
        self.bind("<<NotebookTabChanged>>", self._on_tab_changed)

    # #[PUBLIC METHODS]############################################################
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

        tabs = self._get_data(key=self.__Keys.TABS)
        metadata_list = self._get_data(key=self.__Keys.METADATA)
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
        tabs = self._get_data(key=self.__Keys.TABS)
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
        tabs = self._get_data(key=self.__Keys.TABS)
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
        metadata_list = self._get_data(key=self.__Keys.METADATA)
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
        callbacks = self._get_data(key=self.__Keys.CALLBACKS)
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
        tabs = self._get_data(key=self.__Keys.TABS)
        metadata_list = self._get_data(key=self.__Keys.METADATA)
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

    # #[PROTECTED METHODS]#########################################################
    def _on_tab_changed(self, event: Any) -> None:
        """Internal handler for tab change events.

        ### Arguments:
        * event: Any - The Tkinter event object.
        """
        callbacks = self._get_data(key=self.__Keys.CALLBACKS)
        if callbacks is None:
            return

        current_index = self.get_selected_tab_index()

        for callback in callbacks:
            try:
                callback(current_index)
            except Exception:
                # Log error but don't crash UI
                pass


# #[EOF]#######################################################################
