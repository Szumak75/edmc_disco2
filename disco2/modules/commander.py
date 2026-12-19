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
            key="__fields__", value={}, set_default_type=Dict[str, LabeledEntry]
        )
        self.configure(padding=2)
        self.__setup_ui()

    def update_display(self) -> None:
        """Refresh commander summary values."""
        data = self.__gui.commander_data
        commander = data.get("commander", {})
        ship = data.get("ship", {})
        ranks = commander.get("rank", {}) if isinstance(commander, dict) else {}
        values = {
            "Commander": (
                commander.get("name", "") if isinstance(commander, dict) else ""
            ),
            "Commander ID": (
                commander.get("id", "") if isinstance(commander, dict) else ""
            ),
            "Credits": (
                self.__format_value(commander.get("credits"))
                if isinstance(commander, dict)
                else ""
            ),
            "Debt": (
                self.__format_value(commander.get("debt"))
                if isinstance(commander, dict)
                else ""
            ),
            "Current System": self.__nested_value(ship, "starsystem", "name"),
            "Current Ship": ship.get("shipName", "") if isinstance(ship, dict) else "",
            "Ship Ident": ship.get("shipID", "") if isinstance(ship, dict) else "",
            "Status": self.__status(commander),
            "Combat Rank": ranks.get("combat", "") if isinstance(ranks, dict) else "",
            "Trade Rank": ranks.get("trade", "") if isinstance(ranks, dict) else "",
            "Exploration Rank": (
                ranks.get("explore", "") if isinstance(ranks, dict) else ""
            ),
            "Exobiology Rank": (
                ranks.get("exobiologist", "") if isinstance(ranks, dict) else ""
            ),
        }
        for key, value in values.items():
            field = self.__fields.get(key)
            if field is not None:
                field.set(str(value))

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
    def __fields(self) -> Dict[str, LabeledEntry]:
        """Get summary field widgets."""
        fields: Optional[Dict[str, LabeledEntry]] = self._get_data(key="__fields__")
        if fields is None:
            raise Raise.error(
                "Commander fields not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return fields

    def __setup_ui(self) -> None:
        """Build the commander summary layout."""
        inner = self._create_inner_frame()
        inner.columnconfigure(0, weight=1)
        for row, key in enumerate(
            (
                "Commander",
                "Commander ID",
                "Credits",
                "Debt",
                "Current System",
                "Current Ship",
                "Ship Ident",
                "Status",
                "Combat Rank",
                "Trade Rank",
                "Exploration Rank",
                "Exobiology Rank",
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
