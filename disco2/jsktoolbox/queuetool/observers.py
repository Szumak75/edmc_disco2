"""Observation hooks for QueueTool.

Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Expose processing outcomes without changing delivery semantics.
"""

from dataclasses import dataclass
from enum import Enum
from inspect import currentframe
from threading import Lock
from typing import (
    Callable,
    Dict,
    Generic,
    Optional,
    Protocol,
    Tuple,
    TypeVar,
    runtime_checkable,
)
from uuid import UUID
from weakref import ReferenceType, WeakMethod, ref

from ..attribtool import ReadOnlyClass
from ..basetool import BClasses
from ..basetool import BData
from ..raisetool import Raise
from .messages import Message

T = TypeVar("T")
M_co = TypeVar("M_co", bound=Message, covariant=True)
_CallbackReference = Callable[[T], None] | ReferenceType[Callable[[T], None]]


class ObservationKind(str, Enum):
    """Identify a QueueTool delivery, processing, or failure event.

    ``PUBLISHED`` and ``REJECTED`` describe dispatcher delivery. ``STARTED``,
    ``PROCESSED``, and ``FAILED`` describe worker handling. The enum inherits
    from ``str`` so values remain convenient for logs and serializers.
    """

    # #[CONSTANTS]##############################################################
    FAILED = "failed"
    PROCESSED = "processed"
    PUBLISHED = "published"
    REJECTED = "rejected"
    STARTED = "started"


@dataclass(frozen=True, slots=True)
class Observation(BClasses, Generic[M_co]):
    """Carry one immutable QueueTool observation event.

    ### Attributes:
    * kind: ObservationKind - Category of the observed event.
    * message: M_co | None - Application message, or ``None`` when the event
      is not associated with a specific message.
    * error: BaseException | None - Original failure, when applicable.
    * correlation_id: UUID | None - Request flow identifier, when available.
    """

    # #[CONSTRUCTOR]############################################################
    # #[PUBLIC PROPERTIES]######################################################
    kind: ObservationKind
    message: M_co | None
    error: BaseException | None = None
    correlation_id: UUID | None = None


@runtime_checkable
class Observer(Protocol):
    """Define the callback contract for QueueTool observers.

    Implementations should keep callbacks short and non-blocking. QueueTool
    isolates observer exceptions so diagnostics cannot change delivery or
    terminate a worker.
    """

    # #[PUBLIC METHODS]#########################################################
    def on_event(self, event: Observation[Message]) -> None:
        """Receive one processing observation.

        ### Arguments:
        * event: Observation - Processing event to observe.
        """


