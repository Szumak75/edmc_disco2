# -*- coding: utf-8 -*-
"""
dispatcher.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-02-09

Purpose: Central Dispatcher implementation (v2 Architecture).
Implements dual-thread routing logic (Input/Output Dispatchers) and Smart Routing.
"""

from inspect import currentframe
from math import e
import threading
import queue
import time

from queue import Queue
from typing import Dict, Any, Optional, List
from tkinter import font as tkFont

from disco2.core import App
from disco2.keys import EDEventNames, EDMCEventFilter, EDKeys
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.basetool import ThBaseObject
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin

from disco2.comm.messages import (
    DiscoMessage,
    InfoMessage,
    LocationMessage,
    RawJournalMessage,
    DbArchivalMessage,
    ScreenshotProcessingMessage,
    GuiUpdateMessage,
    DbQueryMessage,
    DbResponseMessage,
    ScanMessage,
    StatusMessage,
)
from disco2.comm.mixins import MessageConsumerMixin, MessageProducerMixin

from disco2.data import CurrentStarSystem, JumpToStarSystem, StarSystem


class _Keys(object, metaclass=ReadOnlyClass):
    """Internal keys for Dispatcher storage."""

    # Threads
    INPUT_THREAD: str = "__input_thread__"
    OUTPUT_THREAD: str = "__output_thread__"

    # Queues (Targets)
    DB_QUEUE: str = "__db_queue__"
    SCREENSHOT_QUEUE: str = "__screenshot_queue__"
    GUI_QUEUES: str = "__gui_queues__"  # List/Dict of queues
    PARENT: str = "__parent__"

    # Sub-dispatchers
    INPUT_DISPATCHER: str = "__input_dispatcher__"
    OUTPUT_DISPATCHER: str = "__output_dispatcher__"


