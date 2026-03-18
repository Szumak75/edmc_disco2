# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-10-20

Purpose: Helper class for timestamp and date formatting used across the project.
"""

# #[MODULES]###################################################################
import datetime
import time
from inspect import currentframe
from typing import Union

from disco2.jsktoolbox.raisetool import Raise


# #[CLASSES]###################################################################


class DateTimeHelper:
    """Utility class for Elite Dangerous timestamp and date formatting.

    Provides static methods for converting ED journal timestamps (ISO 8601)
    to Unix epoch integers and human-readable date strings.
    """

    # #[STATIC/CLASS METHODS]##################################################
    @staticmethod
    def date_formatter(ts: Union[int, str], game_mode: bool = False) -> str:
        """Convert Elite Dangerous timestamp to human-readable date string.

        Handles both integer timestamps (Unix epoch) and ISO 8601 string
        timestamps. Returns a formatted date string in "YYYY-MM-DD HH:MM:SS"
        format.

        ### Arguments:
        * ts: Union[int, str] - Timestamp as integer or ISO 8601 string format.
        * game_mode: bool - When True, shifts year by +1286 to in-game year.

        ### Returns:
        str - Formatted date string.

        ### Raises:
        * ValueError: If year shift produces an invalid date.
        """
        year_offset: int = 1286
        if isinstance(ts, int):
            dt_obj: datetime.datetime = datetime.datetime.fromtimestamp(ts)
            if game_mode:
                try:
                    dt_obj2: datetime.datetime = dt_obj.replace(
                        year=dt_obj.year + year_offset
                    )
                    dt_obj = dt_obj2
                except ValueError as exc:
                    raise Raise.error(
                        f"Invalid timestamp after year shift: {ts}",
                        ValueError,
                        DateTimeHelper.__name__,
                        currentframe(),
                    ) from exc
            return dt_obj.strftime("%Y-%m-%d %H:%M:%S")
        else:
            str_time: time.struct_time = time.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")
            dt_obj = datetime.datetime(*str_time[:6])
            if game_mode:
                try:
                    dt_obj2 = dt_obj.replace(year=dt_obj.year + year_offset)
                    dt_obj = dt_obj2
                except ValueError as exc:
                    raise Raise.error(
                        f"Invalid timestamp after year shift: {ts}",
                        ValueError,
                        DateTimeHelper.__name__,
                        currentframe(),
                    ) from exc
            return dt_obj.strftime("%Y-%m-%d %H:%M:%S")

    @staticmethod
    def timestamp_formatter(ts: Union[int, str]) -> int:
        """Convert Elite Dangerous timestamp to Unix epoch integer.

        Handles both integer timestamps (already in Unix epoch format) and
        ISO 8601 string timestamps from Elite Dangerous journal events.
        String timestamps are parsed and converted to Unix epoch seconds.

        ### Arguments:
        * ts: Union[int, str] - Timestamp as integer or ISO 8601 string format.

        ### Returns:
        int - Unix epoch timestamp as integer.
        """
        if isinstance(ts, int):
            return ts
        str_time: time.struct_time = time.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")
        dt_obj = datetime.datetime(*str_time[:6])
        return int(dt_obj.timestamp())


# #[EOF]#######################################################################
