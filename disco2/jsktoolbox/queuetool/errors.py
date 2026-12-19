"""QueueTool exception hierarchy.

Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Keep transport, routing, lifecycle and request failures distinct.
"""

from ..attribtool import NoDynamicAttributes


class QueueToolError(NoDynamicAttributes, Exception):
    """Base class for all QueueTool transport and lifecycle failures."""

    # #[CONSTRUCTOR]############################################################
    original_error: BaseException | None = None


class QueueClosedError(QueueToolError):
    """Report an attempt to use a queue that no longer accepts or returns data."""

    # #[CONSTRUCTOR]############################################################


class QueueFullError(QueueToolError):
    """Report that a bounded queue remained full until its put timeout expired."""

    # #[CONSTRUCTOR]############################################################


class EndpointNotFoundError(QueueToolError):
    """Report that a dispatcher endpoint name has not been registered."""

    # #[CONSTRUCTOR]############################################################


class EndpointAlreadyRegisteredError(QueueToolError):
    """Report an attempt to register an existing dispatcher endpoint."""

    # #[CONSTRUCTOR]############################################################


class MessageRejectedError(QueueToolError):
    """Report validation or transport rejection of an application message."""

    # #[CONSTRUCTOR]############################################################


class BroadcastDeliveryError(MessageRejectedError):
    """Report partial failure while publishing to multiple subscribers.

    The ``failures`` attribute contains the endpoint and original exception
    for every subscription that could not accept the published envelope.
    """

    # #[CONSTRUCTOR]############################################################
    failures: list[tuple[str, BaseException]] = []

    def __init__(self, failures: list[tuple[str, BaseException]]) -> None:
        """Initialise a broadcast delivery failure.

        ### Arguments:
        * failures: list[tuple[str, BaseException]] - Failed endpoint
          deliveries.
        """
        self.failures = failures
        super().__init__(
            f"Broadcast delivery failed for {len(failures)} subscription(s)"
        )


class RequestTimeoutError(QueueToolError, TimeoutError):
    """Report that a request reply was not received before its timeout."""

    # #[CONSTRUCTOR]############################################################


class WorkerStateError(QueueToolError):
    """Report an invalid worker lifecycle operation or shutdown transition."""

    # #[CONSTRUCTOR]############################################################


class LifecycleError(QueueToolError):
    """Report one or more lifecycle component failures."""

    # #[CONSTRUCTOR]############################################################
    failures: list[tuple[object, BaseException]] = []

    def __init__(self, failures: list[tuple[object, BaseException]]) -> None:
        """Initialise an aggregated lifecycle failure.

        ### Arguments:
        * failures: list[tuple[object, BaseException]] - Components and
          original failures collected during lifecycle coordination.
        """
        self.failures = failures
        super().__init__(f"Lifecycle operation failed for {len(failures)} item(s)")


class HandlerError(QueueToolError):
    """Report a handler failure returned to a request-reply caller."""

    # #[CONSTRUCTOR]############################################################


# #[EOF]########################################################################
