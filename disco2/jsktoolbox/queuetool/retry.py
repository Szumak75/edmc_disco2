"""Retry and backoff policies.

Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Provide explicit opt-in retry execution for transient failures.
"""

from enum import Enum
from inspect import currentframe
from random import uniform
from time import sleep
from typing import Callable, Generic, Optional, Tuple, TypeVar

from ..attribtool import ReadOnlyClass
from ..basetool import BData
from ..raisetool import Raise
from .control import Deadline

R = TypeVar("R")


class BackoffMode(str, Enum):
    """Select how retry delays grow between attempts."""

    # #[CONSTANTS]##############################################################
    EXPONENTIAL = "exponential"
    FIXED = "fixed"


class RetryPolicy(BData, Generic[R]):
    """Execute an operation under an explicit retry and backoff policy."""

    # #[CONSTANTS]##############################################################
    class __Keys(object, metaclass=ReadOnlyClass):
        """Immutable keys for retry policy state."""

        BACKOFF_MODE: str = "__backoff_mode__"
        BASE_DELAY: str = "__base_delay__"
        JITTER: str = "__jitter__"
        MAX_ATTEMPTS: str = "__max_attempts__"
        MAX_DELAY: str = "__max_delay__"
        ON_EXHAUSTED: str = "__on_exhausted__"
        RETRYABLE: str = "__retryable__"

    # #[CONSTRUCTOR]############################################################
    def __init__(
        self,
        max_attempts: int = 3,
        retryable_exceptions: Tuple[type[Exception], ...] = (Exception,),
        backoff_mode: BackoffMode = BackoffMode.FIXED,
        base_delay: float = 0.0,
        max_delay: float | None = None,
        jitter: float = 0.0,
        on_exhausted: Callable[[BaseException], None] | None = None,
    ) -> None:
        """Initialise a retry policy.

        ### Arguments:
        * max_attempts: int - Total operation attempts, including the first.
        * retryable_exceptions: Tuple[type[Exception], ...] - Exceptions that
          may trigger another attempt.
        * backoff_mode: BackoffMode - Fixed or exponential delay strategy.
        * base_delay: float - Base delay in seconds before retrying.
        * max_delay: float | None - Optional delay ceiling.
        * jitter: float - Random delay proportion from zero to this value.
        * on_exhausted: Callable[[BaseException], None] | None - Callback after
          retries are exhausted or a non-retryable error is encountered.

        ### Raises:
        * ValueError: If a numeric policy value is invalid.
        * TypeError: If retryable exception declarations are invalid.
        """
        if max_attempts < 1:
            raise Raise.error(
                "max_attempts must be at least one",
                ValueError,
                self._c_name,
                currentframe(),
            )
        if not retryable_exceptions or not all(
            isinstance(error_type, type) and issubclass(error_type, Exception)
            for error_type in retryable_exceptions
        ):
            raise Raise.error(
                "retryable_exceptions must contain Exception classes",
                TypeError,
                self._c_name,
                currentframe(),
            )
        if base_delay < 0:
            raise Raise.error(
                "base_delay must not be negative",
                ValueError,
                self._c_name,
                currentframe(),
            )
        if max_delay is not None and max_delay < 0:
            raise Raise.error(
                "max_delay must not be negative",
                ValueError,
                self._c_name,
                currentframe(),
            )
        if max_delay is not None and max_delay < base_delay:
            raise Raise.error(
                "max_delay must not be lower than base_delay",
                ValueError,
                self._c_name,
                currentframe(),
            )
        if jitter < 0:
            raise Raise.error(
                "jitter must not be negative",
                ValueError,
                self._c_name,
                currentframe(),
            )
        self._set_data(
            key=self.__Keys.BACKOFF_MODE,
            value=backoff_mode,
            set_default_type=BackoffMode,
        )
        self._set_data(
            key=self.__Keys.BASE_DELAY,
            value=float(base_delay),
            set_default_type=float,
        )
        self._set_data(
            key=self.__Keys.JITTER,
            value=float(jitter),
            set_default_type=float,
        )
        self._set_data(
            key=self.__Keys.MAX_ATTEMPTS,
            value=max_attempts,
            set_default_type=int,
        )
        self._set_data(
            key=self.__Keys.MAX_DELAY,
            value=None if max_delay is None else float(max_delay),
            set_default_type=Optional[float],
        )
        self._set_data(
            key=self.__Keys.ON_EXHAUSTED,
            value=on_exhausted,
            set_default_type=None,
        )
        self._set_data(
            key=self.__Keys.RETRYABLE,
            value=retryable_exceptions,
            set_default_type=None,
        )

    # #[PROTECTED PROPERTIES]###################################################
    @property
    def _backoff_mode(self) -> BackoffMode:
        """Return the configured backoff mode."""
        mode: Optional[BackoffMode] = self._get_data(key=self.__Keys.BACKOFF_MODE)
        if mode is None:
            raise Raise.error(
                "Retry backoff mode is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return mode

    @property
    def _base_delay(self) -> float:
        """Return the configured base delay."""
        delay: Optional[float] = self._get_data(key=self.__Keys.BASE_DELAY)
        if delay is None:
            raise Raise.error(
                "Retry base delay is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return delay

    @property
    def _jitter(self) -> float:
        """Return the configured jitter proportion."""
        jitter: Optional[float] = self._get_data(key=self.__Keys.JITTER)
        if jitter is None:
            raise Raise.error(
                "Retry jitter is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return jitter

    @property
    def _max_attempts(self) -> int:
        """Return the configured attempt limit."""
        attempts: Optional[int] = self._get_data(key=self.__Keys.MAX_ATTEMPTS)
        if attempts is None:
            raise Raise.error(
                "Retry attempt limit is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return attempts

    @property
    def _max_delay(self) -> float | None:
        """Return the optional delay ceiling."""
        return self._get_data(key=self.__Keys.MAX_DELAY)

    @property
    def _on_exhausted(self) -> Callable[[BaseException], None] | None:
        """Return the optional exhaustion callback."""
        return self._get_data(key=self.__Keys.ON_EXHAUSTED)

    @property
    def _retryable(self) -> Tuple[type[Exception], ...]:
        """Return the retryable exception classes."""
        retryable: Optional[Tuple[type[Exception], ...]] = self._get_data(
            key=self.__Keys.RETRYABLE
        )
        if retryable is None:
            raise Raise.error(
                "Retryable exception types are not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return retryable

    # #[PUBLIC METHODS]#########################################################
    def delay(self, attempt: int) -> float:
        """Calculate the delay before a retry attempt.

        ### Arguments:
        * attempt: int - One-based attempt number that just failed.

        ### Returns:
        float - Delay in seconds before the next attempt.
        """
        if attempt < 1:
            raise Raise.error(
                "attempt must be at least one",
                ValueError,
                self._c_name,
                currentframe(),
            )
        if self._backoff_mode is BackoffMode.FIXED:
            delay = self._base_delay
        else:
            delay = self._base_delay * (2 ** (attempt - 1))
        if self._max_delay is not None:
            delay = min(delay, self._max_delay)
        if self._jitter:
            delay += uniform(0, delay * self._jitter)
        return delay

    def execute(
        self,
        operation: Callable[[], R],
        deadline: Deadline | None = None,
    ) -> R:
        """Execute an operation with retries explicitly enabled by the caller.

        ### Arguments:
        * operation: Callable[[], R] - Zero-argument operation to execute.
        * deadline: Deadline | None - Optional total execution deadline.

        ### Returns:
        R - Successful operation result.

        ### Raises:
        * BaseException: The last operation failure or a non-retryable failure.
        """
        if not callable(operation):
            raise Raise.error(
                "operation must be callable",
                TypeError,
                self._c_name,
                currentframe(),
            )
        for attempt in range(1, self._max_attempts + 1):
            try:
                return operation()
            except Exception as error:
                retryable = isinstance(error, self._retryable)
                exhausted = attempt >= self._max_attempts
                if not retryable or exhausted:
                    self._notify_exhausted(error)
                    raise
                delay = self.delay(attempt)
                if deadline is not None:
                    remaining = deadline.timeout(delay)
                    if remaining == 0:
                        self._notify_exhausted(error)
                        raise
                    if remaining is not None:
                        sleep(remaining)
                        if deadline.expired:
                            self._notify_exhausted(error)
                            raise
                        continue
                sleep(delay)
        raise Raise.error(
            "Retry execution ended without a result",
            RuntimeError,
            self._c_name,
            currentframe(),
        )

    # #[PRIVATE METHODS]########################################################
    def _notify_exhausted(self, error: BaseException) -> None:
        """Notify the optional exhaustion callback."""
        if self._on_exhausted is not None:
            self._on_exhausted(error)


# #[EOF]########################################################################
