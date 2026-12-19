"""Typed in-process communication primitives for JskToolBox.

Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Export QueueTool's public message, queue, routing and worker APIs.
"""

from .dispatcher import Dispatcher, Subscription
from .envelopes import Envelope
from .errors import (
    EndpointNotFoundError,
    HandlerError,
    MessageRejectedError,
    QueueClosedError,
    QueueFullError,
    QueueToolError,
    RequestTimeoutError,
    WorkerStateError,
)
from .lifecycle import ShutdownPolicy
from .messages import Message
from .observers import Observation, ObservationKind, Observer
from .protocols import DiagnosticSink, Handler, MessageQueueProtocol
from .queues import MessageQueue, ThreadMessageQueue
from .request_reply import ReplyChannel
from .workers import MessageWorker

__all__ = [
    "Dispatcher",
    "DiagnosticSink",
    "DiagnosticSink",
    "EndpointNotFoundError",
    "Envelope",
    "HandlerError",
    "Handler",
    "Message",
    "MessageQueue",
    "MessageRejectedError",
    "MessageWorker",
    "MessageQueueProtocol",
    "Observation",
    "ObservationKind",
    "Observer",
    "QueueClosedError",
    "QueueFullError",
    "QueueToolError",
    "ReplyChannel",
    "RequestTimeoutError",
    "ShutdownPolicy",
    "Subscription",
    "ThreadMessageQueue",
    "WorkerStateError",
]


# #[EOF]########################################################################
