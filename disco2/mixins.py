# -*- coding: utf-8 -*-
"""
mixins.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-02-09

Purpose: Mixin classes for status message communication.
"""


from inspect import currentframe
from queue import Queue
from typing import Optional

from disco2.comm.messages import StatusMessage
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.raisetool import Raise


class _Keys(object, metaclass=ReadOnlyClass):
    """Keys for internal storage."""

    STATUS_CLIENT_QUEUE: str = "__status_client_queue__"


class StatusClientMixin(BData):
    """Mixin class for components that need to send status messages."""

    # #[PUBLIC METHODS]####################################################################
    def attach_status_queue(self, queue: Queue) -> None:
        """Attach a status message queue to the component.

        This queue is used for sending messages from the client to the StatusProcessor (loose coupling).

        ### Arguments:
        * queue: Queue - The queue to which status messages will be sent.
        """
        self._set_data(
            key=_Keys.STATUS_CLIENT_QUEUE,
            value=queue,
            set_default_type=Queue,
        )

    def send_status_message(self, message: str, timeout: float = 10.0) -> None:
        """Send a status message to the StatusProcessor.

        ### Arguments:
        * message: str - The status message content.
        * timeout: float - Duration in seconds for which the message should be displayed (default: 10.0 seconds).
        """
        status_message = StatusMessage(message=message, timeout=float(timeout))
        self.__status_client_queue.put(status_message)

    # #[PRIVATE PROPERTIES]################################################################
    @property
    def __status_client_queue(self) -> Queue:
        """Get the client communication queue.

        This queue is used for sending messages from the client to the StatusProcessor (loose coupling).

        ### Returns:
        Queue - The client communication queue.

        ### Raises:
        * RuntimeError: If client queue is not initialized.
        """
        queue: Optional[Queue] = self._get_data(
            key=_Keys.STATUS_CLIENT_QUEUE, default_value=None
        )
        if queue is None:
            raise Raise.error(
                f"Client queue not properly initialized: {type(queue)}",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return queue


# #[EOF]#######################################################################
