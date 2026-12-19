"""QueueTool compatibility adapters for the Disco2 communication layer.

Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Bridge legacy Disco2 message queues to the generic QueueTool
transport without coupling JskToolBox to the Disco2 domain.
"""

from inspect import currentframe
from queue import Empty, Queue
from threading import Event, Thread
from typing import Optional

from disco2.comm.messages import CapiDataMessage, DiscoMessage, StatusMessage
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.queuetool import (
    Envelope,
    MessageQueue,
    MessageWorker,
)
from disco2.jsktoolbox.raisetool import Raise


class DiscoMessageQueue(MessageQueue[DiscoMessage]):
    """QueueTool queue with a small legacy-compatible inspection API."""

    # #[PUBLIC METHODS]#########################################################
    def empty(self) -> bool:
        """Return whether the queue currently contains no messages."""
        return self.qsize() == 0

    def get_nowait(self) -> DiscoMessage:
        """Return one message without waiting."""
        return self.get(timeout=0)

    def qsize(self) -> int:
        """Return the approximate number of pending messages."""
        return self._queue.qsize()


class DiscoMessageQueueBridge(Thread):
    """Forward legacy queue items into a QueueTool message queue.

    The bridge drains items already accepted by the legacy queue after stop is
    requested. This preserves the existing best-effort shutdown behavior while
    allowing the QueueTool worker to drain its own transport queue.
    """

    # #[CONSTRUCTOR]############################################################
    def __init__(
        self,
        source_queue: Queue[DiscoMessage] | MessageQueue[DiscoMessage],
        target_queue: MessageQueue[Envelope[DiscoMessage, object]],
    ) -> None:
        """Initialize a legacy-to-QueueTool bridge.

        ### Arguments:
        * source_queue: Queue[DiscoMessage] - Legacy producer-facing queue.
        * target_queue: MessageQueue[Envelope[DiscoMessage, object]] -
          QueueTool queue consumed by the migrated worker.
        """
        super().__init__(name="DiscoMessageQueueBridge", daemon=False)
        self._source_queue = source_queue
        self._target_queue = target_queue
        self._stop_event = Event()

    # #[PUBLIC METHODS]#########################################################
    def request_stop(self) -> None:
        """Request bridge shutdown after accepted source items are forwarded."""
        self._stop_event.set()

    def run(self) -> None:
        """Forward queued messages until stop and source drain complete."""
        while True:
            try:
                message = self._source_queue.get(timeout=0.05)
            except Empty:
                if self._stop_event.is_set():
                    break
                continue
            try:
                self._target_queue.put(Envelope(message))
            finally:
                self._source_queue.task_done()


