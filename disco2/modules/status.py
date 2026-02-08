# -*- coding: utf-8 -*-
"""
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

from typing import TYPE_CHECKING, Optional
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.basetool import ThBaseObject
from disco2.jsktoolbox.edmctool.logs2 import LoggingComponentMixin
from disco2.jsktoolbox.raisetool import Raise

if TYPE_CHECKING:
    from disco2.core import App


class _Keys(object, metaclass=ReadOnlyClass):
    """Keys for StatusProcessor internal storage."""

    # Queue keys
    STATUS_CLIENT_QUEUE: str = "__status_client_queue__"
    STATUS_DIALOG_QUEUE: str = "__status_dialog_queue__"

    # StatusMessage keys
    STATUS_MESSAGE: str = "__status_message__"
    STATUS_MESSAGE_TIMEOUT: str = "__status_message_timeout__"


class StatusClientMixin(BData):
    """Mixin class for components that need to send status messages."""

    # #[PUBLIC METHODS]####################################################################
    def attach_status_queue(self, queue: Queue) -> None:
        """Attach a status message queue to the component.

        This queue is used for sending messages from the client to the StatusProcessor (loose coupling).

        ### Arguments:
        * queue: Queue - The queue to which status messages will be sent.
        """
        self._set_data(
            key=_Keys.STATUS_CLIENT_QUEUE,
            value=queue,
            set_default_type=Queue,
        )

    def send_status_message(self, message: str, timeout: int = 10) -> None:
        """Send a status message to the StatusProcessor.

        ### Arguments:
        * message: str - The status message content.
        * timeout: int - Duration in seconds for which the message should be displayed (default: 10 seconds).
        """
        status_message = StatusMessage(message=message, timeout=timeout)
        self.__status_client_queue.put(status_message)

    # #[PRIVATE PROPERTIES]################################################################
    @property
    def __status_client_queue(self) -> Queue:
        """Get the client communication queue.

        This queue is used for sending messages from the client to the StatusProcessor (loose coupling).

        ### Returns:
        Queue - The client communication queue.

        ### Raises:
        * RuntimeError: If client queue is not initialized.
        """
        queue: Optional[Queue] = self._get_data(
            key=_Keys.STATUS_CLIENT_QUEUE, default_value=None
        )
        if queue is None:
            raise Raise.error(
                f"Client queue not properly initialized: {type(queue)}",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue


class StatusMessage(BData):
    """Data class for status messages."""

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, message: str, timeout: int = 10) -> None:
        """Initialize the StatusMessage.

        ### Arguments:
        * message: str - The status message content.
        * timeout: int - Duration in seconds for which the message should be displayed (default: 10 seconds).
        """
        # Ensure message is a string and timeout is an integer
        message = message if message else ""
        timeout = timeout if isinstance(timeout, int) else 10

        # Store the message in the data storage using predefined keys
        self._set_data(
            key=_Keys.STATUS_MESSAGE,
            value=message,
            set_default_type=str,
        )
        # Store the timeout with a default value of 10 seconds if not provided
        self._set_data(
            key=_Keys.STATUS_MESSAGE_TIMEOUT,
            value=timeout,
            set_default_type=int,
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def message(self) -> str:
        """Get the status message content.

        ### Returns:
        str - The status message content.
        """
        obj: Optional[str] = self._get_data(key=_Keys.STATUS_MESSAGE, default_value="")
        if obj is None:
            return ""
        return obj

    @property
    def timeout(self) -> int:
        """Get the status message timeout duration.

        ### Returns:
        int - The duration in seconds for which the message should be displayed.
        """
        obj: Optional[int] = self._get_data(
            key=_Keys.STATUS_MESSAGE_TIMEOUT, default_value=10
        )
        if obj is None:
            return 10
        return obj


class StatusProcessor(ThBaseObject, LoggingComponentMixin):
    """Processor for handling status journal events.

    Background worker thread that processes status-related journal events
    from the event queue and performs necessary actions based on the events received.
    """

    _thread: Optional[threading.Thread] = None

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
        self._thread = None
        self._debug = False
        if app.debug:
            self._debug = True

        # Store the event queue in the processor's data storage for access in the worker thread
        self._set_data(
            key=_Keys.STATUS_CLIENT_QUEUE,
            value=Queue(),
            set_default_type=Queue,
        )

        # Note: The actual processing logic will be implemented in the worker thread
        # method, which will be started separately after initialization.
        self._set_data(
            key=_Keys.STATUS_DIALOG_QUEUE,
            value=Queue(),
            set_default_type=Queue,
        )

        # Expose the queues to the app for loose coupling
        app.status_client_queue = self.client_queue
        app.status_dialog_queue = self.dialog_queue

    # #[PUBLIC METHODS]####################################################################
    def start(self) -> None:
        """Start the status processor thread.

        Initializes and starts the background worker thread if it's not already running.
        The thread is named 'StatusProcessorThread' and is not a daemon thread.
        """
        if self._thread and self._thread.is_alive():
            return

        self.logger.message_info = "Starting Status Processor"
        self._thread = threading.Thread(
            target=self._run, name="StatusProcessorThread", daemon=False
        )
        self._thread.start()

    def stop(self) -> None:
        """Stop the status processor thread.

        Signals the worker thread to stop processing and waits for it to join.
        Sets the stop event and blocks until the thread terminates.
        """
        if self._thread and self._thread.is_alive():
            self.logger.message_info = "Stopping Status Processor"
            if self._stop_event:
                self._stop_event.set()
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
        self.dialog_queue.put(message)

    def _run(self) -> None:
        """Worker thread method for processing status events.

        Processes events from the event queue and performs necessary actions
        based on the status-related events received.
        """
        self.logger.message_info = "Status Processor thread started"
        while not self.stopped:
            try:
                message = self.client_queue.get(timeout=0.2)
            except queue.Empty:
                continue
            if isinstance(message, StatusMessage):
                self._process_entry(message)
            else:
                self.logger.message_warning = (
                    f"Received unknown message type: {type(message)}"
                )
        self.logger.message_info = "Status Processor thread stopped"

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def client_queue(self) -> Queue:
        """Get the client communication queue.

        This queue is used for sending messages from the client to the StatusProcessor (loose coupling).

        ### Returns:
        Queue - The client communication queue.

        ### Raises:
        * RuntimeError: If client queue is not initialized.
        """
        queue: Optional[Queue] = self._get_data(
            key=_Keys.STATUS_CLIENT_QUEUE, default_value=None
        )
        if queue is None:
            raise Raise.error(
                f"Client queue not properly initialized: {type(queue)}",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue

    @property
    def dialog_queue(self) -> Queue:
        """Get the dialog communication queue.

        This queue is used for sending messages from StatusProcessor
        to other components (loose coupling).

        ### Returns:
        Queue - The dialog communication queue.

        ### Raises:
        * RuntimeError: If dialog queue is not initialized.
        """
        queue: Optional[Queue] = self._get_data(
            key=_Keys.STATUS_DIALOG_QUEUE, default_value=None
        )
        if queue is None:
            raise Raise.error(
                f"Dialog queue not properly initialized: {type(queue)}",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue


# #[EOF]#######################################################################
