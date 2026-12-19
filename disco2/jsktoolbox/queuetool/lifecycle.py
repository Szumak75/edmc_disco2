"""Worker lifecycle policies.

Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Make shutdown behavior explicit and inspectable.
"""

from enum import Enum


class ShutdownPolicy(str, Enum):
    """Define how accepted messages are handled during worker shutdown.

    ``DRAIN`` rejects new messages and processes items already accepted.
    ``DISCARD`` rejects new messages and removes pending items without
    processing them. ``REJECT_AND_DRAIN`` documents the same queue behavior as
    ``DRAIN`` while making the rejection policy explicit to callers.
    """

    # #[CONSTANTS]##############################################################
    DISCARD = "discard"
    DRAIN = "drain"
    REJECT_AND_DRAIN = "reject_and_drain"


# #[EOF]########################################################################
