# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-12

Purpose: Database-backed search for star systems with incomplete scan data.
"""

import math
import logging
import threading
import tkinter as tk
from queue import Empty, SimpleQueue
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
from disco2.jsktoolbox.queuetool import MessageQueue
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
        MAX_JUMP_RANGE_PROVIDER: str = "__max_jump_range_provider__"
        ON_SYSTEM_SELECTED: str = "__on_system_selected__"
        RUNNING: str = "__running__"
        THREAD: str = "__thread__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(
        self,
        app: App,
        input_queue: MessageQueue,
        on_system_selected: Callable[[str, int], None],
        max_jump_range_provider: Optional[Callable[[], Optional[float]]] = None,
    ) -> None:
        """Initialize system search.

        ### Arguments:
        * app: App - Application instance providing Dispatcher access.
        * input_queue: MessageQueue - Dedicated queue receiving location messages.
        * on_system_selected: Callable[[str, int], None] - Opens a result in
          the Star System panel.
        * max_jump_range_provider: Optional[Callable[[], Optional[float]]] -
          Provides the current vessel's maximum jump range.
        """
        self.attach_logger(server=app.logging_server, name=self._c_name)
        self._init_consumer(input_queue)
        self._set_data(key=self.__Keys.APP, value=app, set_default_type=App)
        self._set_data(
            key=self.__Keys.CURRENT_POSITION,
            value=None,
            set_default_type=Optional[Tuple[float, float, float]],
        )
        self._set_data(
            key=self.__Keys.MAX_JUMP_RANGE_PROVIDER,
            value=max_jump_range_provider,
            set_default_type=Optional[Callable],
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
        callback: Optional[Callable[[str, int], None]] = self._get_data(
            key=self.__Keys.ON_SYSTEM_SELECTED
        )
        if callback:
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

        reply_queue: MessageQueue = MessageQueue()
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

    @property
    def max_jump_range(self) -> Optional[float]:
        """Get the current vessel's maximum jump range.

        ### Returns:
        Optional[float] - Current maximum jump range, if available.
        """
        provider: Optional[Callable[[], Optional[float]]] = self._get_data(
            key=self.__Keys.MAX_JUMP_RANGE_PROVIDER
        )
        if provider is None:
            return None
        return provider()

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
            app: Optional[App] = self._get_data(key=self.__Keys.APP)
            if not app:
                raise ValueError("No application instance available")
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
        self.__optimization_pending = False
        self.__current_position: Optional[Tuple[float, float, float]] = None
        self.__current_items: List[Dict[str, Any]] = []
        self.__total_count = 0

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
        self.__route_label = ttk.Label(footer, text="")
        self.__route_label.grid(row=1, column=0, columnspan=5, sticky=tk.W, pady=(4, 0))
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
        self.__optimize_button = ttk.Button(
            footer,
            text="Optimize route",
            command=self.__optimize_route,
        )
        self.__optimize_button.grid(row=0, column=4, padx=(12, 0))
        self.__update_scope_controls()
        self.__update_optimize_button()

    # #[PUBLIC METHODS]####################################################################
    def set_current_position(
        self, position: Optional[Tuple[float, float, float]]
    ) -> None:
        """Update the displayed current coordinates.

        ### Arguments:
        * position: Optional[Tuple[float, float, float]] - Current coordinates.
        """
        self.__current_position = position
        if position is None:
            self.__position_label.config(text="Current position unavailable")
        else:
            self.__position_label.config(
                text=(
                    f"Current position: {position[0]:.2f}, "
                    f"{position[1]:.2f}, {position[2]:.2f}"
                )
            )
        self.__update_optimize_button()

    def set_search_pending(self, pending: bool) -> None:
        """Update controls while a database request is in progress.

        ### Arguments:
        * pending: bool - Whether the request is still running.
        """
        self.__pending = pending
        busy = pending or self.__optimization_pending
        self.__search_button.configure(state=tk.DISABLED if busy else tk.NORMAL)
        self.__all_database_check.configure(state=tk.DISABLED if busy else tk.NORMAL)
        self.__previous_button.configure(
            state=tk.DISABLED if busy or self.__page <= 1 else tk.NORMAL
        )
        self.__next_button.configure(
            state=(
                tk.DISABLED if busy or self.__page >= self.__page_count else tk.NORMAL
            )
        )
        self.__update_scope_controls()
        self.__update_optimize_button()
        if pending:
            self.__status_label.config(text="Searching...")
            self.__route_label.config(text="")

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

        parsed_items: List[Dict[str, Any]] = []
        for item in items:
            if not isinstance(item, dict):
                self.show_search_error("Database returned an invalid result row.")
                return
            name = item.get("name")
            system_address = item.get("system_address")
            scanned_count = item.get("scanned_body_count")
            body_count = item.get("body_count")
            star_pos = item.get("star_pos")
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
            if star_pos is not None and (
                not isinstance(star_pos, (list, tuple))
                or len(star_pos) != 3
                or any(
                    not isinstance(value, (int, float))
                    or isinstance(value, bool)
                    or not math.isfinite(value)
                    for value in star_pos
                )
            ):
                self.show_search_error("Database returned invalid system coordinates.")
                return
            row = dict(item)
            row["star_pos"] = (
                tuple(float(value) for value in star_pos)
                if star_pos is not None
                else None
            )
            parsed_items.append(row)

        self.__page = page
        self.__page_count = max(1, math.ceil(total_count / page_size))
        self.__current_items = parsed_items
        self.__total_count = total_count
        self.__render_results()
        self.__page_label.config(text=f"Page {page} of {self.__page_count}")
        self.__status_label.config(text=f"{total_count} incomplete system(s) found.")
        self.__route_label.config(text="")
        self.set_search_pending(False)

    # #[PRIVATE METHODS]###################################################################
    def __complete_route_optimization(
        self,
        ordered_items: List[Dict[str, Any]],
        route_distance: float,
        route_count: int,
    ) -> None:
        """Display the optimized order and route-length summary."""
        self.__current_items = ordered_items
        self.__render_results()
        self.__optimization_pending = False
        self.set_search_pending(self.__pending)
        self.__route_label.config(
            text=(
                f"Route for page {self.__page}: {route_distance:.2f} ly "
                f"({route_count}/{len(ordered_items)} systems)."
            )
        )

    def __fail_route_optimization(self, message: str) -> None:
        """Restore controls and display an optimization error."""
        self.__optimization_pending = False
        self.set_search_pending(self.__pending)
        self.__route_label.config(text=f"Route optimization failed: {message}")

    def __open_selected_system(self, _event: Any) -> None:
        """Open the selected system in the Star System tab."""
        selected = self.__results.selection()
        if not selected:
            return
        item = self.__results.item(selected[0])
        self.__gui.open_system(item["text"], int(selected[0]))

    def __optimize_route(self) -> None:
        """Optimize the current page's system order in a background worker."""
        max_jump_range = self.__gui.max_jump_range
        if (
            max_jump_range is None
            or not math.isfinite(max_jump_range)
            or max_jump_range <= 0
        ):
            self.__route_label.config(
                text="Cannot optimize: current vessel's max jump range is unavailable."
            )
            return
        if self.__current_position is None:
            self.__status_label.config(
                text="Current position is required to optimize the route."
            )
            return
        if not any(item.get("star_pos") is not None for item in self.__current_items):
            self.__status_label.config(
                text="No systems with coordinates are available to optimize."
            )
            return

        items = [dict(item) for item in self.__current_items]
        start_position = self.__current_position
        # AlgSimulatedAnnealing accepts jump ranges as integer light-years.
        jump_range = int(max_jump_range)
        self.__optimization_pending = True
        self.set_search_pending(self.__pending)
        self.__route_label.config(text="Optimizing route for current page...")
        worker = threading.Thread(
            target=self.__perform_route_optimization,
            args=(items, start_position, jump_range),
            name="SystemSearchGui-Route",
            daemon=True,
        )
        worker.start()

    def __perform_route_optimization(
        self,
        items: List[Dict[str, Any]],
        start_position: Tuple[float, float, float],
        jump_range: int,
    ) -> None:
        """Calculate a route off the Tk thread and marshal results back."""
        try:
            from disco2.jsktoolbox.edmctool.data import RscanData
            from disco2.jsktoolbox.edmctool.math import (
                AlgSimulatedAnnealing,
                Euclid,
            )
            from disco2.jsktoolbox.edmctool.stars import StarsSystem

            routable_items = [
                item for item in items if item.get("star_pos") is not None
            ]
            points = [
                StarsSystem(
                    name=item["name"],
                    address=item["system_address"],
                    star_pos=list(item["star_pos"]),
                )
                for item in routable_items
            ]
            # Euclid consumes a standard-library queue; this is logging data,
            # not a Disco2 message channel.
            log_queue: SimpleQueue = SimpleQueue()
            euclid = Euclid(queue=log_queue, r_data=RscanData())
            start = StarsSystem(
                name="Current position",
                star_pos=list(start_position),
            )
            optimizer = AlgSimulatedAnnealing(
                start=start,
                systems=points,
                jump_range=jump_range,
                log_queue=log_queue,
                euclid_alg=euclid,
                plugin_name="EDMC-Disco2",
            )
            try:
                optimizer.run()
            finally:
                self.__forward_route_logs(log_queue)

            items_by_address = {item["system_address"]: item for item in routable_items}
            route_items: List[Dict[str, Any]] = []
            for system in optimizer.get_final:
                if system.address in items_by_address:
                    route_items.append(items_by_address[system.address])
            route_addresses = {item["system_address"] for item in route_items}
            ordered_items = route_items + [
                item for item in items if item["system_address"] not in route_addresses
            ]
            self.after(
                0,
                self.__complete_route_optimization,
                ordered_items,
                optimizer.final_distance,
                len(route_items),
            )
        except Exception as exc:
            self.__gui.logger.message_error = f"System route optimization failed: {exc}"
            try:
                self.after(0, self.__fail_route_optimization, str(exc))
            except tk.TclError:
                self.__gui.logger.message_debug = (
                    "System search tab closed during route optimization"
                )

    def __forward_route_logs(self, log_queue: SimpleQueue) -> None:
        """Forward Euclid log records to the Disco2 logging system.

        ### Arguments:
        * log_queue: SimpleQueue - External queue populated by Euclid.
        """
        from disco2.jsktoolbox.edmctool.logs import Log

        while True:
            try:
                log_record = log_queue.get_nowait()
            except Empty:
                return

            if not isinstance(log_record, Log):
                self.__gui.logger.message_warning = (
                    f"Unexpected Euclid log record type: {type(log_record)}"
                )
                continue

            for message in log_record.log:
                if log_record.loglevel >= logging.CRITICAL:
                    self.__gui.logger.message_critical = message
                elif log_record.loglevel >= logging.ERROR:
                    self.__gui.logger.message_error = message
                elif log_record.loglevel >= logging.WARNING:
                    self.__gui.logger.message_warning = message
                elif log_record.loglevel >= logging.INFO:
                    self.__gui.logger.message_info = message
                else:
                    self.__gui.logger.message_debug = message

    def __render_results(self) -> None:
        """Render the current result rows in their stored order."""
        for item_id in self.__results.get_children():
            self.__results.delete(item_id)

        for item in self.__current_items:
            body_count = item.get("body_count")
            scanned_count = item["scanned_body_count"]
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
                iid=str(item["system_address"]),
                text=item["name"],
                values=(item["system_address"], progress, distance_text),
            )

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
            tk.DISABLED
            if self.__search_all.get() or self.__pending or self.__optimization_pending
            else tk.NORMAL
        )
        self.__radius_entry.configure(state=radius_state)

    def __update_optimize_button(self) -> None:
        """Enable route optimization only when position and coordinates exist."""
        has_coordinates = any(
            item.get("star_pos") is not None for item in self.__current_items
        )
        can_optimize = (
            self.__current_position is not None
            and has_coordinates
            and not self.__pending
            and not self.__optimization_pending
        )
        self.__optimize_button.configure(
            state=tk.NORMAL if can_optimize else tk.DISABLED
        )


# #[EOF]#############################################################################
