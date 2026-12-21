# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Fleet-carrier CAPI snapshot GUI module.
"""

from inspect import currentframe
from queue import Empty
import threading
import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING, Any, Dict, List, Optional

from disco2.comm import DiscoMessage, MessageConsumerMixin
from disco2.comm.messages import FleetCarrierDataMessage
from disco2.data import FleetCarrierCargoData, FleetCarrierCargoItemData
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin
from disco2.jsktoolbox.queuetool import MessageQueue
from disco2.jsktoolbox.tktool import TkBase
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.tktool.widgets import VerticalScrolledTkFrame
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
    CARGO: str = "__fleet_carrier_cargo__"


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
        self._set_data(
            key=_FleetCarrierGuiKeys.CARGO,
            value=FleetCarrierCargoData(),
            set_default_type=FleetCarrierCargoData,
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
    def cargo(self) -> FleetCarrierCargoData:
        """Get the current typed fleet-carrier cargo collection.

        ### Returns:
        FleetCarrierCargoData - Current cargo entries for other modules.
        """
        value: Optional[FleetCarrierCargoData] = self._get_data(
            key=_FleetCarrierGuiKeys.CARGO
        )
        if value is None:
            raise Raise.error(
                "Fleet-carrier cargo collection is not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return value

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
        commodities = msg.data.get("commodities", {})
        entries = (
            commodities.get("commodities", []) if isinstance(commodities, dict) else []
        )
        self.cargo.update_from_capi(entries)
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
            key="__overview_vars__", value={}, set_default_type=Dict[str, LabeledEntry]
        )
        self._set_data(
            key="__details_panel__",
            value=None,
            set_default_type=Optional[VerticalScrolledTkFrame],
        )
        self._set_data(
            key="__section_states__",
            value={
                "Identity": False,
                "Capacity": False,
                "Itinerary": False,
                "Finances": False,
                "Services": False,
                "Market": False,
                "Cargo": False,
            },
            set_default_type=Dict[str, bool],
        )
        self.configure(padding=2)
        self.__setup_ui()

    def update_display(self) -> None:
        """Refresh fleet-carrier summary values."""
        data = self.__gui.fleet_carrier_data
        name = data.get("name", {})
        capacity = data.get("capacity", {})
        values = {
            "Callsign": name.get("callsign", "") if isinstance(name, dict) else "",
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
        }
        for key, value in values.items():
            field = self.__overview_vars.get(key)
            if field is not None:
                field.set(str(value))
        self.__render_details()

    @property
    def __gui(self) -> FleetCarrierGui:
        """Get the backing GUI manager."""
        gui: Optional[FleetCarrierGui] = self._get_data(key="__gui__")
        if gui is None:
            raise Raise.error(
                "FleetCarrierGui reference not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return gui

    @property
    def __details_panel(self) -> VerticalScrolledTkFrame:
        """Get the fleet-carrier details panel."""
        panel: Optional[VerticalScrolledTkFrame] = self._get_data(
            key="__details_panel__", default_value=None
        )
        if panel is None:
            raise Raise.error(
                "Fleet-carrier details panel not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return panel

    @property
    def __overview_vars(self) -> Dict[str, LabeledEntry]:
        """Get overview field widgets."""
        fields: Optional[Dict[str, LabeledEntry]] = self._get_data(
            key="__overview_vars__", default_value=None
        )
        if fields is None:
            raise Raise.error(
                "Fleet-carrier overview fields not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return fields

    @property
    def __section_states(self) -> Dict[str, bool]:
        """Get collapsible section states."""
        states: Optional[Dict[str, bool]] = self._get_data(
            key="__section_states__", default_value=None
        )
        if states is None:
            raise Raise.error(
                "Fleet-carrier section states not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return states

    def __setup_ui(self) -> None:
        """Build the fleet-carrier summary layout."""
        inner = self._create_inner_frame()
        inner.columnconfigure(0, weight=1)
        inner.rowconfigure(1, weight=1)
        overview_frame = tk.LabelFrame(inner, padx=5, pady=5)
        overview_frame.grid(row=0, column=0, sticky=tk.EW, padx=5, pady=5)
        overview_frame.configure(text=" Overview ", font=("TkDefaultFont", 10, "bold"))
        overview_frame.columnconfigure(0, weight=1)
        for row, key in enumerate(
            (
                "Callsign",
                "System",
                "State",
                "Theme",
                "Balance",
                "Fuel",
                "Free Space",
            )
        ):
            field = LabeledEntry(
                overview_frame,
                label_text=f"{key}:",
                entry_width=40,
                read_only=True,
                label_width=20,
                entry_fill=True,
            )
            field.grid(row=row, column=0, sticky=tk.EW, padx=5, pady=2)
            field.label.configure(
                font=("TkDefaultFont", 9, "bold"), anchor=tk.W, justify=tk.LEFT
            )
            field.entry.configure(font=("TkDefaultFont", 9))
            field.set("-")
            self.__overview_vars[key] = field

        details_frame = tk.LabelFrame(inner, padx=5, pady=5)
        details_frame.grid(row=1, column=0, sticky=tk.NSEW, padx=5, pady=(0, 5))
        details_frame.configure(text=" Details ", font=("TkDefaultFont", 10, "bold"))
        panel = VerticalScrolledTkFrame(details_frame)
        panel.pack(expand=True, fill=tk.BOTH)
        self._set_data(key="__details_panel__", value=panel)

    def __detail_row(self, parent: tk.Widget, label: str, value: Any) -> None:
        """Render a single detail row."""
        row = LabeledEntry(
            parent,
            label_text=f"{label}:",
            entry_width=100,
            read_only=True,
            label_width=24,
            entry_fill=True,
        )
        row.pack(fill=tk.X, pady=1)
        row.label.configure(
            font=("TkDefaultFont", 9, "bold"), anchor=tk.W, justify=tk.LEFT
        )
        row.entry.configure(font=("TkDefaultFont", 9))
        row.set(self.__format_value(value))

    def __detail_section(
        self, parent: tk.Widget, title: str, expanded: bool = False
    ) -> None:
        """Render one collapsible detail section."""
        header = tk.Label(
            parent,
            text=f"{'⊟' if expanded else '⊞'} {title}",
            font=("TkDefaultFont", 10, "bold"),
            anchor=tk.W,
        )
        header.pack(fill=tk.X, pady=(8, 2))

        def on_click(_event: tk.Event, name: str = title) -> None:
            self.__toggle_section(name)

        header.bind("<Button-1>", on_click)
        ttk.Separator(parent, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=(0, 4))
        if expanded:
            content = tk.Frame(parent)
            content.pack(fill=tk.X, padx=4, pady=(0, 4))
            self.__render_section_content(content, title)

    def __render_section_content(self, parent: tk.Widget, title: str) -> None:
        """Render the selected fleet-carrier detail section."""
        data = self.__gui.fleet_carrier_data
        sections = {
            "Identity": data.get("name", {}),
            "Capacity": data.get("capacity", {}),
            "Itinerary": data.get("itinerary", {}),
            "Finances": {
                "finance": data.get("finance", {}),
                "market finances": data.get("marketFinances", {}),
                "blackmarket finances": data.get("blackmarketFinances", {}),
            },
            "Services": (
                data.get("market", {}).get("services", {})
                if isinstance(data.get("market"), dict)
                else {}
            ),
            "Market": data.get("commodities", {}),
            "Cargo": data.get("cargo", []),
        }
        values = sections.get(title, {})
        if title == "Cargo":
            self.__render_cargo(parent)
        elif isinstance(values, dict):
            self.__render_mapping(parent, values)
        elif isinstance(values, list):
            self.__detail_row(parent, title, f"{len(values)} entries")

    def __render_cargo(self, parent: tk.Widget) -> None:
        """Render cargo grouped by sorted category and localized name."""
        grouped: Dict[str, List[FleetCarrierCargoItemData]] = (
            self.__gui.cargo.grouped_items
        )
        if not grouped:
            self.__render_empty_row(parent, "No cargo data.")
            return
        for category, items in grouped.items():
            self.__detail_panel_section_row(parent, category)
            for item in items:
                self.__detail_row(parent, item.loc_name, str(item))

    def __detail_panel_section_row(self, parent: tk.Widget, title: str) -> None:
        """Render a cargo category header."""
        row_frame = tk.Frame(parent, relief=tk.RAISED, borderwidth=1)
        row_frame.pack(fill=tk.X, pady=(4, 2), padx=1)
        label = tk.Label(
            row_frame,
            text=title,
            font=("TkDefaultFont", 9, "bold"),
            anchor=tk.W,
            justify=tk.LEFT,
            padx=6,
            pady=2,
        )
        label.pack(fill=tk.X, expand=True)

    def __render_empty_row(self, parent: tk.Widget, text: str) -> None:
        """Render a placeholder for an empty cargo list."""
        value = tk.Label(parent, text=text, anchor=tk.W, justify=tk.LEFT)
        value.pack(fill=tk.X, pady=1)

    def __render_mapping(
        self, parent: tk.Widget, values: Dict[str, Any], prefix: str = ""
    ) -> None:
        """Render a mapping as labelled detail rows."""
        for key, value in values.items():
            label = f"{prefix}.{key}" if prefix else key
            if isinstance(value, dict):
                self.__render_mapping(parent, value, label)
            elif isinstance(value, list):
                self.__detail_row(parent, label, f"{len(value)} entries")
            else:
                self.__detail_row(parent, label, value)

    def __render_details(self) -> None:
        """Rebuild the fleet-carrier details panel."""
        panel = self.__details_panel
        for widget in panel.interior.winfo_children():
            widget.destroy()
        for title in (
            "Identity",
            "Capacity",
            "Itinerary",
            "Finances",
            "Services",
            "Market",
            "Cargo",
        ):
            self.__detail_section(
                panel.interior, title, self.__section_states.get(title, False)
            )

    def __toggle_section(self, title: str) -> None:
        """Toggle a detail section and refresh the panel."""
        self.__section_states[title] = not self.__section_states.get(title, False)
        self.__render_details()

    @staticmethod
    def __format_value(value: Any) -> str:
        """Format numeric CAPI values."""
        if isinstance(value, (int, float)):
            return f"{value:,}"
        return "" if value is None else str(value)


# #[EOF]#######################################################################
