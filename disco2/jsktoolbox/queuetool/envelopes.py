"""Transport envelopes for QueueTool.

Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Keep transport metadata separate from application-owned messages.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Generic, TypeVar
from uuid import UUID, uuid4

from ..basetool import BClasses
from .messages import Message
from .request_reply import ReplyChannel

M = TypeVar("M", bound=Message)
R = TypeVar("R")


def _utc_now() -> datetime:
    """Return the current timezone-aware UTC timestamp.

    ### Returns:
    datetime - The current UTC time used as the default envelope creation
    timestamp.
    """
    return datetime.now(timezone.utc)


@dataclass(frozen=True, slots=True)
class Envelope(BClasses, Generic[M, R]):
    """Keep transport metadata separate from an application message.

    An envelope is immutable after creation and is intended to move through
    QueueTool queues without changing the domain object. ``message_id`` is
    unique to the transport instance, while ``correlation_id`` links a
    request to related delivery and observation events. ``reply_to`` is
    populated only for request-reply operations.

    ### Attributes:
    * message: M - Application-owned message carried by the envelope.
    * message_id: UUID - Unique identifier for this transport envelope.
    * correlation_id: UUID | None - Identifier shared by a request flow.
    * reply_to: ReplyChannel[R] | None - Optional channel for a reply.
    * created_at: datetime - Time at which the envelope was created.
    """

    # #[CONSTRUCTOR]############################################################
    # #[PUBLIC PROPERTIES]######################################################
    message: M
    message_id: UUID = field(default_factory=uuid4)
    correlation_id: UUID | None = None
    reply_to: ReplyChannel[R] | None = None
    created_at: datetime = field(default_factory=_utc_now)


# #[EOF]########################################################################
