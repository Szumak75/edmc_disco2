"""QueueTool exception hierarchy.

Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Keep transport, routing, lifecycle and request failures distinct.
"""

from ..attribtool import NoDynamicAttributes


class QueueToolError(NoDynamicAttributes, Exception):
    """Base class for all QueueTool transport and lifecycle failures."""

    # #[CONSTRUCTOR]############################################################


class QueueClosedError(QueueToolError):
    """Report an attempt to use a queue that no longer accepts or returns data."""

    # #[CONSTRUCTOR]############################################################


class QueueFullError(QueueToolError):
    """Report that a bounded queue remained full until its put timeout expired."""

    # #[CONSTRUCTOR]############################################################


class EndpointNotFoundError(QueueToolError):
    """Report that a dispatcher endpoint name has not been registered."""

    # #[CONSTRUCTOR]############################################################


class MessageRejectedError(QueueToolError):
    """Report validation or transport rejection of an application message."""

    # #[CONSTRUCTOR]############################################################


class RequestTimeoutError(QueueToolError, TimeoutError):
    """Report that a request reply was not received before its timeout."""

    # #[CONSTRUCTOR]############################################################


class WorkerStateError(QueueToolError):
    """Report an invalid worker lifecycle operation or shutdown transition."""

    # #[CONSTRUCTOR]############################################################


class HandlerError(QueueToolError):
    """Report a handler failure returned to a request-reply caller."""

    # #[CONSTRUCTOR]############################################################


# #[EOF]########################################################################
