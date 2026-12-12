# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-12

Purpose: Database-backed search for star systems with incomplete scan data.
"""

import math
import threading
import tkinter as tk
from queue import Empty, Queue
from tkinter import ttk
from typing import Any, Callable, Dict, List, Optional, Tuple

from disco2.comm.messages import (
    DbResponseMessage,
    DiscoMessage,
    LocationMessage,
    SystemSearchMessage,
)
from disco2.core import App
from disco2.data import CurrentStarSystem
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin
from disco2.keys import ResponseDbQueryStatusKeys
from disco2.modules.frame_mixin import ModuleFrameMixin
from disco2.comm.mixins import MessageConsumerMixin


class SystemSearchGui(LoggingComponentMixin, MessageConsumerMixin):
    """Coordinate system-search UI, current location, and database requests."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal storage keys."""

        APP: str = "__app__"
        CURRENT_POSITION: str = "__current_position__"
        FRAME: str = "__frame__"
        ON_SYSTEM_SELECTED: str = "__on_system_selected__"
        RUNNING: str = "__running__"
        THREAD: str = "__thread__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(
        self,
        app: App,
        input_queue: Queue,
        on_system_selected: Callable[[str, int], None],
    ) -> None:
        """Initialize system search.

        ### Arguments:
        * app: App - Application instance providing Dispatcher access.
        * input_queue: Queue - Dedicated queue receiving location messages.
        * on_system_selected: Callable[[str, int], None] - Opens a result in
          the Star System panel.
        """
        self.attach_logger(server=app.logging_server, name=self._c_name)
        self._init_consumer(input_queue)
        self._set_data(key=self.__Keys.APP, value=app, set_default_type=App)
        self._set_data(
            key=self.__Keys.CURRENT_POSITION,
            value=None,
            set_default_type=Optional[Tuple[float, float, float]],
        )
        self._set_data(key=self.__Keys.FRAME, value=None)
        self._set_data(key=self.__Keys.RUNNING, value=False, set_default_type=bool)
        self._set_data(
            key=self.__Keys.THREAD,
            value=None,
            set_default_type=Optional[threading.Thread],
        )
        self._set_data(
            key=self.__Keys.ON_SYSTEM_SELECTED,
            value=on_system_selected,
            set_default_type=Callable[[str, int], None],
        )

    # #[PUBLIC METHODS]####################################################################
    def create_frame(self, parent: tk.Widget) -> "SystemSearchFrame":
        """Create the system-search tab contents.

        ### Arguments:
        * parent: tk.Widget - Parent tab widget.

        ### Returns:
        SystemSearchFrame - The configured search frame.
        """
        frame = SystemSearchFrame(parent=parent, gui=self)
        self._set_data(
            key=self.__Keys.FRAME, value=frame, set_default_type=SystemSearchFrame
        )
        frame.set_current_position(self.current_position)
        return frame

    def open_system(self, name: str, system_address: int) -> None:
        """Open a selected search result in the Star System panel.

        ### Arguments:
        * name: str - System name.
        * system_address: int - Unique system address.
        """
        callback: Callable[[str, int], None] = self._get_data(
            key=self.__Keys.ON_SYSTEM_SELECTED
        )
        callback(name, system_address)

    def process_message(self, msg: DiscoMessage) -> None:
        """Store the latest current-system position from Dispatcher messages.

        ### Arguments:
        * msg: DiscoMessage - Incoming broadcast message.
        """
        if not isinstance(msg, LocationMessage):
            return
        if not isinstance(msg.star_system, CurrentStarSystem):
            return

        self._set_data(
            key=self.__Keys.CURRENT_POSITION,
            value=msg.star_system.star_position,
        )
        frame: Optional[SystemSearchFrame] = self._get_data(
            key=self.__Keys.FRAME, default_value=None
        )
        if frame is not None:
            self.__schedule_frame(
                frame, frame.set_current_position, self.current_position
            )

    def search_systems(self, radius_ly: float, search_all: bool, page: int = 1) -> None:
        """Submit a paginated search request without blocking Tkinter.

        ### Arguments:
        * radius_ly: float - Search radius in light-years.
        * search_all: bool - Search the entire database when True.
        * page: int - One-based result page. Defaults to 1.
        """
        frame: Optional[SystemSearchFrame] = self._get_data(
            key=self.__Keys.FRAME, default_value=None
        )
        if frame is None:
            self.logger.message_error = "System search frame is not initialized"
            return

        center_position = self.current_position
        if not search_all and center_position is None:
            frame.show_search_error(
                "Current position is unavailable; enable full database search."
            )
            return

        reply_queue: Queue = Queue()
        try:
            message = SystemSearchMessage(
                center_position=center_position,
                radius_ly=radius_ly,
                search_all=search_all,
                page=page,
                page_size=100,
                reply_queue=reply_queue,
            )
        except ValueError as exc:
            frame.show_search_error(str(exc))
            return

        frame.set_search_pending(True)
        worker = threading.Thread(
            target=self.__perform_search,
            args=(message, frame),
            name="SystemSearchGui-Query",
            daemon=True,
        )
        worker.start()

    def start_worker(self) -> None:
        """Start the location-message consumer thread."""
        if self._get_data(key=self.__Keys.RUNNING, default_value=False):
            self.logger.message_warning = "System search worker already running"
            return
        self._set_data(key=self.__Keys.RUNNING, value=True)
        thread = threading.Thread(
            target=self.__run_worker,
            name="SystemSearchGui-Worker",
            daemon=True,
        )
        self._set_data(key=self.__Keys.THREAD, value=thread)
        thread.start()

    def stop(self) -> None:
        """Stop the location-message consumer thread."""
        self._set_data(key=self.__Keys.RUNNING, value=False)
        thread: Optional[threading.Thread] = self._get_data(
            key=self.__Keys.THREAD, default_value=None
        )
        if thread is not None and thread.is_alive():
            thread.join(timeout=2.0)

    # #[PUBLIC PROPERTIES]##################################################################
    @property
    def current_position(self) -> Optional[Tuple[float, float, float]]:
        """Get the most recent current-system coordinates.

        ### Returns:
        Optional[Tuple[float, float, float]] - Current coordinates, if known.
        """
        return self._get_data(key=self.__Keys.CURRENT_POSITION)

    # #[PRIVATE METHODS]###################################################################
    def __perform_search(
        self, message: SystemSearchMessage, frame: "SystemSearchFrame"
    ) -> None:
        """Send a request through Dispatcher and deliver the response to Tk.

        ### Arguments:
        * message: SystemSearchMessage - Database search request.
        * frame: SystemSearchFrame - UI receiving the response.
        """
        try:
            app: App = self._get_data(key=self.__Keys.APP)
            app.dispatcher.input_dispatcher.input_queue.put(message)
            response = message.reply_queue.get(timeout=60.0)
            if not isinstance(response, DbResponseMessage):
                raise TypeError("Unexpected response to system search")
        except Empty:
            self.logger.message_error = "System search timed out"
            self.__schedule_frame(
                frame, frame.show_search_error, "Database search timed out."
            )
        except Exception as exc:
            self.logger.message_error = f"System search request failed: {exc}"
            self.__schedule_frame(frame, frame.show_search_error, str(exc))
        else:
            self.__schedule_frame(frame, frame.show_search_response, response)

    def __run_worker(self) -> None:
        """Consume current-location messages from the dedicated queue."""
        while self._get_data(key=self.__Keys.RUNNING, default_value=False):
            try:
                msg: DiscoMessage = self.input_queue.get(timeout=0.5)
            except Empty:
                continue
            try:
                self.process_message(msg)
            except Exception as exc:
                self.logger.message_error = f"Location update failed: {exc}"

    def __schedule_frame(
        self,
        frame: "SystemSearchFrame",
        callback: Callable[..., None],
        *args: Any,
    ) -> None:
        """Schedule a callback if the tab still exists."""
        try:
            frame.after(0, callback, *args)
        except tk.TclError:
            self.logger.message_debug = "System search tab closed before response"


