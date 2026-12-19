# -*- coding: utf-8 -*-
"""
dispatcher.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-02-09

Purpose: Central Dispatcher implementation (v2 Architecture).

Implements dual-thread routing logic with smart message routing:
- InputDispatcher: Receives RawJournalMessage events, parses them into typed
  messages (DbArchivalMessage, ScreenshotProcessingMessage, ScanMessage,
  LocationMessage, InfoMessage, StatusMessage) and routes them to appropriate
  output queues.
- OutputDispatcher: Distributes processed messages to registered consumer queues
  (DbProcessor, ScreenshotProcessor, GUI queues).
- Dispatcher: Orchestrates both sub-dispatchers and provides the primary
  interface for enqueueing journal events and registering output consumers.
"""

from inspect import currentframe
from math import e
import threading
import queue
import time

from queue import Queue
from typing import Dict, Any, Optional, List

from disco2.comm.info_status import InfoMessageParser, StatusMessageParser
from disco2.core import App
from disco2.keys import (
    EDEventNames,
    EDMCEventFilter,
    EDKeys,
    ResponseDbQueryStatusKeys,
)
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.basetool import ThBaseObject
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin

from disco2.comm.messages import (
    DiscoMessage,
    GuiRefreshMessage,
    InfoMessage,
    LocationMessage,
    NotesUpdateMessage,
    ProbesMessage,
    RawJournalMessage,
    DbArchivalMessage,
    ScreenshotProcessingMessage,
    GuiUpdateMessage,
    DbQueryMessage,
    DbResponseMessage,
    ScanMessage,
    StatusMessage,
    SystemSearchMessage,
)
from disco2.comm.mixins import MessageConsumerMixin, MessageProducerMixin
from disco2.comm.queuetool_adapter import DiscoMessageQueueBridge, DiscoMessageWorker
from disco2.jsktoolbox.queuetool import MessageQueue

from disco2.data import CurrentStarSystem, JumpToStarSystem, StarSystemData


