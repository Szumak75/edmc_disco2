"""Type-based message routing for QueueTool.

Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Route validated messages to direct endpoints and subscriptions.
"""

from dataclasses import dataclass, field
from inspect import currentframe
from threading import Lock
from typing import Dict, List, Optional, Type, cast
from uuid import UUID, uuid4

from ..attribtool import ReadOnlyClass
from ..basetool import BData
from ..raisetool import Raise
from .envelopes import Envelope
from .errors import (
    BroadcastDeliveryError,
    EndpointAlreadyRegisteredError,
    EndpointNotFoundError,
    MessageRejectedError,
    QueueClosedError,
)
from .messages import Message
from .observers import Observation, ObservationKind, Observer
from .protocols import DiagnosticSink, MessageQueueProtocol
from .request_reply import ReplyChannel

EnvelopeQueue = MessageQueueProtocol[Envelope[Message, object]]


@dataclass(frozen=True, slots=True)
class Subscription(BData):
    """Identify one type-based broadcast subscription.

    A subscription associates an application message type with a registered
    endpoint. The generated identifier allows one subscription to be removed
    without affecting other subscriptions for the same endpoint or type.

    ### Attributes:
    * message_type: Type[Message] - Message type accepted by the subscription.
    * endpoint: str - Registered destination endpoint name.
    * subscription_id: UUID - Stable identifier for lifecycle operations.
    """

    # #[CONSTRUCTOR]############################################################
    # #[PUBLIC PROPERTIES]######################################################
    message_type: Type[Message]
    endpoint: str
    subscription_id: UUID = field(default_factory=uuid4)


