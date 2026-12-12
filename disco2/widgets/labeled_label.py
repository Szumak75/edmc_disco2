# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-12

Purpose: Composite label and value label widget for read-only UI presentation.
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
class LabeledLabel(tk.Frame, TkBase, BData):
    """A composite widget combining a title label and a value label."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for LabeledLabel storage."""

        LABEL: str = "__label__"
        VALUE_LABEL: str = "__value_label__"

    # #[CONSTRUCTOR]###############################################################
    def __init__(
        self,
        parent: Union[tk.Widget, tk.Frame, tk.Tk],
        label_text: str,
        value_text: str = "",
        label_width: Optional[int] = None,
        value_width: Optional[int] = None,
        value_fill: bool = False,
        *args: Any,
        **kwargs: Any,
    ) -> None:
        """Initialize the LabeledLabel widget.

        ### Arguments:
        * parent: Union[tk.Widget, tk.Frame, tk.Tk] - The parent widget.
        * label_text: str - Text displayed by the title label.
        * value_text: str - Initial text displayed by the value label.
        * label_width: Optional[int] - Optional fixed title label width.
        * value_width: Optional[int] - Optional fixed value label width.
        * value_fill: bool - Whether the value label expands horizontally.
        * args, **kwargs: Additional arguments passed to tk.Frame.
        """
        tk.Frame.__init__(self, parent, *args, **kwargs)

        label = tk.Label(self, text=label_text)
        if label_width is not None:
            label.configure(width=label_width)
        self._set_data(key=self.__Keys.LABEL, value=label, set_default_type=tk.Label)

        value_label = tk.Label(self, text=value_text, anchor=tk.W)
        if value_width is not None:
            value_label.configure(width=value_width)
        self._set_data(
            key=self.__Keys.VALUE_LABEL,
            value=value_label,
            set_default_type=tk.Label,
        )

        label.pack(side=Pack.Side.LEFT, padx=(0, 5))
        if value_fill:
            value_label.pack(side=Pack.Side.LEFT, fill=tk.X, expand=True)
        else:
            value_label.pack(side=Pack.Side.LEFT)

    # #[PUBLIC METHODS]############################################################
    def get(self) -> str:
        """Get the current text from the value label.

        ### Returns:
        str - The value label text.
        """
        return str(self.value_label.cget("text"))

    def set(self, text: str) -> None:
        """Set the text of the value label.

        ### Arguments:
        * text: str - Text to display.
        """
        self.value_label.configure(text=text)

    # #[PUBLIC PROPERTIES]#########################################################
    @property
    def label(self) -> tk.Label:
        """Get the title label widget.

        ### Returns:
        tk.Label - The title label instance.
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

    @property
    def value_label(self) -> tk.Label:
        """Get the value label widget.

        ### Returns:
        tk.Label - The value label instance.
        """
        value: Optional[tk.Label] = self._get_data(key=self.__Keys.VALUE_LABEL)
        if value is None:
            raise Raise.error(
                "Internal 'value_label' widget is unexpectedly None.",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return value


# #[EOF]#######################################################################
