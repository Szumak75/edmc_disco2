# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-03-28

Purpose: CAPI diagnostic data processor.

Provides CapiDiagnosticProcessor - a background thread that receives raw CAPI
data from EDMC callbacks (capi_fleetcarrier, cmdr_data) and appends it as
JSON lines to separate log files in /tmp for diagnostic analysis:

- Fleet Carrier data → /tmp/edmc_disco2_fc_data.jsonl
- Commander data    → /tmp/edmc_disco2_cmdr_data.jsonl
"""

# #[MODULES]###########################################################################
from inspect import currentframe
import json
import os
from queue import Empty
import threading
import time

from typing import TYPE_CHECKING, Optional

from disco2.comm.messages import (
    CapiDataMessage,
    CommanderDataMessage,
    FleetCarrierDataMessage,
)
from disco2.comm.queuetool_adapter import (
    CapiDataMessageWorker,
    DiscoMessageQueue,
    DiscoMessageQueueBridge,
)
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import ThBaseObject
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin
from disco2.jsktoolbox.queuetool import MessageQueue
from disco2.jsktoolbox.raisetool import Raise
from disco2.keys import EDCapiEventNames

if TYPE_CHECKING:
    from disco2.core import App

# #[MODULE CONSTANTS]##################################################################
_LOG_DIR: str = "/tmp"
_FC_LOG_FILE: str = "edmc_disco2_fc_data.jsonl"
_CMDR_LOG_FILE: str = "edmc_disco2_cmdr_data.jsonl"


class CapiDiagnosticProcessor(ThBaseObject, LoggingComponentMixin):
    """Background processor that logs raw CAPI data to files in /tmp.

    Receives CapiDataMessage objects and appends the payload as JSON lines
    to separate log files depending on the event type. Files are created on
    demand and appended to on each call.
    """

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for CapiDiagnosticProcessor internal storage."""

        INPUT_QUEUE: str = "__cdp_input_queue__"
        BRIDGE: str = "__cdp_queue_bridge__"
        TRANSPORT_QUEUE: str = "__cdp_transport_queue__"
        COMMANDER_QUEUE: str = "__cdp_commander_queue__"
        FLEET_CARRIER_QUEUE: str = "__cdp_fleet_carrier_queue__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, app: "App") -> None:
        """Initialize CapiDiagnosticProcessor.

        ### Arguments:
        * app: App - Application instance providing logging server and configuration.
        """
        self.attach_logger(server=app.logging_server, name=self._c_name)
        self._stop_event = threading.Event()
        self._thread: Optional[CapiDataMessageWorker] = None
        self._set_data(
            key=self.__Keys.BRIDGE,
            value=None,
            set_default_type=None,
        )
        self._set_data(
            key=self.__Keys.TRANSPORT_QUEUE,
            value=DiscoMessageQueue(),
            set_default_type=DiscoMessageQueue,
        )
        self._set_data(
            key=self.__Keys.INPUT_QUEUE,
            value=MessageQueue(),
            set_default_type=MessageQueue,
        )
        self._set_data(
            key=self.__Keys.COMMANDER_QUEUE,
            value=DiscoMessageQueue(),
            set_default_type=DiscoMessageQueue,
        )
        self._set_data(
            key=self.__Keys.FLEET_CARRIER_QUEUE,
            value=DiscoMessageQueue(),
            set_default_type=DiscoMessageQueue,
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def input_queue(self) -> MessageQueue:
        """Get processor input queue.

        ### Returns:
        MessageQueue - Input queue for CapiDataMessage objects.

        ### Raises:
        * RuntimeError: If queue is not initialized.
        """
        value: Optional[MessageQueue] = self._get_data(key=self.__Keys.INPUT_QUEUE)
        if value is None:
            raise Raise.error(
                "Input queue not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return value

    @property
    def commander_queue(self) -> MessageQueue:
        """Get the commander GUI output queue.

        ### Returns:
        MessageQueue - Queue carrying CommanderDataMessage objects.
        """
        value: Optional[MessageQueue] = self._get_data(key=self.__Keys.COMMANDER_QUEUE)
        if value is None:
            raise Raise.error(
                "Commander output queue not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return value

    @property
    def fleet_carrier_queue(self) -> MessageQueue:
        """Get the fleet-carrier GUI output queue.

        ### Returns:
        MessageQueue - Queue carrying FleetCarrierDataMessage objects.
        """
        value: Optional[MessageQueue] = self._get_data(
            key=self.__Keys.FLEET_CARRIER_QUEUE
        )
        if value is None:
            raise Raise.error(
                "Fleet-carrier output queue not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return value

    # #[PUBLIC METHODS]####################################################################
    def start(self) -> None:
        """Start the CAPI diagnostic processor thread."""
        if self._thread and self._thread.is_alive():
            return
        self.logger.message_info = "Starting CAPI Diagnostic Processor"
        transport_queue: Optional[MessageQueue] = self._get_data(
            key=self.__Keys.TRANSPORT_QUEUE
        )
        if transport_queue is None:
            raise Raise.error(
                "Transport queue is not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        self._thread = CapiDataMessageWorker(
            queue=transport_queue,
            processor=self,
        )
        self._thread.start()
        bridge = DiscoMessageQueueBridge(
            source_queue=self.input_queue,
            target_queue=transport_queue,
        )
        self._set_data(key=self.__Keys.BRIDGE, value=bridge)
        bridge.start()

    def stop(self) -> None:
        """Stop the CAPI diagnostic processor thread."""
        if self._thread and self._thread.is_alive():
            self.logger.message_info = "Stopping CAPI Diagnostic Processor"
            if self._stop_event:
                self._stop_event.set()
            bridge: Optional[DiscoMessageQueueBridge] = self._get_data(
                key=self.__Keys.BRIDGE
            )
            if bridge is not None:
                bridge.request_stop()
                bridge.join()
            self._thread.request_stop()
            self._thread.join()
            time.sleep(0.2)

    # #[PROTECTED METHODS]#################################################################
    def _process_entry(self, message: CapiDataMessage) -> None:
        """Write CAPI data entry to the appropriate log file.

        ### Arguments:
        * message: CapiDataMessage - Message containing CAPI event and data payload.
        """
        if message.event == EDCapiEventNames.FC_DATA:
            log_path = os.path.join(_LOG_DIR, _FC_LOG_FILE)
        elif message.event == EDCapiEventNames.CMDR_DATA:
            log_path = os.path.join(_LOG_DIR, _CMDR_LOG_FILE)
        else:
            self.logger.message_warning = f"Unknown CAPI event type: {message.event!r}"
            return

        try:
            with open(log_path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(message.data, default=str) + "\n")
            self.logger.message_debug = f"CAPI {message.event} appended to {log_path}"
        except OSError as exc:
            self.logger.message_error = (
                f"Failed to write CAPI data to {log_path}: {exc}"
            )
            return

        if message.event == EDCapiEventNames.CMDR_DATA:
            self.commander_queue.put(
                CommanderDataMessage(data=message.data, is_beta=message.is_beta)
            )
        elif message.event == EDCapiEventNames.FC_DATA:
            self.fleet_carrier_queue.put(
                FleetCarrierDataMessage(data=message.data, is_beta=message.is_beta)
            )

    def _run(self) -> None:
        """Worker thread main loop."""
        self.logger.message_info = "CAPI Diagnostic Processor thread started"
        while not self.stopped:
            try:
                message = self.input_queue.get(timeout=0.2)
            except Empty:
                continue
            if isinstance(message, CapiDataMessage):
                self._process_entry(message)
        self.logger.message_info = "CAPI Diagnostic Processor thread stopped"


# #[EOF]#######################################################################
