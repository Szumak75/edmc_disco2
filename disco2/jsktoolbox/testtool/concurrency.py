"""Deterministic helpers for testing concurrent components.

Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Provide bounded waits, controlled barriers and captured thread
failures for development tests.
"""

from inspect import currentframe
from threading import Barrier, BrokenBarrierError, Event, Thread
from time import monotonic, sleep
from typing import Callable, Optional

from ..attribtool import ReadOnlyClass
from ..basetool import BData, ThBaseObject
from ..raisetool import Raise


def wait_until(
    predicate: Callable[[], bool],
    timeout: float = 1.0,
    interval: float = 0.01,
    description: str = "condition",
) -> None:
    """Wait until a predicate succeeds or raise a diagnostic timeout.

    ### Arguments:
    * predicate: Callable[[], bool] - Condition checked repeatedly.
    * timeout: float - Maximum wait in seconds.
    * interval: float - Delay between checks in seconds.
    * description: str - Human-readable condition description.

    ### Raises:
    * TimeoutError: If the predicate does not succeed before timeout.
    * ValueError: If timeout or interval is invalid.
    """
    if timeout < 0:
        raise Raise.error(
            "timeout must not be negative",
            ValueError,
            "wait_until",
            currentframe(),
        )
    if interval <= 0:
        raise Raise.error(
            "interval must be greater than zero",
            ValueError,
            "wait_until",
            currentframe(),
        )
    deadline = monotonic() + timeout
    while not predicate():
        remaining = deadline - monotonic()
        if remaining <= 0:
            raise Raise.error(
                f"Timed out waiting for {description}",
                TimeoutError,
                "wait_until",
                currentframe(),
            )
        sleep(min(interval, remaining))


class ControlledBarrier(BData):
    """Wrap a barrier with explicit arrival and release operations."""

    # #[CONSTANTS]##############################################################
    class __Keys(object, metaclass=ReadOnlyClass):
        """Immutable keys for barrier state."""

        BARRIER: str = "__barrier__"

    # #[CONSTRUCTOR]############################################################
    def __init__(self, parties: int) -> None:
        """Initialise a reusable test barrier.

        ### Arguments:
        * parties: int - Number of arrivals required for release.

        ### Raises:
        * ValueError: If parties is less than two.
        """
        if parties < 2:
            raise Raise.error(
                "parties must be at least two",
                ValueError,
                self._c_name,
                currentframe(),
            )
        self._set_data(
            key=self.__Keys.BARRIER,
            value=Barrier(parties),
            set_default_type=Barrier,
        )

    # #[PROTECTED PROPERTIES]###################################################
    @property
    def _barrier(self) -> Barrier:
        """Return the wrapped synchronization barrier."""
        barrier: Optional[Barrier] = self._get_data(key=self.__Keys.BARRIER)
        if barrier is None:
            raise Raise.error(
                "Controlled barrier is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return barrier

    # #[PUBLIC METHODS]#########################################################
    def arrive_and_wait(self, timeout: float | None = None) -> bool:
        """Arrive at the barrier and wait for all other parties.

        ### Arguments:
        * timeout: float | None - Maximum wait in seconds.

        ### Returns:
        bool - ``True`` for the party releasing the barrier.

        ### Raises:
        * TimeoutError: If the barrier cannot be released in time.
        """
        try:
            return self._barrier.wait(timeout) == 0
        except BrokenBarrierError as error:
            raise Raise.error(
                "Controlled barrier was broken",
                TimeoutError,
                self._c_name,
                currentframe(),
            ) from error

    def reset(self) -> None:
        """Reset the barrier for another test phase."""
        self._barrier.reset()


class CapturedThread(ThBaseObject, Thread):
    """Run a test thread while retaining any uncaught exception."""

    # #[CONSTANTS]##############################################################
    class __Keys(object, metaclass=ReadOnlyClass):
        """Immutable keys for captured thread state."""

        COMPLETED: str = "__completed__"
        FAILURE: str = "__failure__"
        TARGET: str = "__target__"

    # #[CONSTRUCTOR]############################################################
    def __init__(self, target: Callable[[], None]) -> None:
        """Initialise a thread with captured failure state.

        ### Arguments:
        * target: Callable[[], None] - Test body executed by the thread.
        """
        Thread.__init__(self)
        if not callable(target):
            raise Raise.error(
                "target must be callable",
                TypeError,
                self._c_name,
                currentframe(),
            )
        self._set_data(
            key=self.__Keys.COMPLETED,
            value=Event(),
            set_default_type=Event,
        )
        self._set_data(
            key=self.__Keys.FAILURE,
            value=None,
            set_default_type=None,
        )
        self._set_data(
            key=self.__Keys.TARGET,
            value=target,
            set_default_type=None,
        )

    # #[PROTECTED PROPERTIES]###################################################
    @property
    def _completed(self) -> Event:
        """Return the thread completion event."""
        completed: Optional[Event] = self._get_data(key=self.__Keys.COMPLETED)
        if completed is None:
            raise Raise.error(
                "Captured thread completion event is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return completed

    @property
    def _target_callable(self) -> Callable[[], None]:
        """Return the captured thread target."""
        target: Optional[Callable[[], None]] = self._get_data(key=self.__Keys.TARGET)
        if target is None:
            raise Raise.error(
                "Captured thread target is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return target

    # #[PUBLIC PROPERTIES]######################################################
    @property
    def failure(self) -> BaseException | None:
        """Return the uncaught target exception, if any.

        ### Returns:
        BaseException | None - Captured failure.
        """
        return self._get_data(key=self.__Keys.FAILURE)

    # #[PUBLIC METHODS]#########################################################
    def run(self) -> None:
        """Execute the target and capture ordinary failures."""
        try:
            self._target_callable()
        except BaseException as error:
            self._set_data(key=self.__Keys.FAILURE, value=error)
        finally:
            self._completed.set()

    def wait(self, timeout: float | None = None) -> bool:
        """Wait until the target thread completes.

        ### Arguments:
        * timeout: float | None - Maximum wait in seconds.

        ### Returns:
        bool - ``True`` when the target has completed.
        """
        return self._completed.wait(timeout)


# #[EOF]########################################################################
