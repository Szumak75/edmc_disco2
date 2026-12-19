# -*- coding: utf-8 -*-
"""
messages.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-02-09

Purpose: Standardized message classes for inter-component communication (v2 Architecture).

Defines a hierarchy of typed message classes used for routing data between
plugin components via queues. All message types inherit from DiscoMessage,
which provides unique IDs and timestamps.

Message types:
- DiscoMessage: Base class with id and timestamp.
- RawJournalMessage: Wraps raw EDMC journal event data with commander context.
- DbArchivalMessage: Carries structured data for database persistence.
- ScreenshotProcessingMessage: Carries screenshot metadata for conversion.
- GuiUpdateMessage: Triggers a widget update with key/value payload.
- DbQueryMessage: Sends a query DTO to DbProcessor with a MessageQueue reply.
- SystemSearchMessage: Carries typed scan-search criteria and a one-shot
  MessageQueue reply.
- DbResponseMessage: Returns query results or error from DbProcessor.
- ScanMessage: Carries parsed scan event data (star system, body, coordinates).
- InfoMessage: Display message with optional color/font for the info panel.
- StatusMessage: Transient status bar message with configurable timeout.
- LocationMessage: Carries current/jump-to star system state for GUI routing.
- VesselMessage: Carries full or partial vessel state for the vessel GUI.
- CommanderDataMessage: Carries a commander CAPI snapshot for the commander GUI.
- FleetCarrierDataMessage: Carries a fleet-carrier CAPI snapshot for its GUI.
- NotesUpdateMessage: Requests save/update of a notes record for body or system.
- ProbesMessage: Requests persistence of a probe scan result to TProbes.
"""

from inspect import currentframe
from logging import INFO
from math import isfinite
from typing import Any, Dict, List, Optional, Tuple, Union

import tkinter as tk
from tkinter import font as tkFont

import time
import uuid

from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.raisetool import Raise
from disco2.jsktoolbox.queuetool import Message, MessageQueue
from disco2.keys import EDKeys

from disco2.data import (
    CurrentStarSystem,
    JumpToStarSystem,
    StarSystemData,
    VesselData,
)


