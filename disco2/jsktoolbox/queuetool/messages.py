"""Message contracts for QueueTool.

Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Define the domain-independent base contract for typed messages.
"""

from ..basetool import BClasses


class Message(BClasses):
    """Define the domain-independent contract for QueueTool messages.

    Applications subclass ``Message`` to create immutable or otherwise
    application-owned command, event, request, and response objects. QueueTool
    does not prescribe message fields, serialization, or a payload container.
    """

    # #[PUBLIC METHODS]#########################################################
    def validate(self) -> None:
        """Validate the message before it is published.

        The default implementation accepts every message. Applications may
        override this method to enforce domain invariants before a dispatcher
        places the message in an endpoint or subscription queue.
        """


# #[EOF]########################################################################
