"""Observation hooks for QueueTool.

Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Expose processing outcomes without changing delivery semantics.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Any, Protocol, runtime_checkable
from uuid import UUID

from ..basetool import BClasses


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
class Observation(BClasses):
    """Carry one immutable QueueTool observation event.

    ### Attributes:
    * kind: ObservationKind - Category of the observed event.
    * message: Any - Application message associated with the event.
    * error: BaseException | None - Original failure, when applicable.
    * correlation_id: UUID | None - Request flow identifier, when available.
    """

    # #[CONSTRUCTOR]############################################################
    # #[PUBLIC PROPERTIES]######################################################
    kind: ObservationKind
    message: Any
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
    def on_event(self, event: Observation) -> None:
        """Receive one processing observation.

        ### Arguments:
        * event: Observation - Processing event to observe.
        """


# #[EOF]########################################################################