class InputDispatcher(ThBaseObject, MessageConsumerMixin, LoggingComponentMixin):
    """Handles incoming requests and routes them to processors."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for Dispatcher storage."""

        # Queues (Targets)
        DB_QUEUE: str = "__db_queue__"
        SCREENSHOT_QUEUE: str = "__screenshot_queue__"
        PARENT: str = "__parent__"
        BRIDGE: str = "__input_queue_bridge__"
        TRANSPORT_QUEUE: str = "__input_transport_queue__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, app: App, parent: "Dispatcher") -> None:
        """Initialize InputDispatcher.

        ### Arguments:
        * app: App - Application instance.
        * parent: Dispatcher - Parent dispatcher instance.
        """
        self._set_data(
            key=self.__Keys.PARENT, value=parent, set_default_type=Dispatcher
        )
        self._stop_event = threading.Event()  # Initialize thread control
        self._init_consumer()
        self.attach_logger(server=app.logging_server, name=self._c_name)

        # Target queues (set via setters)
        self._set_data(
            key=self.__Keys.DB_QUEUE,
            value=None,
            set_default_type=Optional[Queue | MessageQueue],
        )
        self._set_data(
            key=self.__Keys.SCREENSHOT_QUEUE,
            value=None,
            set_default_type=Optional[Queue | MessageQueue],
        )
        self._set_data(
            key=self.__Keys.BRIDGE,
            value=None,
            set_default_type=None,
        )
        self._set_data(
            key=self.__Keys.TRANSPORT_QUEUE,
            value=MessageQueue(),
            set_default_type=MessageQueue,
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
        elif isinstance(msg, SystemSearchMessage):
            self._handle_system_search(msg)
        elif isinstance(msg, NotesUpdateMessage):
            self._handle_notes_update(msg)
        elif isinstance(msg, ProbesMessage):
            self._handle_probes(msg)
        else:
            self.logger.message_warning = f"Unknown message type received: {type(msg)}"

    def register_db_queue(self, q: Queue | MessageQueue) -> None:
        """Register database processor queue.

        ### Arguments:
        * q: Queue | MessageQueue - The queue to register.
        """
        self._set_data(key=self.__Keys.DB_QUEUE, value=q)

    def register_screenshot_queue(self, q: Queue | MessageQueue) -> None:
        """Register screenshot processor queue.

        ### Arguments:
        * q: Queue | MessageQueue - The queue to register.
        """
        self._set_data(key=self.__Keys.SCREENSHOT_QUEUE, value=q)

    # #[PROTECTED METHODS]#################################################################
    def _handle_db_query(self, msg: DbQueryMessage) -> None:
        """Route DB query directly to DB Processor.

        ### Arguments:
        * msg: DbQueryMessage - The query message.
        """
        db_queue: Optional[Queue | MessageQueue] = self._get_data(
            key=self.__Keys.DB_QUEUE
        )
        if db_queue:
            db_queue.put(msg)
        else:
            self.logger.message_error = "DB Queue not registered, dropping query"
            # Optional: send error response to reply_queue

    def _handle_system_search(self, msg: SystemSearchMessage) -> None:
        """Route a system search request to the database processor.

        ### Arguments:
        * msg: SystemSearchMessage - The system search request.
        """
        db_queue: Optional[Queue | MessageQueue] = self._get_data(
            key=self.__Keys.DB_QUEUE
        )
        if db_queue:
            db_queue.put(msg)
            return

        error_msg = "DB Queue not registered; system search was not processed"
        self.logger.message_error = error_msg
        msg.reply_queue.put(
            DbResponseMessage(
                status=ResponseDbQueryStatusKeys.ERROR,
                error_msg=error_msg,
            )
        )

    def _handle_notes_update(self, msg: NotesUpdateMessage) -> None:
        """Route notes update to DB Processor, then trigger GUI refresh.

        Puts the message on the DB queue so the note is persisted, then
        sends a GuiRefreshMessage to the output dispatcher so the existing
        re-enrich mechanism refreshes the displayed panel.

        ### Arguments:
        * msg: NotesUpdateMessage - The notes update message.
        """
        db_queue: Optional[Queue | MessageQueue] = self._get_data(
            key=self.__Keys.DB_QUEUE
        )
        if db_queue:
            db_queue.put(msg)
        else:
            self.logger.message_error = "DB Queue not registered, dropping notes update"
            return

        # Trigger GUI refresh via existing GuiRefreshMessage mechanism
        refresh_message = GuiRefreshMessage(system_address=msg.system_address)
        self.parent.send_to_output(refresh_message)

    def _handle_probes(self, msg: ProbesMessage) -> None:
        """Route probes data to the DB Processor for persistence.

        ### Arguments:
        * msg: ProbesMessage - The probes message to persist.
        """
        db_queue: Optional[Queue | MessageQueue] = self._get_data(
            key=self.__Keys.DB_QUEUE
        )
        if db_queue:
            db_queue.put(msg)
        else:
            self.logger.message_error = (
                "DB Queue not registered, dropping probes message"
            )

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
            db_queue: Optional[Queue | MessageQueue] = self._get_data(
                key=self.__Keys.DB_QUEUE
            )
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

            ss_queue: Optional[Queue | MessageQueue] = self._get_data(
                key=self.__Keys.SCREENSHOT_QUEUE
            )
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
            info_msg: InfoMessage = InfoMessageParser.parse(
                event_type=event_type, raw_data=raw_data
            )

            if info_msg and self.parent:
                self.parent.send_to_output(info_msg)

        # 8. Status Messages
        if event_type in EDMCEventFilter.status_event_filter:
            status_msg: StatusMessage = StatusMessageParser.parse(
                event_type=event_type, raw_data=raw_data
            )
            if status_msg and self.parent:
                self.parent.send_to_output(status_msg)

        # 9. Vessel Data Messages (e.g. Loadout, Ship Locker) - trigger GUI refresh
        if event_type in EDMCEventFilter.vessel_data_event_filter:
            if self.parent:
                self.parent.send_to_output(
                    msg=msg
                )  # Send raw journal for now, can transform to specific VesselDataMessage if needed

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
        obj: Optional["Dispatcher"] = self._get_data(key=self.__Keys.PARENT)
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

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for Dispatcher storage."""

        # Queues (Targets)
        GUI_QUEUES: str = "__gui_queues__"  # List/Dict of queues
        BRIDGE: str = "__output_queue_bridge__"
        TRANSPORT_QUEUE: str = "__output_transport_queue__"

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
        self._set_data(
            key=self.__Keys.GUI_QUEUES,
            value=[],
            set_default_type=List[Queue | MessageQueue],
        )
        self._set_data(
            key=self.__Keys.BRIDGE,
            value=None,
            set_default_type=None,
        )
        self._set_data(
            key=self.__Keys.TRANSPORT_QUEUE,
            value=MessageQueue(),
            set_default_type=MessageQueue,
        )

    # #[PUBLIC METHODS]####################################################################
    def process_message(self, msg: DiscoMessage) -> None:
        """Broadcast message to all registered GUI queues.

        ### Arguments:
        * msg: DiscoMessage - The message to broadcast.
        """
        # Simple broadcast for now.
        # Future: Route to specific widget based on msg content (e.g. GuiUpdateMessage.widget_id)

        queues: Optional[List[Queue | MessageQueue]] = self._get_data(
            key=self.__Keys.GUI_QUEUES
        )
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

    def register_gui_queue(self, q: Queue | MessageQueue) -> None:
        """Register a GUI component queue.

        ### Arguments:
        * q: Queue | MessageQueue - The queue to register.
        """
        queues: Optional[List[Queue | MessageQueue]] = self._get_data(
            key=self.__Keys.GUI_QUEUES
        )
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

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for Dispatcher storage."""

        # Threads
        INPUT_THREAD: str = "__input_thread__"
        OUTPUT_THREAD: str = "__output_thread__"

        # Sub-dispatchers
        INPUT_DISPATCHER: str = "__input_dispatcher__"
        OUTPUT_DISPATCHER: str = "__output_dispatcher__"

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
            key=self.__Keys.INPUT_DISPATCHER,
            value=InputDispatcher(app, self),
            set_default_type=InputDispatcher,
        )
        self._set_data(
            key=self.__Keys.OUTPUT_DISPATCHER,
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

    def register_db_queue(self, q: Queue | MessageQueue) -> None:
        """Register DB Processor queue with Input Dispatcher.

        ### Arguments:
        * q: Queue - The queue to register.
        """
        self.input_dispatcher.register_db_queue(q)

    def register_gui_queue(self, q: Queue | MessageQueue) -> None:
        """Register a GUI component queue with Output Dispatcher.

        ### Arguments:
        * q: Queue - The queue to register.
        """
        self.output_dispatcher.register_gui_queue(q)

    def register_screenshot_queue(self, q: Queue | MessageQueue) -> None:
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
        input_transport: Optional[MessageQueue] = self.input_dispatcher._get_data(
            key="__input_transport_queue__"
        )
        if input_transport is None:
            raise Raise.error(
                "Input transport queue is not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        t_in = DiscoMessageWorker(
            queue=input_transport,
            processor=self.input_dispatcher,
            message_type=(
                RawJournalMessage,
                DbQueryMessage,
                SystemSearchMessage,
                NotesUpdateMessage,
                ProbesMessage,
            ),
        )
        self.input_dispatcher._set_data(key=self.__Keys.INPUT_THREAD, value=t_in)
        t_in.start()
        input_bridge = DiscoMessageQueueBridge(
            source_queue=self.input_dispatcher.input_queue,
            target_queue=input_transport,
        )
        self.input_dispatcher._set_data(
            key="__input_queue_bridge__",
            value=input_bridge,
        )
        input_bridge.start()

        # Output Thread
        output_transport: Optional[MessageQueue] = self.output_dispatcher._get_data(
            key="__output_transport_queue__"
        )
        if output_transport is None:
            raise Raise.error(
                "Output transport queue is not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        t_out = DiscoMessageWorker(
            queue=output_transport,
            processor=self.output_dispatcher,
            message_type=DiscoMessage,
        )
        self.output_dispatcher._set_data(key=self.__Keys.OUTPUT_THREAD, value=t_out)
        t_out.start()
        output_bridge = DiscoMessageQueueBridge(
            source_queue=self.output_dispatcher.input_queue,
            target_queue=output_transport,
        )
        self.output_dispatcher._set_data(
            key="__output_queue_bridge__",
            value=output_bridge,
        )
        output_bridge.start()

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
            key=self.__Keys.INPUT_THREAD
        )
        if t_in and t_in.is_alive():
            input_bridge: Optional[DiscoMessageQueueBridge] = (
                self.input_dispatcher._get_data(key="__input_queue_bridge__")
            )
            if input_bridge is not None:
                input_bridge.request_stop()
                input_bridge.join()
            if isinstance(t_in, DiscoMessageWorker):
                t_in.request_stop()
            t_in.join()

        t_out: Optional[threading.Thread] = self.output_dispatcher._get_data(
            key=self.__Keys.OUTPUT_THREAD
        )
        if t_out and t_out.is_alive():
            output_bridge: Optional[DiscoMessageQueueBridge] = (
                self.output_dispatcher._get_data(key="__output_queue_bridge__")
            )
            if output_bridge is not None:
                output_bridge.request_stop()
                output_bridge.join()
            if isinstance(t_out, DiscoMessageWorker):
                t_out.request_stop()
            t_out.join()

        time.sleep(0.1)

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def input_dispatcher(self) -> InputDispatcher:
        """Get input dispatcher.

        ### Returns:
        InputDispatcher - The input dispatcher instance.
        """
        obj: Optional[InputDispatcher] = self._get_data(
            key=self.__Keys.INPUT_DISPATCHER
        )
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
        obj: Optional[OutputDispatcher] = self._get_data(
            key=self.__Keys.OUTPUT_DISPATCHER
        )
        if obj is None:
            raise Raise.error(
                "OutputDispatcher not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return obj


# #[EOF]#############################################################################
