# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-11-24

Purpose: RotatingMultiLabel widget – a label container that renders each
         history entry on its own tk.Label for per-row styling in Disco2 UI.
"""

# #[MODULES]###################################################################
from inspect import currentframe
import tkinter as tk
from tkinter import font as tkfont
from typing import Any, Dict, List, Optional, Union

from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.tktool import TkBase


# #[CLASSES]###################################################################


class RotatingMultiLabel(tk.Frame, TkBase, BData):
    """A label container that shows each history entry on its own Label.

    This widget stores a history of strings similarly to RotatingLabel, but
    renders each entry on a separate tk.Label to allow per-row styling.
    Each call to set() can provide optional font and color settings specific
    to the added row.
    """

    # #[CONSTANTS]#################################################################

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for RotatingMultiLabel storage."""

        CAPACITY: str = "__capacity__"
        DIRECTION: str = "__direction__"
        HISTORY: str = "__history__"
        ROW_LABELS: str = "__row_labels__"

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

        self._set_data(key=self.__Keys.HISTORY, value=[], set_default_type=List)
        self._set_data(key=self.__Keys.CAPACITY, value=capacity, set_default_type=int)
        self._set_data(key=self.__Keys.DIRECTION, value=direction, set_default_type=str)
        self._set_data(key=self.__Keys.ROW_LABELS, value=[], set_default_type=List)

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

    # #[PROTECTED PROPERTIES]######################################################
    # (no content)

    # #[PRIVATE PROPERTIES]########################################################
    # (no content)

    # #[PUBLIC METHODS]############################################################
    def clear(self) -> None:
        """Clear all history and update display."""
        history = self._get_data(key=self.__Keys.HISTORY)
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
        history = self._get_data(key=self.__Keys.HISTORY)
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

        history = self._get_data(key=self.__Keys.HISTORY)
        direction = self._get_data(key=self.__Keys.DIRECTION)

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

    # #[PROTECTED METHODS]#########################################################
    def _build_label(self, item: Dict[str, Any]) -> tk.Label:
        """Create a label for a single history item.

        ### Arguments:
        * item: Dict[str, Any] - History item with text and optional style.

        ### Returns:
        tk.Label - Configured label widget.
        """
        label = tk.Label(self, text=item.get("text", ""), anchor=tk.W)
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
        history = self._get_data(key=self.__Keys.HISTORY)
        capacity = self._get_data(key=self.__Keys.CAPACITY)
        direction = self._get_data(key=self.__Keys.DIRECTION)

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
        history = self._get_data(key=self.__Keys.HISTORY)
        labels = self._get_data(key=self.__Keys.ROW_LABELS)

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

    # #[PRIVATE METHODS]###########################################################
    # (no content)

    # #[STATIC/CLASS METHODS]######################################################
    # (no content)


# #[EOF]#######################################################################
