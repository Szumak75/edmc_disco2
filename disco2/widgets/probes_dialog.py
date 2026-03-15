# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-11-24

Purpose: ProbesDialog – modal dialog for configuring FSS probe parameters
         in Disco2 UI.
"""

# #[MODULES]###################################################################
import tkinter as tk
from typing import Optional, Union

from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.tktool import TkBase


# #[CLASSES]###################################################################
class ProbesDialog(tk.Toplevel, TkBase, BData):
    """Modal dialog for configuring FSS probe parameters.

    Displays the system scan radius as a read-only label and lets the user
    adjust the probe count with arrow buttons. All values are preserved in
    BData so they remain readable after the dialog is destroyed.

    ### BData Pattern:
    * __Keys.CONFIRMED (bool) - whether OK was clicked
    * __Keys.COUNT (int) - current probe count value
    * __Keys.RADIUS (float) - radius value (read-only display)
    * __Keys.COUNT_LABEL (tk.Label) - label showing current count
    """

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal storage keys for ProbesDialog."""

        CONFIRMED: str = "__confirmed__"
        COUNT: str = "__count__"
        COUNT_LABEL: str = "__count_label__"
        RADIUS: str = "__radius__"
        COUNT_MIN: str = "__count_min__"
        COUNT_MAX: str = "__count_max__"
        COUNT_DEFAULT: str = "__count_default__"

    class __Static(object, metaclass=ReadOnlyClass):
        """Static constants for ProbesDialog."""

        COUNT_MIN: int = 0
        COUNT_MAX: int = 100
        COUNT_DEFAULT: int = 6

    # #[CONSTRUCTOR]###############################################################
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
        self._set_data(key=self.__Keys.CONFIRMED, value=False, set_default_type=bool)
        self._set_data(
            key=self.__Keys.COUNT,
            value=self.__Static.COUNT_DEFAULT,
            set_default_type=int,
        )
        self._set_data(key=self.__Keys.RADIUS, value=0.0, set_default_type=float)

        # Frame with GROOVE relief
        frame = tk.Frame(self, relief=tk.GROOVE, borderwidth=2)
        frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Radius label
        radius_label = tk.Label(frame, text="Radius: 0.0", anchor=tk.W)
        radius_label.pack(fill=tk.X, padx=8, pady=(8, 4))
        self._set_data(
            key=self.__Keys.RADIUS,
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
        count_label = tk.Label(
            count_row, text=str(self.__Static.COUNT_DEFAULT), width=4
        )
        count_label.pack(side=tk.LEFT)
        tk.Button(count_row, text=">", width=2, command=self.__increment).pack(
            side=tk.LEFT, padx=2
        )
        self._set_data(
            key=self.__Keys.COUNT_LABEL, value=count_label, set_default_type=tk.Label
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
        bool - True if OK was clicked, False otherwise.
        """
        value: Optional[bool] = self._get_data(key=self.__Keys.CONFIRMED)
        return bool(value)

    @property
    def count(self) -> int:
        """Get the current probe count.

        ### Returns:
        int - Probe count in range 0–100.
        """
        value: Optional[int] = self._get_data(key=self.__Keys.COUNT)
        if value is None:
            return self.__Static.COUNT_DEFAULT
        return value

    @count.setter
    def count(self, value: int) -> None:
        """Set the probe count and update the display label.

        ### Arguments:
        * value: int - Probe count; clamped to 0–100.
        """
        clamped: int = max(self.__Static.COUNT_MIN, min(self.__Static.COUNT_MAX, value))
        self._set_data(key=self.__Keys.COUNT, value=clamped)
        label: Optional[tk.Label] = self._get_data(key=self.__Keys.COUNT_LABEL)
        if label is not None:
            label.config(text=str(clamped))

    @property
    def radius(self) -> float:
        """Get the radius value.

        ### Returns:
        float - The scan radius.
        """
        value: Optional[float] = self._get_data(key=self.__Keys.RADIUS)
        if value is None:
            return 0.0
        return value

    @radius.setter
    def radius(self, value: float) -> None:
        """Set the radius value and update the display label.

        ### Arguments:
        * value: float - The scan radius to display.
        """
        self._set_data(key=self.__Keys.RADIUS, value=value)
        label: Optional[tk.Label] = self._get_data(key="__radius_label__")
        if label is not None:
            label.config(text=f"Radius: {value}")

    # #[PRIVATE METHODS]###########################################################
    def __cancel_cb(self) -> None:
        """Handle Cancel button or window-close event."""
        self._set_data(key=self.__Keys.CONFIRMED, value=False)
        self.destroy()

    def __decrement(self) -> None:
        """Decrease probe count by one (minimum 0)."""
        self.count = self.count - 1

    def __increment(self) -> None:
        """Increase probe count by one (maximum 100)."""
        self.count = self.count + 1

    def __ok_cb(self) -> None:
        """Handle OK button click."""
        self._set_data(key=self.__Keys.CONFIRMED, value=True)
        self.destroy()

    # #[STATIC/CLASS METHODS]######################################################
    # (no content)


# #[EOF]#######################################################################
