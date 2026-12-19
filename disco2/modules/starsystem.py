# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-02-07

Purpose: Module for managing star system data and related UI components.

Provides GUI components for tracking and displaying Elite Dangerous star
system information:
- StarSystemGui: Tkinter panel widget embedded in the main dialog. Displays
  the current and jump-to star system data, body list with icons, and provides
  a system search interface backed by database queries. Receives LocationMessage
  and ScanMessage events directly from the Dispatcher broadcast queue.
"""

# #[MODULES]###########################################################################
from inspect import currentframe
from queue import Queue, Empty
import queue
import re
import threading
import time
import tkinter as tk

from typing import TYPE_CHECKING, Any, Callable, Dict, List, Optional, Tuple, Union
from tkinter import ttk
from disco2.comm import MessageConsumerMixin
from disco2.comm import DiscoMessage
from disco2.comm.messages import LocationMessage, ScanMessage, GuiRefreshMessage
from disco2.data import (
    CurrentStarSystem,
    CurrentStarSystemMixin,
    JumpToStarSystem,
    SearchStarSystem,
    SearchStarSystemMixin,
    StarSystemData,
)
from disco2.data.gfx import get_body_icon_key, get_icon_data
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.queuetool import MessageQueue
from disco2.comm.queuetool_adapter import DiscoMessageQueue
from disco2.jsktoolbox.tktool import ClipBoard, TkBase
from disco2.jsktoolbox.tktool.widgets import CreateToolTip, VerticalScrolledTkFrame
from disco2.modules.frame_mixin import ModuleFrameMixin
from disco2.keys import ResponseDbQueryStatusKeys
from disco2.tools import DateTimeHelper
from disco2.widgets import LabeledLabel, NotesDisplay

if TYPE_CHECKING:
    from disco2.core import App


class _SSGuiKeys(object, metaclass=ReadOnlyClass):
    """Keys for StarSystemGui internal storage."""

    ACTIVE_SOURCE: str = "__active_source__"
    APP: str = "__app__"
    ATMOSPHERE_COMPOSITION_TOGGLE: str = "__atmosphere_composition_toggle__"
    AUTOCOMPLETE_QUEUE: str = "__autocomplete_queue__"
    AUTOCOMPLETE_RUNNING: str = "__autocomplete_running__"
    AUTOCOMPLETE_THREAD: str = "__autocomplete_thread__"
    BIOLOGICAL_GENUSES_TOGGLE: str = "__biological_genuses_toggle__"
    BODY_NOTES_TOGGLE: str = "__body_notes_toggle__"
    DIALOG_QUEUE: str = "__dialog_queue__"
    DISCOVERY_STATUS_TOGGLE: str = "__discovery_status_toggle__"
    DISPLAY_SYSTEM_ADDRESS: str = "__display_system_address__"
    FRAME_REF: str = "__frame_ref__"
    ICON_CACHE: str = "__icon_cache__"
    MATERIALS_TOGGLE: str = "__materials_toggle__"
    SELECTED_BODY_ID: str = "__selected_body_id__"
    SELECTED_SYSTEM_ADDRESS: str = "__selected_system_address__"
    SIGNALS_TOGGLE: str = "__signals_toggle__"
    SYSTEM_NOTES_TOGGLE: str = "__system_notes_toggle__"
    WORKER_RUNNING: str = "__worker_running__"
    WORKER_THREAD: str = "__worker_thread__"


class StarSystemGui(
    LoggingComponentMixin,
    MessageConsumerMixin,
    CurrentStarSystemMixin,
    SearchStarSystemMixin,
):
    """Runtime GUI manager for star system data display.

    Handles GUI frame creation and worker thread management for displaying
    star system information. This class is intended to be used as a component
    of Disco2MainDialog, not standalone.

    Communication with StarSystemProcessor happens via Queue for loose coupling.

    Note: LoggingComponentMixin already inherits from BData, so we don't need
    to inherit from BData explicitly.
    """

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, app: "App", dialog_queue: Queue) -> None:
        """Initialize the StarSystemGui.

        ### Arguments:
        * app: App - Reference to the main App object for logging.
        * dialog_queue: Queue - Communication queue from StarSystemProcessor.
        """

        # Attach logger
        self.attach_logger(server=app.logging_server, name=self._c_name)

        # Store app reference for DB queries
        self._set_data(key=_SSGuiKeys.APP, value=app, set_default_type=object)
        # Initialize message consumer mixin (creates self._input_queue)
        self._init_consumer(dialog_queue)

        # Initialize worker thread control
        self._set_data(
            key=_SSGuiKeys.WORKER_RUNNING, value=False, set_default_type=bool
        )
        self._set_data(
            key=_SSGuiKeys.WORKER_THREAD,
            value=None,
            set_default_type=Optional[threading.Thread],
        )

        # Initialize autocomplete thread control
        self._set_data(
            key=_SSGuiKeys.AUTOCOMPLETE_RUNNING, value=False, set_default_type=bool
        )
        self._set_data(
            key=_SSGuiKeys.AUTOCOMPLETE_QUEUE,
            value=DiscoMessageQueue(),
            set_default_type=DiscoMessageQueue,
        )
        self._set_data(
            key=_SSGuiKeys.AUTOCOMPLETE_THREAD,
            value=None,
            set_default_type=Optional[threading.Thread],
        )

        # Frame reference (will be set when create_frame is called)
        self._set_data(
            key=_SSGuiKeys.FRAME_REF,
            value=None,
        )

        # Track which source is currently displayed: "current" or "search"
        self._set_data(
            key=_SSGuiKeys.ACTIVE_SOURCE, value="current", set_default_type=str
        )

        # Materials toggle state
        self._set_data(
            key=_SSGuiKeys.MATERIALS_TOGGLE, value=False, set_default_type=bool
        )
        self._set_data(
            key=_SSGuiKeys.ATMOSPHERE_COMPOSITION_TOGGLE,
            value=False,
            set_default_type=bool,
        )
        self._set_data(
            key=_SSGuiKeys.DISCOVERY_STATUS_TOGGLE, value=False, set_default_type=bool
        )
        self._set_data(
            key=_SSGuiKeys.SIGNALS_TOGGLE, value=False, set_default_type=bool
        )
        self._set_data(
            key=_SSGuiKeys.BIOLOGICAL_GENUSES_TOGGLE, value=False, set_default_type=bool
        )
        self._set_data(
            key=_SSGuiKeys.BODY_NOTES_TOGGLE, value=False, set_default_type=bool
        )
        self._set_data(
            key=_SSGuiKeys.SYSTEM_NOTES_TOGGLE, value=False, set_default_type=bool
        )

        # Body selection state: persists across background refreshes of the same system
        self._set_data(
            key=_SSGuiKeys.DISPLAY_SYSTEM_ADDRESS,
            value=None,
            set_default_type=Optional[int],
        )
        self._set_data(
            key=_SSGuiKeys.SELECTED_BODY_ID, value=None, set_default_type=Optional[int]
        )
        self._set_data(
            key=_SSGuiKeys.SELECTED_SYSTEM_ADDRESS,
            value=None,
            set_default_type=Optional[int],
        )

        self.logger.message_info = "StarSystemGui initialized"

    # #[PUBLIC METHODS]####################################################################
    def create_frame(self, parent: tk.Widget) -> "StarSystemFrame":
        """Create GUI frame for star system display.

        ### Arguments:
        * parent: tk.Widget - Parent widget for the frame.

        ### Returns:
        StarSystemFrame - The created frame instance.
        """
        frame: "StarSystemFrame" = StarSystemFrame(parent=parent, gui=self)
        # Store reference for future updates
        self._set_data(
            key=_SSGuiKeys.FRAME_REF, value=frame, set_default_type=StarSystemFrame
        )
        self.__update_controls()  # Initial control state update
        self.request_autocomplete("")
        return frame

    def process_message(self, msg: DiscoMessage) -> None:
        """Process incoming message.

        ### Arguments:
        * msg: DiscoMessage - Message to process.
        """
        from disco2.data import CurrentStarSystem

        self.logger.message_info = f"Received message in StarSystemGui: {type(msg)}"

        if isinstance(msg, LocationMessage):
            css: Union[CurrentStarSystem, JumpToStarSystem] = msg.star_system
            if isinstance(css, CurrentStarSystem):
                self.logger.message_debug = (
                    f"Processing CurrentStarSystem: {css.star_system}"
                )
                self.current_star_system = css
                target_reached: bool = (
                    self.active_source == "search"
                    and self.search_star_system_data.system_address is not None
                    and css.system_address
                    == self.search_star_system_data.system_address
                )
                if target_reached:
                    self.logger.message_info = (
                        f"Reached searched star system: {css.star_system}"
                    )
                    self.__clear_body_selection()
                    self._set_data(key=_SSGuiKeys.ACTIVE_SOURCE, value="current")
                if self.active_source == "current":
                    if self.__ss_frame:
                        self.__ss_frame.update_display(css)
                    self._enrich_star_system_from_db(css)
                else:
                    self.logger.message_debug = (
                        "Keeping searched star system displayed while travelling: "
                        f"{self.search_star_system_data.star_system}"
                    )
            else:
                self.logger.message_debug = (
                    f"Ignoring non-CurrentStarSystem: {type(css)}"
                )
        elif isinstance(msg, ScanMessage):
            system_address: int = msg.system_address
            self.logger.message_debug = (
                f"Received ScanMessage for system_address={system_address}"
            )
            # Refresh panel only when displaying the live current system with matching address.
            # DbProcessor receives the same scan event via DbArchivalMessage (queued before
            # ScanMessage is broadcast), so by the time this handler runs and sends a
            # DbQueryMessage, the DB update has already been processed.
            css_addr: Optional[int] = self.current_star_system.system_address
            if (
                self.active_source == "current"
                and css_addr is not None
                and system_address == css_addr
            ):
                self._enrich_star_system_from_db(self.current_star_system)
        elif isinstance(msg, GuiRefreshMessage):
            system_address: int = msg.system_address
            self.logger.message_debug = (
                f"Received GuiRefreshMessage for system_address={system_address}"
            )
            # Refresh panel only when displaying the live current system with matching address.
            # DbProcessor receives the same scan event via DbArchivalMessage (queued before
            # GuiRefreshMessage is broadcast), so by the time this handler runs and sends a
            # DbQueryMessage, the DB update has already been processed. search
            css_addr: Optional[int] = self.current_star_system.system_address
            sss_addr: Optional[int] = None
            if (
                self.search_star_system_data
                and self.search_star_system_data.system_address is not None
            ):
                sss_addr = self.search_star_system_data.system_address
            if (
                self.active_source == "current"
                and css_addr is not None
                and system_address == css_addr
            ):
                self._enrich_star_system_from_db(self.current_star_system)
            elif (
                self.search_star_system_data
                and self.active_source == "search"
                and sss_addr is not None
                and sss_addr == system_address
            ):
                self._enrich_star_system_from_db(self.search_star_system_data)

    def request_autocomplete(self, prefix: str) -> None:
        """Send autocomplete request for the given prefix.

        Places the prefix into the autocomplete queue for processing by the
        dedicated autocomplete worker thread. Empty prefixes load the pinned
        bookmarks without normal system suggestions.

        ### Arguments:
        * prefix: str - The prefix to search for in system names.
        """
        ac_queue: Optional[Queue] = self._get_data(
            key=_SSGuiKeys.AUTOCOMPLETE_QUEUE, default_value=None
        )
        if ac_queue is None:
            return
        ac_queue.put(prefix)

    def search_star_system(
        self, system_name: str, system_address: Optional[int] = None
    ) -> None:
        """Handle search request for a star system by name or unique address.

        A selected autocomplete entry supplies its system address; manually
        entered names continue to use the existing name-based search path.

        ### Arguments:
        * system_name: str - The star system name to search for.
        * system_address: Optional[int] - The unique address of a selected system.
        """
        self.logger.message_info = f"Search requested for star system: {system_name}"
        thread = threading.Thread(
            target=self.__search_thread_func,
            args=(system_name, system_address),
            name="StarSystemGui-Search",
            daemon=True,
        )
        thread.start()

    def toggle_system_bookmark(
        self,
        system_address: int,
        callback: Callable[[Optional[bool]], None],
    ) -> None:
        """Toggle a locally stored system bookmark asynchronously.

        ### Arguments:
        * system_address: int - Unique address of the system to toggle.
        * callback: Callable[[Optional[bool]], None] - Receives the new state or
          None when the database request fails.
        """
        thread = threading.Thread(
            target=self.__toggle_system_bookmark_thread,
            args=(system_address, callback),
            name="StarSystemGui-Bookmark",
            daemon=True,
        )
        thread.start()

    def show_current_star_system(self) -> None:
        """Reload and display the current star system in the panel.

        Called when the user clicks the cs_button. Switches active_source back
        to "current" and re-enriches the panel from the database.
        Clears any body selection so the system overview is shown.
        """
        self.__clear_body_selection()

        self._set_data(key=_SSGuiKeys.ACTIVE_SOURCE, value="current")
        css: CurrentStarSystem = self.current_star_system
        if css and css.system_address is not None:
            self.logger.message_info = (
                f"cs_button: loading current star system '{css.star_system}'"
            )
            self._enrich_star_system_from_db(css)

    def start_worker(self) -> None:
        """Start the worker and autocomplete threads.

        Creates and starts background threads for processing the dialog queue
        and handling autocomplete requests. If the worker is already running,
        logs a warning and returns without action.
        """
        # Check if worker is already running
        if self._get_data(key=_SSGuiKeys.WORKER_RUNNING, default_value=False):
            self.logger.message_warning = "Worker thread already running"
            return

        # Set running flags
        self._set_data(key=_SSGuiKeys.WORKER_RUNNING, value=True)
        self._set_data(key=_SSGuiKeys.AUTOCOMPLETE_RUNNING, value=True)

        # Create and start worker thread
        worker = threading.Thread(
            target=self._worker_thread, name="StarSystemGui-Worker", daemon=True
        )
        self._set_data(key=_SSGuiKeys.WORKER_THREAD, value=worker)
        worker.start()

        # Create and start autocomplete thread
        ac_worker = threading.Thread(
            target=self.__autocomplete_thread,
            name="StarSystemGui-Autocomplete",
            daemon=True,
        )
        self._set_data(key=_SSGuiKeys.AUTOCOMPLETE_THREAD, value=ac_worker)
        ac_worker.start()

        self.logger.message_info = "Worker threads started"

    def stop(self) -> None:
        """Stop the worker and autocomplete threads gracefully.

        Sets the running flags to False and waits for both threads to finish.
        Should be called during plugin shutdown.
        """
        if not self._get_data(key=_SSGuiKeys.WORKER_RUNNING, default_value=False):
            self.logger.message_debug = "Worker thread not running, nothing to stop"
            return

        self.logger.message_info = "Stopping worker threads..."

        # Signal threads to stop
        self._set_data(key=_SSGuiKeys.WORKER_RUNNING, value=False)
        self._set_data(key=_SSGuiKeys.AUTOCOMPLETE_RUNNING, value=False)

        # Wait for worker thread to finish
        worker: Optional[threading.Thread] = self._get_data(
            key=_SSGuiKeys.WORKER_THREAD, default_value=None
        )
        if worker and worker.is_alive():
            worker.join(timeout=2.0)
            if worker.is_alive():
                self.logger.message_warning = (
                    "Worker thread did not stop within timeout"
                )

        # Wait for autocomplete thread to finish
        ac_worker: Optional[threading.Thread] = self._get_data(
            key=_SSGuiKeys.AUTOCOMPLETE_THREAD, default_value=None
        )
        if ac_worker and ac_worker.is_alive():
            ac_worker.join(timeout=2.0)
            if ac_worker.is_alive():
                self.logger.message_warning = (
                    "Autocomplete thread did not stop within timeout"
                )

        self.logger.message_info = "Worker threads stopped"

    # #[PROTECTED METHODS]#################################################################
    def _enrich_star_system_from_db(
        self, star_system: Union["CurrentStarSystem", "SearchStarSystem"]
    ) -> None:
        """Enrich StarSystemData object with data from database.

        Queries database for star_class, body_count, and scanned_body_count
        using system_address as identifier. Updates StarSystemData properties
        with retrieved data.

        ### Arguments:
        * star_system: Union[CurrentStarSystem, SearchStarSystem] - The star system object to enrich.
        """
        from disco2.comm.messages import DbQueryMessage, DbResponseMessage
        from disco2.data import CurrentStarSystem
        from queue import Queue, Empty as QueueEmpty
        from typing import Any, Dict, List, Union

        # Skip if no system_address
        if star_system.system_address is None:
            self.logger.message_debug = "Cannot enrich: system_address is None"
            return

        # Get app reference
        app: Optional["App"] = self._get_data(key=_SSGuiKeys.APP, default_value=None)
        if app is None:
            self.logger.message_error = "Cannot enrich: app reference is None"
            return

        # Create reply queue
        reply_queue: MessageQueue = MessageQueue()

        # Build query
        query = DbQueryMessage(
            query_object={
                "type": "system_enrichment_full",
                "system_address": star_system.system_address,
            },
            reply_queue=reply_queue,
        )

        # Send to DbProcessor
        app.dispatcher.input_dispatcher.input_queue.put(query)

        # Wait for response with timeout
        try:
            response: DbResponseMessage = reply_queue.get(timeout=3.0)

            if response.status == ResponseDbQueryStatusKeys.OK and response.data:
                # Update star_system with DB data
                data: Optional[Union[Dict, List]] = response.data
                if not data:
                    self.logger.message_debug = f"No DB data found for system_address {star_system.system_address}"
                    return
                if isinstance(data, List):
                    self.logger.message_warning = f"Unexpected list data for system_address {star_system.system_address}"
                    return

                # self.logger.message_debug = f"DB enrichment data for system_address {star_system.system_address}: {data}"
                if star_system.system_address == data.get("system_address", None):
                    star_system.star_system_data_dict = data
                    self.__update_frame(star_system)
            elif response.status == ResponseDbQueryStatusKeys.ERROR:
                self.logger.message_warning = (
                    f"DB enrichment failed: {response.error_msg}"
                )
            else:
                self.logger.message_debug = (
                    f"No DB data found for system_address {star_system.system_address}"
                )

        except QueueEmpty:
            self.logger.message_warning = (
                f"DB enrichment timeout for system_address {star_system.system_address}"
            )
        except Exception as e:
            self.logger.message_error = f"DB enrichment error: {e}"

    def _worker_thread(self) -> None:
        """Worker thread for processing star system data from queue.

        Continuously monitors the dialog queue with 0.5s timeout. When data
        is received, processes it according to star system logic.

        ScanMessages are debounced: when a burst of ScanMessages arrives for
        the same system (e.g. NavBeaconScan generates 70+ events at once),
        only the last message triggers a DB query and panel refresh.
        """
        self.logger.message_info = "Worker thread running"

        while self._get_data(key=_SSGuiKeys.WORKER_RUNNING, default_value=False):
            try:
                # Try to get data from queue with timeout
                data = self.input_queue.get(timeout=0.5)

                # Log received data
                self.logger.message_debug = f"Received star system data: {data}"

                # Debounce ScanMessage bursts (e.g. NavBeaconScan)
                if isinstance(data, ScanMessage):
                    data = self.__collect_latest_scan(data)

                self.process_message(data)

            except Empty:
                # Timeout - no data available, continue loop
                continue

        self.logger.message_info = "Worker thread stopped"

    # #[PRIVATE METHODS]#################################################################
    def __clear_body_selection(self) -> None:
        """Clear body selection to show system overview in info panel.
        Clears SELECTED_BODY_ID and SELECTED_SYSTEM_ADDRESS so that the info panel reverts to showing the system overview instead of a specific body.
        """
        self._set_data(key=_SSGuiKeys.SELECTED_BODY_ID, value=None)
        self._set_data(key=_SSGuiKeys.SELECTED_SYSTEM_ADDRESS, value=None)

    def __collect_latest_scan(self, first_msg: ScanMessage) -> ScanMessage:
        """Debounce a burst of ScanMessages, returning the latest for the same system.

        When NavBeaconScan is received, the game generates one Scan event per
        celestial body (up to 70+) in rapid succession. This method absorbs
        the burst by sleeping briefly then draining all pending ScanMessages
        for the same system_address. Any non-ScanMessage encountered is
        processed immediately to preserve ordering of other event types.

        ### Arguments:
        * first_msg: ScanMessage - The first ScanMessage that triggered the debounce.

        ### Returns:
        ScanMessage - The last ScanMessage received for the same system_address.
        """
        # Short sleep to let the rest of the burst arrive in the queue.
        # NavBeaconScan events propagate through the dispatcher pipeline in
        # milliseconds; 200ms is more than sufficient to absorb a full burst.
        time.sleep(0.2)

        latest: ScanMessage = first_msg
        target_addr: int = first_msg.system_address
        drained: int = 0

        while True:
            try:
                msg: DiscoMessage = self.input_queue.get(timeout=0)
                if isinstance(msg, ScanMessage) and msg.system_address == target_addr:
                    latest = msg
                    drained += 1
                else:
                    # Non-scan or different system – process immediately
                    self.process_message(msg)
            except Empty:
                break

        if drained:
            self.logger.message_debug = (
                f"Scan debounce: discarded {drained} duplicate ScanMessage(s) "
                f"for system_address={target_addr}"
            )
        return latest

    def __restore_body_selection(self, star_system: StarSystemData) -> None:
        """Restore the previously selected body in the info panel after a refresh.

        If a body was selected by the user before a background panel refresh
        (e.g. ScanMessage), this method re-displays the body details in the
        info panel, provided the refreshed system matches the one in which
        the selection was made.

        The selection is NOT restored when the system has changed (different
        system_address), because in that case SELECTED_SYSTEM_ADDRESS will
        not match star_system.system_address.

        ### Arguments:
        * star_system: StarSystemData - The newly refreshed star system data.
        """
        body_id: Optional[int] = self._get_data(key=_SSGuiKeys.SELECTED_BODY_ID)
        sel_addr: Optional[int] = self._get_data(key=_SSGuiKeys.SELECTED_SYSTEM_ADDRESS)

        if body_id is None or sel_addr is None or star_system.system_address is None:
            return

        if sel_addr != star_system.system_address:
            return

        data_dict: Dict = star_system.star_system_data_dict
        if not data_dict:
            return

        bodies: List[Dict] = data_dict.get("bodies") or []
        system_name: str = data_dict.get("name") or star_system.star_system or ""

        body_data: Optional[Dict] = next(
            (b for b in bodies if b.get("body_id") == body_id), None
        )
        if body_data is None:
            # Body no longer present in refreshed data – clear selection
            self.__clear_body_selection()
            return

        # Rebuild children map to get up-to-date children for this body
        _display_list, children_map = self.__build_body_display_list(bodies)
        body_children: List[Dict] = children_map.get(body_id, [])

        self.__show_body_in_info_panel(body_data, body_children, system_name)

    def __search_thread_func(
        self, system_name: str, system_address: Optional[int] = None
    ) -> None:
        """Background thread for processing star system search by name.

        Sends a system_enrichment_full query to DbProcessor using system_name,
        populates search_star_system_data with the result, sets ACTIVE_SOURCE to
        "search", and schedules a UI refresh via after_idle.

        ### Arguments:
        * system_name: str - The star system name to search for.
        """
        from disco2.comm.messages import DbQueryMessage, DbResponseMessage
        from queue import Empty as QueueEmpty

        app: Optional["App"] = self._get_data(key=_SSGuiKeys.APP, default_value=None)
        if app is None:
            self.logger.message_error = "Cannot search: app reference is None"
            return

        reply_queue: MessageQueue = MessageQueue()
        query = DbQueryMessage(
            query_object={
                "type": "system_enrichment_full",
                "system_name": system_name,
                "system_address": system_address,
            },
            reply_queue=reply_queue,
        )
        app.dispatcher.input_dispatcher.input_queue.put(query)

        try:
            response: DbResponseMessage = reply_queue.get(timeout=5.0)

            if (
                response
                and response.status == ResponseDbQueryStatusKeys.OK
                and response.data
            ):
                data: Optional[Union[Dict, List[Dict]]] = response.data
                if not isinstance(data, Dict):
                    self.logger.message_warning = f"Unexpected response data type for '{system_name}': {type(data)}"
                    return
                self.__clear_body_selection()

                # Populate SearchStarSystem from DB response
                sss: SearchStarSystem = self.search_star_system_data
                sss.clear()
                sss.star_system = data.get("name")
                sss.system_address = data.get("system_address")
                sss.star_class = data.get("star_class")
                sss.body_count = data.get("body_count")
                pos_x = data.get("pos_x")
                pos_y = data.get("pos_y")
                pos_z = data.get("pos_z")
                if pos_x is not None and pos_y is not None and pos_z is not None:
                    sss.star_position = (float(pos_x), float(pos_y), float(pos_z))
                sss.star_system_data_dict = data

                # Mark search as active source
                self._set_data(key=_SSGuiKeys.ACTIVE_SOURCE, value="search")

                self.logger.message_info = (
                    f"Search result loaded for '{system_name}': "
                    f"addr={sss.system_address}"
                )

                # Schedule UI update on the main thread
                frame: Optional[StarSystemFrame] = self.__ss_frame
                if frame:
                    frame.after_idle(self.__update_frame, sss)

            elif response.status == ResponseDbQueryStatusKeys.ERROR:
                self.logger.message_warning = (
                    f"Search query failed for '{system_name}': {response.error_msg}"
                )
            else:
                self.logger.message_info = (
                    f"System '{system_name}' not found in database"
                )

        except QueueEmpty:
            self.logger.message_warning = f"Search timeout for '{system_name}'"
        except Exception as e:
            self.logger.message_error = f"Search error for '{system_name}': {e}"

    def __toggle_system_bookmark_thread(
        self,
        system_address: int,
        callback: Callable[[Optional[bool]], None],
    ) -> None:
        """Send a bookmark toggle query and return the result on the UI thread."""
        from queue import Empty as QueueEmpty

        from disco2.comm.messages import DbQueryMessage, DbResponseMessage

        state: Optional[bool] = None
        app: Optional["App"] = self._get_data(key=_SSGuiKeys.APP, default_value=None)
        if app is None:
            self.logger.message_error = "Cannot toggle bookmark: app reference is None"
        else:
            reply_queue: MessageQueue = MessageQueue()
            query = DbQueryMessage(
                query_object={
                    "type": "system_bookmark_toggle",
                    "system_address": system_address,
                },
                reply_queue=reply_queue,
            )
            app.dispatcher.input_dispatcher.input_queue.put(query)
            try:
                response: DbResponseMessage = reply_queue.get(timeout=5.0)
                if response.status == ResponseDbQueryStatusKeys.OK and isinstance(
                    response.data, dict
                ):
                    result: Optional[bool] = response.data.get("is_bookmarked")
                    if isinstance(result, bool):
                        state = result
                    else:
                        self.logger.message_error = (
                            "Bookmark toggle returned an invalid state"
                        )
                else:
                    self.logger.message_error = (
                        f"Bookmark toggle failed for {system_address}: "
                        f"{response.error_msg}"
                    )
            except QueueEmpty:
                self.logger.message_error = (
                    f"Bookmark toggle timed out for system {system_address}"
                )
            except Exception as exc:
                self.logger.message_error = f"Bookmark toggle error: {exc}"

        frame: Optional[StarSystemFrame] = self.__ss_frame
        if frame is not None and frame.winfo_exists():
            frame.after_idle(callback, state)

    def __autocomplete_thread(self) -> None:
        """Worker thread for processing autocomplete requests.

        Continuously monitors the autocomplete queue for incoming prefix strings.
        For each prefix (draining queue to process only the latest), sends a
        DbQueryMessage to the DbProcessor and updates the frame suggestions via
        after_idle to ensure thread-safe UI update.
        """
        from disco2.comm.messages import DbQueryMessage, DbResponseMessage

        self.logger.message_info = "Autocomplete thread started"

        ac_queue: Optional[Queue] = self._get_data(
            key=_SSGuiKeys.AUTOCOMPLETE_QUEUE, default_value=None
        )
        if ac_queue is None:
            self.logger.message_error = "Autocomplete queue not initialized"
            return

        while self._get_data(key=_SSGuiKeys.AUTOCOMPLETE_RUNNING, default_value=False):
            try:
                prefix: str = ac_queue.get(timeout=0.5)

                # Drain queue - process only the latest request
                while not ac_queue.empty():
                    try:
                        prefix = ac_queue.get_nowait()
                    except Empty:
                        break

                # Get app reference for dispatcher access
                app: Optional[App] = self._get_data(
                    key=_SSGuiKeys.APP, default_value=None
                )
                if app is None:
                    continue

                # Send query to DbProcessor
                reply_queue: MessageQueue = MessageQueue()
                query = DbQueryMessage(
                    query_object={
                        "type": "system_name_search",
                        "prefix": prefix,
                        "limit": 15,
                    },
                    reply_queue=reply_queue,
                )
                app.dispatcher.input_dispatcher.input_queue.put(query)

                # Wait for response (blocking is safe here - not UI thread)
                try:
                    response: DbResponseMessage = reply_queue.get(timeout=2.0)
                    if response.status == ResponseDbQueryStatusKeys.OK and isinstance(
                        response.data, dict
                    ):
                        systems: List[Dict] = response.data.get("systems", [])
                        bookmarks: List[Dict] = response.data.get("bookmarks", [])
                    else:
                        systems = []
                        bookmarks = []
                        self.logger.message_warning = (
                            f"Autocomplete query failed for prefix '{prefix}': "
                            f"{response.error_msg}"
                        )
                except Empty:
                    systems = []
                    bookmarks = []
                    self.logger.message_warning = (
                        f"Autocomplete timeout for prefix: {prefix}"
                    )

                # Update UI safely via after_idle
                frame = self.__ss_frame
                if frame:
                    frame.after_idle(frame.update_suggestions, systems, bookmarks)

            except Empty:
                continue
            except Exception as e:
                self.logger.message_error = f"Autocomplete thread error: {e}"

        self.logger.message_info = "Autocomplete thread stopped"

    def __update_controls(self) -> None:
        """Update control states based on current star system data.

        Sets ss_entry always active, updates cs_button based on current star system,
        and updates ss_button based on whether ss_entry contains any text.
        """
        if self.__ss_frame:
            # ss_entry is always active
            self.__ss_frame.ss_entry.config(state=tk.NORMAL)

            # cs_button active only when current star system has system_address
            if self.current_star_system and self.current_star_system.system_address:
                self.__ss_frame.cs_button.config(state=tk.NORMAL)
            else:
                self.__ss_frame.cs_button.config(state=tk.DISABLED)

            # ss_button active only when ss_entry contains text
            entry_text: str = self.__ss_frame.ss_entry.get().strip()
            self.__ss_frame.ss_button.config(
                state=tk.NORMAL if entry_text else tk.DISABLED
            )

    def __update_frame(self, star_system: StarSystemData) -> None:
        """Update the GUI frame with new star system data.

        ### Arguments:
        * star_system: StarSystemData - The star system data to display (CurrentStarSystem or SearchStarSystem).
        """
        if self.__ss_frame:
            self.__update_controls()
            self.__ss_frame.update_display(star_system)
            self.__update_star_system_panel(star_system)
            self.__update_info_panel(star_system)
            self.__restore_body_selection(star_system)

    def __update_star_system_panel(self, star_system: StarSystemData) -> None:
        """Update the star system panel with sorted, filtered body list.

        ### Arguments:
        * star_system: StarSystemData - The star system data to display (CurrentStarSystem or SearchStarSystem).
        """
        if not self.__ss_frame:
            return
        # Track which system is currently rendered in the panel
        self._set_data(
            key=_SSGuiKeys.DISPLAY_SYSTEM_ADDRESS, value=star_system.system_address
        )
        panel: VerticalScrolledTkFrame = self.__ss_frame.sss_panel
        for widget in panel.interior.winfo_children():
            widget.destroy()

        data_dict: Dict = star_system.star_system_data_dict
        if not data_dict:
            return

        bodies: List[Dict] = data_dict.get("bodies", []) or []
        system_name: str = data_dict.get("name") or star_system.star_system or ""

        display_list, children_map = self.__build_body_display_list(bodies)
        for body_data in display_list:
            body_children: List[Dict] = children_map.get(body_data["body_id"], [])
            self.__ss_panel_row(panel, body_data, system_name, children=body_children)

    def __update_info_panel(self, star_system: StarSystemData) -> None:
        """Update the info panel with enriched star system data.

        ### Arguments:
        * star_system: StarSystemData - The star system data to display (CurrentStarSystem or SearchStarSystem).
        """
        if self.__ss_frame:
            info_panel: VerticalScrolledTkFrame = self.__ss_frame.sss_info_panel
            # Clear existing content
            for widget in info_panel.interior.winfo_children():
                widget.destroy()

            # Display enriched data (example)
            if star_system.star_system_data_dict:
                data: Dict = star_system.star_system_data_dict
                system_name: Optional[str] = (
                    data.get("star_system")
                    or data.get("name")
                    or star_system.star_system
                )
                system_address: Optional[int] = (
                    data.get("system_address") or star_system.system_address
                )
                if system_name is not None and system_address is not None:
                    is_bookmarked: bool = bool(data.get("is_bookmarked", False))
                    header_text = f"{system_name} ({system_address})"
                    self.__info_panel_row(
                        label_text="System",
                        value_text=header_text,
                        button_ref=lambda button: self.__toggle_system_bookmark_from_info(
                            button, system_address, data
                        ),
                        button_text="★" if is_bookmarked else "☆",
                        button_tooltip="Toggle system bookmark",
                        additional_buttons=[
                            (
                                lambda _button: self.__copy_system_name_to_clipboard(
                                    system_name
                                ),
                                "📋",
                                "Copy system name",
                            )
                        ],
                    )
                # Discovered date in game date format
                if "create_timestamp" in data:
                    ct = self.__info_panel_row(
                        label_text="Discovered Date",
                        # convert timestamp to readable format if needed, for now just display raw string
                        value_text=DateTimeHelper.date_formatter(
                            data["create_timestamp"], game_mode=True
                        ),
                    )
                    if ct:
                        CreateToolTip(
                            ct, DateTimeHelper.date_formatter(data["create_timestamp"])
                        )

                # last updated date
                if "timestamp" in data:
                    lu = self.__info_panel_row(
                        label_text="Last Updated Date",
                        value_text=DateTimeHelper.date_formatter(
                            data["timestamp"], game_mode=True
                        ),
                    )
                    if lu:
                        CreateToolTip(
                            lu, DateTimeHelper.date_formatter(data["timestamp"])
                        )
                if "star_class" in data:
                    self.__info_panel_row(
                        label_text="Star Class",
                        value_text=data["star_class"],
                    )
                if "body_count" in data:
                    self.__info_panel_row(
                        label_text="Body Count",
                        value_text=str(data["body_count"]),
                    )
                if "scanned_body_count" in data:
                    self.__info_panel_row(
                        label_text="Scanned Bodies",
                        value_text=str(data["scanned_body_count"]),
                    )

                # Display features data
                if "features" in data and isinstance(data["features"], dict):
                    features: Dict = data["features"]
                    if "allegiance" in features:
                        self.__info_panel_row(
                            label_text="Allegiance",
                            value_text=features["allegiance"],
                        )
                    if "economy_localised" in features:
                        self.__info_panel_row(
                            label_text="Economy",
                            value_text=features["economy_localised"],
                        )
                    if "second_economy_localised" in features:
                        self.__info_panel_row(
                            label_text="Second Economy",
                            value_text=features["second_economy_localised"],
                        )
                    if "government_localised" in features:
                        self.__info_panel_row(
                            label_text="Government",
                            value_text=features["government_localised"],
                        )
                    if "security_localised" in features:
                        self.__info_panel_row(
                            label_text="Security",
                            value_text=features["security_localised"],
                        )
                    if "population" in features:
                        pop_formatted = f"{features['population']:,}"
                        self.__info_panel_row(
                            label_text="Population",
                            value_text=pop_formatted,
                        )

                # Display factions
                if "factions" in data and isinstance(data["factions"], list):
                    factions: list = data["factions"]
                    factions.sort(key=lambda f: f.get("influence", 0.0), reverse=True)
                    if factions:
                        self.__info_panel_section_header(header_text="Factions")
                        for faction in factions:
                            if isinstance(faction, dict) and "name" in faction:
                                # Build faction info string
                                faction_parts = []
                                if "influence" in faction:
                                    influence_pct = f"{faction['influence'] * 100:.2f}%"
                                    faction_parts.append(f"Inf: {influence_pct}")
                                if "allegiance" in faction:
                                    faction_parts.append(
                                        f"Alg: {faction['allegiance']}"
                                    )
                                if "state" in faction and faction["state"] != "None":
                                    faction_parts.append(f"St: {faction['state']}")

                                faction_value = (
                                    " | ".join(faction_parts) if faction_parts else ""
                                )
                                self.__info_panel_row(
                                    label_text=faction["name"],
                                    value_text=faction_value,
                                )

                # Notes (always displayed)
                note_text: str = data.get("notes") or ""
                has_note: bool = len(note_text) > 0
                if has_note:
                    notes_pic: str = "⊟" if self.__system_notes_toggle_state else "⊞"
                    notes_header_text: str = f"{notes_pic} Notes"
                else:
                    notes_header_text = "Notes"
                system_notes_header: Optional[tk.Label] = (
                    self.__info_panel_section_header(
                        header_text=notes_header_text,
                        button_ref=lambda ss=star_system, nt=note_text: self.__notes_edit_system_cb(
                            ss, nt
                        ),
                    )
                )
                if has_note and self.__system_notes_toggle_state:
                    self.__info_panel_note(note_text)
                if system_notes_header and has_note:
                    system_notes_header.bind(
                        "<Button-1>",
                        lambda _e, ss=star_system: self.__system_notes_toggle_cb(ss),
                    )

    # Body constants
    _DISPLAY_BODY_TYPES: tuple = ("Star", "Planet", "Ring")
    _SCOOPABLE_STARS: tuple = ("O", "B", "A", "F", "G", "K", "M")

    def __build_body_display_list(
        self, bodies: List[Dict]
    ) -> Tuple[List[Dict], Dict[int, List[Dict]]]:
        """Build hierarchically ordered body list using depth-first tree traversal.

        Filters displayable bodies (Star/Planet/Ring), determines each body's
        immediate display-parent using the highest non-Null parent_body_id in its
        parent chain, inserts placeholder rows for parents not yet in the database,
        and returns the list in DFS order so each body's subtree appears contiguously
        (e.g. all children of Star A follow Star A before Star B is listed).

        The immediate parent is identified as max(non-Null parent_body_ids): in
        Elite Dangerous body_ids always increase with distance from the star, so
        the Ring/Planet/Star closest to a body always has the largest body_id
        among its ancestors.

        ### Arguments:
        * bodies: List[Dict] - Raw body list from star_system_data_dict.

        ### Returns:
        Tuple[List[Dict], Dict[int, List[Dict]]] - (DFS-ordered bodies with
        placeholders, children map: parent_body_id → list of child body dicts).
        """
        # --- 1. Filter displayable bodies; collect Belt Cluster bodies separately ---
        displayable: List[Dict] = []
        belt_clusters: List[Dict] = []
        for body in bodies:
            feat: Dict = body.get("features") or {}
            if (
                feat.get("star_type") is not None
                or feat.get("body_type") in self._DISPLAY_BODY_TYPES
            ):
                displayable.append(body)
            else:
                # Belt Cluster bodies (body_type=None) have parent_name "Ring";
                # keep them for info_panel detail but skip as panel rows.
                parents_raw: List[Dict] = body.get("parents") or []
                if any(p.get("parent_name") == "Ring" for p in parents_raw):
                    belt_clusters.append(body)

        body_map: Dict[int, Dict] = {b["body_id"]: b for b in displayable}
        children: Dict[int, List[Dict]] = {}
        roots: List[Dict] = []

        # --- 2. Build parent→children tree with placeholder insertion ---
        # Iterate over a snapshot; new placeholders are appended to displayable
        # and picked up because we re-check body_map after each addition.
        i: int = 0
        while i < len(displayable):
            body = displayable[i]
            i += 1
            parents: List[Dict] = body.get("parents") or []

            # Immediate display-parent: highest non-Null, non-zero parent_body_id
            non_null: List[Dict] = [
                p
                for p in parents
                if p.get("parent_name") not in (None, "Null")
                and p.get("parent_body_id", 0) > 0
            ]

            found_pid: Optional[int] = None
            if non_null:
                immediate = max(non_null, key=lambda p: p["parent_body_id"])
                pid: int = immediate["parent_body_id"]
                p_name: str = immediate.get("parent_name") or ""

                if pid in body_map:
                    found_pid = pid
                else:
                    # Missing parent – create placeholder so tree stays connected
                    if p_name == "Star":
                        ph_feat: Dict = {"star_type": "?", "body_type": "Star"}
                    elif p_name == "Planet":
                        ph_feat = {"body_type": "Planet"}
                    elif p_name == "Ring":
                        ph_feat = {"body_type": "Ring"}
                    else:
                        ph_feat = {}  # Unknown – still create a generic placeholder
                    placeholder: Dict = {
                        "body_id": pid,
                        "body_name": f"??? (id:{pid})",
                        "features": ph_feat,
                        "parents": [],
                        "signals": None,
                        "rings": [],
                    }
                    body_map[pid] = placeholder
                    displayable.append(placeholder)
                    found_pid = pid

            if found_pid is not None:
                if found_pid not in children:
                    children[found_pid] = []
                children[found_pid].append(body)
            else:
                roots.append(body)

        # --- 3. Sort roots and each child list by body_id ---
        roots.sort(key=lambda b: b.get("body_id", 0))
        for pid in children:
            children[pid].sort(key=lambda b: b.get("body_id", 0))

        # --- 4. DFS traversal ---
        result: List[Dict] = []
        visited: set = set()

        def _dfs(body_list: List[Dict]) -> None:
            for body in body_list:
                bid: int = body["body_id"]
                if bid in visited:
                    continue
                visited.add(bid)
                result.append(body)
                if bid in children:
                    _dfs(children[bid])

        _dfs(roots)

        # Safety net: append any bodies not reached by DFS
        for body in displayable:
            if body["body_id"] not in visited:
                result.append(body)

        # --- 5. Attach Belt Cluster bodies as children of their Ring parents ---
        # These are NOT shown as panel rows but ARE available via info_panel.
        for bc in belt_clusters:
            bc_parents: List[Dict] = bc.get("parents") or []
            ring_parent = next(
                (p for p in bc_parents if p.get("parent_name") == "Ring"), None
            )
            if ring_parent:
                ring_pid: int = ring_parent.get("parent_body_id", 0)
                if ring_pid not in children:
                    children[ring_pid] = []
                children[ring_pid].append(bc)
        for pid in children:
            children[pid].sort(key=lambda b: b.get("body_id", 0))

        return result, children

    def __get_body_icon(
        self,
        icon_key: str,
        has_atm: bool = False,
        has_ring: bool = False,
    ) -> Optional[tk.PhotoImage]:
        """Return a cached PhotoImage for the given icon key with optional overlays.

        Overlays are composited using PIL on first access and cached by the
        composite key ``icon_key|atm|ring`` to prevent garbage collection and
        repeated recomposition.

        ### Arguments:
        * icon_key: str - Icon key as returned by get_body_icon_key().
        * has_atm: bool - When True, draws a thin atmosphere ring around the planet.
        * has_ring: bool - When True, draws a Saturn-like ellipse across the planet.

        ### Returns:
        Optional[tk.PhotoImage] - A PhotoImage instance, or None on error.
        """
        cache: Optional[Dict] = self._get_data(key=_SSGuiKeys.ICON_CACHE)
        if cache is None:
            cache = {}
            self._set_data(
                key=_SSGuiKeys.ICON_CACHE, value=cache, set_default_type=dict
            )
        cache_key: str = f"{icon_key}|{int(has_atm)}|{int(has_ring)}"
        if cache_key not in cache:
            raw_png: Optional[bytes] = get_icon_data(icon_key)
            if raw_png is None:
                cache[cache_key] = None
            else:
                try:
                    import base64 as _b64
                    import io as _io
                    from PIL import Image as _Image, ImageDraw as _IDraw

                    img = _Image.open(_io.BytesIO(raw_png)).convert("RGBA")
                    if has_atm or has_ring:
                        draw = _IDraw.Draw(img)
                        cx, cy = 8, 8
                        if has_atm:
                            # Thin cyan-blue circle just inside icon border
                            r = 7
                            draw.ellipse(
                                [cx - r, cy - r, cx + r, cy + r],
                                outline=(140, 200, 255, 200),
                                width=1,
                            )
                        if has_ring:
                            # Saturn-like ellipse across the planet disk
                            draw.arc(
                                [1, 4, 15, 12],
                                190,
                                350,
                                fill=(210, 200, 170, 230),
                                width=1,
                            )
                            draw.arc(
                                [1, 4, 15, 12],
                                10,
                                170,
                                fill=(210, 200, 170, 110),
                                width=1,
                            )
                    buf = _io.BytesIO()
                    img.save(buf, format="PNG")
                    cache[cache_key] = tk.PhotoImage(
                        data=_b64.b64encode(buf.getvalue()).decode("ascii")
                    )
                except Exception:
                    cache[cache_key] = None
        value: Optional[tk.PhotoImage] = cache.get(cache_key)
        return value

    def __sort_bodies(self, bodies: List[Dict]) -> List[Dict]:
        """Filter and sort celestial bodies for panel display.

        Kept for backward compatibility. New code should use
        __build_body_display_list which also handles hierarchy and placeholders.

        ### Arguments:
        * bodies: List[Dict] - Raw body list from star_system_data_dict.

        ### Returns:
        List[Dict] - Filtered and sorted list of body data dicts.
        """
        visible: List[Dict] = []
        for body in bodies:
            feat: Dict = body.get("features") or {}
            bt: Optional[str] = feat.get("body_type")
            st: Optional[str] = feat.get("star_type")
            if bt in self._DISPLAY_BODY_TYPES or st is not None:
                visible.append(body)
        visible.sort(key=lambda b: b.get("body_id", 0))
        return visible

    def __ss_panel_row(
        self,
        panel: VerticalScrolledTkFrame,
        body_data: Dict,
        system_name: str,
        children: Optional[List[Dict]] = None,
    ) -> None:
        """Create a single row frame for one celestial body in the system panel.

        Builds a packed Frame containing: optional indent spacer, body name label
        (left), and right-aligned status labels (distance, temperature, icons for
        landable / terraform / bio / geo / mining / human / guardian / other /
        first-discovered / first-mapped / scoopable). A left-click on the row
        triggers __show_body_in_info_panel.

        ### Arguments:
        * panel: VerticalScrolledTkFrame - Parent scrolled panel to attach the row to.
        * body_data: Dict - Single body dict from star_system_data_dict["bodies"].
        * system_name: str - Name of the star system (used to shorten body names).
        * children: Optional[List[Dict]] - Direct child bodies (used by Ring rows to
          show Belt Cluster details in info_panel on click). Defaults to None.
        """
        feat: Dict = body_data.get("features") or {}
        body_name: str = body_data.get("body_name") or ""
        body_id: int = body_data.get("body_id", 0)
        parents: List[Dict] = body_data.get("parents") or []
        star_type: Optional[str] = feat.get("star_type")

        # Shorten name: strip system name prefix for planets/moons
        short_name: str = body_name.replace(system_name, "").strip() or body_name
        if not short_name:
            bt: str = feat.get("body_type") or star_type or "?"
            short_name = f"{bt} (id:{body_id})"

        # Visual depth:
        #   Stars are always at depth 0 regardless of parent chain.
        #   Other bodies: count non-Null, non-zero parents.
        #     Planet/Ring orbiting a Star           → 1 non-Null parent  → depth 1
        #     Belt Cluster (Ring parent + Star)      → 2 non-Null parents → depth 2
        #     Moon (Planet parent + Star)            → 2 non-Null parents → depth 2
        #     Planet orbiting BaryCentre only        → 0 non-Null parents → depth 0
        if star_type is not None:
            depth: int = 0
        else:
            depth = sum(
                1
                for p in parents
                if p.get("parent_name") not in (None, "Null")
                and p.get("parent_body_id", 0) > 0
            )
        indent_px: int = depth * 10

        # Parse signals
        signals: Dict = body_data.get("signals") or {}
        sig_list: List[Dict] = signals.get("signals") or []
        bio_count: int = 0
        geo_count: int = 0
        human_count: int = 0
        guardian_count: int = 0
        mining_count: int = 0
        other_count: int = 0
        for sig in sig_list:
            sig_type: str = sig.get("type") or ""
            sig_type_localised: str = sig.get("type_localised") or ""
            sig_count: int = sig.get("count") or 0
            if "Biological" in sig_type:
                bio_count = sig_count
            elif "Geological" in sig_type:
                geo_count = sig_count
            # elif "Human" in sig_type:
            #     human_count = sig_count
            elif "Guardian" in sig_type:
                guardian_count = sig_count
            elif (
                "PlanetaryMiningLocation" in sig_type
                or sig_type_localised == "Planetary Mining Location"
            ):
                mining_count = sig_count
            elif "Other" in sig_type:
                other_count = sig_count

        # Count completed bio scans (ScanOrganic done=True per species)
        bio_done: int = 0
        if bio_count > 0:
            genuses_data: Dict = body_data.get("genuses") or {}
            for genus in genuses_data.get("genuses") or []:
                for scan in genus.get("scans") or []:
                    if scan.get("done"):
                        bio_done += 1

        # Count geo codex entries (CodexEntry with Geology sub_category)
        geo_done: int = 0
        if geo_count > 0:
            for codex in body_data.get("codexes") or []:
                sub_cat: str = codex.get("sub_category") or ""
                if "Geology" in sub_cat:
                    geo_done += 1

        # Row frame
        row_frame = tk.Frame(
            panel.interior,
            relief=tk.GROOVE,
            borderwidth=1,
            cursor="hand2",
        )
        row_frame.pack(fill=tk.X, pady=0)

        # Right-side labels (pack first so name label fills remaining space)
        dist: Optional[float] = feat.get("distance_from_arrival_ls")
        if dist and dist > 0:
            tk.Label(
                row_frame,
                text=f"{int(dist)} ls",
                font=("TkDefaultFont", 8),
            ).pack(side=tk.RIGHT, padx=2)

        temp: Optional[float] = feat.get("surface_temperature")
        if temp:
            tk.Label(
                row_frame,
                text=f"{int(temp)} K",
                font=("TkDefaultFont", 8),
            ).pack(side=tk.RIGHT, padx=2)

        if bio_count > 0:
            bio_all_done: bool = bio_done >= bio_count
            bio_text: str = f"🌿✓{bio_count}" if bio_all_done else f"🌿{bio_count}"
            bio_fg: str = "#888888" if bio_all_done else "#44aa44"
            bio_lbl = tk.Label(
                row_frame,
                text=bio_text,
                font=("TkDefaultFont", 8),
                fg=bio_fg,
            )
            bio_lbl.pack(side=tk.RIGHT, padx=2)
            tip_done: str = f" ({bio_done} complete)" if bio_done > 0 else ""
            CreateToolTip(bio_lbl, f"Biological signals: {bio_count}{tip_done}")

        if geo_count > 0:
            geo_all_done: bool = geo_done >= geo_count
            geo_text: str = f"🌋✓{geo_count}" if geo_all_done else f"🌋{geo_count}"
            geo_fg: str = "#888888" if geo_all_done else "#cc6600"
            geo_lbl = tk.Label(
                row_frame,
                text=geo_text,
                font=("TkDefaultFont", 8),
                fg=geo_fg,
            )
            geo_lbl.pack(side=tk.RIGHT, padx=2)
            geo_tip_done: str = f" ({geo_done} found)" if geo_done > 0 else ""
            CreateToolTip(geo_lbl, f"Geological signals: {geo_count}{geo_tip_done}")

        # if human_count > 0:
        #     hum_lbl = tk.Label(
        #         row_frame,
        #         text=f"👤{human_count}",
        #         font=("TkDefaultFont", 8),
        #         fg="#4444cc",
        #     )
        #     hum_lbl.pack(side=tk.RIGHT, padx=2)
        #     CreateToolTip(hum_lbl, f"Human signals: {human_count}")

        if guardian_count > 0:
            guard_lbl = tk.Label(
                row_frame,
                text=f"👽{guardian_count}",
                font=("TkDefaultFont", 8),
                fg="#aa44aa",
            )
            guard_lbl.pack(side=tk.RIGHT, padx=2)
            CreateToolTip(guard_lbl, f"Guardian signals: {guardian_count}")

        if mining_count > 0:
            mining_lbl = tk.Label(
                row_frame,
                text=f"⛏{mining_count}",
                font=("TkDefaultFont", 8),
                fg="#996633",
            )
            mining_lbl.pack(side=tk.RIGHT, padx=2)
            CreateToolTip(mining_lbl, f"Planetary Mining Locations: {mining_count}")

        if other_count > 0:
            other_lbl = tk.Label(
                row_frame,
                text=f"❓{other_count}",
                font=("TkDefaultFont", 8),
                fg="#aaaaaa",
            )
            other_lbl.pack(side=tk.RIGHT, padx=2)
            CreateToolTip(other_lbl, f"Other signals: {other_count}")

        if feat.get("landable"):
            land_lbl = tk.Label(
                row_frame,
                text="⬇",
                font=("TkDefaultFont", 8),
                fg="#2266cc",
            )
            land_lbl.pack(side=tk.RIGHT, padx=1)
            CreateToolTip(land_lbl, "Landable")

        tf: Optional[str] = feat.get("terraform_state")
        if tf and tf != "None":
            tf_lbl = tk.Label(
                row_frame,
                text="🌍",
                font=("TkDefaultFont", 8),
                fg="#22aa22",
            )
            tf_lbl.pack(side=tk.RIGHT, padx=1)
            CreateToolTip(tf_lbl, f"Terraform: {tf}")

        if feat.get("was_discovered_first"):
            disc_lbl = tk.Label(
                row_frame,
                text="★",
                font=("TkDefaultFont", 8),
                fg="#ffaa00",
            )
            disc_lbl.pack(side=tk.RIGHT, padx=1)
            CreateToolTip(disc_lbl, "First discovered")

        if feat.get("was_mapped_first"):
            map_lbl = tk.Label(
                row_frame,
                text="🗺",
                font=("TkDefaultFont", 8),
                fg="#ffaa00",
            )
            map_lbl.pack(side=tk.RIGHT, padx=1)
            CreateToolTip(map_lbl, "First mapped")

        was_mapped: Optional[bool] = feat.get("was_mapped")
        if (
            was_mapped is not None
            and not was_mapped
            and not feat.get("was_mapped_first")
            and not star_type
        ):
            map_lbl = tk.Label(
                row_frame,
                text="🗺",
                font=("TkDefaultFont", 8),
                fg="#266f01",
            )
            map_lbl.pack(side=tk.RIGHT, padx=1)
            CreateToolTip(map_lbl, "Need to be mapped")

        if star_type and star_type[:1] in self._SCOOPABLE_STARS:
            sc_lbl = tk.Label(
                row_frame,
                text="⛽",
                font=("TkDefaultFont", 8),
                fg="#D22619",
            )
            sc_lbl.pack(side=tk.RIGHT, padx=2)
            CreateToolTip(sc_lbl, "Fuel scoopable")

        if body_data.get("notes"):
            note_lbl = tk.Label(
                row_frame,
                text="📄",
                font=("TkDefaultFont", 8),
            )
            note_lbl.pack(side=tk.RIGHT, padx=1)
            CreateToolTip(note_lbl, "Has note")

        # Indent spacer
        if indent_px > 0:
            tk.Label(
                row_frame,
                text=" " * (indent_px // 5),
                font=("TkDefaultFont", 9),
            ).pack(side=tk.LEFT)

        # Body type icon
        icon_key: Optional[str] = get_body_icon_key(feat)
        if icon_key:
            atm_type: Optional[str] = feat.get("atmosphere_type")
            has_atm: bool = bool(atm_type and atm_type not in ("", "None"))
            has_ring: bool = bool(body_data.get("rings"))
            icon_img = self.__get_body_icon(
                icon_key, has_atm=has_atm, has_ring=has_ring
            )
            if icon_img:
                icon_lbl = tk.Label(row_frame, image=icon_img, padx=1)
                icon_lbl.pack(side=tk.LEFT)

        # Name label
        name_font = ("TkDefaultFont", 9, "bold") if star_type else ("TkDefaultFont", 9)
        name_lbl = tk.Label(
            row_frame,
            text=short_name,
            font=name_font,
            anchor=tk.W,
        )
        name_lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Tooltip for name label
        tip_lines: List[str] = []
        if star_type:
            sc = feat.get("sub_class") or ""
            lum = feat.get("luminosity") or ""
            tip_lines.append(f"Star: {star_type}{sc} {lum}".strip())
            sm: Optional[float] = feat.get("stellar_mass")
            if sm is not None:
                tip_lines.append(f"Stellar mass: {sm:.3f} M☉")
        elif feat.get("planet_class"):
            tip_lines.append(f"Class: {feat['planet_class']}")
            sg: Optional[float] = feat.get("surface_gravity")
            if sg is not None:
                tip_lines.append(f"Gravity: {sg:.2f} g")
            me: Optional[float] = feat.get("mass_em")
            if me is not None:
                tip_lines.append(f"Earth mass: {me:.3f}")
            atm: Optional[str] = feat.get("atmosphere") or feat.get("atmosphere_type")
            if atm:
                tip_lines.append(f"Atmosphere: {atm}")
        if tip_lines:
            CreateToolTip(name_lbl, tip_lines)

        # Click binding: show body details in info_panel
        click_cb = lambda _event, bd=body_data, ch=children, sn=system_name: self.__show_body_in_info_panel(
            bd, ch, sn
        )
        row_frame.bind("<Button-1>", click_cb)
        name_lbl.bind("<Button-1>", click_cb)

    def __show_body_in_info_panel(
        self,
        body_data: Dict,
        children: Optional[List[Dict]] = None,
        system_name: str = "",
    ) -> None:
        """Populate the info panel with details for the selected body.

        Replaces the current info_panel content with data specific to the clicked
        body. All fields are added conditionally – only if the value is present
        in the body features dict. For Ring bodies with children, the Belt Cluster
        list is appended at the bottom.

        ### Arguments:
        * body_data: Dict - Single body dict from star_system_data_dict["bodies"].
        * children: Optional[List[Dict]] - Direct child bodies of this body (Belt
          Clusters for Ring rows). Defaults to None.
        * system_name: str - System name used to shorten child body names. Defaults to "".
        """
        if not self.__ss_frame:
            return

        # Persist body selection so it survives background panel refreshes
        body_id: Optional[int] = body_data.get("body_id")
        display_addr: Optional[int] = self._get_data(
            key=_SSGuiKeys.DISPLAY_SYSTEM_ADDRESS
        )
        self._set_data(key=_SSGuiKeys.SELECTED_BODY_ID, value=body_id)
        self._set_data(key=_SSGuiKeys.SELECTED_SYSTEM_ADDRESS, value=display_addr)

        info_panel: VerticalScrolledTkFrame = self.__ss_frame.sss_info_panel
        for widget in info_panel.interior.winfo_children():
            widget.destroy()

        feat: Dict = body_data.get("features") or {}
        body_name: str = (
            body_data.get("body_name") or f"Body {body_data.get('body_id', '?')}"
        )

        star_type: Optional[str] = feat.get("star_type")
        if star_type is not None:
            self.__info_panel_row("Star", body_name)
        else:
            self.__info_panel_row("Body", body_name)

        # Discovered date in game date format
        if "create_timestamp" in body_data:
            ct = self.__info_panel_row(
                label_text="Discovered Date",
                # convert timestamp to readable format if needed, for now just display raw string
                value_text=DateTimeHelper.date_formatter(
                    body_data["create_timestamp"], game_mode=True
                ),
            )
            if ct:
                CreateToolTip(
                    ct, DateTimeHelper.date_formatter(body_data["create_timestamp"])
                )

        # last updated date
        if "timestamp" in body_data:
            lu = self.__info_panel_row(
                label_text="Last Updated Date",
                value_text=DateTimeHelper.date_formatter(
                    body_data["timestamp"], game_mode=True
                ),
            )
            if lu:
                CreateToolTip(lu, DateTimeHelper.date_formatter(body_data["timestamp"]))

        if star_type is not None:
            # Star-specific fields
            sc: Optional[int] = feat.get("sub_class")
            lum: Optional[str] = feat.get("luminosity")
            spec = f"{star_type}{sc if sc is not None else ''} {lum or ''}".strip()
            self.__info_panel_row("Spectral class", spec)
            sm: Optional[float] = feat.get("stellar_mass")
            if sm is not None:
                self.__info_panel_row("Stellar mass", f"{sm:.3f} M☉")
            age: Optional[int] = feat.get("age_my")
            if age is not None:
                self.__info_panel_row("Age", f"{age} My")
        else:
            # Planet / ring fields
            pc: Optional[str] = feat.get("planet_class")
            if pc:
                self.__info_panel_row("Class", pc)

        # Shared fields
        temp: Optional[float] = feat.get("surface_temperature")
        if temp is not None:
            self.__info_panel_row("Temperature", f"{int(temp)} K")

        dist: Optional[float] = feat.get("distance_from_arrival_ls")
        if dist is not None:
            self.__info_panel_row("Distance", f"{int(dist)} ls")

        radius: Optional[float] = feat.get("radius")
        if radius is not None:
            self.__info_panel_row(
                "Radius",
                f"{int(radius) / 1000:.1f} km",
                button_ref=lambda _button, bd=body_data, r=radius: self.__probes_edit_body_cb(
                    bd, r
                ),
            )

        n_probes: Optional[int] = feat.get("nprobes")
        if n_probes is not None and star_type is None:
            self.__info_panel_row("Estimated Probes", str(n_probes))

        if star_type is None:
            sg: Optional[float] = feat.get("surface_gravity")
            if sg is not None:
                self.__info_panel_row("Gravity", f"{sg:.2f} g")
            me: Optional[float] = feat.get("mass_em")
            if me is not None:
                self.__info_panel_row("Earth mass", f"{me:.3f}")
            atm: Optional[str] = feat.get("atmosphere") or feat.get("atmosphere_type")
            if atm:
                self.__info_panel_row("Atmosphere", atm)
            sp: Optional[float] = feat.get("surface_pressure")
            if sp:
                if float(f"{sp / 101325:.2f}") >= 0.1:
                    self.__info_panel_row("Pressure", f"{sp / 101325:.2f} atm")
                else:
                    self.__info_panel_row("Pressure", f"{int(sp)} Pa")
            volcanism: Optional[str] = feat.get("volcanism")
            if volcanism:
                self.__info_panel_row("Volcanism", volcanism)
            tf: Optional[str] = feat.get("terraform_state")
            if tf and tf != "None":
                self.__info_panel_row("Terraform", tf)
            land: Optional[bool] = feat.get("landable")
            if land is not None:
                self.__info_panel_row("Landable", "Yes" if land else "No")
            res_lvl: Optional[str] = feat.get("reserve_level")
            if res_lvl and res_lvl != "None":
                self.__info_panel_row("Reserve level", res_lvl)

        # Materials
        mats: List[Dict] = feat.get("materials") or []
        if mats:
            materials_pic: str = "⊞" if not self.__materials_toggle_state else "⊟"
            materials_list: Optional[tk.Label] = self.__info_panel_section_header(
                f"{materials_pic} Materials"
            )
            if self.__materials_toggle_state:
                for mat in sorted(
                    mats, key=lambda x: x.get("percentage", 0.0), reverse=True
                ):
                    self.__info_panel_row(
                        mat.get("material") or "?",
                        f"{mat.get('percentage', 0.0):.1f}%",
                    )
            if materials_list:
                materials_list.bind(
                    "<Button-1>",
                    lambda _e, bd=body_data, ch=children, sn=system_name: self.__materials_button_cb(
                        bd, ch, sn
                    ),
                )

        # Atmosphere composition
        atm_comp: List[Dict] = feat.get("atmosphere_composition") or []
        if atm_comp:
            atm_pic: str = (
                "⊞" if not self.__atmosphere_composition_toggle_state else "⊟"
            )
            atmosphere_composition_list: Optional[tk.Label] = (
                self.__info_panel_section_header(f"{atm_pic} Atmosphere composition")
            )
            if self.__atmosphere_composition_toggle_state:
                for comp in sorted(
                    atm_comp, key=lambda x: x.get("percentage", 0.0), reverse=True
                ):
                    self.__info_panel_row(
                        comp.get("gas", "?"),
                        f"{comp.get('percentage', 0.0):.1f}%",
                    )
            if atmosphere_composition_list:
                atmosphere_composition_list.bind(
                    "<Button-1>",
                    lambda _e, bd=body_data, ch=children, sn=system_name: self.__atmosphere_composition_button_cb(
                        bd, ch, sn
                    ),
                )

        # Discovery status
        was_disc_first: bool = feat.get("was_discovered_first") or False
        was_map_first: bool = feat.get("was_mapped_first") or False
        was_foot: Optional[bool] = feat.get("was_footfalled")
        if was_disc_first or was_map_first or was_foot:
            discovery_pic: str = (
                "⊞" if not self.__discovery_status_toggle_state else "⊟"
            )
            discovery_status_list: Optional[tk.Label] = (
                self.__info_panel_section_header(f"{discovery_pic} Discovery status")
            )
            if self.__discovery_status_toggle_state:
                if was_disc_first:
                    self.__info_panel_row("First discovered", "✓")
                if was_map_first:
                    self.__info_panel_row("First mapped", "✓")
                if was_foot:
                    self.__info_panel_row("Footfall", "✓")
            if discovery_status_list:
                discovery_status_list.bind(
                    "<Button-1>",
                    lambda _e, bd=body_data, ch=children, sn=system_name: self.__discovery_status_button_cb(
                        bd, ch, sn
                    ),
                )

        # Signals
        signals: Dict = body_data.get("signals") or {}
        sig_list: List[Dict] = signals.get("signals") or []
        if sig_list:
            signals_pic: str = "⊞" if not self.__signals_toggle_state else "⊟"
            signals_section: Optional[tk.Label] = self.__info_panel_section_header(
                f"{signals_pic} Signals"
            )
            if self.__signals_toggle_state:
                for sig in sig_list:
                    raw_type: str = sig.get("type") or ""
                    lbl: str = sig.get("type_localised") or raw_type
                    if lbl.startswith("$SAA_SignalType_"):
                        lbl = lbl.replace("$SAA_SignalType_", "").replace(";", "")
                    self.__info_panel_row(lbl, str(sig.get("count") or 0))
            if signals_section:
                signals_section.bind(
                    "<Button-1>",
                    lambda _e, bd=body_data, ch=children, sn=system_name: self.__signals_button_cb(
                        bd, ch, sn
                    ),
                )

        # Biological genuses
        genuses_data: Optional[Dict] = body_data.get("genuses")
        if isinstance(genuses_data, dict):
            genus_list: List[Dict] = genuses_data.get("genuses") or []
            if genus_list:
                biological_genuses_pic: str = (
                    "⊞" if not self.__biological_genuses_toggle_state else "⊟"
                )
                biological_genuses_section: Optional[tk.Label] = (
                    self.__info_panel_section_header(
                        f"{biological_genuses_pic} Biological genuses"
                    )
                )
                if self.__biological_genuses_toggle_state:
                    for genus in sorted(
                        genus_list,
                        key=lambda g: (
                            g.get("genus_localised") or g.get("genus") or "?"
                        ),
                    ):
                        genus_name: str = (
                            genus.get("genus_localised") or genus.get("genus") or "?"
                        )
                        scans: List[Dict] = genus.get("scans") or []
                        if scans:
                            for scan in scans:
                                species: str = (
                                    scan.get("species_localised")
                                    or scan.get("species")
                                    or ""
                                )
                                done: bool = scan.get("done") or False
                                count_s: int = scan.get("count") or 0
                                status: str = "✓" if done else f"{count_s}/3"
                                self.__info_panel_row(
                                    genus_name, f"{species} [{status}]"
                                )
                        else:
                            # Genus detected from mapping; no scan data yet
                            label: Optional[tk.Label] = self.__info_panel_row(
                                genus_name, "🔍"
                            )
                            if label:
                                CreateToolTip(
                                    label,
                                    "Genus detected from mapping; no scan data yet",
                                )
                if biological_genuses_section:
                    biological_genuses_section.bind(
                        "<Button-1>",
                        lambda _e, bd=body_data, ch=children, sn=system_name: self.__biological_genuses_button_cb(
                            bd, ch, sn
                        ),
                    )

        # Rings
        rings: List[Dict] = body_data.get("rings") or []
        if rings:
            self.__info_panel_section_header("Rings")
            for ring in rings:
                ring_name: str = ring.get("name") or "Ring"
                ring_class: str = ring.get("ring_class") or ""
                # strip eRingClass_ prefix and parenthetical mass info for cleaner display
                if ring_class.startswith("eRingClass_"):
                    ring_class = (
                        ring_class.replace("eRingClass_", "").split("(")[0].strip()
                    )
                # split ring_class MetalRich/Water/Ice into "Metal-rich", "Water", "Ice"
                if ring_class in ("MetalRich", "Metal-rich"):
                    ring_class = "Metal Rich"

                self.__info_panel_row(ring_name, ring_class)

        # Codex entries
        codexes: List[Dict] = body_data.get("codexes") or []
        if codexes:
            self.__info_panel_section_header("Codex")
            for codex in sorted(
                codexes,
                key=lambda c: (c.get("name_localised") or c.get("name") or "?"),
            ):
                lbl: str = codex.get("name_localised") or codex.get("name") or "?"
                sub_cat: str = codex.get("sub_category_localised") or ""
                voucher: Optional[int] = codex.get("voucher_amount")
                val_parts = []
                if sub_cat:
                    val_parts.append(sub_cat)
                if voucher:
                    val_parts.append(f"{voucher} Cr")
                self.__info_panel_row(lbl, "  |  ".join(val_parts) if val_parts else "")

        # Belt Cluster children (shown when this body is a Ring/Belt body)
        feat_bt: Optional[str] = (body_data.get("features") or {}).get("body_type")
        if feat_bt == "Ring" and children:
            cluster_count: int = len(children)
            self.__info_panel_section_header(f"Belt Clusters ({cluster_count})")
            for cluster in sorted(children, key=lambda c: c.get("body_id", 0)):
                c_name: str = (
                    cluster.get("body_name")
                    or f"Cluster (id:{cluster.get('body_id', '?')})"
                )
                short_c: str = c_name.replace(system_name, "").strip() or c_name
                c_feat: Dict = cluster.get("features") or {}
                c_dist: Optional[float] = c_feat.get("distance_from_arrival_ls")
                # Build value string: distance + discovery flags
                parts: List[str] = []
                if c_dist is not None:
                    parts.append(f"{int(c_dist)} ls")
                flags: List[str] = []
                if c_feat.get("was_discovered"):
                    flags.append("D✓")
                if c_feat.get("was_mapped"):
                    flags.append("M✓")
                if c_feat.get("was_footfalled"):
                    flags.append("F✓")
                if c_feat.get("was_discovered_first"):
                    flags.append("★disc")
                if c_feat.get("was_mapped_first"):
                    flags.append("★map")
                if flags:
                    parts.append("  ".join(flags))
                self.__info_panel_row(short_c, "  ".join(parts))

        # Notes (always displayed)
        body_note_text: str = body_data.get("notes") or ""
        has_body_note: bool = len(body_note_text) > 0
        if has_body_note:
            body_notes_pic: str = "⊟" if self.__body_notes_toggle_state else "⊞"
            body_notes_header_text: str = f"{body_notes_pic} Notes"
        else:
            body_notes_header_text = "Notes"
        body_notes_header: Optional[tk.Label] = self.__info_panel_section_header(
            header_text=body_notes_header_text,
            button_ref=lambda bd=body_data: self.__notes_edit_body_cb(bd),
        )
        if has_body_note and self.__body_notes_toggle_state:
            self.__info_panel_note(body_note_text)
        if body_notes_header and has_body_note:
            body_notes_header.bind(
                "<Button-1>",
                lambda _e, bd=body_data, ch=children, sn=system_name: self.__body_notes_toggle_cb(
                    bd, ch, sn
                ),
            )

    def __info_panel_note(self, note_text: str) -> None:
        """Render a multiline note without a redundant field label.

        ### Arguments:
        * note_text: str - Note text to display.
        """
        if self.__ss_frame:
            info_panel: VerticalScrolledTkFrame = self.__ss_frame.sss_info_panel
            note_display = NotesDisplay(info_panel.interior, text=note_text)
            note_display.pack(fill=tk.X, padx=5, pady=3)

    def __copy_system_name_to_clipboard(self, system_name: str) -> None:
        """Copy only the system name to the system clipboard.

        ### Arguments:
        * system_name: str - System name to copy.
        """
        clipboard = ClipBoard()
        if not clipboard.is_tool:
            self.logger.message_error = "Cannot copy system name: clipboard unavailable"
            return
        clipboard.copy(system_name)

    def __toggle_system_bookmark_from_info(
        self,
        button: tk.Button,
        system_address: int,
        system_data: Dict,
    ) -> None:
        """Toggle a system bookmark and update the Info panel button.

        ### Arguments:
        * button: tk.Button - The bookmark action button.
        * system_address: int - Unique address of the system to toggle.
        * system_data: Dict - Display data updated with the resulting bookmark state.
        """
        button.configure(state=tk.DISABLED)

        def update_button(is_bookmarked: Optional[bool]) -> None:
            if not button.winfo_exists():
                return
            button.configure(state=tk.NORMAL)
            if is_bookmarked is None:
                return
            system_data["is_bookmarked"] = is_bookmarked
            button.configure(text="★" if is_bookmarked else "☆")
            frame: Optional[StarSystemFrame] = self.__ss_frame
            if frame is not None:
                frame.refresh_suggestions()

        self.toggle_system_bookmark(system_address, update_button)

    def __info_panel_row(
        self,
        label_text: str,
        value_text: str,
        button_ref: Optional[Callable[[tk.Button], None]] = None,
        button_text: str = "🦯",
        button_tooltip: str = "Edit probes",
        additional_buttons: Optional[
            List[Tuple[Callable[[tk.Button], None], str, str]]
        ] = None,
    ) -> Optional[tk.Label]:
        """Create a single row for the info panel.

        ### Arguments:
        * label_text: str - The text for the label.
        * value_text: str - The text for the value.
        * button_ref: Optional[Callable[[tk.Button], None]] - Optional action
          callback receiving the button widget.
        * button_text: str - Action button text. Defaults to the probe icon.
        * button_tooltip: str - Action button tooltip.
        * additional_buttons: Optional[List[Tuple[Callable, str, str]]] - Extra
          action buttons with callback, text, and tooltip.

        ### Returns:
        Optional[tk.Label] - The value Label widget, or None if the frame is not set.
        """
        if self.__ss_frame:
            info_panel: VerticalScrolledTkFrame = self.__ss_frame.sss_info_panel
            row = LabeledLabel(
                info_panel.interior,
                label_text=f"{label_text}:",
                value_text=value_text,
                label_width=25,
                value_fill=True,
                relief=tk.FLAT,
                borderwidth=1,
            )
            row.pack(fill=tk.X, pady=1)
            row.label.configure(font=("TkDefaultFont", 9, "bold"), anchor=tk.W)
            row.value_label.configure(font=("TkDefaultFont", 9))
            buttons: List[Tuple[Callable[[tk.Button], None], str, str]] = []
            if button_ref is not None:
                buttons.append((button_ref, button_text, button_tooltip))
            if additional_buttons is not None:
                buttons.extend(additional_buttons)
            for callback, text, tooltip in buttons:
                action_btn = tk.Button(
                    row,
                    text=text,
                    font=("TkDefaultFont", 8),
                    relief=tk.RAISED,
                    borderwidth=1,
                    padx=2,
                    pady=0,
                )
                action_btn.configure(
                    command=lambda btn=action_btn, action=callback: action(btn)
                )
                action_btn.pack(side=tk.RIGHT)
                CreateToolTip(action_btn, tooltip)
            return row.value_label

    def __info_panel_section_header(
        self,
        header_text: str,
        button_ref: Optional[Callable] = None,
    ) -> Optional[tk.Label]:
        """Create a section header in the info panel.

        Creates a header row with an optional action button on the right side.
        When button_ref is provided, a small edit button (📝) is placed on the
        right side of the header row and calls button_ref when clicked.

        ### Arguments:
        * header_text: str - The text for the section header.
        * button_ref: Optional[Callable] - Optional callback for the edit button.
          When provided, a form-icon button is displayed on the right. Defaults to None.

        ### Returns:
        Optional[tk.Label] - The header Label widget, or None if the frame is not set.
        """
        if self.__ss_frame:
            info_panel: VerticalScrolledTkFrame = self.__ss_frame.sss_info_panel
            header_frame = tk.Frame(info_panel.interior, relief=tk.FLAT, borderwidth=0)
            header_frame.pack(fill=tk.X, pady=(8, 2))
            if button_ref is not None:
                edit_btn = tk.Button(
                    header_frame,
                    text="📝",
                    font=("TkDefaultFont", 8),
                    relief=tk.RAISED,
                    borderwidth=1,
                    padx=2,
                    pady=0,
                    command=button_ref,
                )
                edit_btn.pack(side=tk.RIGHT)
                CreateToolTip(edit_btn, "Edit notes")
            header = tk.Label(
                header_frame,
                text=header_text,
                font=("TkDefaultFont", 10, "bold"),
                anchor=tk.W,
            )
            header.pack(side=tk.LEFT, fill=tk.X, expand=True)
            # Optional: Add separator line
            separator = ttk.Separator(info_panel.interior, orient=tk.HORIZONTAL)
            separator.pack(fill=tk.X, pady=(0, 4))
            return header

    def __atmosphere_composition_button_cb(
        self, bd: Dict, ch: Optional[List[Dict]], sn: str
    ) -> None:
        """Callback for the Atmosphere composition toggle button.

        Toggles the atmosphere composition display state and triggers a refresh
        of the current body info panel content.

        ### Arguments:
        * bd: Dict - Body data dict for the currently selected body.
        * ch: Optional[List[Dict]] - Direct child bodies (Belt Clusters for Ring rows).
        * sn: str - System name used to shorten child body names.
        """
        current_state: bool = self.__atmosphere_composition_toggle_state
        self.__atmosphere_composition_toggle_state = not current_state
        self.__show_body_in_info_panel(bd, ch, sn)

    def __biological_genuses_button_cb(
        self, bd: Dict, ch: Optional[List[Dict]], sn: str
    ) -> None:
        """Callback for the Biological genuses toggle button.

        Toggles the biological genuses display state and triggers a refresh
        of the current body info panel content.

        ### Arguments:
        * bd: Dict - Body data dict for the currently selected body.
        * ch: Optional[List[Dict]] - Direct child bodies (Belt Clusters for Ring rows).
        * sn: str - System name used to shorten child body names.
        """
        current_state: bool = self.__biological_genuses_toggle_state
        self.__biological_genuses_toggle_state = not current_state
        self.__show_body_in_info_panel(bd, ch, sn)

    def __body_notes_toggle_cb(
        self, bd: Dict, ch: Optional[List[Dict]], sn: str
    ) -> None:
        """Callback for the body Notes section toggle button.

        Toggles the body notes display state and triggers a refresh
        of the current body info panel content.

        ### Arguments:
        * bd: Dict - Body data dict for the currently selected body.
        * ch: Optional[List[Dict]] - Direct child bodies (Belt Clusters for Ring rows).
        * sn: str - System name used to shorten child body names.
        """
        current_state: bool = self.__body_notes_toggle_state
        self.__body_notes_toggle_state = not current_state
        self.__show_body_in_info_panel(bd, ch, sn)

    def __discovery_status_button_cb(
        self, bd: Dict, ch: Optional[List[Dict]], sn: str
    ) -> None:
        """Callback for the Discovery status toggle button.

        Toggles the discovery status display state and triggers a refresh
        of the current body info panel content.

        ### Arguments:
        * bd: Dict - Body data dict for the currently selected body.
        * ch: Optional[List[Dict]] - Direct child bodies (Belt Clusters for Ring rows).
        * sn: str - System name used to shorten child body names.
        """
        current_state: bool = self.__discovery_status_toggle_state
        self.__discovery_status_toggle_state = not current_state
        self.__show_body_in_info_panel(bd, ch, sn)

    def __materials_button_cb(
        self, bd: Dict, ch: Optional[List[Dict]], sn: str
    ) -> None:
        """Callback for the Materials toggle button.

        Toggles the materials display state and triggers a refresh of the current
        star system display to show/hide materials accordingly.

        ### Arguments:
        * bd: Dict - Body data dict for the currently selected body.
        * ch: Optional[List[Dict]] - Direct child bodies (Belt Clusters for Ring rows).
        * sn: str - System name used to shorten child body names.
        """
        current_state: bool = self.__materials_toggle_state
        self.__materials_toggle_state = not current_state  # Toggle the state
        # Trigger refresh of current star system display to show/hide materials
        self.__show_body_in_info_panel(bd, ch, sn)

    def __notes_edit_body_cb(self, body_data: Dict) -> None:
        """Open the notes editor dialog for a body and save changes.

        Opens a modal editor pre-loaded with the body's current note text.
        If the user confirms with OK, sends a NotesUpdateMessage to the
        dispatcher and returns. The dispatcher persists the note and
        triggers a GUI refresh via the existing ScanMessage mechanism.

        ### Arguments:
        * body_data: Dict - Body data dict for the currently selected body.
        """
        from disco2.widgets import NotesEditorDialog
        from disco2.comm.messages import NotesUpdateMessage

        frame = self.__ss_frame
        if frame is None:
            return

        body_id: Optional[int] = body_data.get("body_id")
        system_address: Optional[int] = body_data.get("system_address")

        if body_id is None or system_address is None:
            self.logger.message_warning = (
                "Cannot save body note: missing body_id or system_address"
            )
            return

        dialog = NotesEditorDialog(frame, title="Edit Body Note")
        dialog.text = body_data.get("notes", "") or ""
        frame.wait_window(dialog)

        if not dialog.confirmed:
            return

        app: Optional["App"] = self._get_data(key=_SSGuiKeys.APP, default_value=None)
        if app is None:
            return

        app.dispatcher.input_dispatcher.input_queue.put(
            NotesUpdateMessage(
                system_address=system_address,
                star_system_name=self.current_star_system.star_system or "",
                note_text=dialog.text,
                body_id=body_id,
            )
        )

    def __notes_edit_system_cb(
        self, star_system: StarSystemData, current_note: str = ""
    ) -> None:
        """Open the notes editor dialog for a star system and save changes.

        Opens a modal editor pre-loaded with the system's current note text.
        If the user confirms with OK, sends a NotesUpdateMessage to the
        dispatcher and returns. The dispatcher persists the note and
        triggers a GUI refresh via the existing ScanMessage mechanism.

        ### Arguments:
        * star_system: StarSystemData - The star system whose note should be edited.
        * current_note: str - Current note text to pre-load in the editor. Defaults to "".
        """
        from disco2.widgets import NotesEditorDialog
        from disco2.comm.messages import NotesUpdateMessage

        frame = self.__ss_frame
        if frame is None:
            return

        system_address: Optional[int] = star_system.system_address
        if system_address is None:
            self.logger.message_warning = (
                "Cannot edit system note: system_address is None"
            )
            return

        dialog = NotesEditorDialog(frame, title="Edit System Note")
        dialog.text = current_note
        frame.wait_window(dialog)

        if not dialog.confirmed:
            return

        app: Optional["App"] = self._get_data(key=_SSGuiKeys.APP, default_value=None)
        if app is None:
            return

        app.dispatcher.input_dispatcher.input_queue.put(
            NotesUpdateMessage(
                system_address=system_address,
                star_system_name=star_system.star_system or "",
                note_text=dialog.text,
            )
        )

    def __probes_edit_body_cb(self, body_data: Dict, radius: float) -> None:
        """Open the ProbesDialog for a body and save the probe count to the database.

        Opens a modal dialog pre-loaded with the body's radius. If the user
        confirms with OK, sends a ProbesMessage to the dispatcher which persists
        the record in the TProbes table. No GUI refresh is triggered.

        ### Arguments:
        * body_data: Dict - Body data dict for the currently selected body.
        * radius: float - Body radius in metres (raw value from features dict).
        """
        from disco2.widgets import ProbesDialog
        from disco2.comm.messages import ProbesMessage

        frame = self.__ss_frame
        if frame is None:
            return

        dialog = ProbesDialog(frame)
        dialog.radius = radius
        frame.wait_window(dialog)

        if not dialog.confirmed:
            return

        app: Optional["App"] = self._get_data(key=_SSGuiKeys.APP, default_value=None)
        if app is None:
            return

        app.dispatcher.input_dispatcher.input_queue.put(
            ProbesMessage(radius=dialog.radius, count=dialog.count)
        )

    def __signals_button_cb(self, bd: Dict, ch: Optional[List[Dict]], sn: str) -> None:
        """Callback for the Signals toggle button.

        Toggles the signals display state and triggers a refresh
        of the current body info panel content.

        ### Arguments:
        * bd: Dict - Body data dict for the currently selected body.
        * ch: Optional[List[Dict]] - Direct child bodies (Belt Clusters for Ring rows).
        * sn: str - System name used to shorten child body names.
        """
        current_state: bool = self.__signals_toggle_state
        self.__signals_toggle_state = not current_state
        self.__show_body_in_info_panel(bd, ch, sn)

    def __system_notes_toggle_cb(self, star_system: StarSystemData) -> None:
        """Callback for the system Notes section toggle button.

        Toggles the system notes display state and triggers a refresh
        of the system info panel content.

        ### Arguments:
        * star_system: StarSystemData - The star system whose notes section is toggled.
        """
        current_state: bool = self.__system_notes_toggle_state
        self.__system_notes_toggle_state = not current_state
        self.__update_info_panel(star_system)

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def active_source(self) -> str:
        """Get the identifier of the currently displayed data source.

        ### Returns:
        str - Either "current" (CurrentStarSystem) or "search" (SearchStarSystem).
        """
        return self._get_data(key=_SSGuiKeys.ACTIVE_SOURCE, default_value="current")  # type: ignore[return-value]

    # #[PRIVATE PROPERTIES]################################################################
    @property
    def __atmosphere_composition_toggle_state(self) -> bool:
        """Get the current toggle state of the atmosphere composition display.

        ### Returns:
        bool - True if atmosphere composition display is enabled, False otherwise.
        """
        toggle: Optional[bool] = self._get_data(
            key=_SSGuiKeys.ATMOSPHERE_COMPOSITION_TOGGLE, default_value=False
        )
        if toggle is None:
            return False
        return toggle

    @__atmosphere_composition_toggle_state.setter
    def __atmosphere_composition_toggle_state(self, value: bool) -> None:
        """Set the toggle state of the atmosphere composition display.

        ### Arguments:
        * value: bool - The new toggle state to set.
        """
        self._set_data(key=_SSGuiKeys.ATMOSPHERE_COMPOSITION_TOGGLE, value=value)

    @property
    def __biological_genuses_toggle_state(self) -> bool:
        """Get the current toggle state of the biological genuses display.

        ### Returns:
        bool - True if biological genuses display is enabled, False otherwise.
        """
        toggle: Optional[bool] = self._get_data(
            key=_SSGuiKeys.BIOLOGICAL_GENUSES_TOGGLE, default_value=False
        )
        if toggle is None:
            return False
        return toggle

    @__biological_genuses_toggle_state.setter
    def __biological_genuses_toggle_state(self, value: bool) -> None:
        """Set the toggle state of the biological genuses display.

        ### Arguments:
        * value: bool - The new toggle state to set.
        """
        self._set_data(key=_SSGuiKeys.BIOLOGICAL_GENUSES_TOGGLE, value=value)

    @property
    def __body_notes_toggle_state(self) -> bool:
        """Get the current toggle state of the body notes display.

        ### Returns:
        bool - True if body notes display is expanded, False otherwise.
        """
        toggle: Optional[bool] = self._get_data(
            key=_SSGuiKeys.BODY_NOTES_TOGGLE, default_value=False
        )
        if toggle is None:
            return False
        return toggle

    @__body_notes_toggle_state.setter
    def __body_notes_toggle_state(self, value: bool) -> None:
        """Set the toggle state of the body notes display.

        ### Arguments:
        * value: bool - The new toggle state to set.
        """
        self._set_data(key=_SSGuiKeys.BODY_NOTES_TOGGLE, value=value)

    @property
    def __discovery_status_toggle_state(self) -> bool:
        """Get the current toggle state of the discovery status display.

        ### Returns:
        bool - True if discovery status display is enabled, False otherwise.
        """
        toggle: Optional[bool] = self._get_data(
            key=_SSGuiKeys.DISCOVERY_STATUS_TOGGLE, default_value=False
        )
        if toggle is None:
            return False
        return toggle

    @__discovery_status_toggle_state.setter
    def __discovery_status_toggle_state(self, value: bool) -> None:
        """Set the toggle state of the discovery status display.

        ### Arguments:
        * value: bool - The new toggle state to set.
        """
        self._set_data(key=_SSGuiKeys.DISCOVERY_STATUS_TOGGLE, value=value)

    @property
    def __materials_toggle_state(self) -> bool:
        """Get the current toggle state of the materials display.

        ### Returns:
        bool - True if materials display is enabled, False otherwise.
        """
        toggle: Optional[bool] = self._get_data(
            key=_SSGuiKeys.MATERIALS_TOGGLE, default_value=False
        )
        if toggle is None:
            return False
        return toggle

    @__materials_toggle_state.setter
    def __materials_toggle_state(self, value: bool) -> None:
        """Set the toggle state of the materials display.

        ### Arguments:
        * value: bool - The new toggle state to set.
        """
        self._set_data(key=_SSGuiKeys.MATERIALS_TOGGLE, value=value)

    @property
    def __signals_toggle_state(self) -> bool:
        """Get the current toggle state of the signals display.

        ### Returns:
        bool - True if signals display is enabled, False otherwise.
        """
        toggle: Optional[bool] = self._get_data(
            key=_SSGuiKeys.SIGNALS_TOGGLE, default_value=False
        )
        if toggle is None:
            return False
        return toggle

    @__signals_toggle_state.setter
    def __signals_toggle_state(self, value: bool) -> None:
        """Set the toggle state of the signals display.

        ### Arguments:
        * value: bool - The new toggle state to set.
        """
        self._set_data(key=_SSGuiKeys.SIGNALS_TOGGLE, value=value)

    @property
    def __ss_frame(self) -> Optional["StarSystemFrame"]:
        """Get reference to the StarSystemFrame instance.

        ### Returns:
        Optional[StarSystemFrame] - The frame instance if set, otherwise None.
        """
        frame: Optional["StarSystemFrame"] = self._get_data(
            key=_SSGuiKeys.FRAME_REF, default_value=None
        )
        return frame

    @property
    def __system_notes_toggle_state(self) -> bool:
        """Get the current toggle state of the system notes display.

        ### Returns:
        bool - True if system notes display is expanded, False otherwise.
        """
        toggle: Optional[bool] = self._get_data(
            key=_SSGuiKeys.SYSTEM_NOTES_TOGGLE, default_value=False
        )
        if toggle is None:
            return False
        return toggle

    @__system_notes_toggle_state.setter
    def __system_notes_toggle_state(self, value: bool) -> None:
        """Set the toggle state of the system notes display.

        ### Arguments:
        * value: bool - The new toggle state to set.
        """
        self._set_data(key=_SSGuiKeys.SYSTEM_NOTES_TOGGLE, value=value)


class StarSystemFrame(ModuleFrameMixin, ttk.Frame, TkBase, BData):
    """GUI frame for star system data display.

    Displays star system information and related data. This frame is
    intended to be embedded in TabbedForm within the main plugin dialog.

    The frame maintains reference to its parent StarSystemGui instance
    for bidirectional communication.
    """

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for StarSystemGui internal storage."""

        AFTER_ID: str = "__after_id__"
        BOOKMARKS: str = "__bookmarks__"
        GUI_REF: str = "__gui_ref__"
        SELECTED_SYSTEM_ADDRESS: str = "__selected_system_address__"

        # PANEL
        CS_BUTTON: str = "__cs_button__"
        INFO_PANEL: str = "__info_panel__"
        SSS_INFO_PANEL: str = "__sss_info_panel__"
        SSS_PANEL: str = "__sss_panel__"
        SS_BUTTON: str = "__ss_button__"
        SS_ENTRY: str = "__ss_entry__"
        SS_ENTRY_VAR: str = "__ss_entry_var__"
        SUGGESTION_ADDRESS_MAP: str = "__suggestion_address_map__"
        STAR_SYSTEM_FRAME: str = "__star_system_frame__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, parent: tk.Widget, gui: StarSystemGui) -> None:
        """Initialize the StarSystemFrame.

        ### Arguments:
        * parent: tk.Widget - Parent widget.
        * gui: StarSystemGui - Parent StarSystemGui instance.
        """
        # Initialize the ttk.Frame
        ttk.Frame.__init__(self, parent)

        # Store reference to parent GUI manager
        self._set_data(
            key=self.__Keys.GUI_REF,
            value=gui,
            set_default_type=StarSystemGui,
        )
        self._set_data(
            key=self.__Keys.BOOKMARKS,
            value=[],
            set_default_type=List[Dict],
        )
        self._set_data(
            key=self.__Keys.SUGGESTION_ADDRESS_MAP,
            value={},
            set_default_type=Dict[str, int],
        )
        self._set_data(
            key=self.__Keys.SELECTED_SYSTEM_ADDRESS,
            value=None,
            set_default_type=Optional[int],
        )

        # Configure frame appearance
        self.configure(padding=2)

        # Create UI components (placeholder)
        self.__setup_ui()

    # #[PUBLIC METHODS]####################################################################
    def update_display(self, star_system: StarSystemData) -> None:
        """Update the display with the given star system data.

        ### Arguments:
        * star_system: StarSystemData - The star system data to display.
        """
        # Example: Update the star system frame title with the star system name
        if not isinstance(star_system, StarSystemData):
            return
        if star_system.star_system:
            self.__ssf_set_name(name=star_system.star_system)
        # Additional UI updates would go here based on the star_system data

    def update_suggestions(self, systems: List[Dict], bookmarks: List[Dict]) -> None:
        """Update the dropdown with pinned bookmarks and matching systems.

        Called from the autocomplete worker thread via after_idle to ensure
        thread-safe UI updates. Bookmarks are displayed first and marked with a star.

        ### Arguments:
        * systems: List[Dict] - Matching non-bookmarked systems.
        * bookmarks: List[Dict] - All saved systems to pin in the dropdown.
        """
        combo: Optional[ttk.Combobox] = self._get_data(
            key=self.__Keys.SS_ENTRY, default_value=None
        )
        if combo is None:
            return
        bookmark_rows: List[Dict] = list(bookmarks)
        self._set_data(key=self.__Keys.BOOKMARKS, value=bookmark_rows)

        values: List[str] = []
        address_map: Dict[str, int] = {}
        self.__append_suggestion_rows(
            rows=bookmark_rows,
            bookmark=True,
            values=values,
            address_map=address_map,
        )
        self.__append_suggestion_rows(
            rows=systems,
            bookmark=False,
            values=values,
            address_map=address_map,
        )
        self._set_data(
            key=self.__Keys.SUGGESTION_ADDRESS_MAP,
            value=address_map,
        )
        combo["values"] = tuple(values)

    def show_bookmarks_only(self) -> None:
        """Keep saved bookmarks visible when the search prefix is too short."""
        bookmarks: Optional[List[Dict]] = self._get_data(
            key=self.__Keys.BOOKMARKS,
            default_value=[],
        )
        if bookmarks is None:
            bookmarks = []
        self.update_suggestions(systems=[], bookmarks=bookmarks)

    def refresh_suggestions(self) -> None:
        """Reload pinned bookmarks and suggestions for the current search text."""
        gui: Optional[StarSystemGui] = self._get_data(
            key=self.__Keys.GUI_REF,
            default_value=None,
        )
        var: Optional[tk.StringVar] = self._get_data(
            key=self.__Keys.SS_ENTRY_VAR,
            default_value=None,
        )
        if gui is None or var is None:
            return
        text: str = var.get().strip()
        address_map: Optional[Dict[str, int]] = self._get_data(
            key=self.__Keys.SUGGESTION_ADDRESS_MAP,
            default_value={},
        )
        if address_map is None:
            address_map = {}
        prefix: str = text if len(text) >= 2 and text not in address_map else ""
        gui.request_autocomplete(prefix)

    def __append_suggestion_rows(
        self,
        rows: List[Dict],
        bookmark: bool,
        values: List[str],
        address_map: Dict[str, int],
    ) -> None:
        """Append unique display labels and preserve each system address.

        ### Arguments:
        * rows: List[Dict] - Database search result rows.
        * bookmark: bool - Whether rows are pinned bookmark entries.
        * values: List[str] - Dropdown values being assembled.
        * address_map: Dict[str, int] - Display label to system address mapping.
        """
        name_counts: Dict[str, int] = {}
        for row in rows:
            name: Optional[str] = row.get("name")
            if isinstance(name, str):
                name_counts[name] = name_counts.get(name, 0) + 1

        for row in rows:
            name: Optional[str] = row.get("name")
            address: Optional[int] = row.get("system_address")
            if (
                not isinstance(name, str)
                or not isinstance(address, int)
                or isinstance(address, bool)
            ):
                continue
            label: str = f"{'★ ' if bookmark else ''}{name}"
            if name_counts.get(name, 0) > 1:
                label = f"{label} [{address}]"
            if label in address_map:
                label = f"{label} [{address}]"
            values.append(label)
            address_map[label] = address

    # #[PRIVATE METHODS]#################################################################
    def __setup_ui(self) -> None:
        """Create and configure UI components for the frame.

        Builds the visual layout including inner frame with border and placeholder
        label. This is a placeholder implementation pending final UI design.
        """
        inner_frame = self._create_inner_frame()

        # Configure grid for inner frame
        inner_frame.columnconfigure(0, weight=3)
        inner_frame.columnconfigure(1, weight=1)
        inner_frame.rowconfigure(0, weight=0)
        inner_frame.rowconfigure(1, weight=1)

        # star system
        star_system_frame = tk.LabelFrame(inner_frame, padx=5, pady=5)
        star_system_frame.grid(
            row=0, rowspan=2, column=0, sticky=tk.NSEW, padx=5, pady=5
        )
        self._set_data(
            key=self.__Keys.STAR_SYSTEM_FRAME,
            value=star_system_frame,
            set_default_type=tk.LabelFrame,
        )
        self.__ssf_set_name(name="Star System")  # Initial placeholder name

        # star system scrolled panel (placeholder)
        star_system_scrolled_panel: VerticalScrolledTkFrame = self.__sss_panel_create(
            star_system_frame
        )
        star_system_scrolled_panel.pack(expand=True, fill=tk.BOTH)

        # button panel (placeholder)
        button_panel = tk.LabelFrame(inner_frame, padx=5, pady=5)
        button_panel.grid(row=0, column=1, sticky=tk.NSEW, padx=5, pady=5)
        button_panel.configure(text=" Controls ", font=("TkDefaultFont", 10, "bold"))
        button_panel.columnconfigure(0, weight=0)
        button_panel.columnconfigure(1, weight=2)
        button_panel.columnconfigure(2, weight=0)
        button_panel.rowconfigure(0, weight=1)

        button_pad: int = 1

        # Current star system button (placeholder)
        cs_button: tk.Button = self.__cs_button_create(parent=button_panel)
        cs_button.grid(
            row=0, column=0, sticky=tk.NSEW, padx=button_pad, pady=button_pad
        )

        # Star system search entry (placeholder)
        ss_search: ttk.Combobox = self.__ss_entry_create(parent=button_panel)
        ss_search.grid(
            row=0, column=1, sticky=tk.NSEW, padx=button_pad, pady=button_pad
        )

        # Star system search button (placeholder)
        ss_search_button: tk.Button = self.__ss_button_create(parent=button_panel)
        ss_search_button.grid(
            row=0, column=2, sticky=tk.NSEW, padx=button_pad, pady=button_pad
        )

        # info panel (placeholder)
        info_panel = tk.LabelFrame(inner_frame, padx=5, pady=5)
        info_panel.grid(row=1, column=1, sticky=tk.NSEW, padx=5, pady=5)
        info_panel.configure(text=" Info ", font=("TkDefaultFont", 10, "bold"))

        # star system info scrolled panel (placeholder)
        info_scrolled_panel: VerticalScrolledTkFrame = self.__sss_info_panel_create(
            info_panel
        )
        info_scrolled_panel.pack(expand=True, fill=tk.BOTH)

    def __ssf_set_name(self, name: str) -> None:
        """Configure the star system frame based on the given name.

        Placeholder method for future implementation of dynamic frame configuration
        based on star system name or other criteria.

        ### Arguments:
        * name: str - The name or identifier for configuring the frame.
        """
        ssf: Optional[tk.LabelFrame] = self._get_data(key=self.__Keys.STAR_SYSTEM_FRAME)
        if ssf is None:
            raise Raise.error(
                "Star System Frame not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        # Placeholder for actual configuration logic
        ssf.configure(text=f" {name} ", font=("TkDefaultFont", 10, "bold"))

    def __sss_panel_create(self, parent: tk.Widget) -> VerticalScrolledTkFrame:
        """Create the star system scrolled panel.

        ### Arguments:
        * parent: tk.Widget - Parent widget for the panel.

        ### Returns:
        VerticalScrolledTkFrame - The created scrolled panel.
        """
        panel: Optional[VerticalScrolledTkFrame] = self._get_data(
            key=self.__Keys.SSS_PANEL, default_value=None
        )
        if panel is None:
            panel = VerticalScrolledTkFrame(parent)
            self._set_data(
                key=self.__Keys.SSS_PANEL,
                value=panel,
                set_default_type=VerticalScrolledTkFrame,
            )
        return panel

    def __sss_info_panel_create(self, parent: tk.Widget) -> VerticalScrolledTkFrame:
        """Create the star system info scrolled panel.

        ### Arguments:
        * parent: tk.Widget - Parent widget for the panel.

        ### Returns:
        VerticalScrolledTkFrame - The created scrolled panel.
        """
        panel: Optional[VerticalScrolledTkFrame] = self._get_data(
            key=self.__Keys.SSS_INFO_PANEL, default_value=None
        )
        if panel is None:
            panel = VerticalScrolledTkFrame(parent)
            self._set_data(
                key=self.__Keys.SSS_INFO_PANEL,
                value=panel,
                set_default_type=VerticalScrolledTkFrame,
            )
        return panel

    def __cs_button_create(self, parent: tk.Widget) -> tk.Button:
        """Create the current star system button.

        ### Arguments:
        * parent: tk.Widget - Parent widget for the button.

        ### Returns:
        tk.Button - The created button.
        """
        button: Optional[tk.Button] = self._get_data(
            key=self.__Keys.CS_BUTTON, default_value=None
        )
        if button is None:
            button = tk.Button(
                parent,
                textvariable=tk.StringVar(value="⚓"),
                command=self.__on_cs_button_click,
            )
            self._set_data(
                key=self.__Keys.CS_BUTTON,
                value=button,
                set_default_type=tk.Button,
            )
            CreateToolTip(button, "Current Star System")
        return button

    def __ss_button_create(self, parent: tk.Widget) -> tk.Button:
        """Create the star system search button.

        ### Arguments:
        * parent: tk.Widget - Parent widget for the button.

        ### Returns:
        tk.Button - The created button.
        """
        button: Optional[tk.Button] = self._get_data(
            key=self.__Keys.SS_BUTTON, default_value=None
        )
        if button is None:
            button = tk.Button(
                parent,
                textvariable=tk.StringVar(value="🔍"),
                state=tk.DISABLED,
                command=self.__on_ss_button_click,
            )
            self._set_data(
                key=self.__Keys.SS_BUTTON,
                value=button,
                set_default_type=tk.Button,
            )
            CreateToolTip(button, "Search Star System")
        return button

    def __ss_entry_create(self, parent: tk.Widget) -> ttk.Combobox:
        """Create the star system search combobox entry.

        ### Arguments:
        * parent: tk.Widget - Parent widget for the entry.

        ### Returns:
        ttk.Combobox - The created combobox entry.
        """
        entry: Optional[ttk.Combobox] = self._get_data(
            key=self.__Keys.SS_ENTRY, default_value=None
        )
        if entry is None:
            var = tk.StringVar(value="")
            self._set_data(
                key=self.__Keys.SS_ENTRY_VAR,
                value=var,
                set_default_type=tk.StringVar,
            )
            # Initialize debounce after-id storage
            self._set_data(
                key=self.__Keys.AFTER_ID,
                value=None,
                set_default_type=Optional[str],
            )
            var.trace_add("write", self.__on_ss_entry_changed)
            entry = ttk.Combobox(parent, textvariable=var)
            entry.bind("<Key>", self.__on_ss_entry_key)
            entry.bind("<Return>", lambda e: self.__on_ss_button_click())
            # When an autocomplete suggestion is selected from the dropdown
            # (via mouse click OR Enter on the listbox), <<ComboboxSelected>>
            # fires on the entry widget – trigger search immediately.
            entry.bind("<<ComboboxSelected>>", lambda e: self.__on_ss_button_click())
            self._set_data(
                key=self.__Keys.SS_ENTRY,
                value=entry,
                set_default_type=ttk.Combobox,
            )
            CreateToolTip(entry, "Enter Star System name to search")
        return entry

    def __on_cs_button_click(self) -> None:
        """Handle current star system button click.

        Delegates to StarSystemGui.show_current_star_system to reload
        and display the live current star system in the panel.
        """
        gui: Optional[StarSystemGui] = self._get_data(key=self.__Keys.GUI_REF)
        if gui is None:
            return
        gui.show_current_star_system()

    def __on_ss_button_click(self) -> None:
        """Handle star system search button click.

        Retrieves the text from the search entry and passes it to the parent
        StarSystemGui instance for search processing.
        """
        var: Optional[tk.StringVar] = self._get_data(key=self.__Keys.SS_ENTRY_VAR)
        if var is None:
            return
        search_text: str = var.get().strip()
        if not search_text:
            return
        gui: Optional[StarSystemGui] = self._get_data(key=self.__Keys.GUI_REF)
        if gui is None:
            return
        address_map: Optional[Dict[str, int]] = self._get_data(
            key=self.__Keys.SUGGESTION_ADDRESS_MAP,
            default_value={},
        )
        if address_map is None:
            address_map = {}
        selected_address: Optional[int] = self._get_data(
            key=self.__Keys.SELECTED_SYSTEM_ADDRESS,
            default_value=None,
        )
        if selected_address is None:
            selected_address = address_map.get(search_text)
        gui.search_star_system(search_text, system_address=selected_address)

    def __on_ss_entry_changed(self, *args: Any) -> None:
        """Handle changes in the star system search entry.

        Updates the ss_button state based on whether the entry contains text.
        Schedules a debounced autocomplete request (250 ms) when input >= 2 chars.
        Called automatically via StringVar trace.

        ### Arguments:
        * args: Any - Trace callback arguments (name, index, mode) - not used.
        """
        var: Optional[tk.StringVar] = self._get_data(key=self.__Keys.SS_ENTRY_VAR)
        if var is None:
            return
        text: str = var.get().strip()
        btn: Optional[tk.Button] = self._get_data(key=self.__Keys.SS_BUTTON)
        if btn is not None:
            btn.config(state=tk.NORMAL if text else tk.DISABLED)

        # Cancel any pending autocomplete call
        after_id: Optional[str] = self._get_data(
            key=self.__Keys.AFTER_ID, default_value=None
        )
        if after_id is not None:
            try:
                self.after_cancel(after_id)
            except Exception:
                pass
            self._set_data(key=self.__Keys.AFTER_ID, value=None)

        address_map: Optional[Dict[str, int]] = self._get_data(
            key=self.__Keys.SUGGESTION_ADDRESS_MAP,
            default_value={},
        )
        if address_map is None:
            address_map = {}
        if text in address_map:
            self._set_data(
                key=self.__Keys.SELECTED_SYSTEM_ADDRESS,
                value=address_map[text],
            )
            return
        self._set_data(
            key=self.__Keys.SELECTED_SYSTEM_ADDRESS,
            value=None,
        )

        if len(text) >= 2:
            new_id: str = self.after(250, self.__trigger_autocomplete)
            self._set_data(key=self.__Keys.AFTER_ID, value=new_id)
        else:
            self.show_bookmarks_only()

    def __on_ss_entry_key(self, event: tk.Event) -> None:
        """Handle key press in the star system search entry.

        Replaces the current selection with the typed character when a printable
        key is pressed. This implements the standard text-editor replace-selection
        behavior that Tkinter does not provide by default.

        ### Arguments:
        * event: tk.Event - Key event from the entry widget.
        """
        if not event.char or len(event.char) != 1 or not event.char.isprintable():
            return
        combo: Optional[ttk.Combobox] = self._get_data(key=self.__Keys.SS_ENTRY)
        if combo is None:
            return
        if combo.selection_present():
            combo.delete(tk.SEL_FIRST, tk.SEL_LAST)

    def __trigger_autocomplete(self) -> None:
        """Execute the autocomplete request after debounce delay.

        Called by the Tkinter after() scheduler. Reads current entry text
        and forwards the request to the parent StarSystemGui if text >= 2 chars.
        """
        self._set_data(key=self.__Keys.AFTER_ID, value=None)
        var: Optional[tk.StringVar] = self._get_data(key=self.__Keys.SS_ENTRY_VAR)
        if var is None:
            return
        text: str = var.get().strip()
        if len(text) < 2:
            return
        gui: Optional[StarSystemGui] = self._get_data(key=self.__Keys.GUI_REF)
        if gui is None:
            return
        gui.request_autocomplete(text)

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def sss_panel(self) -> VerticalScrolledTkFrame:
        """Get the star system scrolled panel reference.

        ### Returns:
        VerticalScrolledTkFrame - The scrolled panel instance.
        """
        sss: Optional[VerticalScrolledTkFrame] = self._get_data(
            key=self.__Keys.SSS_PANEL, default_value=None
        )
        if sss is None:
            raise Raise.error(
                "Star System Scrolled panel not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return sss

    @property
    def sss_info_panel(self) -> VerticalScrolledTkFrame:
        """Get the star system info scrolled panel reference.

        ### Returns:
        VerticalScrolledTkFrame - The info scrolled panel instance.
        """
        sss_info: Optional[VerticalScrolledTkFrame] = self._get_data(
            key=self.__Keys.SSS_INFO_PANEL, default_value=None
        )
        if sss_info is None:
            raise Raise.error(
                "Star System Info Scrolled panel not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return sss_info

    @property
    def cs_button(self) -> tk.Button:
        """Get the current star system button reference.

        ### Returns:
        tk.Button - The current star system button instance.
        """
        cs_btn: Optional[tk.Button] = self._get_data(
            key=self.__Keys.CS_BUTTON, default_value=None
        )
        if cs_btn is None:
            raise Raise.error(
                "Current Star System button not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return cs_btn

    @property
    def ss_button(self) -> tk.Button:
        """Get the star system search button reference.

        ### Returns:
        tk.Button - The star system search button instance.
        """
        ss_btn: Optional[tk.Button] = self._get_data(
            key=self.__Keys.SS_BUTTON, default_value=None
        )
        if ss_btn is None:
            raise Raise.error(
                "Star System Search button not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return ss_btn

    @property
    def ss_entry(self) -> ttk.Combobox:
        """Get the star system search combobox entry reference.

        ### Returns:
        ttk.Combobox - The star system search combobox instance.
        """
        ss_entry: Optional[ttk.Combobox] = self._get_data(
            key=self.__Keys.SS_ENTRY, default_value=None
        )
        if ss_entry is None:
            raise Raise.error(
                "Star System Search entry not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return ss_entry

    # #[PRIVATE PROPERTIES]################################################################


# #[EOF]#######################################################################
