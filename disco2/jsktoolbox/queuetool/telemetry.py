"""Backend-independent diagnostics and metrics contracts.

Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Define typed records and protocols for application telemetry hooks.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Mapping, Protocol, runtime_checkable


class TelemetryKind(str, Enum):
    """Classify generic lifecycle and operation diagnostics."""

    # #[CONSTANTS]##############################################################
    FAILURE = "failure"
    OPERATION_DURATION = "operation_duration"
    QUEUE_DEPTH = "queue_depth"
    RETRY_ATTEMPT = "retry_attempt"
    SHUTDOWN = "shutdown"
    STATE_TRANSITION = "state_transition"


@dataclass(frozen=True, slots=True)
class DiagnosticEvent:
    """Carry a backend-independent diagnostic event."""

    kind: TelemetryKind
    component: str
    message: str = ""
    error: BaseException | None = None
    metadata: Mapping[str, object] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class MetricSample:
    """Carry one numeric metric sample with string tags."""

    name: str
    value: float
    tags: Mapping[str, str] = field(default_factory=dict)


@runtime_checkable
class DiagnosticReporter(Protocol):
    """Define a callback contract for diagnostic events."""

    # #[PUBLIC METHODS]#########################################################
    def report(self, event: DiagnosticEvent) -> None:
        """Report one diagnostic event.

        ### Arguments:
        * event: DiagnosticEvent - Event supplied by a library component.
        """


@runtime_checkable
class MetricsReporter(Protocol):
    """Define a callback contract for metric samples."""

    # #[PUBLIC METHODS]#########################################################
    def record(self, sample: MetricSample) -> None:
        """Record one metric sample.

        ### Arguments:
        * sample: MetricSample - Metric supplied by a library component.
        """


# #[EOF]########################################################################