class SystemSearchFrame(ModuleFrameMixin, ttk.Frame):
    """Filter controls and paginated results for incomplete system scans."""

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, parent: tk.Widget, gui: SystemSearchGui) -> None:
        """Create the search controls and results table.

        ### Arguments:
        * parent: tk.Widget - Parent tab widget.
        * gui: SystemSearchGui - Controller for search and database requests.
        """
        super().__init__(parent)
        self.__gui = gui
        self.__radius = tk.StringVar(master=self, value="100")
        self.__search_all = tk.BooleanVar(master=self, value=False)
        self.__page = 1
        self.__page_count = 1
        self.__pending = False

        inner = self._create_inner_frame()
        inner.grid_columnconfigure(0, weight=1)
        inner.grid_rowconfigure(2, weight=1)

        self.__position_label = ttk.Label(inner, text="Current position unavailable")
        self.__position_label.grid(
            row=0, column=0, columnspan=4, sticky=tk.W, padx=8, pady=(8, 4)
        )

        controls = ttk.Frame(inner)
        controls.grid(row=1, column=0, columnspan=4, sticky=tk.EW, padx=8, pady=4)
        ttk.Label(controls, text="Radius (ly):").pack(side=tk.LEFT)
        self.__radius_entry = ttk.Entry(controls, textvariable=self.__radius, width=8)
        self.__radius_entry.pack(side=tk.LEFT, padx=(4, 12))
        self.__all_database_check = ttk.Checkbutton(
            controls,
            text="Search entire database",
            variable=self.__search_all,
            command=self.__update_scope_controls,
        )
        self.__all_database_check.pack(side=tk.LEFT)
        self.__search_button = ttk.Button(
            controls, text="Search", command=self.__start_search
        )
        self.__search_button.pack(side=tk.RIGHT)

        result_frame = ttk.Frame(inner)
        result_frame.grid(row=2, column=0, columnspan=4, sticky=tk.NSEW, padx=8, pady=4)
        result_frame.grid_columnconfigure(0, weight=1)
        result_frame.grid_rowconfigure(0, weight=1)
        self.__results = ttk.Treeview(
            result_frame,
            columns=("address", "progress", "distance"),
            show="tree headings",
            selectmode="browse",
        )
        self.__results.heading("#0", text="System")
        self.__results.heading("address", text="System address")
        self.__results.heading("progress", text="Scan progress")
        self.__results.heading("distance", text="Distance (ly)")
        self.__results.column("#0", width=260, minwidth=120)
        self.__results.column("address", width=150, anchor=tk.E)
        self.__results.column("progress", width=120, anchor=tk.CENTER)
        self.__results.column("distance", width=110, anchor=tk.E)
        self.__results.grid(row=0, column=0, sticky=tk.NSEW)
        scrollbar = ttk.Scrollbar(
            result_frame, orient=tk.VERTICAL, command=self.__results.yview
        )
        scrollbar.grid(row=0, column=1, sticky=tk.NS)
        self.__results.configure(yscrollcommand=scrollbar.set)
        self.__results.bind("<Double-1>", self.__open_selected_system)

        footer = ttk.Frame(inner)
        footer.grid(row=3, column=0, columnspan=4, sticky=tk.EW, padx=8, pady=8)
        footer.grid_columnconfigure(0, weight=1)
        self.__status_label = ttk.Label(footer, text="Ready")
        self.__status_label.grid(row=0, column=0, sticky=tk.W)
        self.__previous_button = ttk.Button(
            footer, text="Previous", command=self.__show_previous_page
        )
        self.__previous_button.grid(row=0, column=1, padx=4)
        self.__page_label = ttk.Label(footer, text="Page 1 of 1")
        self.__page_label.grid(row=0, column=2, padx=4)
        self.__next_button = ttk.Button(
            footer, text="Next", command=self.__show_next_page
        )
        self.__next_button.grid(row=0, column=3, padx=4)
        self.__update_scope_controls()

    # #[PUBLIC METHODS]####################################################################
    def set_current_position(
        self, position: Optional[Tuple[float, float, float]]
    ) -> None:
        """Update the displayed current coordinates.

        ### Arguments:
        * position: Optional[Tuple[float, float, float]] - Current coordinates.
        """
        if position is None:
            self.__position_label.config(text="Current position unavailable")
            return
        self.__position_label.config(
            text=(
                f"Current position: {position[0]:.2f}, "
                f"{position[1]:.2f}, {position[2]:.2f}"
            )
        )

    def set_search_pending(self, pending: bool) -> None:
        """Update controls while a database request is in progress.

        ### Arguments:
        * pending: bool - Whether the request is still running.
        """
        self.__pending = pending
        self.__search_button.configure(state=tk.DISABLED if pending else tk.NORMAL)
        self.__all_database_check.configure(state=tk.DISABLED if pending else tk.NORMAL)
        self.__previous_button.configure(
            state=tk.DISABLED if pending or self.__page <= 1 else tk.NORMAL
        )
        self.__next_button.configure(
            state=(
                tk.DISABLED
                if pending or self.__page >= self.__page_count
                else tk.NORMAL
            )
        )
        self.__update_scope_controls()
        if pending:
            self.__status_label.config(text="Searching...")

    def show_search_error(self, message: str) -> None:
        """Display a database or validation error.

        ### Arguments:
        * message: str - Error text to display.
        """
        self.set_search_pending(False)
        self.__status_label.config(text=message)

    def show_search_response(self, response: DbResponseMessage) -> None:
        """Display a page of search results.

        ### Arguments:
        * response: DbResponseMessage - Database response message.
        """
        if response.status != ResponseDbQueryStatusKeys.OK:
            self.show_search_error(response.error_msg or "Database search failed.")
            return
        if not isinstance(response.data, dict):
            self.show_search_error("Database returned an invalid search response.")
            return

        data: Dict[str, Any] = response.data
        items = data.get("items")
        total_count = data.get("total_count")
        page = data.get("page")
        page_size = data.get("page_size")
        if (
            not isinstance(items, list)
            or not isinstance(total_count, int)
            or isinstance(total_count, bool)
            or not isinstance(page, int)
            or isinstance(page, bool)
            or not isinstance(page_size, int)
            or isinstance(page_size, bool)
            or page_size < 1
        ):
            self.show_search_error("Database returned incomplete search results.")
            return

        self.__page = page
        self.__page_count = max(1, math.ceil(total_count / page_size))
        for item_id in self.__results.get_children():
            self.__results.delete(item_id)

        for item in items:
            if not isinstance(item, dict):
                self.show_search_error("Database returned an invalid result row.")
                return
            name = item.get("name")
            system_address = item.get("system_address")
            scanned_count = item.get("scanned_body_count")
            body_count = item.get("body_count")
            if (
                not isinstance(name, str)
                or not isinstance(system_address, int)
                or isinstance(system_address, bool)
                or not isinstance(scanned_count, int)
                or isinstance(scanned_count, bool)
                or (
                    body_count is not None
                    and (
                        not isinstance(body_count, int) or isinstance(body_count, bool)
                    )
                )
            ):
                self.show_search_error("Database returned an incomplete result row.")
                return
            progress = (
                f"{scanned_count}/{body_count}"
                if isinstance(body_count, int)
                else f"{scanned_count}/??"
            )
            distance = item.get("distance_ly")
            distance_text = (
                f"{distance:.2f}" if isinstance(distance, (int, float)) else "-"
            )
            self.__results.insert(
                "",
                tk.END,
                iid=str(system_address),
                text=name,
                values=(system_address, progress, distance_text),
            )

        self.__page_label.config(text=f"Page {page} of {self.__page_count}")
        self.__status_label.config(text=f"{total_count} incomplete system(s) found.")
        self.set_search_pending(False)

    # #[PRIVATE METHODS]###################################################################
    def __open_selected_system(self, _event: Any) -> None:
        """Open the selected system in the Star System tab."""
        selected = self.__results.selection()
        if not selected:
            return
        item = self.__results.item(selected[0])
        self.__gui.open_system(item["text"], int(selected[0]))

    def __start_search(self) -> None:
        """Validate form input and request the first result page."""
        self.__request_page(1)

    def __request_page(self, page: int) -> None:
        """Validate current controls and request a result page."""
        try:
            radius = 100.0 if self.__search_all.get() else float(self.__radius.get())
        except ValueError:
            self.show_search_error("Enter a valid search radius.")
            return
        self.__gui.search_systems(
            radius_ly=radius,
            search_all=self.__search_all.get(),
            page=page,
        )

    def __show_next_page(self) -> None:
        """Request the next result page."""
        if self.__page < self.__page_count:
            self.__request_page(self.__page + 1)

    def __show_previous_page(self) -> None:
        """Request the previous result page."""
        if self.__page > 1:
            self.__request_page(self.__page - 1)

    def __update_scope_controls(self) -> None:
        """Disable the radius field for unrestricted database searches."""
        radius_state = (
            tk.DISABLED if self.__search_all.get() or self.__pending else tk.NORMAL
        )
        self.__radius_entry.configure(state=radius_state)


# #[EOF]#############################################################################
