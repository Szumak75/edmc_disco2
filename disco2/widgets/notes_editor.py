# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-11-24

Purpose: NotesEditorDialog – modal multi-line text editor dialog for Disco2 UI.
"""

# #[MODULES]###################################################################
import tkinter as tk
from typing import Optional, Union

from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.tktool import TkBase


# #[CLASSES]###################################################################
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

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal storage keys for NotesEditorDialog."""

        CONFIRMED: str = "__confirmed__"
        TEXT_VALUE: str = "__text_value__"
        TEXT_WIDGET: str = "__text_widget__"

    # #[CONSTRUCTOR]###############################################################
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
        self._set_data(key=self.__Keys.CONFIRMED, value=False, set_default_type=bool)
        self._set_data(key=self.__Keys.TEXT_VALUE, value="", set_default_type=str)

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
            key=self.__Keys.TEXT_WIDGET, value=text_widget, set_default_type=tk.Text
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

    # #[PUBLIC PROPERTIES]#########################################################
    @property
    def confirmed(self) -> bool:
        """Check whether the user confirmed the dialog with OK.

        ### Returns:
        bool - True if OK was clicked, False if Cancel or window was closed.
        """
        value: Optional[bool] = self._get_data(key=self.__Keys.CONFIRMED)
        return bool(value)

    @property
    def text(self) -> str:
        """Get the confirmed text content (valid after dialog closes).

        ### Returns:
        str - The saved text value stripped of trailing whitespace.
        """
        value: Optional[str] = self._get_data(key=self.__Keys.TEXT_VALUE)
        if value is None:
            return ""
        return value

    @text.setter
    def text(self, value: str) -> None:
        """Set the text content of the editor.

        ### Arguments:
        * value: str - The text to load into the editor.
        """
        self._set_data(key=self.__Keys.TEXT_VALUE, value=value)
        widget: Optional[tk.Text] = self._get_data(key=self.__Keys.TEXT_WIDGET)
        if widget is not None:
            widget.delete("1.0", tk.END)
            widget.insert("1.0", value)

    # #[PRIVATE METHODS]###########################################################
    def __cancel_cb(self) -> None:
        """Handle Cancel button or window-close event."""
        self._set_data(key=self.__Keys.CONFIRMED, value=False)
        self.destroy()

    def __ok_cb(self) -> None:
        """Handle OK button click."""
        widget: Optional[tk.Text] = self._get_data(key=self.__Keys.TEXT_WIDGET)
        if widget is not None:
            self._set_data(
                key=self.__Keys.TEXT_VALUE, value=widget.get("1.0", tk.END).strip()
            )
        self._set_data(key=self.__Keys.CONFIRMED, value=True)
        self.destroy()

    # #[STATIC/CLASS METHODS]######################################################
    # (no content)


# #[EOF]#######################################################################
