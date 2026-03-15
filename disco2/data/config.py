# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-03-14

Purpose: Configuration data structure for the disco2 plugin.
"""

from inspect import currentframe
from typing import Optional

from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.raisetool import Raise


class Configuration(BData):
    """Data structure representing plugin configuration."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for Configuration BData storage."""

        CONF_EXAMPLE_SETTINGS: str = "__conf_example_settings__"
        WINDOW_HEIGHT: str = "__window_height__"
        WINDOW_WIDTH: str = "__window_width__"
        WINDOW_X: str = "__window_x__"
        WINDOW_Y: str = "__window_y__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self) -> None:
        """Initialize the Configuration data structure."""
        self._set_data(
            key=self.__Keys.CONF_EXAMPLE_SETTINGS, value=False, set_default_type=bool
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def example_setting(self) -> bool:
        """Get the example setting.

        ### Returns:
        bool - The current value of the example setting.

        ### Raises:
        * RuntimeError: If example_setting is None (unexpected state).
        """
        data: Optional[bool] = self._get_data(
            key=self.__Keys.CONF_EXAMPLE_SETTINGS, default_value=None
        )
        if data is None:
            raise Raise.error(
                "Configuration.example_setting is None, expected bool.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return data

    @example_setting.setter
    def example_setting(self, value: bool) -> None:
        """Set the example setting.

        ### Arguments:
        * value: bool - The new value for the example setting.

        ### Raises:
        * TypeError: If value is not a bool.
        """
        if not isinstance(value, bool):
            raise Raise.error(
                f"Configuration.example_setting expected bool, got {type(value)}.",
                TypeError,
                self._c_name,
                currentframe=currentframe(),
            )
        self._set_data(key=self.__Keys.CONF_EXAMPLE_SETTINGS, value=value)

    @property
    def window_height(self) -> Optional[int]:
        """Get window height.

        ### Returns:
        Optional[int] - The window height in pixels, or None if not set.
        """
        return self._get_data(key=self.__Keys.WINDOW_HEIGHT, default_value=None)

    @window_height.setter
    def window_height(self, value: Optional[int]) -> None:
        """Set window height.

        ### Arguments:
        * value: Optional[int] - The window height in pixels, or None.

        ### Raises:
        * TypeError: If value is not int or None.
        """
        if value is not None and not isinstance(value, int):
            raise Raise.error(
                f"Configuration.window_height expected int or None, got {type(value)}.",
                TypeError,
                self._c_name,
                currentframe=currentframe(),
            )
        self._set_data(
            key=self.__Keys.WINDOW_HEIGHT, value=value, set_default_type=Optional[int]
        )

    @property
    def window_width(self) -> Optional[int]:
        """Get window width.

        ### Returns:
        Optional[int] - The window width in pixels, or None if not set.
        """
        return self._get_data(key=self.__Keys.WINDOW_WIDTH, default_value=None)

    @window_width.setter
    def window_width(self, value: Optional[int]) -> None:
        """Set window width.

        ### Arguments:
        * value: Optional[int] - The window width in pixels, or None.

        ### Raises:
        * TypeError: If value is not int or None.
        """
        if value is not None and not isinstance(value, int):
            raise Raise.error(
                f"Configuration.window_width expected int or None, got {type(value)}.",
                TypeError,
                self._c_name,
                currentframe=currentframe(),
            )
        self._set_data(
            key=self.__Keys.WINDOW_WIDTH, value=value, set_default_type=Optional[int]
        )

    @property
    def window_x(self) -> Optional[int]:
        """Get window X position.

        ### Returns:
        Optional[int] - The window X coordinate, or None if not set.
        """
        return self._get_data(key=self.__Keys.WINDOW_X, default_value=None)

    @window_x.setter
    def window_x(self, value: Optional[int]) -> None:
        """Set window X position.

        ### Arguments:
        * value: Optional[int] - The window X coordinate, or None.

        ### Raises:
        * TypeError: If value is not int or None.
        """
        if value is not None and not isinstance(value, int):
            raise Raise.error(
                f"Configuration.window_x expected int or None, got {type(value)}.",
                TypeError,
                self._c_name,
                currentframe=currentframe(),
            )
        self._set_data(
            key=self.__Keys.WINDOW_X, value=value, set_default_type=Optional[int]
        )

    @property
    def window_y(self) -> Optional[int]:
        """Get window Y position.

        ### Returns:
        Optional[int] - The window Y coordinate, or None if not set.
        """
        return self._get_data(key=self.__Keys.WINDOW_Y, default_value=None)

    @window_y.setter
    def window_y(self, value: Optional[int]) -> None:
        """Set window Y position.

        ### Arguments:
        * value: Optional[int] - The window Y coordinate, or None.

        ### Raises:
        * TypeError: If value is not int or None.
        """
        if value is not None and not isinstance(value, int):
            raise Raise.error(
                f"Configuration.window_y expected int or None, got {type(value)}.",
                TypeError,
                self._c_name,
                currentframe=currentframe(),
            )
        self._set_data(
            key=self.__Keys.WINDOW_Y, value=value, set_default_type=Optional[int]
        )


# #[EOF]#######################################################################
