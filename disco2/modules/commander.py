# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Commander CAPI snapshot GUI module.
"""

from inspect import currentframe
from queue import Empty
import threading
import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING, Any, Dict, Optional

from disco2.comm import DiscoMessage, MessageConsumerMixin
from disco2.comm.messages import CommanderDataMessage
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin
from disco2.jsktoolbox.queuetool import MessageQueue
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.tktool import TkBase
from disco2.jsktoolbox.tktool.widgets import VerticalScrolledTkFrame
from disco2.modules.frame_mixin import ModuleFrameMixin
from disco2.widgets import LabeledEntry, TabbedForm

if TYPE_CHECKING:
    from disco2.core import App


class _CommanderGuiKeys(object, metaclass=ReadOnlyClass):
    """Internal storage keys for CommanderGui."""

    DATA: str = "__commander_data__"
    FRAME: str = "__commander_frame__"
    TAB_FORM: str = "__commander_tab_form__"
    TAB_INDEX: str = "__commander_tab_index__"
    RUNNING: str = "__commander_running__"
    THREAD: str = "__commander_thread__"


class CommanderGui(LoggingComponentMixin, MessageConsumerMixin):
    """Manage commander CAPI snapshots for a notebook tab."""

    def __init__(self, app: "App", dialog_queue: MessageQueue) -> None:
        """Initialize CommanderGui.

        ### Arguments:
        * app: App - Application instance used for logging.
        * dialog_queue: MessageQueue - Queue carrying commander snapshots.
        """
        self.attach_logger(server=app.logging_server, name=self._c_name)
        self._init_consumer(dialog_queue)
        self._set_data(key=_CommanderGuiKeys.DATA, value={}, set_default_type=Dict)
        self._set_data(
            key=_CommanderGuiKeys.FRAME, value=None, set_default_type=Optional[object]
        )
        self._set_data(
            key=_CommanderGuiKeys.TAB_FORM,
            value=None,
            set_default_type=Optional[TabbedForm],
        )
        self._set_data(
            key=_CommanderGuiKeys.TAB_INDEX, value=None, set_default_type=Optional[int]
        )
        self._set_data(
            key=_CommanderGuiKeys.RUNNING, value=False, set_default_type=bool
        )
        self._set_data(
            key=_CommanderGuiKeys.THREAD,
            value=None,
            set_default_type=Optional[threading.Thread],
        )

    @property
    def commander_data(self) -> Dict[str, Any]:
        """Get the latest commander snapshot.

        ### Returns:
        Dict[str, Any] - Latest commander data.
        """
        data: Optional[Dict[str, Any]] = self._get_data(key=_CommanderGuiKeys.DATA)
        if data is None:
            raise Raise.error(
                "Commander data is not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return data

    @property
    def tab_title(self) -> str:
        """Get the notebook tab title.

        ### Returns:
        str - Tab title.
        """
        commander = self.commander_data.get("commander", {})
        name = commander.get("name") if isinstance(commander, dict) else None
        return f"Commander: {name}" if name else "Commander"

    def create_frame(self, parent: tk.Widget) -> "CommanderFrame":
        """Create the commander display frame.

        ### Arguments:
        * parent: tk.Widget - Parent widget.

        ### Returns:
        CommanderFrame - Created display frame.
        """
        frame = CommanderFrame(parent=parent, gui=self)
        self._set_data(key=_CommanderGuiKeys.FRAME, value=frame)
        frame.update_display()
        return frame

    def process_message(self, msg: DiscoMessage) -> None:
        """Accept a commander snapshot message.

        ### Arguments:
        * msg: DiscoMessage - Message emitted by CapiDiagnosticProcessor.
        """
        if not isinstance(msg, CommanderDataMessage):
            return
        self._set_data(key=_CommanderGuiKeys.DATA, value=msg.data)
        frame: Optional[CommanderFrame] = self._get_data(
            key=_CommanderGuiKeys.FRAME, default_value=None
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
        self._set_data(key=_CommanderGuiKeys.TAB_FORM, value=tab_form)
        self._set_data(key=_CommanderGuiKeys.TAB_INDEX, value=tab_index)
        self.__update_tab_title()

    def start_worker(self) -> None:
        """Start the GUI queue worker."""
        thread: Optional[threading.Thread] = self._get_data(
            key=_CommanderGuiKeys.THREAD, default_value=None
        )
        if thread is not None and thread.is_alive():
            return
        self._set_data(key=_CommanderGuiKeys.RUNNING, value=True)
        worker = threading.Thread(
            target=self._run, name="CommanderGui-Worker", daemon=True
        )
        self._set_data(key=_CommanderGuiKeys.THREAD, value=worker)
        worker.start()

    def stop(self) -> None:
        """Stop the GUI queue worker."""
        self._set_data(key=_CommanderGuiKeys.RUNNING, value=False)
        thread: Optional[threading.Thread] = self._get_data(
            key=_CommanderGuiKeys.THREAD, default_value=None
        )
        if thread is not None and thread.is_alive():
            thread.join(timeout=1.0)

    def _run(self) -> None:
        """Consume commander snapshot messages."""
        while self._get_data(key=_CommanderGuiKeys.RUNNING, default_value=False):
            try:
                self.process_message(self.input_queue.get(timeout=0.2))
            except Empty:
                continue

    def __update_tab_title(self) -> None:
        """Update the notebook tab title."""
        tab_form: Optional[TabbedForm] = self._get_data(
            key=_CommanderGuiKeys.TAB_FORM, default_value=None
        )
        tab_index: Optional[int] = self._get_data(
            key=_CommanderGuiKeys.TAB_INDEX, default_value=None
        )
        if tab_form is not None and tab_index is not None:
            tab_form.set_tab_title(tab_index, self.tab_title)


class CommanderFrame(ModuleFrameMixin, ttk.Frame, TkBase, BData):
    """Notebook frame displaying a commander CAPI summary."""

    def __init__(self, parent: tk.Widget, gui: CommanderGui) -> None:
        """Initialize CommanderFrame.

        ### Arguments:
        * parent: tk.Widget - Parent widget.
        * gui: CommanderGui - Backing GUI manager.
        """
        super().__init__(master=parent)
        self._set_data(key="__gui__", value=gui, set_default_type=CommanderGui)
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
                "Commander": False,
                "Ranks": False,
                "Capabilities": False,
                "Current Ship": False,
                "Inventory": False,
            },
            set_default_type=Dict[str, bool],
        )
        self.configure(padding=2)
        self.__setup_ui()

    def update_display(self) -> None:
        """Refresh commander summary values."""
        data = self.__gui.commander_data
        commander = data.get("commander", {})
        ship = data.get("ship", {})
        values = {
            "Commander": (
                commander.get("name", "") if isinstance(commander, dict) else ""
            ),
            "Credits": (
                self.__format_value(commander.get("credits"))
                if isinstance(commander, dict)
                else ""
            ),
            "Current System": self.__nested_value(ship, "starsystem", "name"),
            "Current Ship": ship.get("shipName", "") if isinstance(ship, dict) else "",
            "Ship Ident": ship.get("shipID", "") if isinstance(ship, dict) else "",
            "Status": self.__status(commander),
        }
        for key, value in values.items():
            field = self.__overview_vars.get(key)
            if field is not None:
                field.set(str(value))
        self.__render_details()

    @property
    def __gui(self) -> CommanderGui:
        """Get the backing GUI manager."""
        gui: Optional[CommanderGui] = self._get_data(key="__gui__")
        if gui is None:
            raise Raise.error(
                "CommanderGui reference not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return gui

    @property
    def __details_panel(self) -> VerticalScrolledTkFrame:
        """Get the commander details panel."""
        panel: Optional[VerticalScrolledTkFrame] = self._get_data(
            key="__details_panel__", default_value=None
        )
        if panel is None:
            raise Raise.error(
                "Commander details panel not initialized",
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
                "Commander overview fields not initialized",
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
                "Commander section states not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return states

    def __setup_ui(self) -> None:
        """Build the commander summary layout."""
        inner = self._create_inner_frame()
        inner.columnconfigure(0, weight=1)
        inner.rowconfigure(1, weight=1)
        overview_frame = tk.LabelFrame(inner, padx=5, pady=5)
        overview_frame.grid(row=0, column=0, sticky=tk.EW, padx=5, pady=5)
        overview_frame.configure(text=" Overview ", font=("TkDefaultFont", 10, "bold"))
        overview_frame.columnconfigure(0, weight=1)
        for row, key in enumerate(
            (
                "Commander",
                "Credits",
                "Current System",
                "Current Ship",
                "Ship Ident",
                "Status",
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
        """Render the selected commander detail section."""
        data = self.__gui.commander_data
        commander = data.get("commander", {})
        ship = data.get("ship", {})
        if title == "Commander" and isinstance(commander, dict):
            self.__render_mapping(parent, commander)
        elif title == "Ranks" and isinstance(commander, dict):
            self.__render_mapping(parent, commander.get("rank", {}))
        elif title == "Capabilities" and isinstance(commander, dict):
            self.__render_mapping(parent, commander.get("capabilities", {}))
        elif title == "Current Ship" and isinstance(ship, dict):
            self.__render_mapping(parent, ship, excluded={"modules"})
        elif title == "Inventory":
            for key in ("ships", "suits", "cargo", "commodities", "market"):
                value = data.get(key)
                if isinstance(value, (dict, list)):
                    self.__detail_row(parent, key, f"{len(value)} entries")
                elif value is not None:
                    self.__detail_row(parent, key, value)

    def __render_mapping(
        self,
        parent: tk.Widget,
        values: Dict[str, Any],
        excluded: Optional[set[str]] = None,
    ) -> None:
        """Render a mapping as labelled detail rows."""
        for key, value in values.items():
            if excluded and key in excluded:
                continue
            if isinstance(value, (dict, list)):
                value = f"{len(value)} entries"
            self.__detail_row(parent, key, value)

    def __render_details(self) -> None:
        """Rebuild the commander details panel."""
        panel = self.__details_panel
        for widget in panel.interior.winfo_children():
            widget.destroy()
        for title in (
            "Commander",
            "Ranks",
            "Capabilities",
            "Current Ship",
            "Inventory",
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

    @staticmethod
    def __nested_value(data: Any, parent: str, key: str) -> str:
        """Read a nested string value."""
        value = data.get(parent, {}) if isinstance(data, dict) else {}
        return str(value.get(key, "")) if isinstance(value, dict) else ""

    @staticmethod
    def __status(commander: Any) -> str:
        """Build a concise commander status string."""
        if not isinstance(commander, dict):
            return ""
        values = []
        for key in ("alive", "docked", "onfoot"):
            if key in commander:
                values.append(f"{key}={commander[key]}")
        return ", ".join(values)


# #[EOF]#######################################################################
