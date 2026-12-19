# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Fleet-carrier CAPI snapshot GUI module.
"""

from queue import Empty
import threading
import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING, Any, Dict, Optional

from disco2.comm import DiscoMessage, MessageConsumerMixin
from disco2.comm.messages import FleetCarrierDataMessage
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin
from disco2.jsktoolbox.queuetool import MessageQueue
from disco2.jsktoolbox.tktool import TkBase
from disco2.modules.frame_mixin import ModuleFrameMixin
from disco2.widgets import LabeledEntry, TabbedForm

if TYPE_CHECKING:
    from disco2.core import App


class _FleetCarrierGuiKeys(object, metaclass=ReadOnlyClass):
    """Internal storage keys for FleetCarrierGui."""

    DATA: str = "__fleet_carrier_data__"
    FRAME: str = "__fleet_carrier_frame__"
    TAB_FORM: str = "__fleet_carrier_tab_form__"
    TAB_INDEX: str = "__fleet_carrier_tab_index__"
    RUNNING: str = "__fleet_carrier_running__"
    THREAD: str = "__fleet_carrier_thread__"


class FleetCarrierGui(LoggingComponentMixin, MessageConsumerMixin):
    """Manage fleet-carrier CAPI snapshots for a notebook tab."""

    def __init__(self, app: "App", dialog_queue: MessageQueue) -> None:
        """Initialize FleetCarrierGui.

        ### Arguments:
        * app: App - Application instance used for logging.
        * dialog_queue: MessageQueue - Queue carrying fleet-carrier snapshots.
        """
        self.attach_logger(server=app.logging_server, name=self._c_name)
        self._init_consumer(dialog_queue)
        self._set_data(key=_FleetCarrierGuiKeys.DATA, value={}, set_default_type=Dict)
        self._set_data(
            key=_FleetCarrierGuiKeys.FRAME,
            value=None,
            set_default_type=Optional[object],
        )
        self._set_data(
            key=_FleetCarrierGuiKeys.TAB_FORM,
            value=None,
            set_default_type=Optional[TabbedForm],
        )
        self._set_data(
            key=_FleetCarrierGuiKeys.TAB_INDEX,
            value=None,
            set_default_type=Optional[int],
        )
        self._set_data(
            key=_FleetCarrierGuiKeys.RUNNING, value=False, set_default_type=bool
        )
        self._set_data(
            key=_FleetCarrierGuiKeys.THREAD,
            value=None,
            set_default_type=Optional[threading.Thread],
        )

    @property
    def fleet_carrier_data(self) -> Dict[str, Any]:
        """Get the latest fleet-carrier snapshot.

        ### Returns:
        Dict[str, Any] - Latest fleet-carrier data.
        """
        data: Optional[Dict[str, Any]] = self._get_data(key=_FleetCarrierGuiKeys.DATA)
        if data is None:
            return {}
        return data

    @property
    def tab_title(self) -> str:
        """Get the notebook tab title.

        ### Returns:
        str - Tab title.
        """
        name = self.fleet_carrier_data.get("name", {})
        callsign = name.get("callsign") if isinstance(name, dict) else None
        return f"Fleet Carrier: {callsign}" if callsign else "Fleet Carrier"

    def create_frame(self, parent: tk.Widget) -> "FleetCarrierFrame":
        """Create the fleet-carrier display frame.

        ### Arguments:
        * parent: tk.Widget - Parent widget.

        ### Returns:
        FleetCarrierFrame - Created display frame.
        """
        frame = FleetCarrierFrame(parent=parent, gui=self)
        self._set_data(key=_FleetCarrierGuiKeys.FRAME, value=frame)
        frame.update_display()
        return frame

    def process_message(self, msg: DiscoMessage) -> None:
        """Accept a fleet-carrier snapshot message.

        ### Arguments:
        * msg: DiscoMessage - Message emitted by CapiDiagnosticProcessor.
        """
        if not isinstance(msg, FleetCarrierDataMessage):
            return
        self._set_data(key=_FleetCarrierGuiKeys.DATA, value=msg.data)
        frame: Optional[FleetCarrierFrame] = self._get_data(
            key=_FleetCarrierGuiKeys.FRAME, default_value=None
        )
        if frame is not None:
            frame.after(0, frame.update_display)
        self.__update_tab_title()

    def set_tab_binding(self, tab_form: TabbedForm, tab_index: int) -> None:
        """Bind the GUI to its notebook tab.

        ### Arguments:
        * tab_form: TabbedForm - Parent notebook.
        * tab_index: int - Tab index.
        """
        self._set_data(key=_FleetCarrierGuiKeys.TAB_FORM, value=tab_form)
        self._set_data(key=_FleetCarrierGuiKeys.TAB_INDEX, value=tab_index)
        self.__update_tab_title()

    def start_worker(self) -> None:
        """Start the GUI queue worker."""
        thread: Optional[threading.Thread] = self._get_data(
            key=_FleetCarrierGuiKeys.THREAD, default_value=None
        )
        if thread is not None and thread.is_alive():
            return
        self._set_data(key=_FleetCarrierGuiKeys.RUNNING, value=True)
        worker = threading.Thread(
            target=self._run, name="FleetCarrierGui-Worker", daemon=True
        )
        self._set_data(key=_FleetCarrierGuiKeys.THREAD, value=worker)
        worker.start()

    def stop(self) -> None:
        """Stop the GUI queue worker."""
        self._set_data(key=_FleetCarrierGuiKeys.RUNNING, value=False)
        thread: Optional[threading.Thread] = self._get_data(
            key=_FleetCarrierGuiKeys.THREAD, default_value=None
        )
        if thread is not None and thread.is_alive():
            thread.join(timeout=1.0)

    def _run(self) -> None:
        """Consume fleet-carrier snapshot messages."""
        while self._get_data(key=_FleetCarrierGuiKeys.RUNNING, default_value=False):
            try:
                self.process_message(self.input_queue.get(timeout=0.2))
            except Empty:
                continue

    def __update_tab_title(self) -> None:
        """Update the notebook tab title."""
        tab_form: Optional[TabbedForm] = self._get_data(
            key=_FleetCarrierGuiKeys.TAB_FORM, default_value=None
        )
        tab_index: Optional[int] = self._get_data(
            key=_FleetCarrierGuiKeys.TAB_INDEX, default_value=None
        )
        if tab_form is not None and tab_index is not None:
            tab_form.set_tab_title(tab_index, self.tab_title)


class FleetCarrierFrame(ModuleFrameMixin, ttk.Frame, TkBase, BData):
    """Notebook frame displaying a fleet-carrier CAPI summary."""

    def __init__(self, parent: tk.Widget, gui: FleetCarrierGui) -> None:
        """Initialize FleetCarrierFrame.

        ### Arguments:
        * parent: tk.Widget - Parent widget.
        * gui: FleetCarrierGui - Backing GUI manager.
        """
        super().__init__(master=parent)
        self._set_data(key="__gui__", value=gui, set_default_type=FleetCarrierGui)
        self._set_data(
            key="__fields__", value={}, set_default_type=Dict[str, LabeledEntry]
        )
        self.configure(padding=2)
        self.__setup_ui()

    def update_display(self) -> None:
        """Refresh fleet-carrier summary values."""
        data = self.__gui.fleet_carrier_data
        name = data.get("name", {})
        capacity = data.get("capacity", {})
        finances = data.get("finance", {})
        itinerary = data.get("itinerary", {})
        values = {
            "Callsign": name.get("callsign", "") if isinstance(name, dict) else "",
            "Name": name.get("vanityName", "") if isinstance(name, dict) else "",
            "System": data.get("currentStarSystem", ""),
            "State": data.get("state", ""),
            "Theme": data.get("theme", ""),
            "Balance": self.__format_value(data.get("balance")),
            "Fuel": self.__format_value(data.get("fuel")),
            "Free Space": (
                self.__format_value(capacity.get("freeSpace"))
                if isinstance(capacity, dict)
                else ""
            ),
            "Cargo for Sale": (
                self.__format_value(capacity.get("cargoForSale"))
                if isinstance(capacity, dict)
                else ""
            ),
            "Services": (
                self.__format_value(finances.get("numServices"))
                if isinstance(finances, dict)
                else ""
            ),
            "Optional Services": (
                self.__format_value(finances.get("numOptionalServices"))
                if isinstance(finances, dict)
                else ""
            ),
            "Jumps": (
                self.__format_value(itinerary.get("totalDistanceJumpedLY"))
                if isinstance(itinerary, dict)
                else ""
            ),
        }
        for key, value in values.items():
            field = self.__fields.get(key)
            if field is not None:
                field.set(str(value))

    @property
    def __gui(self) -> FleetCarrierGui:
        """Get the backing GUI manager."""
        gui: Optional[FleetCarrierGui] = self._get_data(key="__gui__")
        if gui is None:
            raise RuntimeError("FleetCarrierGui reference not initialized")
        return gui

    @property
    def __fields(self) -> Dict[str, LabeledEntry]:
        """Get summary field widgets."""
        fields: Optional[Dict[str, LabeledEntry]] = self._get_data(key="__fields__")
        if fields is None:
            raise RuntimeError("Fleet-carrier fields not initialized")
        return fields

    def __setup_ui(self) -> None:
        """Build the fleet-carrier summary layout."""
        inner = self._create_inner_frame()
        inner.columnconfigure(0, weight=1)
        for row, key in enumerate(
            (
                "Callsign",
                "Name",
                "System",
                "State",
                "Theme",
                "Balance",
                "Fuel",
                "Free Space",
                "Cargo for Sale",
                "Services",
                "Optional Services",
                "Jumps",
            )
        ):
            field = LabeledEntry(
                inner,
                label_text=f"{key}:",
                entry_width=40,
                read_only=True,
                label_width=20,
                entry_fill=True,
            )
            field.grid(row=row, column=0, sticky=tk.EW, padx=5, pady=2)
            field.set("-")
            self.__fields[key] = field

    @staticmethod
    def __format_value(value: Any) -> str:
        """Format numeric CAPI values."""
        if isinstance(value, (int, float)):
            return f"{value:,}"
        return "" if value is None else str(value)


# #[EOF]#######################################################################
