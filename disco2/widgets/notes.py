# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-12

Purpose: Read-only multiline note presentation widget.
"""

# #[MODULES]###################################################################
from inspect import currentframe
import tkinter as tk
from tkinter import ttk
from typing import Optional, Tuple

from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.tktool import TkBase


# #[CLASSES]###################################################################
class NotesDisplay(tk.Frame, TkBase, BData):
    """Display multiline note text in a read-only, auto-sizing text widget."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for NotesDisplay storage."""

        TEXT_WIDGET: str = "__text_widget__"

    # #[CONSTRUCTOR]###############################################################
    def __init__(self, parent: tk.Widget, text: str = "", *args, **kwargs) -> None:
        """Initialize the note display.

        ### Arguments:
        * parent: tk.Widget - The parent widget.
        * text: str - Initial note text.
        * args, **kwargs: Additional arguments passed to tk.Frame.
        """
        if "background" not in kwargs and "bg" not in kwargs:
            if isinstance(parent, ttk.Widget):
                background: str = ttk.Style(parent).lookup(
                    parent.winfo_class(), "background"
                )
                if not background:
                    background = str(parent.winfo_toplevel().cget("background"))
            else:
                background = str(parent.cget("background"))
            kwargs["background"] = background

        tk.Frame.__init__(self, parent, *args, **kwargs)

        text_widget = tk.Text(
            self,
            wrap=tk.WORD,
            width=1,
            height=1,
            padx=6,
            pady=4,
            borderwidth=0,
            highlightthickness=0,
            takefocus=False,
            cursor="arrow",
            background=self.cget("background"),
        )
        self._set_data(
            key=self.__Keys.TEXT_WIDGET,
            value=text_widget,
            set_default_type=tk.Text,
        )
        text_widget.pack(fill=tk.BOTH, expand=True)
        text_widget.bind("<Configure>", self.__update_height)
        self.set(text)

    # #[PUBLIC METHODS]############################################################
    def get(self) -> str:
        """Get the displayed note text.

        ### Returns:
        str - The note text without Tk's trailing newline.
        """
        return self.__text_widget.get("1.0", "end-1c")

    def set(self, text: str) -> None:
        """Replace the displayed note text.

        ### Arguments:
        * text: str - The note text to display.
        """
        self.__text_widget.configure(state=tk.NORMAL)
        self.__text_widget.delete("1.0", tk.END)
        self.__text_widget.insert("1.0", text, "left")
        self.__text_widget.tag_configure("left", justify=tk.LEFT)
        self.__text_widget.configure(state=tk.DISABLED)
        self.__update_height()

    # #[PRIVATE PROPERTIES]########################################################
    @property
    def __text_widget(self) -> tk.Text:
        """Get the internal text widget.

        ### Returns:
        tk.Text - The read-only multiline text widget.

        ### Raises:
        * RuntimeError: If the widget has not been initialized.
        """
        widget: Optional[tk.Text] = self._get_data(
            key=self.__Keys.TEXT_WIDGET, default_value=None
        )
        if widget is None:
            raise Raise.error(
                "NotesDisplay text widget is not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return widget

    # #[PRIVATE METHODS]###########################################################
    def __update_height(self, event: Optional[tk.Event] = None) -> None:
        """Resize the text widget to show all wrapped lines.

        ### Arguments:
        * event: Optional[tk.Event] - Text widget configure event, if provided.
        """
        display_lines: Optional[Tuple[int, ...]] = self.__text_widget.count(
            "1.0", "end-1c", "displaylines"
        )
        line_count: int = (
            display_lines[0] + 1 if display_lines and display_lines[0] else 1
        )
        if int(self.__text_widget.cget("height")) != line_count:
            self.__text_widget.configure(height=line_count)


# #[EOF]#######################################################################
