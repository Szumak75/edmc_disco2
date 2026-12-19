"""Thread workers for QueueTool.

Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Consume envelopes with explicit stop and handler-error behavior.
"""

from queue import Empty
from inspect import currentframe
from threading import Event, Thread
from typing import Generic, Optional, TypeVar

from ..attribtool import ReadOnlyClass
from ..basetool import ThBaseObject
from ..raisetool import Raise
from .envelopes import Envelope
from .errors import QueueClosedError, WorkerStateError
from .lifecycle import ShutdownPolicy
from .observers import Observation, ObservationKind, Observer
from .protocols import DiagnosticSink, MessageQueueProtocol

M = TypeVar("M")


class MessageWorker(ThBaseObject, Thread, Generic[M]):
    """Consume message envelopes on a dedicated worker thread.

    Subclasses implement ``handle`` to provide application behavior. The
    worker owns queue consumption, reply publication, exception boundaries,
    observation events, and the configured shutdown policy. Queue and handler
    contracts remain independent of the application domain.
    """

    # #[CONSTANTS]##############################################################
    class __Keys(object, metaclass=ReadOnlyClass):
        """Immutable keys for worker state."""

        # #[CONSTANTS]##########################################################
        DIAGNOSTIC_SINK: str = "__diagnostic_sink__"
        OBSERVER: str = "__observer__"
        QUEUE: str = "__queue__"
        SHUTDOWN_POLICY: str = "__shutdown_policy__"
        STOP_REQUESTED: str = "__stop_requested__"

    # #[CONSTRUCTOR]############################################################
    def __init__(
        self,
        queue: MessageQueueProtocol[Envelope[M]],
        shutdown_policy: ShutdownPolicy = ShutdownPolicy.DRAIN,
        observer: Observer | None = None,
        diagnostic_sink: DiagnosticSink | None = None,
    ) -> None:
        """Initialise a worker.

        ### Arguments:
        * queue: MessageQueueProtocol[Envelope[M]] - Queue consumed by the worker.
        * shutdown_policy: ShutdownPolicy - Pending-message stop behavior.
        * observer: Observer | None - Optional processing observer.
        * diagnostic_sink: DiagnosticSink | None - Optional external
          diagnostic callback.
        """
        Thread.__init__(self)
        if not isinstance(queue, MessageQueueProtocol):
            raise Raise.error(
                "Worker queue does not implement MessageQueueProtocol",
                TypeError,
                self._c_name,
                currentframe(),
            )
        if diagnostic_sink is not None and not isinstance(
            diagnostic_sink, DiagnosticSink
        ):
            raise Raise.error(
                "Worker diagnostic sink does not implement DiagnosticSink",
                TypeError,
                self._c_name,
                currentframe(),
            )
        self._set_data(
            key=self.__Keys.QUEUE,
            value=queue,
            set_default_type=None,
        )
        self._set_data(
            key=self.__Keys.SHUTDOWN_POLICY,
            value=shutdown_policy,
            set_default_type=ShutdownPolicy,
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
        self._set_data(
            key=self.__Keys.STOP_REQUESTED,
            value=Event(),
            set_default_type=Event,
        )

    # #[PROTECTED PROPERTIES]###################################################
    @property
    def _observer(self) -> Optional[Observer]:
        """Return the optional processing observer.

        ### Returns:
        Observer | None - Observer receiving worker lifecycle events.
        """
        return self._get_data(key=self.__Keys.OBSERVER)

    @property
    def _diagnostic_sink(self) -> Optional[DiagnosticSink]:
        """Return the optional external diagnostic callback.

        ### Returns:
        Optional[DiagnosticSink] - Callback receiving observer failures.
        """
        return self._get_data(key=self.__Keys.DIAGNOSTIC_SINK)

    @property
    def _queue(self) -> MessageQueueProtocol[Envelope[M]]:
        """Return the queue consumed by the worker.

        ### Returns:
        MessageQueueProtocol[Envelope[M]] - Worker input queue.

        ### Raises:
        * ValueError: If internal state was not initialized.
        """
        queue: Optional[MessageQueueProtocol[Envelope[M]]] = self._get_data(
            key=self.__Keys.QUEUE
        )
        if queue is None:
            raise Raise.error(
                "Worker queue is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return queue

    @property
    def _shutdown_policy(self) -> ShutdownPolicy:
        """Return the configured shutdown policy.

        ### Returns:
        ShutdownPolicy - Policy applied by ``request_stop``.

        ### Raises:
        * ValueError: If internal state was not initialized.
        """
        shutdown_policy: Optional[ShutdownPolicy] = self._get_data(
            key=self.__Keys.SHUTDOWN_POLICY
        )
        if shutdown_policy is None:
            raise Raise.error(
                "Worker shutdown policy is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return shutdown_policy

    @property
    def _stop_requested(self) -> Event:
        """Return the event set when shutdown has been requested.

        ### Returns:
        Event - Worker stop signal.

        ### Raises:
        * ValueError: If internal state was not initialized.
        """
        stop_requested: Optional[Event] = self._get_data(  # noqa: E501
            key=self.__Keys.STOP_REQUESTED
        )
        if stop_requested is None:
            raise Raise.error(
                "Worker stop event is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return stop_requested

    # #[PUBLIC METHODS]#########################################################
    def handle(self, message: M) -> object:
        """Handle one application message.

        Subclasses must override this method. Returning a value publishes that
        value to a request-reply channel when the envelope contains one.

        ### Arguments:
        * message: M - Application message.

        ### Raises:
        * NotImplementedError: Always, unless overridden by a subclass.
        """
        raise Raise.error(
            "MessageWorker.handle() must be overridden",
            NotImplementedError,
            self._c_name,
            currentframe(),
        )

    def request_stop(self) -> None:
        """Request shutdown and apply the configured queue policy.

        The queue is closed before pending items are either drained or
        discarded. A worker must be started before shutdown can be requested.

        ### Raises:
        * WorkerStateError: If the worker has not been started.
        """
        if not self.is_alive() and self.ident is None:
            raise Raise.error(
                "Worker has not been started",
                WorkerStateError,
                self._c_name,
                currentframe(),
            )
        self._stop_requested.set()
        self._queue.close()
        if self._shutdown_policy is ShutdownPolicy.DISCARD:
            self._discard_pending()

    def run(self) -> None:
        """Consume messages until the queue is closed and exhausted.

        Handler exceptions are returned to requesters and reported through
        failed observation events without terminating unrelated queue users.
        """
        while True:
            try:
                envelope = self._queue.get(timeout=0.05)
            except QueueClosedError:
                return
            try:
                self._observe(
                    Observation(
                        ObservationKind.STARTED,
                        envelope.message,
                        correlation_id=envelope.correlation_id,
                    )
                )
                result = self.handle(envelope.message)
                if envelope.reply_to is not None:
                    envelope.reply_to.reply(result)
                self._observe(
                    Observation(
                        ObservationKind.PROCESSED,
                        envelope.message,
                        correlation_id=envelope.correlation_id,
                    )
                )
            except BaseException as error:
                if envelope.reply_to is not None:
                    envelope.reply_to.fail(error)
                self._observe(
                    Observation(
                        ObservationKind.FAILED,
                        envelope.message,
                        error,
                        envelope.correlation_id,
                    )
                )
            finally:
                self._queue.task_done()

    # #[PROTECTED METHODS]######################################################
    def _discard_pending(self) -> None:
        """Remove pending messages without invoking their handlers.

        Request envelopes removed by this policy receive a lifecycle failure
        through their reply channels so requesters are not left waiting.
        """
        while True:
            try:
                envelope = self._queue.get(timeout=0)
            except QueueClosedError:
                return
            except Empty:
                return
            else:
                if envelope.reply_to is not None:
                    envelope.reply_to.fail(
                        Raise.error(
                            "Request was discarded during worker shutdown",
                            WorkerStateError,
                            self._c_name,
                            currentframe(),
                        )
                    )
                self._queue.task_done()

    def _observe(self, event: Observation) -> None:
        """Send an event to the optional observer.

        Observer callback failures are reported to the optional external
        diagnostic sink and isolated from message processing.

        ### Arguments:
        * event: Observation - Processing event to report.
        """
        if self._observer is not None:
            try:
                self._observer.on_event(event)
            except Exception as error:
                if self._diagnostic_sink is not None:
                    try:
                        self._diagnostic_sink(
                            f"QueueTool observer callback failed: {error}"
                        )
                    except Exception:
                        pass


# #[EOF]########################################################################
