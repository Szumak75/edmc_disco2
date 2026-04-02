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
from queue import Empty, Queue
import threading
import tkinter as tk

from tkinter import ttk
from typing import TYPE_CHECKING, Dict, List, Optional

from disco2.comm import DiscoMessage, MessageConsumerMixin
from disco2.comm.messages import RawJournalMessage, VesselMessage
from disco2.data import LockerItemData, ModulesData, VesselData
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData, ThBaseObject
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.tktool import TkBase
from disco2.jsktoolbox.tktool.widgets import VerticalScrolledTkFrame
from disco2.widgets import TabbedForm

if TYPE_CHECKING:
    from disco2.core import App


# #[CLASSES]###########################################################################
class _FrameKeys(object, metaclass=ReadOnlyClass):
    """Internal BData storage keys for VesselFrame."""

    CARGO_TEXT: str = "__cargo_text__"
    GUI_REF: str = "__gui_ref__"
    LOCKER_TEXT: str = "__locker_text__"
    MODULES_TEXT: str = "__modules_text__"
    OVERVIEW_VARS: str = "__overview_vars__"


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


class VesselProcessor(ThBaseObject, LoggingComponentMixin, MessageConsumerMixin):
    """Processor translating raw journal events into VesselMessage payloads."""

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, app: "App", queue: Optional[Queue] = None) -> None:
        """Initialize VesselProcessor.

        ### Arguments:
        * app: App - Application instance providing logger and debug flag.
        * queue: Optional[Queue] - Optional input queue for raw messages.
        """
        self.attach_logger(server=app.logging_server, name=self._c_name)
        self._debug: bool = bool(app.debug)
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._init_consumer(queue)
        self._set_data(
            key=_ProcKeys.DIALOG_QUEUE,
            value=Queue(),
            set_default_type=Queue,
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def dialog_queue(self) -> Queue:
        """Get the queue consumed by VesselGui.

        ### Returns:
        Queue - Queue with VesselMessage objects.

        ### Raises:
        * RuntimeError: If dialog queue is not initialized.
        """
        queue_obj: Optional[Queue] = self._get_data(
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
        self._thread = threading.Thread(
            target=self._run,
            name="VesselProcessor-Thread",
            daemon=False,
        )
        self._thread.start()

    def stop(self) -> None:
        """Stop the processor thread."""
        if self._stop_event:
            self._stop_event.set()
        if self._thread and self._thread.is_alive():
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
    def __init__(self, app: "App", dialog_queue: Queue) -> None:
        """Initialize VesselGui.

        ### Arguments:
        * app: App - Application instance used for logging.
        * dialog_queue: Queue - Queue consumed from VesselProcessor.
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
        title = f"{ship_name}"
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


class VesselFrame(ttk.Frame, TkBase, BData):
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
            key=_FrameKeys.CARGO_TEXT,
            value=None,
            set_default_type=Optional[tk.Text],
        )
        self._set_data(
            key=_FrameKeys.LOCKER_TEXT,
            value=None,
            set_default_type=Optional[tk.Text],
        )
        self._set_data(
            key=_FrameKeys.MODULES_TEXT,
            value=None,
            set_default_type=Optional[tk.Text],
        )
        self._set_data(
            key=_FrameKeys.OVERVIEW_VARS,
            value={},
            set_default_type=Dict[str, tk.StringVar],
        )

        # Configure frame appearance
        self.configure(padding=2)

        # Create UI components (placeholder)
        self.__setup_ui()

    # #[PUBLIC METHODS]####################################################################
    def update_display(self) -> None:
        """Refresh all displayed vessel information from the bound VesselGui."""
        vessel = self.__gui.vessel_data

        overview_data = {
            "Cargo Capacity": self.__format_int(vessel.cargo_capacity),
            "Hull Health": self.__format_float(vessel.hull_health),
            "Max Jump Range": self.__format_float(vessel.max_jump_range),
            "Modules Value": self.__format_int(vessel.modules_value),
            "Rebuy": self.__format_int(vessel.rebuy),
            "Ship ID": self.__format_int(vessel.ship_id),
            "Ship Ident": vessel.ship_ident or "-",
            "Ship Name": vessel.ship_name or "-",
            "Ship Type": (vessel.ship_localised or vessel.ship or "-"),
            "Unladen Mass": self.__format_float(vessel.unladen_mass),
            "Vessel Scope": vessel.vessel or "-",
        }
        for key, value in overview_data.items():
            self.__overview_vars.get(key, tk.StringVar()).set(value)

        self.__set_text(self.__cargo_text, self.__format_inventory(vessel))
        self.__set_text(self.__locker_text, self.__format_locker(vessel))
        self.__set_text(self.__modules_text, self.__format_modules(vessel))

    # #[PRIVATE PROPERTIES]################################################################
    @property
    def __cargo_text(self) -> tk.Text:
        """Get the cargo text widget.

        ### Returns:
        tk.Text - Cargo text widget.

        ### Raises:
        * RuntimeError: If widget was not initialized.
        """
        widget: Optional[tk.Text] = self._get_data(
            key=_FrameKeys.CARGO_TEXT, default_value=None
        )
        if widget is None:
            raise Raise.error(
                "Cargo text widget not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return widget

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
    def __locker_text(self) -> tk.Text:
        """Get the locker text widget.

        ### Returns:
        tk.Text - Locker text widget.

        ### Raises:
        * RuntimeError: If widget was not initialized.
        """
        widget: Optional[tk.Text] = self._get_data(
            key=_FrameKeys.LOCKER_TEXT, default_value=None
        )
        if widget is None:
            raise Raise.error(
                "Locker text widget not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return widget

    @property
    def __modules_text(self) -> tk.Text:
        """Get the modules text widget.

        ### Returns:
        tk.Text - Modules text widget.

        ### Raises:
        * RuntimeError: If widget was not initialized.
        """
        widget: Optional[tk.Text] = self._get_data(
            key=_FrameKeys.MODULES_TEXT, default_value=None
        )
        if widget is None:
            raise Raise.error(
                "Modules text widget not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return widget

    @property
    def __overview_vars(self) -> Dict[str, tk.StringVar]:
        """Get overview string variables.

        ### Returns:
        Dict[str, tk.StringVar] - Mapping of overview labels to StringVar objects.
        """
        vars_dict: Optional[Dict[str, tk.StringVar]] = self._get_data(
            key=_FrameKeys.OVERVIEW_VARS, default_value=None
        )
        if vars_dict is None:
            vars_dict = {}
            self._set_data(
                key=_FrameKeys.OVERVIEW_VARS,
                value=vars_dict,
                set_default_type=Dict[str, tk.StringVar],
            )
        return vars_dict

    # #[PRIVATE METHODS]###################################################################
    def __build_section(self, parent: tk.Widget, title: str) -> ttk.LabelFrame:
        """Create a styled section frame.

        ### Arguments:
        * parent: tk.Widget - Parent widget.
        * title: str - Section title.

        ### Returns:
        ttk.LabelFrame - Created section frame.
        """
        frame = ttk.LabelFrame(parent, text=title)
        frame.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)
        return frame

    def __build_text(self, parent: tk.Widget) -> tk.Text:
        """Create a read-only multiline text widget.

        ### Arguments:
        * parent: tk.Widget - Parent widget.

        ### Returns:
        tk.Text - Configured read-only text widget.
        """
        widget = tk.Text(parent, height=10, wrap=tk.WORD)
        widget.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)
        widget.configure(state=tk.DISABLED)
        return widget

    def __setup_ui(self) -> None:
        """Build the vessel frame layout."""

        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        # Create inner frame with groove border
        inner_frame = tk.Frame(
            self,
            relief=tk.GROOVE,
            # relief=tk.FLAT,
            borderwidth=2,
        )
        inner_frame.grid(row=0, column=0, sticky=tk.NSEW, padx=0, pady=0)

        inner_frame.columnconfigure(0, weight=1)
        inner_frame.rowconfigure(0, weight=1)

        panel = VerticalScrolledTkFrame(inner_frame)
        panel.grid(row=0, column=0, sticky=tk.NSEW)

        overview_frame = self.__build_section(panel.interior, "Overview")
        overview_frame.columnconfigure(1, weight=1)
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
            label = ttk.Label(overview_frame, text=f"{key}:")
            label.grid(row=row_index, column=0, sticky=tk.W, padx=4, pady=2)
            var = tk.StringVar(value="-")
            ttk.Label(overview_frame, textvariable=var).grid(
                row=row_index,
                column=1,
                sticky=tk.W,
                padx=4,
                pady=2,
            )
            self.__overview_vars[key] = var

        cargo_frame = self.__build_section(panel.interior, "Cargo Inventory")
        self._set_data(
            key=_FrameKeys.CARGO_TEXT,
            value=self.__build_text(cargo_frame),
        )

        modules_frame = self.__build_section(panel.interior, "Modules")
        self._set_data(
            key=_FrameKeys.MODULES_TEXT,
            value=self.__build_text(modules_frame),
        )

        locker_frame = self.__build_section(panel.interior, "Ship Locker")
        self._set_data(
            key=_FrameKeys.LOCKER_TEXT,
            value=self.__build_text(locker_frame),
        )

        self.update_display()

    def __format_float(self, value: Optional[float]) -> str:
        """Format optional float values for display.

        ### Arguments:
        * value: Optional[float] - Value to format.

        ### Returns:
        str - Formatted string.
        """
        if value is None:
            return "-"
        return f"{value:.2f}"

    def __format_int(self, value: Optional[int]) -> str:
        """Format optional integer values for display.

        ### Arguments:
        * value: Optional[int] - Value to format.

        ### Returns:
        str - Formatted string.
        """
        if value is None:
            return "-"
        return f"{value:,}"

    def __format_inventory(self, vessel: VesselData) -> str:
        """Format cargo inventory grouped as a flat list.

        ### Arguments:
        * vessel: VesselData - Source vessel data.

        ### Returns:
        str - Formatted cargo representation.
        """
        if not vessel.inventory:
            return "No cargo inventory data."

        lines: List[str] = []
        for item in sorted(
            vessel.inventory,
            key=lambda entry: ((entry.name or "").lower(), -(entry.count or 0)),
        ):
            name = item.name or "-"
            count = item.count if item.count is not None else 0
            stolen = item.stolen if item.stolen is not None else 0
            suffix = f" (stolen: {stolen})" if stolen else ""
            lines.append(f"{name}: {count}{suffix}")
        return "\n".join(lines)

    def __format_locker(self, vessel: VesselData) -> str:
        """Format ShipLocker items grouped by category.

        ### Arguments:
        * vessel: VesselData - Source vessel data.

        ### Returns:
        str - Formatted ShipLocker representation.
        """
        if not vessel.items:
            return "No ShipLocker data."

        grouped: Dict[str, List[LockerItemData]] = {}
        for item in vessel.items:
            category = item.category or "other"
            grouped.setdefault(category, []).append(item)

        lines: List[str] = []
        for category in sorted(grouped):
            if lines:
                lines.append("")
            lines.append(category.title())
            for item in sorted(
                grouped[category],
                key=lambda entry: (entry.name_localised or entry.name or "").lower(),
            ):
                name = item.name_localised or item.name or "-"
                count = item.count if item.count is not None else 0
                lines.append(f"  {name}: {count}")
        return "\n".join(lines)

    def __format_module_line(self, module: ModulesData) -> str:
        """Format a single module line.

        ### Arguments:
        * module: ModulesData - Module to format.

        ### Returns:
        str - Formatted module description.
        """
        item_name = module.item_localised or module.item or "-"
        details: List[str] = []
        if module.priority is not None:
            details.append(f"prio {module.priority}")
        if module.health is not None:
            details.append(f"health {module.health:.2f}")
        if module.value is not None:
            details.append(f"value {module.value:,}")
        if module.on is not None:
            details.append("on" if module.on else "off")
        if module.engineering and module.engineering.blueprint_name:
            details.append(f"eng {module.engineering.blueprint_name}")
        suffix = f" ({', '.join(details)})" if details else ""
        return f"{item_name}{suffix}"

    def __format_modules(self, vessel: VesselData) -> str:
        """Format modules grouped by slot category.

        ### Arguments:
        * vessel: VesselData - Source vessel data.

        ### Returns:
        str - Formatted module representation.
        """
        if not vessel.modules:
            return "No loadout data."

        grouped: Dict[str, List[ModulesData]] = {}
        for module in vessel.modules:
            slot = (module.slot or "").lower()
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

        lines: List[str] = []
        for category in sorted(grouped):
            if lines:
                lines.append("")
            lines.append(category)
            for module in sorted(
                grouped[category],
                key=lambda entry: (
                    entry.slot or "",
                    entry.item_localised or entry.item or "",
                ),
            ):
                slot_name = module.slot or "-"
                lines.append(f"  {slot_name}: {self.__format_module_line(module)}")
        return "\n".join(lines)

    def __set_text(self, widget: tk.Text, text: str) -> None:
        """Replace the contents of a read-only text widget.

        ### Arguments:
        * widget: tk.Text - Target widget.
        * text: str - New text content.
        """
        widget.configure(state=tk.NORMAL)
        widget.delete("1.0", tk.END)
        widget.insert("1.0", text)
        widget.configure(state=tk.DISABLED)


# #[EOF]#######################################################################
