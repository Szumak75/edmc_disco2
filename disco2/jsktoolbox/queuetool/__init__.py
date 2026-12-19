"""Typed in-process communication primitives for JskToolBox.

Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Export QueueTool's public message, queue, routing and worker APIs.
"""

from .dispatcher import Dispatcher, Subscription
from .control import CancellationToken, Deadline
from .envelopes import Envelope
from .errors import (
    BroadcastDeliveryError,
    EndpointAlreadyRegisteredError,
    EndpointNotFoundError,
    HandlerError,
    LifecycleError,
    MessageRejectedError,
    QueueClosedError,
    QueueFullError,
    QueueToolError,
    RequestTimeoutError,
    WorkerStateError,
)
from .lifecycle import (
    LifecycleCoordinator,
    LifecycleProtocol,
    LifecycleRegistry,
    LifecycleState,
    ShutdownPolicy,
)
from .messages import Message
from .observers import EventEmitter, Observation, ObservationKind, Observer
from .protocols import (
    CloseableResourceProtocol,
    DiagnosticSink,
    Handler,
    MessageQueueProtocol,
)
from .periodic import (
    PeriodicExceptionPolicy,
    PeriodicMode,
    PeriodicTask,
)
from .queues import MessageQueue, ThreadMessageQueue
from .request_reply import ReplyChannel
from .result import Failure, Result, ResultValue, Success
from .retry import BackoffMode, RetryPolicy
from .telemetry import (
    DiagnosticEvent,
    DiagnosticReporter,
    MetricSample,
    MetricsReporter,
    TelemetryKind,
)
from .workers import MessageWorker

__all__ = [
    "Dispatcher",
    "BroadcastDeliveryError",
    "EndpointAlreadyRegisteredError",
    "BackoffMode",
    "CancellationToken",
    "CloseableResourceProtocol",
    "Deadline",
    "DiagnosticSink",
    "DiagnosticEvent",
    "DiagnosticReporter",
    "EndpointNotFoundError",
    "EventEmitter",
    "Envelope",
    "HandlerError",
    "Handler",
    "LifecycleCoordinator",
    "LifecycleError",
    "LifecycleProtocol",
    "LifecycleRegistry",
    "LifecycleState",
    "Message",
    "MessageQueue",
    "MessageRejectedError",
    "MessageWorker",
    "MetricSample",
    "MetricsReporter",
    "MessageQueueProtocol",
    "Observation",
    "ObservationKind",
    "Observer",
    "PeriodicExceptionPolicy",
    "PeriodicMode",
    "PeriodicTask",
    "QueueClosedError",
    "QueueFullError",
    "QueueToolError",
    "ReplyChannel",
    "Failure",
    "Result",
    "ResultValue",
    "RetryPolicy",
    "Success",
    "RequestTimeoutError",
    "ShutdownPolicy",
    "Subscription",
    "TelemetryKind",
    "ThreadMessageQueue",
    "WorkerStateError",
]


# #[EOF]########################################################################
