# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-11-24

Purpose: RotatingLabel widget – a label that displays rotating string history
         with configurable direction for Disco2 UI.
"""

# #[MODULES]###################################################################
from inspect import currentframe
import tkinter as tk
from typing import Any, List, Optional, Union

from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.tktool import TkBase


# #[CLASSES]###################################################################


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

    # #[CONSTANTS]#################################################################

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for RotatingLabel storage."""

        CAPACITY: str = "__capacity__"
        DIRECTION: str = "__direction__"
        DISPLAY_LABEL: str = "__display_label__"
        HISTORY: str = "__history__"
        STRING_VAR: str = "__string_var__"

    class Direction(object, metaclass=ReadOnlyClass):
        """Rotation direction constants."""

        NEWEST_FIRST: str = "newest_first"  # FIFO - new items at start
        OLDEST_FIRST: str = "oldest_first"  # LIFO - new items at end

    # #[CONSTRUCTOR]###############################################################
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
        self._set_data(key=self.__Keys.HISTORY, value=[], set_default_type=List)
        self._set_data(key=self.__Keys.CAPACITY, value=capacity, set_default_type=int)
        self._set_data(key=self.__Keys.DIRECTION, value=direction, set_default_type=str)

        # Create display label
        label = tk.Label(self, text="")
        self._set_data(
            key=self.__Keys.DISPLAY_LABEL, value=label, set_default_type=tk.Label
        )
        label.pack(fill=tk.BOTH, expand=True)

        # Setup StringVar binding if provided
        if textvariable:
            self._set_data(
                key=self.__Keys.STRING_VAR,
                value=textvariable,
                set_default_type=tk.StringVar,
            )
            # Add trace callback for automatic updates
            textvariable.trace_add("write", self._on_stringvar_changed)
        else:
            self._set_data(
                key=self.__Keys.STRING_VAR,
                value=None,
                set_default_type=Optional[tk.StringVar],
            )

    # #[PUBLIC PROPERTIES]#########################################################
    @property
    def capacity(self) -> int:
        """Get the current capacity (maximum history size).

        ### Returns:
        int - The current capacity value.
        """
        value: Optional[int] = self._get_data(key=self.__Keys.CAPACITY)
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

        self._set_data(key=self.__Keys.CAPACITY, value=value)
        self._trim_history()
        self._update_display()

    @property
    def direction(self) -> str:
        """Get the current rotation direction.

        ### Returns:
        str - Current direction: "newest_first" or "oldest_first".
        """
        value: Optional[str] = self._get_data(key=self.__Keys.DIRECTION)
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

        self._set_data(key=self.__Keys.DIRECTION, value=value)
        # Note: Changing direction doesn't reorder existing history,
        # only affects future additions

    @property
    def label(self) -> tk.Label:
        """Get the internal display label widget.

        ### Returns:
        tk.Label - The label widget displaying the history.
        """
        value: Optional[tk.Label] = self._get_data(key=self.__Keys.DISPLAY_LABEL)
        if value is None:
            raise Raise.error(
                "Internal 'label' widget is unexpectedly None.",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return value

    # #[PUBLIC METHODS]############################################################
    def clear(self) -> None:
        """Clear all history and update display."""
        history = self._get_data(key=self.__Keys.HISTORY)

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
        label = self._get_data(key=self.__Keys.DISPLAY_LABEL)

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
        history = self._get_data(key=self.__Keys.HISTORY)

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

        history = self._get_data(key=self.__Keys.HISTORY)
        capacity = self._get_data(key=self.__Keys.CAPACITY)
        direction = self._get_data(key=self.__Keys.DIRECTION)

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

    # #[PROTECTED METHODS]#########################################################
    def _on_stringvar_changed(self, *args: Any) -> None:
        """Internal callback for StringVar changes.

        ### Arguments:
        * args: Any - Tkinter trace callback arguments (unused).
        """
        string_var = self._get_data(key=self.__Keys.STRING_VAR)
        if string_var and isinstance(string_var, tk.StringVar):
            value = string_var.get()
            if value:  # Only add non-empty strings
                self.set(value)

    def _trim_history(self) -> None:
        """Trim history to fit current capacity."""
        history = self._get_data(key=self.__Keys.HISTORY)
        capacity = self._get_data(key=self.__Keys.CAPACITY)
        direction = self._get_data(key=self.__Keys.DIRECTION)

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
        history = self._get_data(key=self.__Keys.HISTORY)
        label = self._get_data(key=self.__Keys.DISPLAY_LABEL)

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


# #[EOF]#######################################################################
