"""Request-reply primitives for QueueTool.

Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Provide typed replies and explicit timeout behavior.
"""

from queue import Empty, Full, Queue
from inspect import currentframe
from threading import Event
from typing import Generic, Optional, Tuple, TypeVar, cast
from uuid import UUID

from ..attribtool import ReadOnlyClass
from ..basetool import BData
from ..raisetool import Raise
from .errors import HandlerError, RequestTimeoutError

R = TypeVar("R")
ReplyValue = Tuple[bool, R | BaseException]


class ReplyChannel(BData, Generic[R]):
    """Coordinate exactly one reply between a worker and a requester.

    A channel has a one-item internal buffer. A worker publishes either a
    successful value with ``reply`` or the original handler exception with
    ``fail``. The requester consumes that result through ``wait``. The
    optional correlation identifier allows the channel to be associated with
    its request envelope.
    """

    # #[CONSTANTS]##############################################################
    class __Keys(object, metaclass=ReadOnlyClass):
        """Immutable keys for reply channel state."""

        # #[CONSTANTS]##########################################################
        CANCELLED: str = "__cancelled__"
        CORRELATION_ID: str = "__correlation_id__"
        QUEUE: str = "__queue__"

    # #[CONSTRUCTOR]############################################################
    def __init__(self, correlation_id: UUID | None = None) -> None:
        """Initialise an empty reply channel.

        ### Arguments:
        * correlation_id: UUID | None - Request correlation identifier.
        """
        self._set_data(
            key=self.__Keys.CORRELATION_ID,
            value=correlation_id,
            set_default_type=Optional[UUID],
        )
        self._set_data(
            key=self.__Keys.CANCELLED,
            value=Event(),
            set_default_type=Event,
        )
        self._set_data(
            key=self.__Keys.QUEUE,
            value=Queue(maxsize=1),
            set_default_type=Queue,
        )

    # #[PROTECTED PROPERTIES]###################################################
    @property
    def _correlation_id(self) -> Optional[UUID]:
        """Return the stored request correlation identifier.

        ### Returns:
        UUID | None - Identifier associated with the request, if available.
        """
        return self._get_data(key=self.__Keys.CORRELATION_ID)

    @property
    def _cancelled(self) -> Event:
        """Return the event set after request cancellation.

        ### Returns:
        Event - Cancellation event for this reply channel.

        ### Raises:
        * ValueError: If the cancellation event was not initialized.
        """
        cancelled: Optional[Event] = self._get_data(key=self.__Keys.CANCELLED)
        if cancelled is None:
            raise Raise.error(
                "Reply cancellation event is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return cancelled

    @property
    def _queue(self) -> Queue[ReplyValue]:
        """Return the internal one-item reply queue.

        ### Returns:
        Queue[ReplyValue] - Internal reply storage.

        ### Raises:
        * ValueError: If internal state was not initialized.
        """
        queue: Optional[Queue[ReplyValue]] = self._get_data(  # noqa: E501
            key=self.__Keys.QUEUE
        )
        if queue is None:
            raise Raise.error(
                "Reply queue is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return queue

    # #[PUBLIC PROPERTIES]######################################################
    @property
    def cancelled(self) -> bool:
        """Return whether the requester has cancelled this channel.

        ### Returns:
        bool - ``True`` after a timeout or explicit cancellation.
        """
        return self._cancelled.is_set()

    @property
    def correlation_id(self) -> UUID | None:
        """Return the request correlation identifier.

        ### Returns:
        UUID | None - Identifier shared with the request envelope.
        """
        return self._correlation_id

    # #[PUBLIC METHODS]#########################################################
    def cancel(self) -> None:
        """Cancel the channel and reject replies published afterwards.

        ### Returns:
        None - The cancellation state is set idempotently.
        """
        self._cancelled.set()

    def fail(self, error: BaseException) -> None:
        """Publish a handler failure to the waiting requester.

        ### Arguments:
        * error: BaseException - Failure raised by the request handler.
        """
        self._publish(False, error)

    def reply(self, value: R) -> None:
        """Publish a successful response to the requester.

        ### Arguments:
        * value: R - Response value.
        """
        self._publish(True, value)

    def wait(self, timeout: float | None = None) -> R:
        """Wait for and return the single response.

        The original handler exception is chained to ``HandlerError`` when the
        worker reports failure. A timeout is translated to
        ``RequestTimeoutError``.

        ### Arguments:
        * timeout: float | None - Maximum wait in seconds.

        ### Raises:
        * RequestTimeoutError: When no response arrives before timeout.
        * HandlerError: When the handler reports a failure.
        """
        if self.cancelled:
            raise Raise.error(
                "Request timed out",
                RequestTimeoutError,
                self._c_name,
                currentframe(),
            )
        try:
            success, result = self._queue.get(timeout=timeout)
        except Empty as error:
            self.cancel()
            raise Raise.error(
                "Request timed out",
                RequestTimeoutError,
                self._c_name,
                currentframe(),
            ) from error
        if not success:
            failure = cast(
                HandlerError,
                Raise.error(
                    "Request handler failed",
                    HandlerError,
                    self._c_name,
                    currentframe(),
                ),
            )
            failure.original_error = result
            raise failure from result
        if isinstance(result, BaseException):
            raise Raise.error(
                "Request handler returned an invalid reply",
                HandlerError,
                self._c_name,
                currentframe(),
            )
        return result

    # #[PRIVATE METHODS]########################################################
    def _publish(self, success: bool, value: R | BaseException) -> None:
        """Publish a response once without blocking a worker.

        ### Arguments:
        * success: bool - Whether the value is a successful reply.
        * value: R | BaseException - Reply value or handler failure.
        """
        if self.cancelled:
            return
        try:
            self._queue.put_nowait((success, value))
        except Full:
            return


# #[EOF]########################################################################
