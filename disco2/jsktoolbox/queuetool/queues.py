"""Thread-safe message queues for QueueTool.

Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Wrap the standard-library queue with explicit close semantics.
"""

from queue import Empty, Full, Queue
from inspect import currentframe
from threading import Event, Lock
from time import monotonic, sleep
from typing import Generic, Optional, TypeVar

from ..attribtool import ReadOnlyClass
from ..basetool import BData
from ..raisetool import Raise
from .errors import QueueClosedError, QueueFullError

T = TypeVar("T")


class MessageQueue(BData, Generic[T]):
    """Provide a typed FIFO queue with explicit close and capacity semantics.

    The implementation wraps ``queue.Queue`` and adds a lifecycle flag. A
    closed queue rejects future ``put`` calls, while already accepted items
    remain available to ``get`` until they are drained. A zero ``maxsize``
    creates an unbounded queue; a positive value enables bounded behavior.
    """

    # #[CONSTANTS]##############################################################
    class __Keys(object, metaclass=ReadOnlyClass):
        """Immutable keys for internal queue state."""

        # #[CONSTANTS]##########################################################
        CLOSED: str = "__closed__"
        CLOSED_COMPLETE: str = "__closed_complete__"
        LOCK: str = "__lock__"
        QUEUE: str = "__queue__"

    # #[CONSTRUCTOR]############################################################
    def __init__(self, maxsize: int = 0) -> None:
        """Initialise a queue.

        ### Arguments:
        * maxsize: int - Maximum number of pending items; zero means unbounded.
        """
        if maxsize < 0:
            raise Raise.error(
                "maxsize must not be negative",
                ValueError,
                self.__class__.__name__,
                currentframe(),
            )
        self._set_data(
            key=self.__Keys.QUEUE,
            value=Queue(maxsize=maxsize),
            set_default_type=Queue,
        )
        self._set_data(
            key=self.__Keys.CLOSED,
            value=False,
            set_default_type=bool,
        )
        self._set_data(
            key=self.__Keys.CLOSED_COMPLETE,
            value=Event(),
            set_default_type=Event,
        )
        self._set_data(
            key=self.__Keys.LOCK,
            value=Lock(),
            set_default_type=None,
        )

    # #[PROTECTED PROPERTIES]###################################################
    @property
    def _closed_complete(self) -> Event:
        """Return the event set after a closed queue is fully drained.

        ### Returns:
        Event - Queue closure completion event.

        ### Raises:
        * ValueError: If the event was not initialized.
        """
        closed_complete: Optional[Event] = self._get_data(
            key=self.__Keys.CLOSED_COMPLETE
        )
        if closed_complete is None:
            raise Raise.error(
                "Queue completion event is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return closed_complete

    @property
    def _queue(self) -> Queue[T]:
        """Return the standard-library queue used for item storage.

        ### Returns:
        Queue[T] - Internal FIFO storage.

        ### Raises:
        * ValueError: If internal state was not initialized.
        """
        queue: Optional[Queue[T]] = self._get_data(key=self.__Keys.QUEUE)
        if queue is None:
            raise Raise.error(
                "Queue storage is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return queue

    @property
    def _state_lock(self) -> Lock:
        """Return the lock protecting queue lifecycle state.

        ### Returns:
        Lock - Lock used to coordinate close and put operations.

        ### Raises:
        * ValueError: If internal state was not initialized.
        """
        state_lock: Optional[Lock] = self._get_data(key=self.__Keys.LOCK)
        if state_lock is None:
            raise Raise.error(
                "Queue state lock is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return state_lock

    # #[PUBLIC PROPERTIES]######################################################
    @property
    def closed(self) -> bool:
        """Return whether this queue rejects new items.

        ### Returns:
        bool - ``True`` after ``close`` has been called; otherwise ``False``.
        """
        with self._state_lock:
            return bool(self._get_data(key=self.__Keys.CLOSED))

    # #[PUBLIC METHODS]#########################################################
    def close(self) -> None:
        """Close the queue for new items while preserving pending items.

        Closing is idempotent. Items already accepted remain available and
        must still be completed with ``task_done`` before ``join`` returns.
        """
        with self._state_lock:
            self._set_data(key=self.__Keys.CLOSED, value=True)
            if self._queue.unfinished_tasks == 0:
                self._closed_complete.set()

    def wait_closed(self, timeout: float | None = None) -> bool:
        """Wait until the queue is closed and all accepted items are done.

        ### Arguments:
        * timeout: float | None - Maximum wait in seconds.

        ### Returns:
        bool - ``True`` when the queue is closed and drained.

        ### Raises:
        * ValueError: If timeout is negative.
        """
        if timeout is not None and timeout < 0:
            raise Raise.error(
                "timeout must not be negative",
                ValueError,
                self._c_name,
                currentframe(),
            )
        if not self.closed:
            return False
        return self._closed_complete.wait(timeout)

    def get(self, timeout: float | None = None) -> T:
        """Remove and return the next FIFO item.

        An empty open queue follows the standard-library queue behavior. Once
        the queue is closed and no item remains, the method translates the
        empty condition into ``QueueClosedError``.

        ### Arguments:
        * timeout: float | None - Maximum wait in seconds.

        ### Raises:
        * QueueClosedError: When closed and no pending item remains.
        """
        if timeout is not None and timeout < 0:
            raise Raise.error(
                "timeout must not be negative",
                ValueError,
                self._c_name,
                currentframe(),
            )
        deadline: Optional[float] = None if timeout is None else monotonic() + timeout
        while True:
            try:
                return self._queue.get_nowait()
            except Empty as error:
                if self.closed:
                    raise Raise.error(
                        "Queue is closed",
                        QueueClosedError,
                        self._c_name,
                        currentframe(),
                    ) from error
                if timeout == 0:
                    raise
                if deadline is not None:
                    remaining = deadline - monotonic()
                    if remaining <= 0:
                        raise
                    sleep(min(remaining, 0.05))
                else:
                    sleep(0.05)

    def join(self) -> None:
        """Wait until every accepted item has been marked done.

        The method delegates to the standard-library unfinished-task counter.
        Each successful ``get`` must be paired with exactly one
        ``task_done`` call.
        """
        self._queue.join()

    def put(self, item: T, timeout: float | None = None) -> None:
        """Append an item unless the queue is closed or remains full.

        The method checks closure while waiting for capacity so a blocked
        producer can be released by ``close``. A ``None`` timeout waits until
        capacity becomes available or the queue closes.

        ### Arguments:
        * item: T - Item to append.
        * timeout: float | None - Maximum wait in seconds.

        ### Raises:
        * QueueClosedError: When the queue is closed.
        * QueueFullError: When the queue reaches its capacity.
        """
        if timeout is not None and timeout < 0:
            raise Raise.error(
                "timeout must not be negative",
                ValueError,
                self._c_name,
                currentframe(),
            )
        deadline: Optional[float] = None if timeout is None else monotonic() + timeout
        while True:
            with self._state_lock:
                if self._get_data(key=self.__Keys.CLOSED):
                    raise Raise.error(
                        "Queue is closed",
                        QueueClosedError,
                        self._c_name,
                        currentframe(),
                    )
                try:
                    self._queue.put_nowait(item)
                    return
                except Full as error:
                    full_error = error

            if timeout == 0:
                raise Raise.error(
                    "Queue is full",
                    QueueFullError,
                    self._c_name,
                    currentframe(),
                ) from full_error
            if deadline is not None:
                remaining = deadline - monotonic()
                if remaining <= 0:
                    raise Raise.error(
                        "Queue is full",
                        QueueFullError,
                        self._c_name,
                        currentframe(),
                    ) from full_error
                sleep(min(remaining, 0.05))
            else:
                sleep(0.05)

    def task_done(self) -> None:
        """Mark one item returned by ``get`` as processed.

        ### Raises:
        * ValueError: If called more times than successful ``get`` calls.
        """
        self._queue.task_done()
        if self.closed and self._queue.unfinished_tasks == 0:
            self._closed_complete.set()


ThreadMessageQueue = MessageQueue


# #[EOF]########################################################################