class DiscoMessage(BData, Message):
    """Base class for all Disco2 system messages."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for internal storage in message objects."""

        # Base keys
        ID: str = "__dm_id__"
        TIMESTAMP: str = "__dm_timestamp__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self) -> None:
        """Initialize base message with ID and Timestamp."""
        self._set_data(
            key=self.__Keys.ID, value=str(uuid.uuid4()), set_default_type=str
        )
        self._set_data(
            key=self.__Keys.TIMESTAMP, value=time.time(), set_default_type=float
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def id(self) -> str:
        """Get message unique ID.

        ### Returns:
        str - UUID of the message.
        """
        out: Optional[str] = self._get_data(key=self.__Keys.ID)
        if out is None:
            raise Raise.error(
                "Message ID is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    @property
    def timestamp(self) -> float:
        """Get message creation timestamp.

        ### Returns:
        float - Timestamp of creation.
        """
        out: Optional[float] = self._get_data(key=self.__Keys.TIMESTAMP)
        if out is None:
            raise Raise.error(
                "Message timestamp is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out


class RawJournalMessage(DiscoMessage):
    """Message carrying raw journal event data from load.py."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for internal storage in message objects."""

        # RawJournalMessage
        CMDR: str = "__rjm_cmdr__"
        IS_BETA: str = "__rjm_is_beta__"
        RAW_DATA: str = "__rjm_raw_data__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, cmdr: str, is_beta: bool, raw_data: Dict[str, Any]) -> None:
        """Initialize RawJournalMessage.

        ### Arguments:
        * cmdr: str - Commander name.
        * is_beta: bool - Flag indicating if running in beta universe.
        * raw_data: Dict[str, Any] - The raw journal entry.
        """
        super().__init__()
        self._set_data(key=self.__Keys.CMDR, value=cmdr, set_default_type=str)
        self._set_data(key=self.__Keys.IS_BETA, value=is_beta, set_default_type=bool)
        self._set_data(key=self.__Keys.RAW_DATA, value=raw_data, set_default_type=Dict)

    # #[PUBLIC METHODS]####################################################################
    def get_event_type(self) -> str:
        """Helper to get event type from raw data.

        ### Returns:
        str - The event type.
        """
        return self.raw_data.get(EDKeys.EVENT, "")

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def cmdr(self) -> str:
        """Get Commander name.

        ### Returns:
        str - Commander name.
        """
        out: Optional[str] = self._get_data(key=self.__Keys.CMDR)
        if out is None:
            raise Raise.error(
                "Commander name is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    @property
    def is_beta(self) -> bool:
        """Get beta status.

        ### Returns:
        bool - True if beta, False otherwise.
        """
        out: Optional[bool] = self._get_data(key=self.__Keys.IS_BETA)
        if out is None:
            # is_beta defaults to False if not set in some logic? No, constructor sets it.
            # But here we enforce non-None.
            raise Raise.error(
                "Beta status is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    @property
    def raw_data(self) -> Dict[str, Any]:
        """Get raw journal data.

        ### Returns:
        Dict[str, Any] - Raw journal entry.
        """
        out: Optional[Dict[str, Any]] = self._get_data(key=self.__Keys.RAW_DATA)
        if out is None:
            raise Raise.error(
                "Raw data is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    # #[PRIVATE METHODS]###################################################################
    def __str__(self) -> str:
        """String representation for debugging."""
        event_type = self.get_event_type()
        return f"RawJournalMessage(cmdr='{self.cmdr}', is_beta={self.is_beta}, event='{event_type}')"


class DbArchivalMessage(DiscoMessage):
    """Message carrying data to be archived in database."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for internal storage in message objects."""

        # DbArchivalMessage
        DATA: str = "__dam_data__"
        TABLE_NAME: str = "__dam_table_name__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, data: Dict[str, Any]) -> None:
        """Initialize DbArchivalMessage.

        ### Arguments:
        * data: Dict[str, Any] - Data to archive.
        """
        super().__init__()
        self._set_data(key=self.__Keys.DATA, value=data, set_default_type=Dict)

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def data(self) -> Dict[str, Any]:
        """Get data to archive.

        ### Returns:
        Dict[str, Any] - The data dictionary.
        """
        out: Optional[Dict[str, Any]] = self._get_data(key=self.__Keys.DATA)
        if out is None:
            raise Raise.error(
                "Data is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    # #[PRIVATE METHODS]###################################################################
    def __str__(self) -> str:
        """String representation for debugging."""
        return f"DbArchivalMessage(data=...)"


class ScreenshotProcessingMessage(DiscoMessage):
    """Message carrying screenshot metadata for processing."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for internal storage in message objects."""

        # ScreenshotProcessingMessage
        BODY: str = "__spm_body__"
        CMDR: str = "__spm_cmdr__"
        FILENAME: str = "__spm_filename__"
        HEIGHT: str = "__spm_height__"
        TIMESTAMP: str = "__spm_timestamp__"
        SYSTEM: str = "__spm_system__"
        WIDTH: str = "__spm_width__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(
        self,
        filename: str,
        width: int,
        height: int,
        system: str,
        body: str,
        cmdr: str,
        timestamp: str,
    ) -> None:
        """Initialize ScreenshotProcessingMessage.

        ### Arguments:
        * filename: str - Screenshot filename.
        * width: int - Screenshot width.
        * height: int - Screenshot height.
        * system: str - System name.
        * body: str - Body name.
        * cmdr: str - Commander name.
        * timestamp: str - Event timestamp (ISO 8601 string).
        """
        super().__init__()
        self._set_data(key=self.__Keys.FILENAME, value=filename, set_default_type=str)
        self._set_data(key=self.__Keys.WIDTH, value=width, set_default_type=int)
        self._set_data(key=self.__Keys.HEIGHT, value=height, set_default_type=int)
        self._set_data(key=self.__Keys.SYSTEM, value=system, set_default_type=str)
        self._set_data(key=self.__Keys.BODY, value=body, set_default_type=str)
        self._set_data(key=self.__Keys.CMDR, value=cmdr, set_default_type=str)
        self._set_data(key=self.__Keys.TIMESTAMP, value=timestamp, set_default_type=str)

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def event_timestamp(self) -> str:
        """Get event timestamp.

        ### Returns:
        str - Event timestamp string.
        """
        out: Optional[str] = self._get_data(key=self.__Keys.TIMESTAMP)
        if out is None:
            raise Raise.error(
                "Event timestamp is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    @property
    def body(self) -> str:
        """Get body name.

        ### Returns:
        str - Body name.
        """
        out: Optional[str] = self._get_data(key=self.__Keys.BODY)
        if out is None:
            raise Raise.error(
                "Body name is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    @property
    def cmdr(self) -> str:
        """Get commander name.

        ### Returns:
        str - Commander name.
        """
        out: Optional[str] = self._get_data(key=self.__Keys.CMDR)
        if out is None:
            raise Raise.error(
                "Commander name is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    @property
    def filename(self) -> str:
        """Get filename.

        ### Returns:
        str - Filename.
        """
        out: Optional[str] = self._get_data(key=self.__Keys.FILENAME)
        if out is None:
            raise Raise.error(
                "Filename is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    @property
    def height(self) -> int:
        """Get screenshot height.

        ### Returns:
        int - Screenshot height.
        """
        out: Optional[int] = self._get_data(key=self.__Keys.HEIGHT)
        if out is None:
            raise Raise.error(
                "Height is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    @property
    def system(self) -> str:
        """Get system name.

        ### Returns:
        str - System name.
        """
        out: Optional[str] = self._get_data(key=self.__Keys.SYSTEM)
        if out is None:
            raise Raise.error(
                "System name is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    @property
    def width(self) -> int:
        """Get screenshot width.

        ### Returns:
        int - Screenshot width.
        """
        out: Optional[int] = self._get_data(key=self.__Keys.WIDTH)
        if out is None:
            raise Raise.error(
                "Width is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    # #[PRIVATE METHODS]###################################################################
    def __str__(self) -> str:
        """String representation for debugging."""
        return (
            f"ScreenshotProcessingMessage(filename={self.filename}, "
            f"system={self.system}, body={self.body}, cmdr={self.cmdr}, "
            f"timestamp={self.event_timestamp})"
        )


class GuiUpdateMessage(DiscoMessage):
    """Message carrying data to update a specific GUI element."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for internal storage in message objects."""

        # GuiUpdateMessage
        WIDGET_ID: str = "__gum_widget_id__"
        KEY: str = "__gum_key__"
        VALUE: str = "__gum_value__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, widget_id: str, key: str, value: Any) -> None:
        """Initialize GuiUpdateMessage.

        ### Arguments:
        * widget_id: str - Target widget ID.
        * key: str - Property key to update.
        * value: Any - New value.
        """
        super().__init__()
        self._set_data(key=self.__Keys.WIDGET_ID, value=widget_id, set_default_type=str)
        self._set_data(key=self.__Keys.KEY, value=key, set_default_type=str)
        # Value can be any type, so we don't set default type strictly or use Any if supported
        self._set_data(key=self.__Keys.VALUE, value=value)

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def key(self) -> str:
        """Get update key.

        ### Returns:
        str - Update key.
        """
        out: Optional[str] = self._get_data(key=self.__Keys.KEY)
        if out is None:
            raise Raise.error(
                "Key is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    @property
    def value(self) -> Any:
        """Get update value.

        ### Returns:
        Any - Update value.
        """
        # Value can be None, so no None check here unless we decide Value cannot be None.
        # But Any implies it can be anything. However, _get_data returns Optional[Any] which is Any.
        return self._get_data(key=self.__Keys.VALUE)

    @property
    def widget_id(self) -> str:
        """Get widget ID.

        ### Returns:
        str - Widget ID.
        """
        out: Optional[str] = self._get_data(key=self.__Keys.WIDGET_ID)
        if out is None:
            raise Raise.error(
                "Widget ID is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    # #[PRIVATE METHODS]###################################################################
    def __str__(self) -> str:
        """String representation for debugging."""
        return f"GuiUpdateMessage(widget_id='{self.widget_id}', key='{self.key}', value={self.value})"


class GuiRefreshMessage(DiscoMessage):
    """Message to trigger a full GUI refresh, optionally with a target star system."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for internal storage in message objects."""

        SYSTEM_ADDRESS: str = "__grm_system_address__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, system_address: int) -> None:
        """Initialize GuiRefreshMessage.

        ### Arguments:
        * system_address: int - The system address to refresh the GUI to.
        """
        super().__init__()
        self._set_data(
            key=self.__Keys.SYSTEM_ADDRESS,
            value=system_address,
            set_default_type=int,
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def system_address(self) -> int:
        """Get target system address for refresh.

        ### Returns:
        int - Target system address.
        """
        out: Optional[int] = self._get_data(key=self.__Keys.SYSTEM_ADDRESS)
        if out is None:
            raise Raise.error(
                "System address is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    # #[PRIVATE METHODS]###################################################################
    def __str__(self) -> str:
        """String representation for debugging."""
        return f"GuiRefreshMessage(system_address={self.system_address})"


class DbQueryMessage(DiscoMessage):
    """Message carrying a database query request."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for internal storage in message objects."""

        # DbQueryMessage
        QUERY_OBJECT: str = "__dqm_query_object__"
        REPLY_QUEUE: str = "__dqm_reply_queue__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, query_object: Any, reply_queue: MessageQueue) -> None:
        """Initialize DbQueryMessage.

        ### Arguments:
        * query_object: Any - The query parameters/object.
        * reply_queue: MessageQueue - Queue for the response.
        """
        super().__init__()
        # query_object can be any DTO class
        self._set_data(key=self.__Keys.QUERY_OBJECT, value=query_object)
        self._set_data(
            key=self.__Keys.REPLY_QUEUE,
            value=reply_queue,
            set_default_type=None,
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def query_object(self) -> Any:
        """Get query object.

        ### Returns:
        Any - The query object.
        """
        return self._get_data(key=self.__Keys.QUERY_OBJECT)

    @property
    def reply_queue(self) -> MessageQueue:
        """Get reply queue.

        ### Returns:
        MessageQueue - The reply queue.
        """
        out: Optional[MessageQueue] = self._get_data(key=self.__Keys.REPLY_QUEUE)
        if out is None:
            raise Raise.error(
                "Reply queue is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    # #[PRIVATE METHODS]###################################################################
    def __str__(self) -> str:
        """String representation for debugging."""
        return f"DbQueryMessage(query_object={self.query_object})"


class SystemSearchMessage(DiscoMessage):
    """Request a paginated search for systems with incomplete scan data."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for internal storage in the message."""

        CENTER_POSITION: str = "__ssm_center_position__"
        PAGE: str = "__ssm_page__"
        PAGE_SIZE: str = "__ssm_page_size__"
        RADIUS_LY: str = "__ssm_radius_ly__"
        REPLY_QUEUE: str = "__ssm_reply_queue__"
        SEARCH_ALL: str = "__ssm_search_all__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(
        self,
        center_position: Optional[Tuple[float, float, float]],
        radius_ly: float,
        search_all: bool,
        page: int,
        page_size: int,
        reply_queue: MessageQueue,
    ) -> None:
        """Initialize a typed system search request.

        ### Arguments:
        * center_position: Optional[Tuple[float, float, float]] - Search center.
        * radius_ly: float - Search radius in light-years.
        * search_all: bool - Search the entire database when True.
        * page: int - One-based result page.
        * page_size: int - Maximum results per page.
        * reply_queue: MessageQueue - One-shot queue for the database response.

        ### Raises:
        * ValueError: If search criteria or pagination values are invalid.
        """
        super().__init__()
        if not isinstance(search_all, bool):
            raise ValueError("search_all must be a bool")
        if not isinstance(radius_ly, (int, float)) or isinstance(radius_ly, bool):
            raise ValueError("radius_ly must be numeric")
        if not isfinite(radius_ly) or radius_ly < 0:
            raise ValueError("radius_ly must be finite and non-negative")
        if center_position is not None and (
            len(center_position) != 3
            or any(
                not isinstance(value, (int, float))
                or isinstance(value, bool)
                or not isfinite(value)
                for value in center_position
            )
        ):
            raise ValueError("center_position must contain three finite numbers")
        if not search_all and center_position is None:
            raise ValueError("center_position is required for radius searches")
        if not isinstance(page, int) or isinstance(page, bool) or page < 1:
            raise ValueError("page must be a positive integer")
        if (
            not isinstance(page_size, int)
            or isinstance(page_size, bool)
            or not 1 <= page_size <= 500
        ):
            raise ValueError("page_size must be between 1 and 500")
        if not isinstance(reply_queue, MessageQueue):
            raise ValueError("reply_queue must be a MessageQueue")

        self._set_data(
            key=self.__Keys.CENTER_POSITION,
            value=center_position,
            set_default_type=Optional[Tuple[float, float, float]],
        )
        self._set_data(
            key=self.__Keys.RADIUS_LY, value=float(radius_ly), set_default_type=float
        )
        self._set_data(
            key=self.__Keys.SEARCH_ALL, value=search_all, set_default_type=bool
        )
        self._set_data(key=self.__Keys.PAGE, value=page, set_default_type=int)
        self._set_data(key=self.__Keys.PAGE_SIZE, value=page_size, set_default_type=int)
        self._set_data(
            key=self.__Keys.REPLY_QUEUE,
            value=reply_queue,
            set_default_type=None,
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def center_position(self) -> Optional[Tuple[float, float, float]]:
        """Get the search center coordinates.

        ### Returns:
        Optional[Tuple[float, float, float]] - Search center or None.
        """
        out = self._get_data(key=self.__Keys.CENTER_POSITION)
        if out is None:
            return None
        if (
            not isinstance(out, tuple)
            or len(out) != 3
            or any(
                not isinstance(value, (int, float))
                or isinstance(value, bool)
                or not isfinite(value)
                for value in out
            )
        ):
            return None
        return out

    @property
    def page(self) -> int:
        """Get the requested result page.

        ### Returns:
        int - One-based page number.
        """
        out: Optional[int] = self._get_data(key=self.__Keys.PAGE)
        if out is None:
            raise Raise.error(
                "Page number is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    @property
    def page_size(self) -> int:
        """Get the maximum results per page.

        ### Returns:
        int - Page size.
        """
        out = self._get_data(key=self.__Keys.PAGE_SIZE)
        if out is None:
            raise Raise.error(
                "Page size is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    @property
    def radius_ly(self) -> float:
        """Get the search radius.

        ### Returns:
        float - Radius in light-years.
        """
        out = self._get_data(key=self.__Keys.RADIUS_LY)
        if out is None:
            raise Raise.error(
                "Radius is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    @property
    def reply_queue(self) -> MessageQueue:
        """Get the one-shot response queue.

        ### Returns:
        MessageQueue - Queue receiving a DbResponseMessage.
        """
        out = self._get_data(key=self.__Keys.REPLY_QUEUE)
        if out is None:
            raise Raise.error(
                "Reply queue is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    @property
    def search_all(self) -> bool:
        """Determine whether the whole database should be searched.

        ### Returns:
        bool - True for an unrestricted database search.
        """
        out = self._get_data(key=self.__Keys.SEARCH_ALL)
        if out is None:
            raise Raise.error(
                "Search all is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out


class DbResponseMessage(DiscoMessage):
    """Message carrying response from database processor."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for internal storage in message objects."""

        # DbResponseMessage
        DATA: str = "__drm_data__"
        ERROR_MSG: str = "__drm_error_msg__"
        STATUS: str = "__drm_status__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(
        self,
        status: str,
        data: Optional[Union[Dict, List[Dict]]] = None,
        error_msg: Optional[str] = None,
    ) -> None:
        """Initialize DbResponseMessage.

        ### Arguments:
        * status: str - Status code (e.g. "OK", "ERROR").
        * data: Optional[Union[Dict, List[Dict]]] - Response data.
        * error_msg: Optional[str] - Error message if status is ERROR.
        """
        super().__init__()
        self._set_data(key=self.__Keys.STATUS, value=status, set_default_type=str)
        self._set_data(
            key=self.__Keys.DATA,
            value=data,
            set_default_type=Optional[Union[Dict, List[Dict]]],
        )
        self._set_data(
            key=self.__Keys.ERROR_MSG, value=error_msg, set_default_type=Optional[str]
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def data(self) -> Optional[Union[Dict, List[Dict]]]:
        """Get response data.

        ### Returns:
        Optional[Union[Dict, List[Dict]]] - The data or None.
        """
        # Return type is Optional, so direct return is fine
        return self._get_data(key=self.__Keys.DATA)

    @property
    def error_msg(self) -> Optional[str]:
        """Get error message.

        ### Returns:
        Optional[str] - Error message or None.
        """
        # Return type is Optional, so direct return is fine
        return self._get_data(key=self.__Keys.ERROR_MSG)

    @property
    def status(self) -> str:
        """Get status.

        ### Returns:
        str - Status code.
        """
        out: Optional[str] = self._get_data(key=self.__Keys.STATUS)
        if out is None:
            raise Raise.error(
                "Status is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    # #[PRIVATE METHODS]###################################################################
    def __str__(self) -> str:
        """String representation for debugging."""
        return (
            f"DbResponseMessage(status='{self.status}', error_msg='{self.error_msg}')"
        )


class ScanMessage(DiscoMessage):
    """Message carrying normalized scan data (DTO) for Live Feed."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for internal storage in message objects."""

        # ScanMessage (Live Feed)
        STAR_SYSTEM: str = "__sm_star_system__"
        SYSTEM_ADDRESS: str = "__sm_system_address__"
        STAR_POS: str = "__sm_star_pos__"
        SCAN_DATA: str = "__sm_scan_data__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(
        self,
        star_system: str,
        system_address: int,
        star_pos: List[float],
        scan_data: Dict[str, Any],
    ) -> None:
        """Initialize ScanMessage.

        ### Arguments:
        * star_system: str - System name.
        * system_address: int - System address (64-bit).
        * star_pos: List[float] - Coordinates [x, y, z].
        * scan_data: Dict[str, Any] - Full scan event data.
        """
        super().__init__()
        self._set_data(
            key=self.__Keys.STAR_SYSTEM, value=star_system, set_default_type=str
        )
        self._set_data(
            key=self.__Keys.SYSTEM_ADDRESS, value=system_address, set_default_type=int
        )
        self._set_data(
            key=self.__Keys.STAR_POS, value=star_pos, set_default_type=List[float]
        )
        self._set_data(
            key=self.__Keys.SCAN_DATA, value=scan_data, set_default_type=Dict
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def scan_data(self) -> Dict[str, Any]:
        """Get full scan event data.

        ### Returns:
        Dict[str, Any] - Scan data.
        """
        out: Optional[Dict[str, Any]] = self._get_data(key=self.__Keys.SCAN_DATA)
        if out is None:
            raise Raise.error(
                "Scan data is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    @property
    def star_pos(self) -> List[float]:
        """Get star position.

        ### Returns:
        List[float] - [x, y, z].
        """
        out: Optional[List[float]] = self._get_data(key=self.__Keys.STAR_POS)
        if out is None:
            raise Raise.error(
                "Star position is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    @property
    def star_system(self) -> str:
        """Get star system name.

        ### Returns:
        str - System name.
        """
        out: Optional[str] = self._get_data(key=self.__Keys.STAR_SYSTEM)
        if out is None:
            raise Raise.error(
                "Star system name is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    @property
    def system_address(self) -> int:
        """Get system address.

        ### Returns:
        int - System address.
        """
        out: Optional[int] = self._get_data(key=self.__Keys.SYSTEM_ADDRESS)
        if out is None:
            raise Raise.error(
                "System address is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    # #[PUBLIC METHODS]####################################################################
    def __str__(self) -> str:
        """String representation for debugging."""
        return (
            f"ScanMessage(star_system={self.star_system}, "
            f"system_address={self.system_address}, "
            f"star_pos={self.star_pos})"
        )


class InfoMessage(DiscoMessage):
    """Message carrying informational updates for GUI."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for internal storage in message objects."""

        # InfoMessage
        INFO_MSG: str = "__im_info_msg__"
        INFO_BG: str = "__im_info_bg__"
        INFO_FG: str = "__im_info_fg__"
        INFO_FONT: str = "__im_info_font__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(
        self,
        message: Union[str, tk.StringVar],
        font: Optional[Union[str, tkFont.Font]] = None,
        foreground_color: Optional[str] = None,
        background_color: Optional[str] = None,
    ) -> None:
        """Initialize InfoMessage.

        ### Arguments:
        * message: Union[str, tk.StringVar] - The informational message to display.
        * font: Optional[Union[str, tkFont.Font]] - Optional font for the message.
        * foreground_color: Optional[str] - Optional foreground color (e.g. "#RRGGBB").
        * background_color: Optional[str] - Optional background color (e.g. "#RRGGBB").
        """
        super().__init__()
        self._set_data(
            key=self.__Keys.INFO_MSG,
            value=message,
            set_default_type=Union[str, tk.StringVar],
        )
        self._set_data(
            key=self.__Keys.INFO_BG,
            value=background_color,
            set_default_type=Optional[str],
        )
        self._set_data(
            key=self.__Keys.INFO_FG,
            value=foreground_color,
            set_default_type=Optional[str],
        )
        self._set_data(
            key=self.__Keys.INFO_FONT,
            value=font,
            set_default_type=Optional[Union[str, tkFont.Font]],
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def message(self) -> Union[str, tk.StringVar]:
        """Get informational message text.

        ### Returns:
        Union[str, tk.StringVar] - The message.
        """
        out: Optional[Union[str, tk.StringVar]] = self._get_data(
            key=self.__Keys.INFO_MSG
        )
        if out is None:
            raise Raise.error(
                "Info message is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    @property
    def background_color(self) -> Optional[str]:
        """Get background color.

        ### Returns:
        Optional[str] - Background color or None.
        """
        return self._get_data(key=self.__Keys.INFO_BG)

    @property
    def foreground_color(self) -> Optional[str]:
        """Get foreground color.

        ### Returns:
        Optional[str] - Foreground color or None.
        """
        return self._get_data(key=self.__Keys.INFO_FG)

    @property
    def font(self) -> Optional[Union[str, tkFont.Font]]:
        """Get font.

        ### Returns:
        Optional[Union[str, tkFont.Font]] - Font or None.
        """
        return self._get_data(key=self.__Keys.INFO_FONT)

    # #[PRIVATE METHODS]###################################################################
    def __str__(self) -> str:
        """String representation for debugging."""
        return (
            f"InfoMessage(message='{self.message}', "
            f"background_color='{self.background_color}', "
            f"foreground_color='{self.foreground_color}', "
            f"font='{self.font}')"
        )


class StatusMessage(DiscoMessage):
    """Message carrying status bar updates."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for internal storage in message objects."""

        # StatusMessage
        MESSAGE: str = "__stm_message__"
        TIMEOUT: str = "__stm_timeout__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, message: str, timeout: float = 5.0) -> None:
        """Initialize StatusMessage.

        ### Arguments:
        * message: str - The message to display.
        * timeout: float - Display duration in seconds.
        """
        super().__init__()
        self._set_data(key=self.__Keys.MESSAGE, value=message, set_default_type=str)
        self._set_data(
            key=self.__Keys.TIMEOUT, value=float(timeout), set_default_type=float
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def message(self) -> str:
        """Get status message text.

        ### Returns:
        str - The message.
        """
        out: Optional[str] = self._get_data(key=self.__Keys.MESSAGE)
        if out is None:
            raise Raise.error(
                "Message is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    @property
    def timeout(self) -> float:
        """Get timeout.

        ### Returns:
        float - Timeout in seconds.
        """
        out: Optional[float] = self._get_data(key=self.__Keys.TIMEOUT)
        if out is None:
            raise Raise.error(
                "Timeout is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    # #[PRIVATE METHODS]###################################################################
    def __str__(self) -> str:
        """String representation for debugging."""
        return f"StatusMessage(message='{self.message}', timeout={self.timeout})"


class LocationMessage(DiscoMessage):
    """Message carrying location updates for GUI."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for internal storage in message objects."""

        STAR_SYSTEM: str = "__lm_star_system__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, star_system: Union[CurrentStarSystem, JumpToStarSystem]) -> None:
        """Initialize LocationMessage.

        ### Arguments:
        * star_system: Union[CurrentStarSystem, JumpToStarSystem] - Current/jump-to star system.
        """
        super().__init__()
        self._set_data(
            key=self.__Keys.STAR_SYSTEM,
            value=star_system,
            set_default_type=Union[CurrentStarSystem, JumpToStarSystem],
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def star_system(self) -> Union[CurrentStarSystem, JumpToStarSystem]:
        """Get current/jump-to star system.

        ### Returns:
        Union[CurrentStarSystem, JumpToStarSystem] - Star system.
        """
        out: Optional[Union[CurrentStarSystem, JumpToStarSystem]] = self._get_data(
            key=self.__Keys.STAR_SYSTEM
        )
        if out is None:
            raise Raise.error(
                "Star system is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    # #[PRIVATE METHODS]###################################################################
    def __str__(self) -> str:
        """String representation for debugging."""
        return f"LocationMessage(star_system={self.star_system})"


class VesselMessage(DiscoMessage):
    """Message carrying partial or full VesselData updates for the GUI."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for internal storage in message objects."""

        VESSEL_DATA: str = "__vm_vessel_data__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, vessel_data: VesselData) -> None:
        """Initialize VesselMessage.

        ### Arguments:
        * vessel_data: VesselData - Partial or full vessel update payload.
        """
        super().__init__()
        self._set_data(
            key=self.__Keys.VESSEL_DATA,
            value=vessel_data,
            set_default_type=VesselData,
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def vessel_data(self) -> VesselData:
        """Get the vessel payload.

        ### Returns:
        VesselData - Partial or full vessel update payload.
        """
        out: Optional[VesselData] = self._get_data(key=self.__Keys.VESSEL_DATA)
        if out is None:
            raise Raise.error(
                "Vessel data is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return out

    # #[PRIVATE METHODS]###################################################################
    def __str__(self) -> str:
        """String representation for debugging."""
        return f"VesselMessage(event={self.vessel_data.event})"


class NotesUpdateMessage(DiscoMessage):
    """Message requesting save/update of a notes record for a body or system.

    If ``body_id`` is None the note belongs to the star system;
    if ``body_id`` is set the note belongs to that body within the system.
    """

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for internal storage in message objects."""

        # NotesUpdateMessage
        NOTE_BODY_ID: str = "__num_note_body_id__"
        NOTE_STAR_SYSTEM_NAME: str = "__num_note_star_system_name__"
        NOTE_SYSTEM_ADDRESS: str = "__num_note_system_address__"
        NOTE_TEXT: str = "__num_note_text__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(
        self,
        system_address: int,
        star_system_name: str,
        note_text: str,
        body_id: Optional[int] = None,
    ) -> None:
        """Initialize NotesUpdateMessage.

        ### Arguments:
        * system_address: int - System address used for DB lookup.
        * star_system_name: str - System name used to trigger GUI refresh.
        * note_text: str - Note text to save.
        * body_id: Optional[int] - Body ID; None means system note. Defaults to None.
        """
        super().__init__()
        self._set_data(
            key=self.__Keys.NOTE_SYSTEM_ADDRESS,
            value=system_address,
            set_default_type=int,
        )
        self._set_data(
            key=self.__Keys.NOTE_STAR_SYSTEM_NAME,
            value=star_system_name,
            set_default_type=str,
        )
        self._set_data(key=self.__Keys.NOTE_TEXT, value=note_text, set_default_type=str)
        self._set_data(
            key=self.__Keys.NOTE_BODY_ID, value=body_id, set_default_type=Optional[int]
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def body_id(self) -> Optional[int]:
        """Get the body ID (None for system-level note).

        ### Returns:
        Optional[int] - Body ID or None.
        """
        return self._get_data(key=self.__Keys.NOTE_BODY_ID)

    @property
    def note_text(self) -> str:
        """Get the note text to save.

        ### Returns:
        str - The note text.
        """
        value: Optional[str] = self._get_data(key=self.__Keys.NOTE_TEXT)
        if value is None:
            return ""
        return value

    @property
    def star_system_name(self) -> str:
        """Get the star system name for ScanMessage trigger.

        ### Returns:
        str - The star system name.
        """
        value: Optional[str] = self._get_data(key=self.__Keys.NOTE_STAR_SYSTEM_NAME)
        if value is None:
            return ""
        return value

    @property
    def system_address(self) -> int:
        """Get the system address.

        ### Returns:
        int - The system address.
        """
        value: Optional[int] = self._get_data(key=self.__Keys.NOTE_SYSTEM_ADDRESS)
        if value is None:
            raise Raise.error(
                "system_address is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return value

    # #[PRIVATE METHODS]###################################################################
    def __str__(self) -> str:
        """String representation for debugging."""
        return (
            f"NotesUpdateMessage(system_address={self.system_address}, "
            f"body_id={self.body_id})"
        )


class ProbesMessage(DiscoMessage):
    """Message requesting persistence of a probe scan result to TProbes."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for internal storage in message objects."""

        # ProbesMessage
        PROBES_COUNT: str = "__pm_probes_count__"
        PROBES_RADIUS: str = "__pm_probes_radius__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, radius: float, count: int) -> None:
        """Initialize ProbesMessage.

        ### Arguments:
        * radius: float - Body radius in km.
        * count: int - Number of probes used.
        """
        super().__init__()
        self._set_data(
            key=self.__Keys.PROBES_RADIUS, value=radius, set_default_type=float
        )
        self._set_data(key=self.__Keys.PROBES_COUNT, value=count, set_default_type=int)

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def count(self) -> int:
        """Get the probe count.

        ### Returns:
        int - Number of probes used.
        """
        value: Optional[int] = self._get_data(key=self.__Keys.PROBES_COUNT)
        if value is None:
            return 0
        return value

    @property
    def radius(self) -> float:
        """Get the body radius.

        ### Returns:
        float - Body radius in km.
        """
        value: Optional[float] = self._get_data(key=self.__Keys.PROBES_RADIUS)
        if value is None:
            return 0.0
        return value

    # #[PRIVATE METHODS]###################################################################
    def __str__(self) -> str:
        """String representation for debugging."""
        return f"ProbesMessage(radius={self.radius}, count={self.count})"


class CapiDataMessage(DiscoMessage):
    """Message carrying raw CAPI data from EDMC callbacks.

    Used to transport Fleet Carrier or Commander data received from EDMC's
    capi_fleetcarrier() and cmdr_data() callbacks to the CapiDiagnosticProcessor
    for diagnostic logging.
    """

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for CapiDataMessage internal storage."""

        DATA: str = "__cdm_data__"
        EVENT: str = "__cdm_event__"
        IS_BETA: str = "__cdm_is_beta__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, event: str, data: Dict[str, Any], is_beta: bool = False) -> None:
        """Initialize CapiDataMessage.

        ### Arguments:
        * event: str - Event identifier (e.g. 'fc_data', 'cmdr_data').
        * data: Dict[str, Any] - The raw CAPI data payload.
        * is_beta: bool - True if the game is running in beta mode. Defaults to False.
        """
        super().__init__()
        self._set_data(key=self.__Keys.EVENT, value=event, set_default_type=str)
        self._set_data(key=self.__Keys.DATA, value=data, set_default_type=Dict)
        self._set_data(key=self.__Keys.IS_BETA, value=is_beta, set_default_type=bool)

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def data(self) -> Dict[str, Any]:
        """Get raw CAPI data payload.

        ### Returns:
        Dict[str, Any] - The CAPI data payload.
        """
        value: Optional[Dict[str, Any]] = self._get_data(key=self.__Keys.DATA)
        if value is None:
            return {}
        return value

    @property
    def event(self) -> str:
        """Get event identifier.

        ### Returns:
        str - Event identifier string.
        """
        value: Optional[str] = self._get_data(key=self.__Keys.EVENT)
        if value is None:
            return ""
        return value

    @property
    def is_beta(self) -> bool:
        """Get beta mode flag.

        ### Returns:
        bool - True if running in beta mode.
        """
        value: Optional[bool] = self._get_data(key=self.__Keys.IS_BETA)
        if value is None:
            return False
        return value

    # #[PRIVATE METHODS]###################################################################
    def __str__(self) -> str:
        """String representation for debugging."""
        return f"CapiDataMessage(event={self.event}, is_beta={self.is_beta})"


class CommanderDataMessage(DiscoMessage):
    """Message carrying a commander CAPI snapshot for GUI presentation."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for CommanderDataMessage internal storage."""

        DATA: str = "__cmd_data__"
        IS_BETA: str = "__cmd_is_beta__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, data: Dict[str, Any], is_beta: bool = False) -> None:
        """Initialize CommanderDataMessage.

        ### Arguments:
        * data: Dict[str, Any] - Commander CAPI snapshot.
        * is_beta: bool - True if the snapshot comes from the beta universe.
        """
        super().__init__()
        self._set_data(key=self.__Keys.DATA, value=data, set_default_type=Dict)
        self._set_data(key=self.__Keys.IS_BETA, value=is_beta, set_default_type=bool)

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def data(self) -> Dict[str, Any]:
        """Get the commander CAPI snapshot.

        ### Returns:
        Dict[str, Any] - Commander snapshot data.
        """
        value: Optional[Dict[str, Any]] = self._get_data(key=self.__Keys.DATA)
        if value is None:
            return {}
        return value

    @property
    def is_beta(self) -> bool:
        """Get the beta-universe flag.

        ### Returns:
        bool - True when the snapshot comes from the beta universe.
        """
        value: Optional[bool] = self._get_data(key=self.__Keys.IS_BETA)
        if value is None:
            return False
        return value

    # #[PRIVATE METHODS]###################################################################
    def __str__(self) -> str:
        """String representation for debugging."""
        return f"CommanderDataMessage(is_beta={self.is_beta})"


class FleetCarrierDataMessage(DiscoMessage):
    """Message carrying a fleet-carrier CAPI snapshot for GUI presentation."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for FleetCarrierDataMessage internal storage."""

        DATA: str = "__fcd_data__"
        IS_BETA: str = "__fcd_is_beta__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, data: Dict[str, Any], is_beta: bool = False) -> None:
        """Initialize FleetCarrierDataMessage.

        ### Arguments:
        * data: Dict[str, Any] - Fleet-carrier CAPI snapshot.
        * is_beta: bool - True if the snapshot comes from the beta universe.
        """
        super().__init__()
        self._set_data(key=self.__Keys.DATA, value=data, set_default_type=Dict)
        self._set_data(key=self.__Keys.IS_BETA, value=is_beta, set_default_type=bool)

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def data(self) -> Dict[str, Any]:
        """Get the fleet-carrier CAPI snapshot.

        ### Returns:
        Dict[str, Any] - Fleet-carrier snapshot data.
        """
        value: Optional[Dict[str, Any]] = self._get_data(key=self.__Keys.DATA)
        if value is None:
            return {}
        return value

    @property
    def is_beta(self) -> bool:
        """Get the beta-universe flag.

        ### Returns:
        bool - True when the snapshot comes from the beta universe.
        """
        value: Optional[bool] = self._get_data(key=self.__Keys.IS_BETA)
        if value is None:
            return False
        return value

    # #[PRIVATE METHODS]###################################################################
    def __str__(self) -> str:
        """String representation for debugging."""
        return f"FleetCarrierDataMessage(is_beta={self.is_beta})"


# #[EOF]#############################################################################
