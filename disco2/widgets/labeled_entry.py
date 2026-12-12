# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-11-24

Purpose: LabeledEntry widget – a composite label + entry field for Disco2 UI.
"""

# #[MODULES]###################################################################
from inspect import currentframe
import tkinter as tk
from typing import Any, Optional, Union

from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.tktool import Pack, TkBase


# #[CLASSES]###################################################################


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

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for LabeledEntry storage."""

        ENTRY: str = "__entry__"
        LABEL: str = "__label__"

    # #[CONSTRUCTOR]###############################################################
    def __init__(
        self,
        parent: Union[tk.Widget, tk.Frame, tk.Tk],
        label_text: str,
        entry_width: int = 20,
        read_only: bool = False,
        label_width: Optional[int] = None,
        entry_fill: bool = False,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize the LabeledEntry widget.

        Creates a composite widget containing a label and an entry field,
        properly laid out and stored in BData for type-safe access.

        ### Arguments:
        * parent: Union[tk.Widget, tk.Frame, tk.Tk] - The parent widget.
        * label_text: str - The text for the label.
        * entry_width: int - The width of the entry field (default is 20).
        * read_only: bool - Whether the entry is presentation-only.
        * label_width: Optional[int] - Optional fixed label width.
        * entry_fill: bool - Whether the entry expands horizontally.
        * args, **kwargs: Additional arguments passed to tk.Frame.
        """
        # Initialize Frame first
        tk.Frame.__init__(self, parent, *args, **kwargs)

        # Create label widget and store in BData
        label = tk.Label(self, text=label_text)
        if label_width is not None:
            label.configure(width=label_width)
        self._set_data(key=self.__Keys.LABEL, value=label, set_default_type=tk.Label)

        # Create entry widget and store in BData
        entry = tk.Entry(self, width=entry_width)
        self._set_data(key=self.__Keys.ENTRY, value=entry, set_default_type=tk.Entry)
        self.set_read_only(read_only)

        # Layout widgets
        label.pack(side=Pack.Side.LEFT, padx=(0, 5))
        if entry_fill:
            entry.pack(side=Pack.Side.LEFT, fill=tk.X, expand=True)
        else:
            entry.pack(side=Pack.Side.LEFT)

    # #[PUBLIC METHODS]############################################################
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
        state: str = str(self.entry.cget("state"))
        if state == "readonly":
            self.entry.configure(state="normal")
        self.entry.delete(0, tk.END)
        self.entry.insert(0, text)
        if state == "readonly":
            self.entry.configure(state="readonly")

    def set_read_only(self, read_only: bool) -> None:
        """Set whether the entry accepts direct user editing.

        ### Arguments:
        * read_only: bool - True enables presentation-only mode.
        """
        self.entry.configure(state="readonly" if read_only else "normal")

    # #[PUBLIC PROPERTIES]#########################################################
    @property
    def entry(self) -> tk.Entry:
        """Return the entry widget.

        ### Returns:
        tk.Entry - The entry widget instance.
        """
        value: Optional[tk.Entry] = self._get_data(key=self.__Keys.ENTRY)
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
        value: Optional[tk.Label] = self._get_data(key=self.__Keys.LABEL)
        if value is None:
            raise Raise.error(
                "Internal 'label' widget is unexpectedly None.",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return value


# #[EOF]#######################################################################
