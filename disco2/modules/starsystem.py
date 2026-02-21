# -*- coding: utf-8 -*-
"""
starsystem.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-02-07

Purpose: Module for managing star system data and related UI components.
"""

# #[MODULES]###########################################################################
from inspect import currentframe
from queue import Queue, Empty
import queue
import re
import threading
import time
import tkinter as tk

from typing import TYPE_CHECKING, Any, Dict, Optional
from tkinter import ttk
from disco2.comm import MessageConsumerMixin
from disco2.comm import DiscoMessage
from disco2.comm.messages import LocationMessage
from disco2.data import CurrentStarSystem, CurrentStarSystemMixin, StarSystem
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.basetool import ThBaseObject
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.tktool import TkBase
from disco2.jsktoolbox.tktool.widgets import CreateToolTip, VerticalScrolledTkFrame

if TYPE_CHECKING:
    from disco2.core import App


class _Keys(object, metaclass=ReadOnlyClass):
    """Keys for StarSystemProcessor internal storage."""

    DIALOG_QUEUE: str = "__dialog_queue__"
    GUI_REF: str = "__gui_ref__"

    # PANEL
    SSS_PANEL: str = "__sss_panel__"
    SSS_INFO_PANEL: str = "__sss_info_panel__"
    INFO_PANEL: str = "__info_panel__"
    STAR_SYSTEM_FRAME: str = "__star_system_name__"


