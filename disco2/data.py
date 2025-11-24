# -*- coding: utf-8 -*-
"""
data.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-03-22

Purpose: Data structures and models for disco2 plugin.

Reserved for future data model implementations, including journal event
parsing structures, discovery data models, and exploration statistics.
"""

from inspect import currentframe
from typing import Dict, Optional

import tkinter as tk

from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.raisetool import Raise
from disco2.keys import EDKeys, EDEventNames


class _Keys(object, metaclass=ReadOnlyClass):
    """Class for holding constant keys used in data structures."""

    STAR_SYSTEM: str = "__star_system__"
    SYSTEM_ADDRESS: str = "__system_address__"
    STAR_POSITION: str = "__star_position__"

    BODY_ID: str = "__body_id__"
    BODY_NAME: str = "__body_name__"

    CONF_EXAMPLE_SETTINGS: str = "__conf_example_settings__"
    CONF_MY_SETTINGS: str = "__conf_my_settings__"


class Configuration(BData):
    """Data structure representing plugin configuration."""

    def __init__(self) -> None:
        """Initialize the Configuration data structure."""
        # Set default values
        # Example setting
        self._set_data(
            key=_Keys.CONF_EXAMPLE_SETTINGS, value=False, set_default_type=bool
        )
        # IntVar will be initialized lazily when first accessed
        self._set_data(
            key=_Keys.CONF_MY_SETTINGS, value=None, set_default_type=Optional[tk.IntVar]
        )

    @property
    def my_settings(self) -> tk.IntVar:
        """Get the my_settings IntVar.

        Lazily initializes the IntVar if it doesn't exist yet.
        """
        data: Optional[tk.IntVar] = self._get_data(
            key=_Keys.CONF_MY_SETTINGS, default_value=None
        )
        if data is None:
            # Lazy initialization - create IntVar when first accessed
            data = tk.IntVar()
            self._set_data(key=_Keys.CONF_MY_SETTINGS, value=data)
        return data

    @my_settings.setter
    def my_settings(self, value: tk.IntVar) -> None:
        """Set the my_settings IntVar."""
        if not isinstance(value, tk.IntVar):
            raise Raise.error(
                f"Configuration.my_settings expected tk.IntVar, got {type(value)}.",
                TypeError,
                self._c_name,
                currentframe=currentframe(),
            )
        self._set_data(key=_Keys.CONF_MY_SETTINGS, value=value)

    @property
    def example_setting(self) -> bool:
        """Get the example setting."""
        data: Optional[bool] = self._get_data(
            key=_Keys.CONF_EXAMPLE_SETTINGS, default_value=None
        )
        if data is None:
            raise Raise.error(
                f"Configuration.example_setting is None, expected bool.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return data

    @example_setting.setter
    def example_setting(self, value: bool) -> None:
        """Set the example setting."""
        if not isinstance(value, bool):
            raise Raise.error(
                f"Configuration.example_setting expected bool, got {type(value)}.",
                TypeError,
                self._c_name,
                currentframe=currentframe(),
            )
        self._set_data(key=_Keys.CONF_EXAMPLE_SETTINGS, value=value)


class StarSystem(BData):
    """Data structure representing a star system."""

    def __init__(self) -> None:
        """Initialize the StarSystem data structure."""
        # Set default values
        # Star System Name
        self._set_data(
            key=_Keys.STAR_SYSTEM, value=None, set_default_type=Optional[str]
        )
        # System Address
        self._set_data(
            key=_Keys.SYSTEM_ADDRESS, value=None, set_default_type=Optional[int]
        )
        # Star Position (x, y, z)
        self._set_data(
            key=_Keys.STAR_POSITION,
            value=None,
            set_default_type=Optional[tuple[float, float, float]],
        )
        # Body ID
        self._set_data(key=_Keys.BODY_ID, value=None, set_default_type=Optional[int])
        # Body Name
        self._set_data(key=_Keys.BODY_NAME, value=None, set_default_type=Optional[str])

    def clear(self) -> None:
        """Clear the StarSystem data structure."""
        self._clear_data(key=_Keys.STAR_SYSTEM)
        self._clear_data(key=_Keys.SYSTEM_ADDRESS)
        self._clear_data(key=_Keys.STAR_POSITION)
        self._clear_data(key=_Keys.BODY_ID)
        self._clear_data(key=_Keys.BODY_NAME)

    def update_from_event(self, event: Dict) -> None:
        """Update StarSystem data from journal event data.

        ### Arguments:
            * event: dict - Event data from Elite Dangerous journal.
        """
        if not isinstance(event, Dict):
            return

        if event.get(EDKeys.EVENT) in (
            EDEventNames.CARRIER_JUMP,
            EDEventNames.FSD_JUMP,
        ):
            self.clear()

        star_system = event.get(EDKeys.STAR_SYSTEM, None)
        if star_system is not None:
            self.star_system = star_system

        system_address = event.get(EDKeys.SYSTEM_ADDRESS, None)
        if system_address is not None:
            self.system_address = system_address

        star_pos = event.get(EDKeys.STAR_POS, None)
        if star_pos is not None and isinstance(star_pos, list) and len(star_pos) == 3:
            self.star_position = (
                float(star_pos[0]),
                float(star_pos[1]),
                float(star_pos[2]),
            )

        body_id = event.get(EDKeys.BODY_ID, None)
        if body_id is not None:
            self.body_id = body_id

        body_name = event.get(EDKeys.BODY_NAME, None)
        if body_name is None:
            body_name = event.get(EDKeys.BODY, None)
        if body_name is not None:
            self.body_name = body_name

        if event.get(EDKeys.EVENT) in (
            EDEventNames.LEAVE_BODY,
            EDEventNames.SUPERCRUISE_ENTRY,
        ):
            self.body_id = None
            self.body_name = None

    @property
    def star_system(self) -> Optional[str]:
        """Get the star system name."""
        return self._get_data(key=_Keys.STAR_SYSTEM)

    @star_system.setter
    def star_system(self, value: Optional[str]) -> None:
        """Set the star system name."""
        self._set_data(key=_Keys.STAR_SYSTEM, value=value)

    @property
    def system_address(self) -> Optional[int]:
        """Get the system address."""
        return self._get_data(key=_Keys.SYSTEM_ADDRESS)

    @system_address.setter
    def system_address(self, value: Optional[int]) -> None:
        """Set the system address."""
        self._set_data(key=_Keys.SYSTEM_ADDRESS, value=value)

    @property
    def star_position(self) -> Optional[tuple[float, float, float]]:
        """Get the star position."""
        return self._get_data(key=_Keys.STAR_POSITION)

    @star_position.setter
    def star_position(self, value: Optional[tuple[float, float, float]]) -> None:
        """Set the star position."""
        self._set_data(key=_Keys.STAR_POSITION, value=value)

    @property
    def body_id(self) -> Optional[int]:
        """Get the body ID."""
        return self._get_data(key=_Keys.BODY_ID)

    @body_id.setter
    def body_id(self, value: Optional[int]) -> None:
        """Set the body ID."""
        self._set_data(key=_Keys.BODY_ID, value=value)

    @property
    def body_name(self) -> Optional[str]:
        """Get the body name."""
        return self._get_data(key=_Keys.BODY_NAME)

    @body_name.setter
    def body_name(self, value: Optional[str]) -> None:
        """Set the body name."""
        self._set_data(key=_Keys.BODY_NAME, value=value)


# #[EOF]#######################################################################
