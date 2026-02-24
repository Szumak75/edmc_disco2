# -*- coding: utf-8 -*-
"""
messages.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-02-08

Purpose: Standardized message classes for inter-component communication.
"""

from typing import Optional, List, Dict, Any

from disco2.keys import EDKeys
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData


class _Keys(object, metaclass=ReadOnlyClass):
    """Keys for internal storage."""

    # Current status message keys
    STATUS_MESSAGE: str = "__status_message__"
    STATUS_MESSAGE_TIMEOUT: str = "__status_message_timeout__"


class StatusMessage(BData):
    """Data class for status messages."""

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, message: str, timeout: int = 10) -> None:
        """Initialize the StatusMessage.

        ### Arguments:
        * message: str - The status message content.
        * timeout: int - Duration in seconds for which the message should be displayed (default: 10 seconds).
        """
        # Ensure message is a string and timeout is an integer
        message = message if message else ""
        timeout = timeout if isinstance(timeout, int) else 10

        # Store the message in the data storage using predefined keys
        self._set_data(
            key=_Keys.STATUS_MESSAGE,
            value=message,
            set_default_type=str,
        )
        # Store the timeout with a default value of 10 seconds if not provided
        self._set_data(
            key=_Keys.STATUS_MESSAGE_TIMEOUT,
            value=timeout,
            set_default_type=int,
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def message(self) -> str:
        """Get the status message content.

        ### Returns:
        str - The status message content.
        """
        obj: Optional[str] = self._get_data(key=_Keys.STATUS_MESSAGE, default_value="")
        if obj is None:
            return ""
        return obj

    @property
    def timeout(self) -> int:
        """Get the status message timeout duration.

        ### Returns:
        int - The duration in seconds for which the message should be displayed.
        """
        obj: Optional[int] = self._get_data(
            key=_Keys.STATUS_MESSAGE_TIMEOUT, default_value=10
        )
        if obj is None:
            return 10
        return obj

    # #[PRIVATE METHODS]###################################################################
    def __str__(self) -> str:
        """String representation of the StatusMessage for debugging purposes."""
        return f"StatusMessage(message='{self.message}', timeout={self.timeout})"


# #[EOF]#######################################################################