class StarSystemProcessor(ThBaseObject, LoggingComponentMixin, MessageConsumerMixin):
    """Processor for handling star system journal events.

    Background worker thread that processes star system-related journal events
    from the event queue and performs necessary actions based on the events received.
    """

    _thread: Optional[threading.Thread] = None

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, app: "App", queue: Optional[Queue] = None) -> None:
        """Initialize the StarSystemProcessor.

        ### Arguments:
        * app: App - Reference to the main App object for accessing
          configuration, logging, and other components.
        * queue: Optional[Queue] - Queue for handling star system events.
        """
        # Attach logger
        self.attach_logger(server=app.logging_server, name=self._c_name)

        self._stop_event = threading.Event()
        self._thread = None
        self._debug = False
        if app.debug:
            self._debug = True

        # init message consumer mixin (creates self._input_queue)
        self._init_consumer(queue)

        # Note: The actual processing logic will be implemented in the worker thread
        # method, which will be started separately after initialization.
        self._set_data(
            key=_Keys.DIALOG_QUEUE,
            value=Queue(),
            set_default_type=Queue,
        )

    # #[PUBLIC METHODS]####################################################################
    def process_message(self, msg: DiscoMessage) -> None:
        """Process incoming DiscoMessage from the event queue.

        Converts V2 message format to the format expected by legacy processing logic.

        ### Arguments:
        * msg: DiscoMessage - Message object containing star system event data.
        """
        if isinstance(msg, LocationMessage):
            # This is an example of how we might convert a LocationMessage to the expected format
            self.logger.message_info = f"Received LocationMessage in StarSystemProcessor: {msg} - Processing logic pending"
            if isinstance(msg.star_system, CurrentStarSystem):
                star_system_data = {
                    "StarSystem": msg.star_system.star_system,
                    "StarPos": msg.star_system.star_position,
                    "SystemAddress": msg.star_system.system_address,
                    # Add other necessary fields as needed
                }
                self.logger.message_debug = (
                    f"Converted LocationMessage to legacy format: {star_system_data}"
                )
                self.dialog_queue.put(msg)
        else:
            self.logger.message_warning = f"Received unknown message type in StarSystemProcessor: {type(msg)} - Ignoring"

    def start(self) -> None:
        """Start the star system processor thread.

        Creates and starts a new background thread for processing star system events.
        If the thread is already running, this method returns without action.
        """
        if self._thread and self._thread.is_alive():
            return

        self.logger.message_info = "Starting Star System Processor"
        self._thread = threading.Thread(
            target=self._run, name="StarSystemProcessorThread", daemon=False
        )
        self._thread.start()

    def stop(self) -> None:
        """Stop the star system processor thread.

        Signals the worker thread to stop and waits for it to complete.
        If the thread is not running, this method returns without action.
        """
        if self._thread and self._thread.is_alive():
            self.logger.message_info = "Stopping Star System Processor"
            if self._stop_event:
                self._stop_event.set()
            self._thread.join()
            time.sleep(0.2)  # Allow thread to stop

    # #[PROTECTED METHODS]#################################################################
    def _run(self) -> None:
        """Worker thread main loop for processing messages.

        Continuously polls the input queue for new messages and processes them
        until the stop event is set.
        """
        while not self.stopped:
            try:
                msg = self.input_queue.get(timeout=0.2)

                if isinstance(msg, DiscoMessage):
                    # Placeholder for actual message processing logic
                    self.process_message(msg)

            except queue.Empty:
                continue

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def dialog_queue(self) -> Queue:
        """Queue for communication with StarSystemGui component.

        ### Returns:
        Queue - Communication queue instance.

        ### Raises:
        * RuntimeError: If the dialog queue is not properly initialized.
        """
        queue: Optional[Queue] = self._get_data(
            key=_Keys.DIALOG_QUEUE, default_value=None
        )
        if queue is None:
            raise Raise.error(
                f"Dialog queue not properly initialized: {type(queue)}",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue

    # #[PRIVATE PROPERTIES]################################################################


class _SSGuiKeys(object, metaclass=ReadOnlyClass):
    """Keys for StarSystemGui internal storage."""

    APP: str = "__app__"
    DIALOG_QUEUE: str = "__dialog_queue__"
    FRAME_REF: str = "__frame_ref__"
    WORKER_RUNNING: str = "__worker_running__"
    WORKER_THREAD: str = "__worker_thread__"


class StarSystemGui(
    LoggingComponentMixin, MessageConsumerMixin, CurrentStarSystemMixin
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

        # Frame reference (will be set when create_frame is called)
        self._set_data(
            key=_SSGuiKeys.FRAME_REF,
            value=None,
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
        return frame

    def process_message(self, msg: DiscoMessage) -> None:
        """Process incoming message.

        ### Arguments:
        * msg: DiscoMessage - Message to process.
        """
        from disco2.comm.messages import LocationMessage
        from disco2.data import CurrentStarSystem

        self.logger.message_info = f"Received message in StarSystemGui: {type(msg)}"

        if isinstance(msg, LocationMessage):
            css = msg.star_system
            if isinstance(css, CurrentStarSystem):
                self.logger.message_debug = (
                    f"Processing CurrentStarSystem: {css.star_system}"
                )
                self.current_star_system = css
                if self.__ss_frame:
                    self.__ss_frame.update_display(css)
                # Enrich with DB data
                self._enrich_star_system_from_db(css)
            else:
                self.logger.message_debug = (
                    f"Ignoring non-CurrentStarSystem: {type(css)}"
                )

    def start_worker(self) -> None:
        """Start the worker thread for processing star system queue.

        Creates and starts a new background thread that monitors the dialog queue
        for incoming star system data. If the worker is already running, this method
        logs a warning and returns without action.
        """
        # Check if worker is already running
        if self._get_data(key=_SSGuiKeys.WORKER_RUNNING, default_value=False):
            self.logger.message_warning = "Worker thread already running"
            return

        # Set running flag
        self._set_data(key=_SSGuiKeys.WORKER_RUNNING, value=True)

        # Create and start worker thread
        worker = threading.Thread(
            target=self._worker_thread, name="StarSystemGui-Worker", daemon=True
        )
        self._set_data(key=_SSGuiKeys.WORKER_THREAD, value=worker)
        worker.start()

        self.logger.message_info = "Worker thread started"

    def stop(self) -> None:
        """Stop the worker thread gracefully.

        Sets the running flag to False and waits for the thread to finish.
        Should be called during plugin shutdown.
        """
        if not self._get_data(key=_SSGuiKeys.WORKER_RUNNING, default_value=False):
            self.logger.message_debug = "Worker thread not running, nothing to stop"
            return

        self.logger.message_info = "Stopping worker thread..."

        # Signal thread to stop
        self._set_data(key=_SSGuiKeys.WORKER_RUNNING, value=False)

        # Wait for thread to finish
        worker: Optional[threading.Thread] = self._get_data(
            key=_SSGuiKeys.WORKER_THREAD, default_value=None
        )
        if worker and worker.is_alive():
            worker.join(timeout=2.0)  # Wait max 2 seconds

            if worker.is_alive():
                self.logger.message_warning = (
                    "Worker thread did not stop within timeout"
                )
            else:
                self.logger.message_info = "Worker thread stopped successfully"

    # #[PROTECTED METHODS]#################################################################
    def _enrich_star_system_from_db(self, star_system: "CurrentStarSystem") -> None:
        """Enrich StarSystem object with data from database.

        Queries database for star_class, body_count, and scanned_body_count
        using system_address as identifier. Updates StarSystem properties
        with retrieved data.

        ### Arguments:
        * star_system: CurrentStarSystem - The star system object to enrich.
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
        reply_queue: Queue = Queue()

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

            if response.status == "OK" and response.data:
                # Update star_system with DB data
                data: Optional[Union[Dict, List]] = response.data
                if not data:
                    self.logger.message_debug = f"No DB data found for system_address {star_system.system_address}"
                    return
                if isinstance(data, List):
                    self.logger.message_warning = f"Unexpected list data for system_address {star_system.system_address}"
                    return

                self.logger.message_debug = f"DB enrichment data for system_address {star_system.system_address}: {data}"
                if star_system.system_address == data.get("system_address", None):
                    star_system.star_system_data_dict = data
                    self.__update_frame(star_system)
            elif response.status == "ERROR":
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

        Business logic placeholder - to be implemented.
        """
        self.logger.message_info = "Worker thread running"

        while self._get_data(key=_SSGuiKeys.WORKER_RUNNING, default_value=False):
            try:
                # Try to get data from queue with timeout
                data = self.input_queue.get(timeout=0.5)

                # Log received data
                self.logger.message_debug = f"Received star system data: {data}"

                # Placeholder for actual processing logic
                self.process_message(data)

            except Empty:
                # Timeout - no data available, continue loop
                continue

        self.logger.message_info = "Worker thread stopped"

    # #[PRIVATE METHODS]#################################################################
    def __update_frame(self, star_system: CurrentStarSystem) -> None:
        """Update the GUI frame with new star system data.

        ### Arguments:
        * star_system: CurrentStarSystem - The star system data to display.
        """
        if self.__ss_frame:
            self.__ss_frame.update_display(star_system)
            self.__update_star_system_panel(star_system)
            self.__update_info_panel(star_system)

    def __update_star_system_panel(self, star_system: CurrentStarSystem) -> None:
        """Update the star system panel with new data.

        ### Arguments:
        * star_system: CurrentStarSystem - The star system data to display.
        """
        if self.__ss_frame:
            panel: VerticalScrolledTkFrame = self.__ss_frame.sss_panel
            # Clear existing content
            for widget in panel.interior.winfo_children():
                widget.destroy()

            # Display new data (example)
            # if star_system.star_system:
            #     label = tk.Label(panel, text=f"Star System: {star_system.star_system}")
            #     label.pack(anchor=tk.NW, padx=5, pady=5)

    def __update_info_panel(self, star_system: CurrentStarSystem) -> None:
        """Update the info panel with enriched star system data.

        ### Arguments:
        * star_system: CurrentStarSystem - The star system data to display.
        """
        if self.__ss_frame:
            info_panel: VerticalScrolledTkFrame = self.__ss_frame.sss_info_panel
            # Clear existing content
            for widget in info_panel.interior.winfo_children():
                widget.destroy()

            # Display enriched data (example)
            if star_system.star_system_data_dict:
                data: Dict = star_system.star_system_data_dict
                # SystemName and SystemAddress
                if "star_system" in data and "system_address" in data:
                    header_text = f"{data['star_system']} ({data['system_address']})"
                    self.__info_panel_row(
                        label_text="System",
                        value_text=header_text,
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

    def __info_panel_row(self, label_text: str, value_text: str) -> None:
        """Create a single row for the info panel.

        ### Arguments:
        * label_text: str - The text for the label.
        * value_text: str - The text for the value.
        """
        if self.__ss_frame:
            info_panel: VerticalScrolledTkFrame = self.__ss_frame.sss_info_panel
            row_frame = tk.Frame(info_panel.interior, relief=tk.FLAT, borderwidth=1)
            row_frame.pack(fill=tk.X, pady=1)
            label = tk.Label(
                row_frame, text=label_text + ": ", font=("TkDefaultFont", 9, "bold")
            )
            label.pack(side=tk.LEFT)
            value = tk.Label(row_frame, text=value_text, font=("TkDefaultFont", 9))
            value.pack(side=tk.LEFT)

    def __info_panel_section_header(self, header_text: str) -> None:
        """Create a section header in the info panel.

        ### Arguments:
        * header_text: str - The text for the section header.
        """
        if self.__ss_frame:
            info_panel: VerticalScrolledTkFrame = self.__ss_frame.sss_info_panel
            header_frame = tk.Frame(info_panel.interior, relief=tk.FLAT, borderwidth=0)
            header_frame.pack(fill=tk.X, pady=(8, 2))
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

    # #[PUBLIC PROPERTIES]#################################################################
    # #[PRIVATE PROPERTIES]################################################################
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


class StarSystemFrame(ttk.Frame, TkBase, BData):
    """GUI frame for star system data display.

    Displays star system information and related data. This frame is
    intended to be embedded in TabbedForm within the main plugin dialog.

    The frame maintains reference to its parent StarSystemGui instance
    for bidirectional communication.
    """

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
            key=_Keys.GUI_REF,
            value=gui,
            set_default_type=StarSystemGui,
        )

        # Configure frame appearance
        self.configure(padding=2)

        # Create UI components (placeholder)
        self._create_ui()

    # #[PUBLIC METHODS]####################################################################
    def update_display(self, star_system: StarSystem) -> None:
        """Update the display with the given star system data.

        ### Arguments:
        * star_system: StarSystem - The star system data to display.
        """
        # Example: Update the star system frame title with the star system name
        if not isinstance(star_system, StarSystem):
            return
        if star_system.star_system:
            self.__ssf_set_name(name=star_system.star_system)
        # Additional UI updates would go here based on the star_system data

    # #[PROTECTED METHODS]#################################################################
    def _create_ui(self) -> None:
        """Create and configure UI components for the frame.

        Builds the visual layout including inner frame with border and placeholder
        label. This is a placeholder implementation pending final UI design.
        """
        # Create inner frame with groove border
        inner_frame = tk.Frame(
            self,
            relief=tk.GROOVE,
            # relief=tk.FLAT,
            borderwidth=2,
        )
        inner_frame.grid(row=0, column=0, sticky=tk.NSEW, padx=0, pady=0)

        # Configure grid for main frame
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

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
            key=_Keys.STAR_SYSTEM_FRAME,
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
        cs_button = tk.Button(button_panel, textvariable=tk.StringVar(value="⚓"))
        cs_button.grid(
            row=0, column=0, sticky=tk.NSEW, padx=button_pad, pady=button_pad
        )
        CreateToolTip(cs_button, "Current Star System")

        ss_search = tk.Entry(button_panel, textvariable=tk.StringVar(value=""))
        ss_search.grid(
            row=0, column=1, sticky=tk.NSEW, padx=button_pad, pady=button_pad
        )
        CreateToolTip(ss_search, "Enter Star System name to search")

        ss_search_button = tk.Button(
            button_panel, textvariable=tk.StringVar(value="🔍")
        )
        ss_search_button.grid(
            row=0, column=2, sticky=tk.NSEW, padx=button_pad, pady=button_pad
        )
        CreateToolTip(ss_search_button, "Search Star System")

        # info panel (placeholder)
        info_panel = tk.LabelFrame(inner_frame, padx=5, pady=5)
        info_panel.grid(row=1, column=1, sticky=tk.NSEW, padx=5, pady=5)
        info_panel.configure(text=" Info ", font=("TkDefaultFont", 10, "bold"))

        # star system info scrolled panel (placeholder)
        info_scrolled_panel: VerticalScrolledTkFrame = self.__sss_info_panel_create(
            info_panel
        )
        info_scrolled_panel.pack(expand=True, fill=tk.BOTH)

    # #[PRIVATE METHODS]#################################################################
    def __ssf_set_name(self, name: str) -> None:
        """Configure the star system frame based on the given name.

        Placeholder method for future implementation of dynamic frame configuration
        based on star system name or other criteria.

        ### Arguments:
        * name: str - The name or identifier for configuring the frame.
        """
        ssf: Optional[tk.LabelFrame] = self._get_data(key=_Keys.STAR_SYSTEM_FRAME)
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
            key=_Keys.SSS_PANEL, default_value=None
        )
        if panel is None:
            panel = VerticalScrolledTkFrame(parent)
            self._set_data(
                key=_Keys.SSS_PANEL,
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
            key=_Keys.SSS_INFO_PANEL, default_value=None
        )
        if panel is None:
            panel = VerticalScrolledTkFrame(parent)
            self._set_data(
                key=_Keys.SSS_INFO_PANEL,
                value=panel,
                set_default_type=VerticalScrolledTkFrame,
            )
        return panel

    # #[PRIVATE PROPERTIES]#################################################################
    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def sss_panel(self) -> VerticalScrolledTkFrame:
        """Get the star system scrolled panel reference.

        ### Returns:
        VerticalScrolledTkFrame - The scrolled panel instance.
        """
        sss: Optional[VerticalScrolledTkFrame] = self._get_data(
            key=_Keys.SSS_PANEL, default_value=None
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
            key=_Keys.SSS_INFO_PANEL, default_value=None
        )
        if sss_info is None:
            raise Raise.error(
                "Star System Info Scrolled panel not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return sss_info


# #[EOF]#######################################################################
