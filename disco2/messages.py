# -*- coding: utf-8 -*-
"""
messages.py
Author : Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 8.02.2026, 23:17:25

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


class __StarSystemMessageBase(BData):
    """Base data class for star system messages."""

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def star_system(self) -> str:
        """Get the star system name.

        ### Returns:
        str - The star system name.
        """
        obj: Optional[str] = self._get_data(key=EDKeys.STAR_SYSTEM, default_value="")
        if obj is None:
            return ""
        return obj

    @star_system.setter
    def star_system(self, value: str) -> None:
        """Set the star system name.

        ### Arguments:
        * value: str - The star system name.
        """
        value = value if value else ""
        self._set_data(
            key=EDKeys.STAR_SYSTEM,
            value=value,
            set_default_type=str,
        )

    @property
    def system_address(self) -> int:
        """Get the system address.

        ### Returns:
        int - The system address.
        """
        obj: Optional[int] = self._get_data(key=EDKeys.SYSTEM_ADDRESS, default_value=0)
        if obj is None:
            return 0
        return obj

    @system_address.setter
    def system_address(self, value: int) -> None:
        """Set the system address.

        ### Arguments:
        * value: int - The system address.
        """
        value = value if isinstance(value, int) else 0
        self._set_data(
            key=EDKeys.SYSTEM_ADDRESS,
            value=value,
            set_default_type=int,
        )

    @property
    def star_pos(self) -> List[float]:
        """Get the star position.

        ### Returns:
        List[float] - The star position coordinates [x, y, z].
        """
        obj: Optional[List[float]] = self._get_data(
            key=EDKeys.STAR_POS, default_value=[]
        )
        if obj is None:
            return []
        return obj

    @star_pos.setter
    def star_pos(self, value: List[float]) -> None:
        """Set the star position.

        ### Arguments:
        * value: List[float] - The star position coordinates [x, y, z].
        """
        value = value if isinstance(value, list) else []
        self._set_data(
            key=EDKeys.STAR_POS,
            value=value,
            set_default_type=List[float],
        )

    @property
    def star_class(self) -> str:
        """Get the star class.

        ### Returns:
        str - The star class.
        """
        obj: Optional[str] = self._get_data(key=EDKeys.STAR_CLASS, default_value="")
        if obj is None:
            return ""
        return obj

    @star_class.setter
    def star_class(self, value: str) -> None:
        """Set the star class.

        ### Arguments:
        * value: str - The star class.
        """
        value = value if value else ""
        self._set_data(
            key=EDKeys.STAR_CLASS,
            value=value,
            set_default_type=str,
        )

    # #[PUBLIC METHODS]####################################################################
    def update_from_event(self, journal: Dict[str, Any]) -> None:
        """Update message data from journal event.

        ### Arguments:
        * journal: Dict[str, Any] - The journal event data.
        """
        if not isinstance(journal, dict):
            return

        if EDKeys.STAR_SYSTEM in journal:
            self.star_system = journal[EDKeys.STAR_SYSTEM]

        if EDKeys.SYSTEM_ADDRESS in journal:
            self.system_address = journal[EDKeys.SYSTEM_ADDRESS]

        if EDKeys.STAR_POS in journal:
            self.star_pos = journal[EDKeys.STAR_POS]

        if EDKeys.STAR_CLASS in journal:
            self.star_class = journal[EDKeys.STAR_CLASS]


class CurrentStarSystemMessage(__StarSystemMessageBase):
    """Data class for current star system messages."""
    pass


class JumpToStarSystemMessage(__StarSystemMessageBase):
    """Data class for jump to star system messages."""
    pass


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


# #[EOF]#######################################################################
