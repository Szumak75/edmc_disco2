"""Structural protocols for QueueTool extensions.

Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Describe small extension contracts without imposing inheritance.
"""

from abc import abstractmethod
from typing import Protocol, TypeVar, runtime_checkable

T = TypeVar("T")
T_contra = TypeVar("T_contra", contravariant=True)


@runtime_checkable
class DiagnosticSink(Protocol):
    """Define an optional external channel for QueueTool diagnostics.

    The consuming application may adapt a logging client, such as
    ``LoggerClient.message_error``, to this callable contract. QueueTool does
    not own the sink or its lifecycle.
    """

    # #[PUBLIC METHODS]#########################################################
    @abstractmethod
    def __call__(self, message: str) -> None:
        """Publish one diagnostic message to an external sink.

        ### Arguments:
        * message: str - Diagnostic message supplied by QueueTool.
        """
        ...


@runtime_checkable
class MessageQueueProtocol(Protocol[T]):
    """Define the structural queue contract used by QueueTool.

    A custom queue does not need to inherit from ``MessageQueue``. It must
    provide the lifecycle, blocking, FIFO, and task-accounting operations
    declared below.
    """

    # #[PUBLIC PROPERTIES]######################################################
    @property
    @abstractmethod
    def closed(self) -> bool:
        """Return whether the queue rejects new items.

        ### Returns:
        bool - ``True`` when the queue is closed.
        """
        ...

    # #[PUBLIC METHODS]#########################################################
    @abstractmethod
    def close(self) -> None:
        """Close the queue for new items.

        Accepted items remain available until drained.
        """
        ...

    @abstractmethod
    def get(self, timeout: float | None = None) -> T:
        """Remove and return one queued item.

        ### Arguments:
        * timeout: float | None - Maximum wait time in seconds.

        ### Returns:
        T - Next item in FIFO order.
        """
        ...

    @abstractmethod
    def join(self) -> None:
        """Wait until all accepted items are marked done."""
        ...

    @abstractmethod
    def put(self, item: T, timeout: float | None = None) -> None:
        """Add one item to the queue.

        ### Arguments:
        * item: T - Item to enqueue.
        * timeout: float | None - Maximum wait time for capacity.
        """
        ...

    @abstractmethod
    def task_done(self) -> None:
        """Mark one item returned by ``get`` as processed."""
        ...


@runtime_checkable
class CloseableResourceProtocol(Protocol):
    """Define a close-and-drain contract for reusable resources."""

    # #[PUBLIC PROPERTIES]######################################################
    @property
    @abstractmethod
    def closed(self) -> bool:
        """Return whether the resource accepts new work.

        ### Returns:
        bool - ``True`` after closure has been requested.
        """
        ...

    # #[PUBLIC METHODS]#########################################################
    @abstractmethod
    def close(self) -> None:
        """Reject new work while preserving accepted work."""
        ...

    @abstractmethod
    def wait_closed(self, timeout: float | None = None) -> bool:
        """Wait until closure and accepted-work completion.

        ### Arguments:
        * timeout: float | None - Maximum wait in seconds.

        ### Returns:
        bool - ``True`` when the resource is closed and drained.
        """
        ...


@runtime_checkable
class Handler(Protocol[T_contra]):
    """Define the callable contract for application message handlers.

    A handler receives one application message and may return a value for a
    request-reply caller. One-way handlers may return ``None``.
    """

    # #[PUBLIC METHODS]#########################################################
    @abstractmethod
    def __call__(self, message: T_contra) -> object:
        """Handle a message and optionally return a reply.

        ### Arguments:
        * message: T_contra - Input message.
        """
        ...


# #[EOF]########################################################################
