# -*- coding: utf-8 -*-
"""
status.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-02-08

Purpose: Status message processing module.

Provides components for handling status messages in a decoupled architecture:
- StatusClientMixin: Mixin for components that send status messages
- StatusMessage: Data class for status message content and timeout
- StatusProcessor: Background thread that processes status messages
"""

# #[MODULES]###########################################################################
from inspect import currentframe
from queue import Queue
import queue
import threading
import time

from typing import TYPE_CHECKING, Callable, Optional
from disco2.comm.messages import StatusMessage
from disco2.comm.queuetool_adapter import (
    DiscoMessageQueue,
    DiscoMessageQueueBridge,
    StatusMessageWorker,
)
from disco2.jsktoolbox.queuetool import MessageQueue
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.basetool import ThBaseObject
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin
from disco2.jsktoolbox.raisetool import Raise

if TYPE_CHECKING:
    from disco2.core import App
    from disco2.dialogs import Disco2MainDialog


class StatusProcessor(ThBaseObject, LoggingComponentMixin):
    """Processor for handling status journal events.

    Background worker thread that processes status-related journal events
    from the event queue and performs necessary actions based on the events received.
    """

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for StatusProcessor internal storage."""

        BRIDGE: str = "__status_queue_bridge__"
        DIALOG_HANDLER: str = "__dialog_handler__"
        STATUS_INPUT_QUEUE: str = "__status_input_queue__"
        TRANSPORT_QUEUE: str = "__status_transport_queue__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, app: "App") -> None:
        """Initialize the StatusProcessor.

        ### Arguments:
        * app: App - Reference to the main App object for accessing
          configuration, logging, and other components.
        """
        # Attach logger
        self.attach_logger(server=app.logging_server, name=self._c_name)

        self._stop_event = threading.Event()
        self._thread: Optional[StatusMessageWorker] = None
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
        self._debug = False
        if app.debug:
            self._debug = True

        # StatusProcessor consumes broadcast messages from Dispatcher and
        # filters only StatusMessage objects.
        self._set_data(
            key=self.__Keys.STATUS_INPUT_QUEUE,
            value=MessageQueue(),
            set_default_type=MessageQueue,
        )
        self._set_data(
            key=self.__Keys.DIALOG_HANDLER,
            value=None,
        )

    def attach_dialog(self, dialog: "Disco2MainDialog") -> None:
        """Attach main dialog status handler.

        ### Arguments:
        * dialog: Disco2MainDialog - Dialog instance that receives StatusMessage objects.
        """
        self._set_data(
            key=self.__Keys.DIALOG_HANDLER,
            value=dialog.send_status_message,
        )

    def detach_dialog(self) -> None:
        """Detach dialog status handler."""
        self._set_data(
            key=self.__Keys.DIALOG_HANDLER,
            value=None,
        )

    # #[PUBLIC METHODS]####################################################################
    def start(self) -> None:
        """Start the status processor thread.

        Initializes and starts the background worker thread if it's not already running.
        The thread is named 'StatusProcessorThread' and is not a daemon thread.
        """
        if self._thread and self._thread.is_alive():
            return

        self.logger.message_info = "Starting Status Processor"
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
        self._thread = StatusMessageWorker(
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
        """Stop the status processor thread.

        Signals the worker thread to stop processing and waits for it to join.
        Sets the stop event and blocks until the thread terminates.
        """
        if self._thread and self._thread.is_alive():
            self.logger.message_info = "Stopping Status Processor"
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
            time.sleep(0.2)  # Allow thread to stop

    # #[PROTECTED METHODS]#################################################################
    def _process_entry(self, message: StatusMessage) -> None:
        """Process a single journal entry.

        ### Arguments:
        * message: StatusMessage - Status message data to process.
        """
        # Placeholder for actual processing logic
        self.logger.message_info = (
            f"Processing status event with message: {message.message} "
            f"and timeout: {message.timeout} seconds"
        )
        handler: Optional[Callable[[StatusMessage], None]] = self.__dialog_handler
        if handler is not None:
            handler(message)

    def _run(self) -> None:
        """Worker thread method for processing status events.

        Processes events from the event queue and performs necessary actions
        based on the status-related events received.
        """
        self.logger.message_info = "Status Processor thread started"
        while not self.stopped:
            try:
                message = self.input_queue.get(timeout=0.2)
            except queue.Empty:
                continue
            if isinstance(message, StatusMessage):
                self._process_entry(message)
        self.logger.message_info = "Status Processor thread stopped"

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def input_queue(self) -> Queue | MessageQueue:
        """Get processor input queue.

        This queue should be registered in Dispatcher as one of GUI broadcast consumers.

        ### Returns:
        Queue - The input queue.

        ### Raises:
        * RuntimeError: If queue is not initialized.
        """
        queue: Optional[Queue] = self._get_data(
            key=self.__Keys.STATUS_INPUT_QUEUE, default_value=None
        )
        if queue is None:
            raise Raise.error(
                f"Input queue not properly initialized: {type(queue)}",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue

    # #[PRIVATE PROPERTIES]################################################################
    @property
    def __dialog_handler(self) -> Optional[Callable[[StatusMessage], None]]:
        """Get dialog handler callback."""
        return self._get_data(key=self.__Keys.DIALOG_HANDLER, default_value=None)


class StatusClientMixin(BData):
    """Mixin class for components that need to send status messages."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for StatusProcessor internal storage."""

        STATUS_OUTPUT_QUEUE: str = "__status_output_queue__"

    # #[PUBLIC METHODS]####################################################################
    def attach_status_queue(self, queue: Queue | MessageQueue) -> None:
        """Attach a status message queue to the component.

        This queue is used for sending messages from the client to the StatusProcessor (loose coupling).

        ### Arguments:
        * queue: Queue - The queue to which status messages will be sent.
        """
        self._set_data(
            key=self.__Keys.STATUS_OUTPUT_QUEUE,
            value=queue,
            set_default_type=Queue if isinstance(queue, Queue) else MessageQueue,
        )

    def send_status_message(self, message: str, timeout: float = 10.0) -> None:
        """Send a status message to the StatusProcessor.

        ### Arguments:
        * message: str - The status message content.
        * timeout: float - Duration in seconds for which the message should be displayed (default: 10.0 seconds).
        """
        status_message = StatusMessage(message=message, timeout=float(timeout))
        self.__status_output_queue.put(status_message)

    # #[PRIVATE PROPERTIES]################################################################
    @property
    def __status_output_queue(self) -> Queue:
        """Get the output queue.

        This queue is used by status-capable components to push StatusMessage
        into Dispatcher broadcast.

        ### Returns:
        Queue - The output queue.

        ### Raises:
        * RuntimeError: If queue is not initialized.
        """
        queue: Optional[Queue] = self._get_data(
            key=self.__Keys.STATUS_OUTPUT_QUEUE, default_value=None
        )
        if queue is None:
            raise Raise.error(
                f"Output queue not properly initialized: {type(queue)}",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue


# #[EOF]#######################################################################
