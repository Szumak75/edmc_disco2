"""Periodic execution primitives for QueueTool.

Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Provide cancellable monotonic-clock polling loops.
"""

from enum import Enum
from inspect import currentframe
from threading import Event, Thread
from time import monotonic
from typing import Callable, Optional

from ..attribtool import ReadOnlyClass
from ..basetool import ThBaseObject
from ..raisetool import Raise
from .control import CancellationToken
from .lifecycle import LifecycleState


class PeriodicMode(str, Enum):
    """Select how the interval is measured."""

    # #[CONSTANTS]##############################################################
    FIXED_DELAY = "fixed_delay"
    FIXED_RATE = "fixed_rate"


class PeriodicExceptionPolicy(str, Enum):
    """Select whether a callback failure stops the loop."""

    # #[CONSTANTS]##############################################################
    CONTINUE = "continue"
    STOP = "stop"


class PeriodicTask(ThBaseObject, Thread):
    """Run a callback periodically on a dedicated thread."""

    # #[CONSTANTS]##############################################################
    class __Keys(object, metaclass=ReadOnlyClass):
        """Immutable keys for periodic task state."""

        CALLBACK: str = "__callback__"
        COMPLETED: str = "__completed__"
        ERROR_SINK: str = "__error_sink__"
        EXCEPTION_POLICY: str = "__exception_policy__"
        INITIAL_DELAY: str = "__initial_delay__"
        INTERVAL: str = "__interval__"
        MODE: str = "__mode__"
        TOKEN: str = "__token__"

    # #[CONSTRUCTOR]############################################################
    def __init__(
        self,
        callback: Callable[[], None],
        interval: float,
        mode: PeriodicMode = PeriodicMode.FIXED_DELAY,
        initial_delay: float = 0.0,
        exception_policy: PeriodicExceptionPolicy = PeriodicExceptionPolicy.STOP,
        error_sink: Callable[[BaseException], None] | None = None,
        cancellation_token: CancellationToken | None = None,
    ) -> None:
        """Initialise a periodic callback task.

        ### Arguments:
        * callback: Callable[[], None] - Work executed on each iteration.
        * interval: float - Positive interval between iterations.
        * mode: PeriodicMode - Fixed-delay or fixed-rate scheduling.
        * initial_delay: float - Delay before the first callback.
        * exception_policy: PeriodicExceptionPolicy - Failure handling policy.
        * error_sink: Callable[[BaseException], None] | None - Optional
          callback receiving callback failures.
        * cancellation_token: CancellationToken | None - Optional external
          cancellation signal.

        ### Raises:
        * ValueError: If interval or initial_delay is invalid.
        * TypeError: If callback or cancellation_token is invalid.
        """
        Thread.__init__(self)
        if not callable(callback):
            raise Raise.error(
                "callback must be callable",
                TypeError,
                self._c_name,
                currentframe(),
            )
        if interval <= 0:
            raise Raise.error(
                "interval must be greater than zero",
                ValueError,
                self._c_name,
                currentframe(),
            )
        if initial_delay < 0:
            raise Raise.error(
                "initial_delay must not be negative",
                ValueError,
                self._c_name,
                currentframe(),
            )
        if cancellation_token is not None and not isinstance(
            cancellation_token, CancellationToken
        ):
            raise Raise.error(
                "cancellation_token must be a CancellationToken",
                TypeError,
                self._c_name,
                currentframe(),
            )
        self._set_data(
            key=self.__Keys.CALLBACK,
            value=callback,
            set_default_type=None,
        )
        self._set_data(
            key=self.__Keys.COMPLETED,
            value=Event(),
            set_default_type=Event,
        )
        self._set_data(
            key=self.__Keys.ERROR_SINK,
            value=error_sink,
            set_default_type=None,
        )
        self._set_data(
            key=self.__Keys.EXCEPTION_POLICY,
            value=exception_policy,
            set_default_type=PeriodicExceptionPolicy,
        )
        self._set_data(
            key=self.__Keys.INTERVAL,
            value=interval,
            set_default_type=float,
        )
        self._set_data(
            key=self.__Keys.INITIAL_DELAY,
            value=initial_delay,
            set_default_type=float,
        )
        self._set_data(
            key=self.__Keys.MODE,
            value=mode,
            set_default_type=PeriodicMode,
        )
        self._set_data(
            key=self.__Keys.TOKEN,
            value=cancellation_token or CancellationToken(),
            set_default_type=CancellationToken,
        )

    # #[PROTECTED PROPERTIES]###################################################
    @property
    def _callback(self) -> Callable[[], None]:
        """Return the periodic callback."""
        callback: Optional[Callable[[], None]] = self._get_data(
            key=self.__Keys.CALLBACK
        )
        if callback is None:
            raise Raise.error(
                "Periodic callback is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return callback

    @property
    def _completed(self) -> Event:
        """Return the completion event."""
        completed: Optional[Event] = self._get_data(key=self.__Keys.COMPLETED)
        if completed is None:
            raise Raise.error(
                "Periodic completion event is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return completed

    @property
    def _error_sink(self) -> Callable[[BaseException], None] | None:
        """Return the optional callback failure sink."""
        return self._get_data(key=self.__Keys.ERROR_SINK)

    @property
    def _exception_policy(self) -> PeriodicExceptionPolicy:
        """Return the callback exception policy."""
        policy: Optional[PeriodicExceptionPolicy] = self._get_data(
            key=self.__Keys.EXCEPTION_POLICY
        )
        if policy is None:
            raise Raise.error(
                "Periodic exception policy is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return policy

    @property
    def _initial_delay(self) -> float:
        """Return the configured initial delay."""
        initial_delay: Optional[float] = self._get_data(key=self.__Keys.INITIAL_DELAY)
        if initial_delay is None:
            raise Raise.error(
                "Periodic initial delay is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return initial_delay

    @property
    def _interval(self) -> float:
        """Return the configured interval."""
        interval: Optional[float] = self._get_data(key=self.__Keys.INTERVAL)
        if interval is None:
            raise Raise.error(
                "Periodic interval is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return interval

    @property
    def _mode(self) -> PeriodicMode:
        """Return the configured scheduling mode."""
        mode: Optional[PeriodicMode] = self._get_data(key=self.__Keys.MODE)
        if mode is None:
            raise Raise.error(
                "Periodic mode is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return mode

    @property
    def _token(self) -> CancellationToken:
        """Return the task cancellation token."""
        token: Optional[CancellationToken] = self._get_data(key=self.__Keys.TOKEN)
        if token is None:
            raise Raise.error(
                "Periodic cancellation token is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return token

    # #[PUBLIC PROPERTIES]######################################################
    @property
    def state(self) -> LifecycleState:
        """Return the task lifecycle state.

        ### Returns:
        LifecycleState - Current task state.
        """
        if self.ident is None:
            return LifecycleState.CREATED
        if self.is_alive():
            return LifecycleState.RUNNING
        return LifecycleState.STOPPED

    # #[PUBLIC METHODS]#########################################################
    def request_stop(self) -> None:
        """Request cancellation of the periodic loop."""
        self._token.cancel("periodic task stopped")

    def run(self) -> None:
        """Execute the callback according to the configured schedule."""
        try:
            if self._token.wait(self._initial_delay):
                return
            next_run = monotonic()
            while not self._token.cancelled:
                try:
                    self._callback()
                except Exception as error:
                    if self._error_sink is not None:
                        self._error_sink(error)
                    if self._exception_policy is PeriodicExceptionPolicy.STOP:
                        self._token.cancel("callback failure")
                        return
                if self._mode is PeriodicMode.FIXED_DELAY:
                    if self._token.wait(self._interval):
                        return
                else:
                    next_run += self._interval
                    delay = max(0.0, next_run - monotonic())
                    if self._token.wait(delay):
                        return
        finally:
            self._completed.set()

    def wait_completed(self, timeout: float | None = None) -> bool:
        """Wait until the periodic loop exits.

        ### Arguments:
        * timeout: float | None - Maximum wait in seconds.

        ### Returns:
        bool - ``True`` when the loop has completed.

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
        return self._completed.wait(timeout)


# #[EOF]########################################################################