class EventEmitter(BData, Generic[T]):
    """Deliver typed events to ordered, removable callback subscriptions."""

    # #[CONSTANTS]##############################################################
    class __Keys(object, metaclass=ReadOnlyClass):
        """Immutable keys for emitter state."""

        CLOSED: str = "__closed__"
        ERROR_SINK: str = "__error_sink__"
        LOCK: str = "__lock__"
        NEXT_TOKEN: str = "__next_token__"
        SUBSCRIBERS: str = "__subscribers__"

    # #[CONSTRUCTOR]############################################################
    def __init__(
        self,
        error_sink: Callable[[BaseException], None] | None = None,
    ) -> None:
        """Initialise an open event emitter.

        ### Arguments:
        * error_sink: Callable[[BaseException], None] | None - Optional sink
          receiving callback failures.
        """
        self._set_data(
            key=self.__Keys.CLOSED,
            value=False,
            set_default_type=bool,
        )
        self._set_data(
            key=self.__Keys.ERROR_SINK,
            value=error_sink,
            set_default_type=None,
        )
        self._set_data(
            key=self.__Keys.LOCK,
            value=Lock(),
            set_default_type=None,
        )
        self._set_data(
            key=self.__Keys.NEXT_TOKEN,
            value=1,
            set_default_type=int,
        )
        self._set_data(
            key=self.__Keys.SUBSCRIBERS,
            value={},
            set_default_type=None,
        )

    # #[PROTECTED PROPERTIES]###################################################
    @property
    def _error_sink(self) -> Callable[[BaseException], None] | None:
        """Return the optional callback failure sink."""
        return self._get_data(key=self.__Keys.ERROR_SINK)

    @property
    def _lock(self) -> Lock:
        """Return the lock protecting subscription state."""
        lock: Optional[Lock] = self._get_data(key=self.__Keys.LOCK)
        if lock is None:
            raise Raise.error(
                "Event emitter lock is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return lock

    @property
    def _subscribers(self) -> Dict[int, _CallbackReference[T]]:
        """Return the internal ordered subscriber map."""
        subscribers: Optional[Dict[int, _CallbackReference[T]]] = self._get_data(
            key=self.__Keys.SUBSCRIBERS
        )
        if subscribers is None:
            raise Raise.error(
                "Event emitter subscribers are not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return subscribers

    # #[PUBLIC PROPERTIES]######################################################
    @property
    def closed(self) -> bool:
        """Return whether the emitter rejects new subscriptions and events.

        ### Returns:
        bool - ``True`` after ``close()`` has been called.
        """
        with self._lock:
            return bool(self._get_data(key=self.__Keys.CLOSED))

    # #[PUBLIC METHODS]#########################################################
    def close(self) -> None:
        """Close the emitter and remove all subscriptions."""
        with self._lock:
            self._set_data(key=self.__Keys.CLOSED, value=True)
            self._subscribers.clear()

    def emit(self, event: T) -> Tuple[BaseException, ...]:
        """Deliver one event to a snapshot of subscribers in registration order.

        ### Arguments:
        * event: T - Event value delivered to callbacks.

        ### Returns:
        Tuple[BaseException, ...] - Callback failures isolated from emit.

        ### Raises:
        * RuntimeError: If the emitter is closed.
        """
        with self._lock:
            if self._get_data(key=self.__Keys.CLOSED):
                raise Raise.error(
                    "Event emitter is closed",
                    RuntimeError,
                    self._c_name,
                    currentframe(),
                )
            subscribers = tuple(self._subscribers.values())
        failures: list[BaseException] = []
        for callback_ref in subscribers:
            callback = (
                callback_ref()
                if isinstance(callback_ref, ReferenceType)
                else callback_ref
            )
            if callback is None:
                continue
            try:
                callback(event)
            except Exception as error:
                failures.append(error)
                self._report(error)
        return tuple(failures)

    def subscribe(self, callback: Callable[[T], None], weak: bool = False) -> int:
        """Register one callback and return its subscription token.

        ### Arguments:
        * callback: Callable[[T], None] - Event callback.
        * weak: bool - Store a weak reference when supported.

        ### Returns:
        int - Token used by ``unsubscribe``.

        ### Raises:
        * RuntimeError: If the emitter is closed.
        * TypeError: If callback is not callable.
        """
        if not callable(callback):
            raise Raise.error(
                "Event callback must be callable",
                TypeError,
                self._c_name,
                currentframe(),
            )
        callback_ref: _CallbackReference[T] = callback
        if weak:
            try:
                callback_ref = (
                    WeakMethod(callback)
                    if getattr(callback, "__self__", None) is not None
                    else ref(callback)
                )
            except TypeError as error:
                raise Raise.error(
                    "Weak event subscriptions require weak-referenceable callbacks",
                    TypeError,
                    self._c_name,
                    currentframe(),
                ) from error
        with self._lock:
            if self._get_data(key=self.__Keys.CLOSED):
                raise Raise.error(
                    "Event emitter is closed",
                    RuntimeError,
                    self._c_name,
                    currentframe(),
                )
            token: Optional[int] = self._get_data(key=self.__Keys.NEXT_TOKEN)
            if token is None:
                raise Raise.error(
                    "Event emitter token counter is not initialized",
                    ValueError,
                    self._c_name,
                    currentframe(),
                )
            self._set_data(key=self.__Keys.NEXT_TOKEN, value=token + 1)
            self._subscribers[token] = callback_ref
            return token

    def unsubscribe(self, token: int) -> bool:
        """Remove a callback subscription.

        ### Arguments:
        * token: int - Token returned by ``subscribe``.

        ### Returns:
        bool - ``True`` when a subscription was removed.
        """
        with self._lock:
            return self._subscribers.pop(token, None) is not None

    # #[PRIVATE METHODS]########################################################
    def _report(self, error: BaseException) -> None:
        """Forward a callback failure to the optional external sink."""
        if self._error_sink is not None:
            self._error_sink(error)


# #[EOF]########################################################################