class StatusMessageWorker(MessageWorker[StatusMessage]):
    """Adapt QueueTool worker handling to the legacy status processor."""

    # #[CONSTANTS]##############################################################
    class __Keys(object, metaclass=ReadOnlyClass):
        """Immutable keys for worker state."""

        PROCESSOR: str = "__processor__"

    # #[CONSTRUCTOR]############################################################
    def __init__(
        self,
        queue: MessageQueue[Envelope[StatusMessage, object]],
        processor: object,
    ) -> None:
        """Initialize the status message worker.

        ### Arguments:
        * queue: MessageQueue[Envelope[StatusMessage, object]] -
          QueueTool input queue.
        * processor: object - Owner exposing ``_process_entry``.
        """
        super().__init__(
            queue=queue,
            message_type=StatusMessage,
        )
        self._set_data(
            key=self.__Keys.PROCESSOR,
            value=processor,
            set_default_type=None,
        )

    # #[PUBLIC METHODS]#########################################################
    def handle(self, message: StatusMessage) -> object:
        """Process one wrapped status message.

        ### Arguments:
        * message: StatusMessage - Status message to process.

        ### Returns:
        None - The legacy processor does not produce a reply.
        """
        processor: Optional[object] = self._get_data(key=self.__Keys.PROCESSOR)
        if processor is None:
            raise Raise.error(
                "Status processor owner is not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        processor._process_entry(message)  # type: ignore[attr-defined]
        return None


class CapiDataMessageWorker(MessageWorker[CapiDataMessage]):
    """Adapt QueueTool worker handling to the CAPI diagnostic processor."""

    # #[CONSTANTS]##############################################################
    class __Keys(object, metaclass=ReadOnlyClass):
        """Immutable keys for worker state."""

        PROCESSOR: str = "__processor__"

    # #[CONSTRUCTOR]############################################################
    def __init__(
        self,
        queue: MessageQueue[Envelope[CapiDataMessage, object]],
        processor: object,
    ) -> None:
        """Initialize the CAPI diagnostic message worker.

        ### Arguments:
        * queue: MessageQueue[Envelope[CapiDataMessage, object]] -
          QueueTool input queue.
        * processor: object - Owner exposing ``_process_entry``.
        """
        super().__init__(
            queue=queue,
            message_type=CapiDataMessage,
        )
        self._set_data(
            key=self.__Keys.PROCESSOR,
            value=processor,
            set_default_type=None,
        )

    # #[PUBLIC METHODS]#########################################################
    def handle(self, message: CapiDataMessage) -> object:
        """Process one wrapped CAPI data message.

        ### Arguments:
        * message: CapiDataMessage - CAPI data message to process.

        ### Returns:
        None - The legacy processor does not produce a reply.

        ### Raises:
        * TypeError: If the wrapped message is not a CAPI data message.
        """
        processor: Optional[object] = self._get_data(key=self.__Keys.PROCESSOR)
        if processor is None:
            raise Raise.error(
                "CAPI diagnostic processor owner is not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        processor._process_entry(message)  # type: ignore[attr-defined]
        return None


class DiscoMessageWorker(MessageWorker[DiscoMessage]):
    """Dispatch one typed legacy message to a processor method."""

    # #[CONSTANTS]##############################################################
    class __Keys(object, metaclass=ReadOnlyClass):
        """Immutable keys for worker state."""

        EXPECTED_MESSAGE_TYPE: str = "__expected_message_type__"
        PROCESSOR: str = "__processor__"

    # #[CONSTRUCTOR]############################################################
    def __init__(
        self,
        queue: MessageQueue[Envelope[DiscoMessage, object]],
        processor: object,
        message_type: type[DiscoMessage] | tuple[type[DiscoMessage], ...],
    ) -> None:
        """Initialize a typed legacy message worker.

        ### Arguments:
        * queue: MessageQueue[Envelope[DiscoMessage, object]] -
          QueueTool input queue.
        * processor: object - Owner exposing ``process_message``.
        * message_type: type[DiscoMessage] | tuple[type[DiscoMessage], ...] -
          Accepted legacy message type or types.
        """
        super().__init__(
            queue=queue,
            message_type=message_type,
        )
        if not self._valid_message_type(message_type):
            raise Raise.error(
                "Legacy worker message_type must contain only class objects",
                TypeError,
                self._c_name,
                currentframe(),
            )
        self._set_data(
            key=self.__Keys.EXPECTED_MESSAGE_TYPE,
            value=message_type,
            set_default_type=None,
        )
        self._set_data(
            key=self.__Keys.PROCESSOR,
            value=processor,
            set_default_type=None,
        )

    # #[PUBLIC METHODS]#########################################################
    def handle(self, message: DiscoMessage) -> object:
        """Dispatch one typed legacy message to its processor.

        ### Arguments:
        * message: DiscoMessage - Domain message to dispatch.

        ### Returns:
        None - The legacy processor does not produce a reply.

        ### Raises:
        * TypeError: If the wrapped message has an unexpected type.
        """
        expected_type: Optional[type[DiscoMessage] | tuple[type[DiscoMessage], ...]] = (
            self._get_data(key=self.__Keys.EXPECTED_MESSAGE_TYPE)
        )
        processor: Optional[object] = self._get_data(key=self.__Keys.PROCESSOR)
        if expected_type is None or processor is None:
            raise Raise.error(
                "Legacy message worker is not initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        if not isinstance(message, expected_type):
            raise Raise.error(
                f"Worker requires {self._type_names(expected_type)}",
                TypeError,
                self._c_name,
                currentframe(),
            )
        processor.process_message(message)  # type: ignore[attr-defined]
        return None

    # #[STATIC/CLASS METHODS]###################################################
    @staticmethod
    def _valid_message_type(
        message_type: type[DiscoMessage] | tuple[type[DiscoMessage], ...],
    ) -> bool:
        """Validate a legacy message type declaration.

        ### Arguments:
        * message_type: type[DiscoMessage] | tuple[type[DiscoMessage], ...] -
          Type declaration to validate.

        ### Returns:
        bool - True when the declaration contains only classes.
        """
        if isinstance(message_type, type):
            return True
        return (
            isinstance(message_type, tuple)
            and len(message_type) > 0
            and all(isinstance(item, type) for item in message_type)
        )

    @staticmethod
    def _type_names(
        message_type: type[DiscoMessage] | tuple[type[DiscoMessage], ...],
    ) -> str:
        """Return readable names for a legacy message type declaration."""
        if isinstance(message_type, tuple):
            return ", ".join(item.__name__ for item in message_type)
        return message_type.__name__


# #[EOF]########################################################################