class InputDispatcher(ThBaseObject, MessageConsumerMixin, LoggingComponentMixin):
    """Handles incoming requests and routes them to processors."""

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, app: App, parent: "Dispatcher") -> None:
        """Initialize InputDispatcher.

        ### Arguments:
        * app: App - Application instance.
        * parent: Dispatcher - Parent dispatcher instance.
        """
        self._set_data(key=_Keys.PARENT, value=parent, set_default_type=Dispatcher)
        self._stop_event = threading.Event()  # Initialize thread control
        self._init_consumer()
        self.attach_logger(server=app.logging_server, name=self._c_name)

        # Target queues (set via setters)
        self._set_data(key=_Keys.DB_QUEUE, value=None, set_default_type=Optional[Queue])
        self._set_data(
            key=_Keys.SCREENSHOT_QUEUE,
            value=None,
            set_default_type=Optional[Queue],
        )

    # #[PUBLIC METHODS]####################################################################
    def process_message(self, msg: DiscoMessage) -> None:
        """Route message based on type and content.

        ### Arguments:
        * msg: DiscoMessage - The message to process.
        """
        if isinstance(msg, RawJournalMessage):
            self._handle_raw_journal(msg)
        elif isinstance(msg, DbQueryMessage):
            self._handle_db_query(msg)
        else:
            self.logger.message_warning = f"Unknown message type received: {type(msg)}"

    def register_db_queue(self, q: Queue) -> None:
        """Register database processor queue.

        ### Arguments:
        * q: Queue - The queue to register.
        """
        self._set_data(key=_Keys.DB_QUEUE, value=q)

    def register_screenshot_queue(self, q: Queue) -> None:
        """Register screenshot processor queue.

        ### Arguments:
        * q: Queue - The queue to register.
        """
        self._set_data(key=_Keys.SCREENSHOT_QUEUE, value=q)

    # #[PROTECTED METHODS]#################################################################
    def _handle_db_query(self, msg: DbQueryMessage) -> None:
        """Route DB query directly to DB Processor.

        ### Arguments:
        * msg: DbQueryMessage - The query message.
        """
        db_queue: Optional[Queue] = self._get_data(key=_Keys.DB_QUEUE)
        if db_queue:
            db_queue.put(msg)
        else:
            self.logger.message_error = "DB Queue not registered, dropping query"
            # Optional: send error response to reply_queue

    def _handle_raw_journal(self, msg: RawJournalMessage) -> None:
        """Analyze and transform raw journal data.

        ### Arguments:
        * msg: RawJournalMessage - The journal message.
        """
        event_type = msg.get_event_type()
        raw_data = msg.raw_data

        # 1. Transform to DTOs
        # TODO: Move specific transformation logic to a helper or specialized method
        # For now, simplistic transformation logic

        # 2. Logic: DbArchival (Filtered)
        # Check filters from EDMCEventFilter
        is_db_event = False
        if event_type in EDMCEventFilter.jump_and_scan_event_filter:
            is_db_event = True
        elif event_type in EDMCEventFilter.body_signals_event_filter:
            is_db_event = True
        elif event_type in EDMCEventFilter.star_system_data_container_event_filter:
            is_db_event = True

        if is_db_event:
            db_msg = DbArchivalMessage(data=raw_data)
            db_queue: Optional[Queue] = self._get_data(key=_Keys.DB_QUEUE)
            if db_queue:
                db_queue.put(db_msg)

        # 3. Logic: Screenshot
        if event_type in EDMCEventFilter.screenshot_event_filter:
            # Get timestamp string, default to empty or now?
            # Prefer raw string from journal
            ts_str = raw_data.get(EDKeys.TIMESTAMP, "")

            ss_msg = ScreenshotProcessingMessage(
                filename=raw_data.get(EDKeys.FILENAME, ""),
                width=raw_data.get(EDKeys.WIDTH, 0),
                height=raw_data.get(EDKeys.HEIGHT, 0),
                system=raw_data.get(EDKeys.SYSTEM, ""),
                body=raw_data.get(EDKeys.BODY, ""),
                cmdr=msg.cmdr,
                timestamp=ts_str,
            )

            ss_queue: Optional[Queue] = self._get_data(key=_Keys.SCREENSHOT_QUEUE)
            if ss_queue:
                ss_queue.put(ss_msg)

        # 4. Logic: Live Feed (Scan) - Parallel Push
        if event_type in (
            EDEventNames.SCAN,
            EDEventNames.FSS_ALL_BODIES_FOUND,
            EDEventNames.FSS_DISCOVERY_SCAN,
        ):
            # Transform to ScanMessage
            scan_msg = ScanMessage(
                star_system=raw_data.get(
                    EDKeys.STAR_SYSTEM, raw_data.get(EDKeys.SYSTEM_NAME, "")
                ),
                system_address=raw_data.get(EDKeys.SYSTEM_ADDRESS, 0),
                star_pos=raw_data.get(EDKeys.STAR_POS, []),
                scan_data=raw_data,
            )

            # Send to Output Dispatcher for GUI
            if self.parent:
                self.parent.send_to_output(scan_msg)

        # 5. Logic: Live Feed (Signals/Codex) - trigger GUI refresh
        if event_type in EDMCEventFilter.body_signals_event_filter:
            system = (
                raw_data.get(EDKeys.STAR_SYSTEM)
                or raw_data.get(EDKeys.SYSTEM_NAME)
                or raw_data.get(EDKeys.SYSTEM, "Unknown Name")
            )
            system_address = raw_data.get(EDKeys.SYSTEM_ADDRESS, 0)
            if system and system_address:
                sig_scan_msg = ScanMessage(
                    star_system=system,
                    system_address=system_address,
                    star_pos=raw_data.get(EDKeys.STAR_POS, []),
                    scan_data=raw_data,
                )
                if self.parent:
                    self.parent.send_to_output(sig_scan_msg)

        # 6. Update Location (Disco2, Disco2MainDialog)
        if event_type in EDMCEventFilter.location_event_filter:

            if event_type in (
                EDEventNames.FSD_TARGET,
                EDEventNames.CARRIER_JUMP_REQUEST,
            ):
                lss_obj = JumpToStarSystem()
                lss_obj.update_from_event(raw_data)
            elif event_type in (
                EDEventNames.NAV_ROUTE_CLEAR,
                EDEventNames.CARRIER_JUMP_CANCELLED,
                EDEventNames.CARRIER_LOCATION,
            ):
                # Clear current star system on route clear
                lss_obj = JumpToStarSystem()
            else:
                lss_obj = CurrentStarSystem()
                lss_obj.update_from_event(raw_data)

            loc_msg = LocationMessage(star_system=lss_obj)

            # Send to Output Dispatcher for GUI
            if self.parent:
                self.parent.send_to_output(loc_msg)

        # 7. Generate GUI Info Messages based on filters
        if event_type in EDMCEventFilter.info_event_filter:
            info_msg = None
            if event_type == EDEventNames.FRIENDS:
                info_msg = InfoMessage(
                    message=f"Commander {raw_data.get(EDKeys.NAME, 'Unknown')} is {str(raw_data.get(EDKeys.STATUS, 'unknown')).lower()} now.",
                    foreground_color=(
                        "green" if raw_data.get(EDKeys.STATUS) == "Online" else "gray"
                    ),
                )
            if event_type == EDEventNames.RECEIVE_TEXT:
                tmp_msg: str = raw_data.get(EDKeys.MESSAGE, "")
                if tmp_msg.startswith("$Pirate_HunterHostile"):
                    info_msg = InfoMessage(
                        message=f"💀 Pirate {raw_data.get(EDKeys.FROM_LOCALISED, 'Unknown')} message received: {raw_data.get(EDKeys.MESSAGE_LOCALISED, '')}",
                    )
                elif tmp_msg.startswith("$Pirate_StartInterdiction"):
                    info_msg = InfoMessage(
                        message=f"⚠️ Interdiction by {raw_data.get(EDKeys.FROM_LOCALISED, 'Unknown')} started!",
                    )
                elif tmp_msg.startswith("$Pirate_OnDeclarePiracyAttack"):
                    info_msg = InfoMessage(
                        message=f"⚔️ Pirate {raw_data.get(EDKeys.FROM_LOCALISED, 'Unknown')} declared piracy against you!",
                    )
                elif tmp_msg.startswith("$Pirate_Arrival"):
                    info_msg = InfoMessage(
                        message=f"🚨 Pirate {raw_data.get(EDKeys.FROM_LOCALISED, 'Unknown')} has arrived!",
                    )
                elif tmp_msg.startswith("$Pirate_OnEnemyShipDetection"):
                    info_msg = InfoMessage(
                        message=f"👀 Pirate {raw_data.get(EDKeys.FROM_LOCALISED, 'Unknown')} detected your ship!",
                    )
                elif tmp_msg.startswith("$Pirate_OnStartScanCargo"):
                    info_msg = InfoMessage(
                        message=f"📦 Pirate {raw_data.get(EDKeys.FROM_LOCALISED, 'Unknown')} started scanning your cargo!",
                    )
                elif tmp_msg.startswith("$Pirate_OnCargoFound"):
                    info_msg = InfoMessage(
                        message=f"📦 Pirate {raw_data.get(EDKeys.FROM_LOCALISED, 'Unknown')} found your cargo!",
                    )
                elif tmp_msg.startswith("$Pirate_UnprovokedAttack"):
                    info_msg = InfoMessage(
                        message=f"⚔️ Unprovoked attack by {raw_data.get(EDKeys.FROM_LOCALISED, 'Unknown')}!",
                    )
                elif tmp_msg.startswith("$Pirate_LargeCargoIgnoreThreat"):
                    info_msg = InfoMessage(
                        message=f"⚠️ Pirate {raw_data.get(EDKeys.FROM_LOCALISED, 'Unknown')} found your large cargo!",
                    )
                elif tmp_msg.startswith("$Pirate_OnTargetFleeing"):
                    info_msg = InfoMessage(
                        message=f"🏃 Pirate {raw_data.get(EDKeys.FROM_LOCALISED, 'Unknown')} is fleeing!",
                    )
            if event_type == EDEventNames.UNDER_ATTACK:
                info_msg = InfoMessage(
                    message="🚨 Under attack! Stay alert!",
                    foreground_color="red",
                    font=tkFont.Font(weight="bold"),
                )
            if event_type == EDEventNames.DOCKING_DENIED:
                info_msg = InfoMessage(
                    message="⛔ Docking denied! Check your ship status and surroundings.",
                    foreground_color="orange",
                )
            if event_type == EDEventNames.FSS_SIGNAL_DISCOVERED:
                tmp_msg = raw_data.get(EDKeys.SIGNAL_NAME, "")
                if tmp_msg.startswith("$Fixed_Event_Life_Cloud"):
                    info_msg = InfoMessage(
                        message=f"🔍 {raw_data.get(EDKeys.SIGNAL_NAME_LOCALISED)}",
                        foreground_color="blue",
                        font=tkFont.Font(weight="bold"),
                    )

            if info_msg and self.parent:
                self.parent.send_to_output(info_msg)

        # 8. Status Messages
        if event_type in EDMCEventFilter.status_event_filter:
            status_msg = None
            if event_type in (EDEventNames.DOCKED, EDEventNames.UNDOCKED):
                station_name = raw_data.get(EDKeys.STATION_NAME, "Unknown Station")
                station_type = raw_data.get(EDKeys.STATION_TYPE, "Unknown Type")
                event = "Docked" if event_type == EDEventNames.DOCKED else "Undocked"
                message: str = f"⛴️ {event} at {station_name} ({station_type})"

                status_msg = StatusMessage(
                    message=message,
                    timeout=5.0,
                )
            if event_type in (
                EDEventNames.DOCKING_GRANTED,
                EDEventNames.DOCKING_REQUESTED,
                EDEventNames.DOCKING_CANCELLED,
                EDEventNames.DOCKING_TIMEOUT,
            ):
                station_name = raw_data.get(EDKeys.STATION_NAME, "Unknown Station")
                station_type = raw_data.get(EDKeys.STATION_TYPE, "Unknown Type")
                event = ""
                if event_type == EDEventNames.DOCKING_GRANTED:
                    event = "Docking Granted"
                elif event_type == EDEventNames.DOCKING_REQUESTED:
                    event = "Docking Requested"
                elif event_type == EDEventNames.DOCKING_CANCELLED:
                    event = "Docking Cancelled"
                elif event_type == EDEventNames.DOCKING_TIMEOUT:
                    event = "Docking Timeout"

                message = f"⛴️ {event} at {station_name} ({station_type})"

                status_msg = StatusMessage(
                    message=message,
                    timeout=5.0,
                )
            if status_msg and self.parent:
                self.parent.send_to_output(status_msg)

    def _run(self) -> None:
        """Thread loop."""
        while not self.stopped:
            try:
                msg = self.input_queue.get(timeout=0.2)
                self.process_message(msg)
            except queue.Empty:
                continue
            except Exception as e:
                self.logger.message_error = f"Error in InputDispatcher: {e}"
                # Log traceback?

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def parent(self) -> "Dispatcher":
        """Get parent dispatcher.

        ### Returns:
        Dispatcher - Parent dispatcher instance.
        """
        obj: Optional["Dispatcher"] = self._get_data(key=_Keys.PARENT)
        if obj is None:
            raise Raise.error(
                "Dispatcher not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return obj


class OutputDispatcher(ThBaseObject, MessageConsumerMixin, LoggingComponentMixin):
    """Handles outgoing notifications and broadcasts them to GUI components."""

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, app: App) -> None:
        """Initialize OutputDispatcher.

        ### Arguments:
        * app: App - Application instance.
        """
        self._stop_event = threading.Event()  # Initialize thread control
        self._init_consumer()
        self.attach_logger(server=app.logging_server, name=self._c_name)

        # Registry of GUI queues
        self._set_data(key=_Keys.GUI_QUEUES, value=[], set_default_type=List[Queue])

    # #[PUBLIC METHODS]####################################################################
    def process_message(self, msg: DiscoMessage) -> None:
        """Broadcast message to all registered GUI queues.

        ### Arguments:
        * msg: DiscoMessage - The message to broadcast.
        """
        # Simple broadcast for now.
        # Future: Route to specific widget based on msg content (e.g. GuiUpdateMessage.widget_id)

        queues: Optional[List[Queue]] = self._get_data(key=_Keys.GUI_QUEUES)
        if queues is None:
            self.logger.message_error = (
                "GUI Queues not initialized, cannot broadcast message"
            )
            return
        for q in queues:
            try:
                q.put(msg)
            except Exception as e:
                self.logger.message_error = f"Failed to put message to GUI queue: {e}"

    def register_gui_queue(self, q: Queue) -> None:
        """Register a GUI component queue.

        ### Arguments:
        * q: Queue - The queue to register.
        """
        queues: Optional[List[Queue]] = self._get_data(key=_Keys.GUI_QUEUES)
        if queues is None:
            self.logger.message_error = (
                "GUI Queues not initialized, cannot register queue"
            )
            return
        if q not in queues:
            queues.append(q)

    # #[PROTECTED METHODS]#################################################################
    def _run(self) -> None:
        """Thread loop."""
        while not self.stopped:
            try:
                msg = self.input_queue.get(timeout=0.2)
                self.process_message(msg)
            except queue.Empty:
                continue
            except Exception as e:
                self.logger.message_error = f"Error in OutputDispatcher: {e}"


