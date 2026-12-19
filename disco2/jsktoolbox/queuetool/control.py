"""Reusable cancellation and deadline primitives.

Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Provide monotonic-clock coordination helpers for interruptible work.
"""

from inspect import currentframe
from threading import Event, Lock
from time import monotonic
from typing import Optional

from ..attribtool import ReadOnlyClass
from ..basetool import BData
from ..raisetool import Raise


class CancellationToken(BData):
    """Represent a thread-safe, idempotent cancellation signal."""

    # #[CONSTANTS]##############################################################
    class __Keys(object, metaclass=ReadOnlyClass):
        """Immutable keys for cancellation state."""

        # #[CONSTANTS]##########################################################
        EVENT: str = "__event__"
        LOCK: str = "__lock__"
        REASON: str = "__reason__"

    # #[CONSTRUCTOR]############################################################
    def __init__(self) -> None:
        """Initialise an unset cancellation token."""
        self._set_data(
            key=self.__Keys.EVENT,
            value=Event(),
            set_default_type=Event,
        )
        self._set_data(
            key=self.__Keys.LOCK,
            value=Lock(),
            set_default_type=None,
        )
        self._set_data(
            key=self.__Keys.REASON,
            value=None,
            set_default_type=Optional[str],
        )

    # #[PROTECTED PROPERTIES]###################################################
    @property
    def _event(self) -> Event:
        """Return the internal cancellation event.

        ### Returns:
        Event - Event used to publish and wait for cancellation.

        ### Raises:
        * ValueError: If the event was not initialized.
        """
        event: Optional[Event] = self._get_data(key=self.__Keys.EVENT)
        if event is None:
            raise Raise.error(
                "Cancellation event is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return event

    @property
    def _lock(self) -> Lock:
        """Return the lock protecting cancellation state.

        ### Returns:
        Lock - Lock used to preserve the first cancellation reason.

        ### Raises:
        * ValueError: If the lock was not initialized.
        """
        lock: Optional[Lock] = self._get_data(key=self.__Keys.LOCK)
        if lock is None:
            raise Raise.error(
                "Cancellation lock is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return lock

    # #[PUBLIC PROPERTIES]######################################################
    @property
    def cancelled(self) -> bool:
        """Return whether cancellation has been requested.

        ### Returns:
        bool - ``True`` after the first successful cancellation request.
        """
        return self._event.is_set()

    @property
    def reason(self) -> str | None:
        """Return the first cancellation reason.

        ### Returns:
        str | None - Reason supplied to ``cancel``, if one was supplied.
        """
        with self._lock:
            return self._get_data(key=self.__Keys.REASON)

    # #[PUBLIC METHODS]#########################################################
    def cancel(self, reason: str | None = None) -> None:
        """Request cancellation without replacing an earlier reason.

        ### Arguments:
        * reason: str | None - Optional explanation for the cancellation.
        """
        with self._lock:
            if not self._event.is_set():
                self._set_data(key=self.__Keys.REASON, value=reason)
                self._event.set()

    def wait(self, timeout: float | None = None) -> bool:
        """Wait until cancellation is requested or the timeout expires.

        ### Arguments:
        * timeout: float | None - Maximum wait in seconds.

        ### Returns:
        bool - ``True`` if cancelled, otherwise ``False``.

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
        return self._event.wait(timeout)


class Deadline(BData):
    """Represent an optional absolute deadline based on ``monotonic``."""

    # #[CONSTANTS]##############################################################
    class __Keys(object, metaclass=ReadOnlyClass):
        """Immutable keys for deadline state."""

        # #[CONSTANTS]##########################################################
        TIMESTAMP: str = "__timestamp__"

    # #[CONSTRUCTOR]############################################################
    def __init__(self, timeout: float | None = None) -> None:
        """Create a deadline relative to the current monotonic clock.

        ### Arguments:
        * timeout: float | None - Duration in seconds; ``None`` means no
          deadline.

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
        timestamp = None if timeout is None else monotonic() + timeout
        self._set_data(
            key=self.__Keys.TIMESTAMP,
            value=timestamp,
            set_default_type=Optional[float],
        )

    # #[PUBLIC PROPERTIES]######################################################
    @property
    def expired(self) -> bool:
        """Return whether the deadline has elapsed.

        ### Returns:
        bool - ``True`` only for a finite elapsed deadline.
        """
        remaining = self.remaining
        return remaining is not None and remaining <= 0

    @property
    def remaining(self) -> float | None:
        """Return the non-negative time remaining.

        ### Returns:
        float | None - Remaining seconds, or ``None`` without a deadline.
        """
        timestamp: Optional[float] = self._get_data(key=self.__Keys.TIMESTAMP)
        if timestamp is None:
            return None
        return max(0.0, timestamp - monotonic())

    # #[PUBLIC METHODS]#########################################################
    def timeout(self, maximum: float | None = None) -> float | None:
        """Return a wait timeout constrained by this deadline.

        ### Arguments:
        * maximum: float | None - Optional caller-specific upper bound.

        ### Returns:
        float | None - The smaller remaining duration, or ``None`` when both
          limits are unbounded.

        ### Raises:
        * ValueError: If maximum is negative.
        """
        if maximum is not None and maximum < 0:
            raise Raise.error(
                "maximum must not be negative",
                ValueError,
                self._c_name,
                currentframe(),
            )
        remaining = self.remaining
        if remaining is None:
            return maximum
        if maximum is None:
            return remaining
        return min(remaining, maximum)


# #[EOF]########################################################################