class Dispatcher(BData):
    """Route validated messages to named endpoints and subscriptions.

    ``Dispatcher`` owns routing only. It does not execute handlers, inspect
    application state, or impose a payload format. Direct messages are sent to
    one endpoint, while published messages are copied logically to every
    matching subscription. An optional observer receives delivery events.
    """

    # #[CONSTANTS]##############################################################
    class __Keys(object, metaclass=ReadOnlyClass):
        """Immutable keys for dispatcher state."""

        # #[CONSTANTS]##########################################################
        DIAGNOSTIC_SINK: str = "__diagnostic_sink__"
        ENDPOINTS: str = "__endpoints__"
        LOCK: str = "__lock__"
        OBSERVER: str = "__observer__"
        SUBSCRIPTIONS: str = "__subscriptions__"

    # #[CONSTRUCTOR]############################################################
    def __init__(
        self,
        observer: Observer | None = None,
        diagnostic_sink: DiagnosticSink | None = None,
    ) -> None:
        """Initialise an empty dispatcher.

        ### Arguments:
        * observer: Observer | None - Optional delivery observer.
        * diagnostic_sink: DiagnosticSink | None - Optional external
          diagnostic callback.
        """
        if diagnostic_sink is not None and not isinstance(
            diagnostic_sink, DiagnosticSink
        ):
            raise Raise.error(
                "Dispatcher diagnostic sink does not implement DiagnosticSink",
                TypeError,
                self._c_name,
                currentframe(),
            )
        self._set_data(
            key=self.__Keys.ENDPOINTS,
            value={},
            set_default_type=Dict,
        )
        self._set_data(
            key=self.__Keys.SUBSCRIPTIONS,
            value=[],
            set_default_type=List,
        )
        self._set_data(
            key=self.__Keys.LOCK,
            value=Lock(),
            set_default_type=None,
        )
        self._set_data(
            key=self.__Keys.OBSERVER,
            value=observer,
            set_default_type=Optional[Observer],
        )
        self._set_data(
            key=self.__Keys.DIAGNOSTIC_SINK,
            value=diagnostic_sink,
            set_default_type=Optional[DiagnosticSink],
        )

    # #[PROTECTED PROPERTIES]###################################################
    @property
    def _endpoints(self) -> Dict[str, EnvelopeQueue]:
        """Return the endpoint registry.

        ### Returns:
        Dict[str, EnvelopeQueue] - Registered destination queues.

        ### Raises:
        * ValueError: If internal state was not initialized.
        """
        endpoints: Optional[Dict[str, EnvelopeQueue]] = self._get_data(
            key=self.__Keys.ENDPOINTS
        )
        if endpoints is None:
            raise Raise.error(
                "Dispatcher endpoints are not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return endpoints

    @property
    def _diagnostic_sink(self) -> Optional[DiagnosticSink]:
        """Return the optional external diagnostic callback.

        ### Returns:
        Optional[DiagnosticSink] - Callback receiving observer failures.
        """
        return self._get_data(key=self.__Keys.DIAGNOSTIC_SINK)

    @property
    def _observer(self) -> Optional[Observer]:
        """Return the optional delivery observer.

        ### Returns:
        Observer | None - Observer receiving dispatcher events.
        """
        return self._get_data(key=self.__Keys.OBSERVER)

    @property
    def _state_lock(self) -> Lock:
        """Return the lock protecting endpoint and subscription state.

        ### Returns:
        Lock - Dispatcher state lock.

        ### Raises:
        * ValueError: If internal state was not initialized.
        """
        state_lock: Optional[Lock] = self._get_data(key=self.__Keys.LOCK)
        if state_lock is None:
            raise Raise.error(
                "Dispatcher state lock is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return state_lock

    @property
    def _subscriptions(self) -> List[Subscription]:
        """Return the registered subscription list.

        ### Returns:
        List[Subscription] - Current broadcast subscriptions.

        ### Raises:
        * ValueError: If internal state was not initialized.
        """
        subscriptions: Optional[List[Subscription]] = self._get_data(
            key=self.__Keys.SUBSCRIPTIONS
        )
        if subscriptions is None:
            raise Raise.error(
                "Dispatcher subscriptions are not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return subscriptions

    # #[PUBLIC METHODS]#########################################################
    def publish(self, message: Message) -> None:
        """Publish a message to every matching subscription.

        Each matching subscription receives the same transport message and
        retains FIFO ordering within its own endpoint queue. Routing failures
        are reported to the optional observer and propagated to the caller.

        ### Arguments:
        * message: Message - Message to publish.
        """
        self._validate_message(message)
        envelope = Envelope(message)
        with self._state_lock:
            subscriptions: tuple[Subscription, ...] = tuple(  # noqa: E501
                self._subscriptions
            )
        failures: list[tuple[str, BaseException]] = []
        for subscription in subscriptions:
            if isinstance(message, subscription.message_type):
                try:
                    self._queue_for(subscription.endpoint).put(envelope)
                except Exception as error:
                    failures.append((subscription.endpoint, error))
        if failures:
            error = BroadcastDeliveryError(failures)
            self._observe(Observation(ObservationKind.REJECTED, message, error))
            raise error
        self._observe(Observation(ObservationKind.PUBLISHED, message))

    def register(self, endpoint: str, queue: EnvelopeQueue) -> None:
        """Register a borrowed queue under a unique endpoint name.

        ### Arguments:
        * endpoint: str - Endpoint name.
        * queue: MessageQueueProtocol[Envelope[Message, object]] - Destination
          queue.

        ### Raises:
        * EndpointAlreadyRegisteredError: If the endpoint is already registered.

        The dispatcher does not take ownership of ``queue`` and never closes it.
        Callers must close the queue explicitly after unregistering it.
        """
        with self._state_lock:
            if endpoint in self._endpoints:
                raise Raise.error(
                    f"Endpoint '{endpoint}' is already registered",
                    EndpointAlreadyRegisteredError,
                    self._c_name,
                    currentframe(),
                )
            self._endpoints[endpoint] = queue

    def request(
        self, endpoint: str, message: Message, timeout: float | None = None
    ) -> object:
        """Send a message and wait for the handler result.

        A fresh correlation identifier is generated for every request and is
        stored in both the envelope and its reply channel. The request caller
        owns the timeout policy.

        ### Arguments:
        * endpoint: str - Destination endpoint name.
        * message: Message - Request message.
        * timeout: float | None - Maximum wait in seconds.

        ### Returns:
        object - Value returned by the endpoint handler.
        """
        correlation_id = uuid4()
        channel: ReplyChannel[object] = ReplyChannel(correlation_id)
        self._send_envelope(
            endpoint,
            Envelope(
                message,
                correlation_id=correlation_id,
                reply_to=channel,
            ),
        )
        return channel.wait(timeout)

    def send(self, endpoint: str, message: Message) -> None:
        """Send a message to exactly one endpoint.

        ### Arguments:
        * endpoint: str - Destination endpoint name.
        * message: Message - Message to send.
        """
        self._send_envelope(endpoint, Envelope(message))

    def subscribe(  # noqa: E501
        self, message_type: Type[Message], endpoint: str
    ) -> Subscription:
        """Subscribe an endpoint to a message type.

        A published message is delivered to every subscription whose declared
        type accepts the message through ``isinstance`` matching.

        ### Arguments:
        * message_type: Type[Message] - Type routed to the endpoint.
        * endpoint: str - Registered endpoint name.

        ### Returns:
        Subscription - Handle used to remove the subscription.
        """
        self._queue_for(endpoint)
        subscription = Subscription(message_type, endpoint)
        with self._state_lock:
            self._subscriptions.append(subscription)
        return subscription

    def unregister(self, endpoint: str) -> None:
        """Remove an endpoint and its subscriptions without closing its queue.

        ### Arguments:
        * endpoint: str - Endpoint name.
        """
        with self._state_lock:
            self._endpoints.pop(endpoint, None)
            self._subscriptions[:] = [
                item  # noqa: E501
                for item in self._subscriptions
                if item.endpoint != endpoint
            ]

    def unsubscribe(self, subscription: Subscription) -> None:
        """Remove one subscription without affecting other registrations.

        ### Arguments:
        * subscription: Subscription - Subscription to remove.
        """
        with self._state_lock:
            self._subscriptions[:] = [
                item
                for item in self._subscriptions
                if item.subscription_id != subscription.subscription_id
            ]

    # #[PROTECTED METHODS]######################################################
    def _observe(self, event: Observation) -> None:
        """Send a delivery event to the optional observer.

        Observer failures are reported to the optional external diagnostic
        sink and isolated so diagnostics cannot alter message delivery or stop
        a dispatcher caller.

        ### Arguments:
        * event: Observation - Delivery event to report.
        """
        if self._observer is not None:
            try:
                self._observer.on_event(event)
            except Exception as error:
                if self._diagnostic_sink is not None:
                    try:
                        self._diagnostic_sink(
                            f"QueueTool dispatcher observer failed: {error}"
                        )
                    except Exception:
                        pass

    def _queue_for(self, endpoint: str) -> EnvelopeQueue:
        """Resolve an endpoint name to its queue.

        ### Arguments:
        * endpoint: str - Endpoint name to resolve.
        """
        with self._state_lock:
            try:
                return self._endpoints[endpoint]
            except KeyError as error:
                raise Raise.error(
                    f"Endpoint '{endpoint}' is not registered",
                    EndpointNotFoundError,
                    self._c_name,
                    currentframe(),
                ) from error

    def _send_envelope(  # noqa: E501
        self, endpoint: str, envelope: Envelope[Message, object]
    ) -> None:
        """Validate and enqueue one envelope.

        This internal operation is shared by direct send and request-reply.
        It preserves endpoint and closure errors while translating unrelated
        transport failures into ``MessageRejectedError``.

        ### Arguments:
        * endpoint: str - Destination endpoint name.
        * envelope: Envelope[Message, object] - Transport envelope to enqueue.
        """
        try:
            self._validate_message(envelope.message)
            self._queue_for(endpoint).put(envelope)
        except MessageRejectedError:
            raise
        except (EndpointNotFoundError, QueueClosedError) as error:
            self._observe(
                Observation(
                    ObservationKind.REJECTED,
                    envelope.message,
                    error,
                    envelope.correlation_id,
                )
            )
            raise
        except Exception as error:
            self._observe(
                Observation(
                    ObservationKind.REJECTED,
                    envelope.message,
                    error,
                    envelope.correlation_id,
                )
            )
            rejection = cast(
                MessageRejectedError,
                Raise.error(
                    "Message was rejected",
                    MessageRejectedError,
                    self._c_name,
                    currentframe(),
                ),
            )
            rejection.original_error = error
            raise rejection from error
        self._observe(
            Observation(
                ObservationKind.PUBLISHED,
                envelope.message,
                correlation_id=envelope.correlation_id,
            )
        )

    def _validate_message(self, message: Message) -> None:
        """Validate one message and preserve a stable public error type.

        Application validation exceptions are chained to
        ``MessageRejectedError`` and reported to the optional observer.

        ### Arguments:
        * message: Message - Message to validate.
        """
        try:
            message.validate()
        except Exception as error:
            self._observe(Observation(ObservationKind.REJECTED, message, error))
            rejection = cast(
                MessageRejectedError,
                Raise.error(
                    "Message was rejected",
                    MessageRejectedError,
                    self._c_name,
                    currentframe(),
                ),
            )
            rejection.original_error = error
            raise rejection from error


# #[EOF]########################################################################