class Dispatcher(ThBaseObject, LoggingComponentMixin):
    """Main Dispatcher facade managing Input and Output threads."""

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, app: App) -> None:
        """Initialize Dispatcher.

        ### Arguments:
        * app: App - Application instance.
        """
        self._stop_event = threading.Event()
        self.attach_logger(server=app.logging_server, name=self._c_name)

        # Initialize sub-dispatchers
        self._set_data(
            key=_Keys.INPUT_DISPATCHER,
            value=InputDispatcher(app, self),
            set_default_type=InputDispatcher,
        )
        self._set_data(
            key=_Keys.OUTPUT_DISPATCHER,
            value=OutputDispatcher(app),
            set_default_type=OutputDispatcher,
        )

    # #[PUBLIC METHODS]####################################################################
    def journal_dispatcher(self, cmdr: str, journal: Dict[str, Any]) -> None:
        """Public API for load.py.

        ### Arguments:
        * cmdr: str - Commander name.
        * journal: Dict[str, Any] - Raw journal entry.
        """
        msg = RawJournalMessage(
            cmdr=cmdr, is_beta=False, raw_data=journal
        )  # TODO: is_beta handling
        self.input_dispatcher.input_queue.put(msg)

    def register_db_queue(self, q: Queue) -> None:
        """Register DB Processor queue with Input Dispatcher.

        ### Arguments:
        * q: Queue - The queue to register.
        """
        self.input_dispatcher.register_db_queue(q)

    def register_gui_queue(self, q: Queue) -> None:
        """Register a GUI component queue with Output Dispatcher.

        ### Arguments:
        * q: Queue - The queue to register.
        """
        self.output_dispatcher.register_gui_queue(q)

    def register_screenshot_queue(self, q: Queue) -> None:
        """Register Screenshot Processor queue with Input Dispatcher.

        ### Arguments:
        * q: Queue - The queue to register.
        """
        self.input_dispatcher.register_screenshot_queue(q)

    def send_to_output(self, msg: DiscoMessage) -> None:
        """Internal helper to bridge Input -> Output.

        ### Arguments:
        * msg: DiscoMessage - The message to send.
        """
        self.output_dispatcher.input_queue.put(msg)

    def start(self) -> None:
        """Start all sub-dispatchers."""
        self.logger.message_info = "Starting Dispatcher (V2)"

        # Input Thread
        t_in = threading.Thread(
            target=self.input_dispatcher._run,
            name="InputDispatcherThread",
            daemon=False,
        )
        self.input_dispatcher._set_data(key=_Keys.INPUT_THREAD, value=t_in)
        t_in.start()

        # Output Thread
        t_out = threading.Thread(
            target=self.output_dispatcher._run,
            name="OutputDispatcherThread",
            daemon=False,
        )
        self.output_dispatcher._set_data(key=_Keys.OUTPUT_THREAD, value=t_out)
        t_out.start()

    def stop(self) -> None:
        """Stop all sub-dispatchers."""
        self.logger.message_info = "Stopping Dispatcher (V2)"

        # Signal stop
        if self.input_dispatcher._stop_event:
            self.input_dispatcher._stop_event.set()
        if self.output_dispatcher._stop_event:
            self.output_dispatcher._stop_event.set()

        # Join threads
        t_in: Optional[threading.Thread] = self.input_dispatcher._get_data(
            key=_Keys.INPUT_THREAD
        )
        if t_in and t_in.is_alive():
            t_in.join()

        t_out: Optional[threading.Thread] = self.output_dispatcher._get_data(
            key=_Keys.OUTPUT_THREAD
        )
        if t_out and t_out.is_alive():
            t_out.join()

        time.sleep(0.1)

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def input_dispatcher(self) -> InputDispatcher:
        """Get input dispatcher.

        ### Returns:
        InputDispatcher - The input dispatcher instance.
        """
        obj: Optional[InputDispatcher] = self._get_data(key=_Keys.INPUT_DISPATCHER)
        if obj is None:
            raise Raise.error(
                "InputDispatcher not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return obj

    @property
    def output_dispatcher(self) -> OutputDispatcher:
        """Get output dispatcher.

        ### Returns:
        OutputDispatcher - The output dispatcher instance.
        """
        obj: Optional[OutputDispatcher] = self._get_data(key=_Keys.OUTPUT_DISPATCHER)
        if obj is None:
            raise Raise.error(
                "OutputDispatcher not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return obj


# #[EOF]#############################################################################
