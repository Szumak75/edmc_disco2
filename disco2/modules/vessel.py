# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-04-01

Purpose: Vessel processor and GUI module for ship state presentation.

Provides a dedicated processing pipeline for vessel-related journal records:
- VesselProcessor converts RawJournalMessage journal events into VesselData
  snapshots or deltas wrapped in VesselMessage.
- VesselGui maintains the current VesselData instance for the GUI and updates
  the tab title when the ship name or identifier changes.
- VesselFrame renders grouped vessel information, fitted modules, cargo
  inventory, and ShipLocker items inside the main dialog.
"""

# #[MODULES]###########################################################################
from inspect import currentframe
from queue import Empty
import threading
import tkinter as tk
import re

from tkinter import ttk
from typing import TYPE_CHECKING, Dict, List, Optional

from disco2.comm import DiscoMessage, MessageConsumerMixin
from disco2.comm.messages import RawJournalMessage, VesselMessage
from disco2.comm.queuetool_adapter import (
    DiscoMessageQueue,
    DiscoMessageQueueBridge,
    DiscoMessageWorker,
)
from disco2.data import LockerItemData, ModulesData, VesselData
from disco2.jsktoolbox.attribtool import NoDynamicAttributes, ReadOnlyClass
from disco2.jsktoolbox.basetool import BData, ThBaseObject
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin
from disco2.jsktoolbox.queuetool import MessageQueue
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.tktool import TkBase
from disco2.jsktoolbox.tktool.widgets import VerticalScrolledTkFrame
from disco2.modules.frame_mixin import ModuleFrameMixin
from disco2.widgets import LabeledEntry, TabbedForm

if TYPE_CHECKING:
    from disco2.core import App


# #[CLASSES]###########################################################################
class _FrameKeys(object, metaclass=ReadOnlyClass):
    """Internal BData storage keys for VesselFrame."""

    DETAILS_PANEL: str = "__details_panel__"
    GUI_REF: str = "__gui_ref__"
    OVERVIEW_VARS: str = "__overview_vars__"
    SECTION_STATES: str = "__section_states__"


class _GuiKeys(object, metaclass=ReadOnlyClass):
    """Internal BData storage keys for VesselGui."""

    FRAME_REF: str = "__frame_ref__"
    TAB_FORM: str = "__tab_form__"
    TAB_INDEX: str = "__tab_index__"
    VESSEL_DATA: str = "__vessel_data__"
    WORKER_RUNNING: str = "__worker_running__"
    WORKER_THREAD: str = "__worker_thread__"


class _ProcKeys(object, metaclass=ReadOnlyClass):
    """Internal BData storage keys for VesselProcessor."""

    DIALOG_QUEUE: str = "__dialog_queue__"
    BRIDGE: str = "__vessel_queue_bridge__"
    TRANSPORT_QUEUE: str = "__vessel_transport_queue__"


class VesselProcessor(ThBaseObject, LoggingComponentMixin, MessageConsumerMixin):
    """Processor translating raw journal events into VesselMessage payloads."""

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, app: "App", queue: Optional[MessageQueue] = None) -> None:
        """Initialize VesselProcessor.

        ### Arguments:
        * app: App - Application instance providing logger and debug flag.
        * queue: Optional[MessageQueue] - Optional input queue for raw messages.
        """
        self.attach_logger(server=app.logging_server, name=self._c_name)
        self._debug: bool = bool(app.debug)
        self._stop_event = threading.Event()
        self._thread: Optional[DiscoMessageWorker] = None
        self._init_consumer(queue)
        self._set_data(
            key=_ProcKeys.BRIDGE,
            value=None,
            set_default_type=None,
        )
        self._set_data(
            key=_ProcKeys.TRANSPORT_QUEUE,
            value=DiscoMessageQueue(),
            set_default_type=DiscoMessageQueue,
        )
        self._set_data(
            key=_ProcKeys.DIALOG_QUEUE,
            value=DiscoMessageQueue(),
            set_default_type=DiscoMessageQueue,
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def dialog_queue(self) -> MessageQueue:
        """Get the queue consumed by VesselGui.

        ### Returns:
        MessageQueue - Queue with VesselMessage objects.

        ### Raises:
        * RuntimeError: If dialog queue is not initialized.
        """
        queue_obj: Optional[MessageQueue] = self._get_data(
            key=_ProcKeys.DIALOG_QUEUE, default_value=None
        )
        if queue_obj is None:
            raise Raise.error(
                "VesselProcessor dialog queue not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue_obj

    # #[PUBLIC METHODS]####################################################################
    def process_message(self, msg: DiscoMessage) -> None:
        """Process an incoming message and emit VesselMessage when supported.

        ### Arguments:
        * msg: DiscoMessage - Incoming message from Dispatcher or test queue.
        """
        if not isinstance(msg, RawJournalMessage):
            return

        vessel_data = VesselData()
        vessel_data.update_from_event(msg.raw_data)
        if vessel_data.event is None:
            return

        self.dialog_queue.put(VesselMessage(vessel_data=vessel_data))

    def start(self) -> None:
        """Start the processor thread."""
        if self._thread and self._thread.is_alive():
            return

        if self._stop_event:
            self._stop_event.clear()
        transport_queue: Optional[MessageQueue] = self._get_data(
            key=_ProcKeys.TRANSPORT_QUEUE
        )
        if transport_queue is None:
            raise Raise.error(
                "Transport queue is not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        self._thread = DiscoMessageWorker(
            queue=transport_queue,
            processor=self,
            message_type=RawJournalMessage,
        )
        self._thread.start()
        bridge = DiscoMessageQueueBridge(
            source_queue=self.input_queue,
            target_queue=transport_queue,
        )
        self._set_data(key=_ProcKeys.BRIDGE, value=bridge)
        bridge.start()

    def stop(self) -> None:
        """Stop the processor thread."""
        if self._stop_event:
            self._stop_event.set()
        if self._thread and self._thread.is_alive():
            bridge: Optional[DiscoMessageQueueBridge] = self._get_data(
                key=_ProcKeys.BRIDGE
            )
            if bridge is not None:
                bridge.request_stop()
                bridge.join()
            self._thread.request_stop()
            self._thread.join(timeout=1.0)

    # #[PRIVATE METHODS]###################################################################
    def _run(self) -> None:
        """Main processor loop."""
        self.logger.message_info = "VesselProcessor worker started"
        if self._stop_event is None:
            self.logger.message_info = (
                "VesselProcessor stop event not initialized, exiting"
            )
            return
        while not self._stop_event.is_set():
            try:
                msg = self.input_queue.get(timeout=0.2)
                self.process_message(msg)
            except Empty:
                continue
        self.logger.message_info = "VesselProcessor worker stopped"


class VesselGui(LoggingComponentMixin, MessageConsumerMixin):
    """GUI-side vessel state manager used by the main dialog."""

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, app: "App", dialog_queue: MessageQueue) -> None:
        """Initialize VesselGui.

        ### Arguments:
        * app: App - Application instance used for logging.
        * dialog_queue: MessageQueue - Queue consumed from VesselProcessor.
        """
        self.attach_logger(server=app.logging_server, name=self._c_name)
        self._init_consumer(dialog_queue)
        self._set_data(
            key=_GuiKeys.FRAME_REF,
            value=None,
            set_default_type=Optional[object],
        )
        self._set_data(
            key=_GuiKeys.TAB_FORM,
            value=None,
            set_default_type=Optional[TabbedForm],
        )
        self._set_data(
            key=_GuiKeys.TAB_INDEX,
            value=None,
            set_default_type=Optional[int],
        )
        self._set_data(
            key=_GuiKeys.VESSEL_DATA,
            value=VesselData(),
            set_default_type=VesselData,
        )
        self._set_data(
            key=_GuiKeys.WORKER_RUNNING,
            value=False,
            set_default_type=bool,
        )
        self._set_data(
            key=_GuiKeys.WORKER_THREAD,
            value=None,
            set_default_type=Optional[threading.Thread],
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def tab_title(self) -> str:
        """Get the current notebook tab title.

        ### Returns:
        str - Computed title based on current VesselData.
        """
        ship_name: Optional[str] = self.vessel_data.ship_name
        ship_ident: Optional[str] = self.vessel_data.ship_ident
        if not ship_name:
            return "Vessel"
        title: str = f"{ship_name}"
        if ship_ident:
            title = f"{title} [{ship_ident}]"
        return title

    @property
    def vessel_data(self) -> VesselData:
        """Get the current GUI vessel state.

        ### Returns:
        VesselData - Current vessel state.

        ### Raises:
        * RuntimeError: If vessel data storage is not initialized.
        """
        vessel_data: Optional[VesselData] = self._get_data(
            key=_GuiKeys.VESSEL_DATA, default_value=None
        )
        if vessel_data is None:
            raise Raise.error(
                "VesselGui vessel data not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return vessel_data

    # #[PUBLIC METHODS]####################################################################
    def create_frame(self, parent: tk.Widget) -> "VesselFrame":
        """Create the GUI frame used to display vessel information.

        ### Arguments:
        * parent: tk.Widget - Parent widget for the frame.

        ### Returns:
        VesselFrame - Created vessel frame.
        """
        frame = VesselFrame(parent=parent, gui=self)
        self._set_data(key=_GuiKeys.FRAME_REF, value=frame)
        self.__refresh_frame()
        return frame

    def process_message(self, msg: DiscoMessage) -> None:
        """Process GUI-side vessel updates.

        ### Arguments:
        * msg: DiscoMessage - Message emitted by VesselProcessor.
        """
        if not isinstance(msg, VesselMessage):
            return

        self.vessel_data.update_from_vessel(msg.vessel_data)
        self.__schedule_refresh()

    def set_tab_binding(self, tab_form: TabbedForm, tab_index: int) -> None:
        """Bind this GUI instance to a notebook tab.

        ### Arguments:
        * tab_form: TabbedForm - Notebook used in the main dialog.
        * tab_index: int - Index of the vessel tab.
        """
        self._set_data(key=_GuiKeys.TAB_FORM, value=tab_form)
        self._set_data(key=_GuiKeys.TAB_INDEX, value=tab_index)
        self.__update_tab_title()

    def start_worker(self) -> None:
        """Start the GUI worker thread."""
        thread: Optional[threading.Thread] = self._get_data(
            key=_GuiKeys.WORKER_THREAD, default_value=None
        )
        if thread and thread.is_alive():
            return

        self._set_data(key=_GuiKeys.WORKER_RUNNING, value=True, set_default_type=bool)
        worker = threading.Thread(
            target=self._run,
            name="VesselGui-Worker",
            daemon=True,
        )
        self._set_data(
            key=_GuiKeys.WORKER_THREAD,
            value=worker,
        )
        worker.start()

    def stop(self) -> None:
        """Stop the GUI worker thread."""
        self._set_data(key=_GuiKeys.WORKER_RUNNING, value=False, set_default_type=bool)
        thread: Optional[threading.Thread] = self._get_data(
            key=_GuiKeys.WORKER_THREAD, default_value=None
        )
        if thread and thread.is_alive():
            thread.join(timeout=1.0)

    # #[PRIVATE METHODS]###################################################################
    def _run(self) -> None:
        """Worker loop consuming VesselMessage objects."""
        self.logger.message_info = "VesselGui worker started"
        while self._get_data(key=_GuiKeys.WORKER_RUNNING, default_value=False):
            try:
                msg = self.input_queue.get(timeout=0.2)
                self.process_message(msg)
            except Empty:
                continue
        self.logger.message_info = "VesselGui worker stopped"

    def __refresh_frame(self) -> None:
        """Refresh the bound frame and tab title."""
        frame: Optional[VesselFrame] = self._get_data(
            key=_GuiKeys.FRAME_REF, default_value=None
        )
        if frame is not None:
            frame.update_display()
        self.__update_tab_title()

    def __schedule_refresh(self) -> None:
        """Schedule a GUI refresh on the Tk main thread when possible."""
        frame: Optional[VesselFrame] = self._get_data(
            key=_GuiKeys.FRAME_REF, default_value=None
        )
        if frame is not None:
            frame.after(0, self.__refresh_frame)

    def __update_tab_title(self) -> None:
        """Update the notebook tab title to reflect current ship identity."""
        tab_form: Optional[TabbedForm] = self._get_data(
            key=_GuiKeys.TAB_FORM, default_value=None
        )
        tab_index: Optional[int] = self._get_data(
            key=_GuiKeys.TAB_INDEX, default_value=None
        )
        if tab_form is None or tab_index is None:
            return
        tab_form.set_tab_title(tab_index, self.tab_title)


class VesselFrame(ModuleFrameMixin, ttk.Frame, TkBase, BData):
    """Notebook frame showing the current vessel state."""

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, parent: tk.Widget, gui: VesselGui) -> None:
        """Initialize VesselFrame.

        ### Arguments:
        * parent: tk.Widget - Parent widget for the frame.
        * gui: VesselGui - Backing GUI manager instance.
        """
        super().__init__(master=parent)
        self._set_data(key=_FrameKeys.GUI_REF, value=gui, set_default_type=VesselGui)
        self._set_data(
            key=_FrameKeys.DETAILS_PANEL,
            value=None,
            set_default_type=Optional[VerticalScrolledTkFrame],
        )
        self._set_data(
            key=_FrameKeys.OVERVIEW_VARS,
            value={},
            set_default_type=Dict[str, LabeledEntry],
        )
        self._set_data(
            key=_FrameKeys.SECTION_STATES,
            value={
                "Cargo Inventory": False,
                "Modules": False,
                "Ship Locker": False,
            },
            set_default_type=Dict[str, bool],
        )

        # Configure frame appearance
        self.configure(padding=2)

        # Create UI components (placeholder)
        self.__setup_ui()

    # #[PUBLIC METHODS]####################################################################
    def update_display(self) -> None:
        """Refresh all displayed vessel information from the bound VesselGui."""
        vessel: VesselData = self.__gui.vessel_data

        overview_data: Dict[str, str] = {
            "Cargo Capacity": self.__format_int(vessel.cargo_capacity),
            "Hull Health": self.__format_float(vessel.hull_health),
            "Max Jump Range": self.__format_float(vessel.max_jump_range),
            "Modules Value": self.__format_int(vessel.modules_value),
            "Rebuy": self.__format_int(vessel.rebuy),
            "Ship ID": self.__format_int(vessel.ship_id),
            "Ship Ident": vessel.ship_ident or "",
            "Ship Name": vessel.ship_name or "",
            "Ship Type": (vessel.ship_localised or vessel.ship or ""),
            "Unladen Mass": self.__format_float(vessel.unladen_mass),
            "Vessel Scope": vessel.vessel or "",
        }
        for key, value in overview_data.items():
            widget: Optional[LabeledEntry] = self.__overview_vars.get(key)
            if widget is not None:
                widget.set(value)

        self.__render_details()

    # #[PRIVATE PROPERTIES]################################################################
    @property
    def __details_panel(self) -> VerticalScrolledTkFrame:
        """Get the vessel details scrolled panel.

        ### Returns:
        VerticalScrolledTkFrame - Vessel details scrolled panel.

        ### Raises:
        * RuntimeError: If panel was not initialized.
        """
        panel: Optional[VerticalScrolledTkFrame] = self._get_data(
            key=_FrameKeys.DETAILS_PANEL, default_value=None
        )
        if panel is None:
            raise Raise.error(
                "Details panel not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return panel

    @property
    def __gui(self) -> VesselGui:
        """Get the bound VesselGui instance.

        ### Returns:
        VesselGui - Bound VesselGui instance.

        ### Raises:
        * RuntimeError: If GUI reference is not initialized.
        """
        gui: Optional[VesselGui] = self._get_data(
            key=_FrameKeys.GUI_REF, default_value=None
        )
        if gui is None:
            raise Raise.error(
                "VesselGui reference not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return gui

    @property
    def __overview_vars(self) -> Dict[str, LabeledEntry]:
        """Get overview labeled entry widgets.

        ### Returns:
        Dict[str, LabeledEntry] - Mapping of overview labels to widgets.
        """
        widgets: Optional[Dict[str, LabeledEntry]] = self._get_data(
            key=_FrameKeys.OVERVIEW_VARS, default_value=None
        )
        if widgets is None:
            widgets = {}
            self._set_data(
                key=_FrameKeys.OVERVIEW_VARS,
                value=widgets,
                set_default_type=Dict[str, LabeledEntry],
            )
        return widgets

    @property
    def __section_states(self) -> Dict[str, bool]:
        """Get collapsible section states.

        ### Returns:
        Dict[str, bool] - Mapping of section titles to expanded state.
        """
        states: Optional[Dict[str, bool]] = self._get_data(
            key=_FrameKeys.SECTION_STATES, default_value=None
        )
        if states is None:
            states = {}
            self._set_data(
                key=_FrameKeys.SECTION_STATES,
                value=states,
                set_default_type=Dict[str, bool],
            )
        return states

    # #[PRIVATE METHODS]###################################################################
    def __add_section_content(self, parent: tk.Widget, title: str) -> None:
        """Render the content rows for a named section.

        ### Arguments:
        * parent: tk.Widget - Parent container for generated rows.
        * title: str - Section title to render.
        """
        vessel: VesselData = self.__gui.vessel_data
        if title == "Cargo Inventory":
            self.__render_inventory_rows(parent, vessel)
        elif title == "Modules":
            self.__render_module_rows(parent, vessel)
        elif title == "Ship Locker":
            self.__render_locker_rows(parent, vessel)

    def __setup_ui(self) -> None:
        """Build the vessel frame layout."""

        inner_frame = self._create_inner_frame()

        inner_frame.columnconfigure(0, weight=1)
        inner_frame.rowconfigure(0, weight=0)
        inner_frame.rowconfigure(1, weight=1)

        overview_frame = tk.LabelFrame(inner_frame, padx=5, pady=5)
        overview_frame.grid(row=0, column=0, sticky=tk.EW, padx=5, pady=5)
        overview_frame.configure(text=" Overview ", font=("TkDefaultFont", 10, "bold"))
        overview_frame.columnconfigure(0, weight=1)

        for row_index, key in enumerate(
            [
                "Ship Name",
                "Ship Ident",
                "Ship Type",
                "Ship ID",
                "Cargo Capacity",
                "Hull Health",
                "Modules Value",
                "Rebuy",
                "Max Jump Range",
                "Unladen Mass",
                "Vessel Scope",
            ]
        ):
            widget = LabeledEntry(
                overview_frame,
                label_text=f"{key}:",
                entry_width=40,
                read_only=True,
                label_width=18,
                entry_fill=True,
            )
            widget.grid(row=row_index, column=0, sticky=tk.EW, padx=4, pady=2)
            widget.label.configure(
                font=("TkDefaultFont", 9, "bold"), anchor=tk.W, justify=tk.LEFT
            )
            widget.entry.configure(font=("TkDefaultFont", 9))
            widget.set("-")
            self.__overview_vars[key] = widget

        details_frame = tk.LabelFrame(inner_frame, padx=5, pady=5)
        details_frame.grid(row=1, column=0, sticky=tk.NSEW, padx=5, pady=(0, 5))
        details_frame.configure(text=" Details ", font=("TkDefaultFont", 10, "bold"))

        panel = VerticalScrolledTkFrame(details_frame)
        panel.pack(expand=True, fill=tk.BOTH)
        self._set_data(
            key=_FrameKeys.DETAILS_PANEL,
            value=panel,
        )

        self.update_display()

    def __detail_panel_row(
        self, parent: tk.Widget, label_text: str, value_text: str
    ) -> None:
        """Create a single details row.

        ### Arguments:
        * parent: tk.Widget - Parent container.
        * label_text: str - Left-side label text.
        * value_text: str - Right-side value text.
        """
        row = LabeledEntry(
            parent,
            label_text=f"{label_text}:",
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
        row.set(value_text)

    def __detail_panel_section_row(self, parent: tk.Widget, title: str) -> None:
        """Create a highlighted category row inside a details section.

        ### Arguments:
        * parent: tk.Widget - Parent container.
        * title: str - Category title text.
        """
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

    def __detail_section(
        self, parent: tk.Widget, title: str, expanded: bool = False
    ) -> None:
        """Render a collapsible detail section.

        ### Arguments:
        * parent: tk.Widget - Parent container.
        * title: str - Section title.
        * expanded: bool - Expansion state flag. Defaults to False.
        """
        header_frame = tk.Frame(parent, relief=tk.FLAT, borderwidth=0)
        header_frame.pack(fill=tk.X, pady=(8, 2))

        icon: str = "⊟" if expanded else "⊞"
        header = tk.Label(
            header_frame,
            text=f"{icon} {title}",
            font=("TkDefaultFont", 10, "bold"),
            anchor=tk.W,
        )
        header.pack(side=tk.LEFT, fill=tk.X, expand=True)
        header.bind(
            "<Button-1>", lambda _event, section=title: self.__toggle_section(section)
        )

        separator = ttk.Separator(parent, orient=tk.HORIZONTAL)
        separator.pack(fill=tk.X, pady=(0, 4))

        if expanded:
            content_frame = tk.Frame(parent, relief=tk.FLAT, borderwidth=0)
            content_frame.pack(fill=tk.X, padx=4, pady=(0, 4))
            self.__add_section_content(content_frame, title)

    def __format_float(self, value: Optional[float]) -> str:
        """Format optional float values for display.

        ### Arguments:
        * value: Optional[float] - Value to format.

        ### Returns:
        str - Formatted string.
        """
        if value is None:
            return ""
        return f"{value:.2f}"

    def __format_int(self, value: Optional[int]) -> str:
        """Format optional integer values for display.

        ### Arguments:
        * value: Optional[int] - Value to format.

        ### Returns:
        str - Formatted string.
        """
        if value is None:
            return ""
        return f"{value:,}"

    def __render_details(self) -> None:
        """Rebuild the lower details panel."""
        panel: VerticalScrolledTkFrame = self.__details_panel
        for widget in panel.interior.winfo_children():
            widget.destroy()

        for title in ("Cargo Inventory", "Modules", "Ship Locker"):
            self.__detail_section(
                parent=panel.interior,
                title=title,
                expanded=self.__section_states.get(title, False),
            )

    def __render_empty_row(self, parent: tk.Widget, text: str) -> None:
        """Render a placeholder row for empty sections.

        ### Arguments:
        * parent: tk.Widget - Parent container.
        * text: str - Placeholder message.
        """
        row_frame = tk.Frame(parent, relief=tk.FLAT, borderwidth=0)
        row_frame.pack(fill=tk.X, pady=1)
        value = tk.Label(
            row_frame,
            text=text,
            font=("TkDefaultFont", 9),
            anchor=tk.W,
            justify=tk.LEFT,
            wraplength=760,
        )
        value.pack(side=tk.LEFT, fill=tk.X, expand=True)

    def __render_inventory_rows(self, parent: tk.Widget, vessel: VesselData) -> None:
        """Render cargo inventory rows.

        ### Arguments:
        * parent: tk.Widget - Parent container.
        * vessel: VesselData - Source vessel data.
        """
        if not vessel.inventory:
            self.__render_empty_row(parent, "No cargo inventory data.")
            return

        for item in sorted(
            vessel.inventory,
            key=lambda entry: ((entry.name or "").lower(), -(entry.count or 0)),
        ):
            name: str = ItemNameHelper.format_item_name(item.name)
            count: int = item.count if item.count is not None else 0
            stolen: int = item.stolen if item.stolen is not None else 0
            value_parts: List[str] = [f"{count}"]
            if stolen:
                value_parts.append(f"Stolen {stolen}")
            self.__detail_panel_row(parent, name, " | ".join(value_parts))

    def __render_locker_rows(self, parent: tk.Widget, vessel: VesselData) -> None:
        """Render Ship Locker rows grouped by category.

        ### Arguments:
        * parent: tk.Widget - Parent container.
        * vessel: VesselData - Source vessel data.
        """
        if not vessel.items:
            self.__render_empty_row(parent, "No ShipLocker data.")
            return

        grouped: Dict[str, List[LockerItemData]] = {}
        for item in vessel.items:
            category: str = item.category or "other"
            grouped.setdefault(category, []).append(item)

        for category in sorted(grouped):
            self.__detail_panel_section_row(parent, category.title())
            for item in sorted(
                grouped[category],
                key=lambda entry: (entry.name_localised or entry.name or "").lower(),
            ):
                name: str = item.name_localised or ItemNameHelper.format_item_name(
                    item.name
                )
                count: int = item.count if item.count is not None else 0
                self.__detail_panel_row(parent, name, f"{count}")

    def __format_module_line(self, module: ModulesData) -> str:
        """Format a single module line.

        ### Arguments:
        * module: ModulesData - Module to format.

        ### Returns:
        str - Formatted module description.
        """
        item_name: str = module.item_localised or ItemNameHelper.format_item_value(
            module.item
        )
        details: List[str] = []
        if module.priority is not None:
            details.append(f"prio: {module.priority}")
        if module.health is not None:
            details.append(f"health: {module.health:.2f}")
        if module.value is not None:
            details.append(f"value: {module.value:,}")
        if module.on is not None:
            details.append("on" if module.on else "off")
        if module.engineering and module.engineering.blueprint_name:
            details.append(
                f"eng: {ItemNameHelper.format_item_value(module.engineering.blueprint_name)}"
            )
        suffix: str = f" ({', '.join(details)})" if details else ""
        return f"{item_name}{suffix}"

    def __render_module_rows(self, parent: tk.Widget, vessel: VesselData) -> None:
        """Render modules grouped by slot category.

        ### Arguments:
        * parent: tk.Widget - Parent container.
        * vessel: VesselData - Source vessel data.
        """
        if not vessel.modules:
            self.__render_empty_row(parent, "No loadout data.")
            return

        grouped: Dict[str, List[ModulesData]] = {}
        for module in vessel.modules:
            slot: str = (module.slot or "").lower()
            if slot.startswith("hardpoint"):
                category = "Hardpoints"
            elif slot.startswith("utility"):
                category = "Utility"
            elif slot.startswith("slot"):
                category = "Internal"
            elif slot.startswith("military"):
                category = "Military"
            elif slot:
                category = "Core / Other"
            else:
                category = "Unknown"
            grouped.setdefault(category, []).append(module)

        for category in sorted(grouped):
            self.__detail_panel_section_row(parent, category)
            for module in sorted(
                grouped[category],
                key=lambda entry: (
                    entry.slot or "",
                    entry.item_localised or entry.item or "",
                ),
            ):
                slot_name: str = ItemNameHelper.format_slot_name(module.slot)
                self.__detail_panel_row(
                    parent, slot_name, self.__format_module_line(module)
                )

    def __toggle_section(self, title: str) -> None:
        """Toggle a detail section and refresh the panel.

        ### Arguments:
        * title: str - Section title to toggle.
        """
        states: Dict[str, bool] = self.__section_states
        states[title] = not states.get(title, False)
        self.__render_details()


class ItemNameHelper(NoDynamicAttributes):
    """Helper class for consistent item name formatting across the vessel frame."""

    @staticmethod
    def format_item_value(item: Optional[str]) -> str:
        """Format a module item value string for display.

        Removes known prefixes (e.g. 'int_') and converts the remaining
        underscore-separated, CamelCase or alphanumeric string into a
        human-readable, title-cased phrase.

        ### Arguments:
        * item: Optional[str] - Raw item value string.

        ### Returns:
        str - Formatted item name.
        """
        if not item:
            return "-"
        if item.startswith("int_"):
            item = item[4:]
        elif item.startswith("htp_"):
            item = item[4:]
        return ItemNameHelper.format_slot_name(item)

    @staticmethod
    def format_slot_name(slot: Optional[str]) -> str:
        """Format a module slot name for display.

        ### Arguments:
        * slot: Optional[str] - Raw slot identifier.

        ### Returns:
        str - Formatted slot name.
        """
        if not slot:
            return "-"
        slot_name: str = re.sub(
            r"(?<=[a-z])(?=[A-Z])|(?<=[a-zA-Z])(?=[0-9])|(?<=[0-9])(?=[a-zA-Z])",
            " ",
            slot,
        )
        slot_name = slot_name.replace("_", " ")
        return slot_name.title()

    @staticmethod
    def format_item_name(name: Optional[str]) -> str:
        """Format an item name for display.

        ### Arguments:
        * name: Optional[str] - Raw item identifier.

        ### Returns:
        str - Formatted item name.
        """
        if not name:
            return "-"
        item_name: str = name
        return item_name.title()


# #[EOF]#######################################################################
