# -*- coding: utf-8 -*-
"""
data.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-03-22

Purpose: Data structures and models for disco2 plugin.

Provides core data classes for representing Elite Dangerous exploration state:
- Configuration: Plugin configuration container with window geometry.
- StarSystem: Base data structure for star system state (name, class, position, bodies).
- CurrentStarSystem / CurrentStarSystemMixin: Currently visited system tracking.
- JumpToStarSystem / JumpToStarSystemMixin: Pending jump target tracking.
- SearchStarSystem / SearchStarSystemMixin: Search query system tracking.

All classes extend BData for type-safe internal storage via ReadOnlyClass keys.
"""

from inspect import currentframe
from typing import Dict, List, Optional


from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.raisetool import Raise
from disco2.keys import EDKeys, EDEventNames


class _Keys(object, metaclass=ReadOnlyClass):
    """Class for holding constant keys used in data structures."""

    STAR_CLASS: str = "__star_class__"
    STAR_POSITION: str = "__star_position__"
    STAR_SYSTEM: str = "__star_system__"
    SYSTEM_ADDRESS: str = "__system_address__"
    BODY_COUNT: str = "__body_count__"
    DATA_DICT: str = "__data_dict__"

    BODY_ID: str = "__body_id__"
    BODY_NAME: str = "__body_name__"
    SCANNED_BODY_COUNT: str = "__scanned_body_count__"

    CONF_EXAMPLE_SETTINGS: str = "__conf_example_settings__"

    # Window geometry
    WINDOW_HEIGHT: str = "__window_height__"
    WINDOW_WIDTH: str = "__window_width__"
    WINDOW_X: str = "__window_x__"
    WINDOW_Y: str = "__window_y__"

    CURRENT_STAR_SYSTEM: str = "__current_star_system__"
    JUMP_TO_STAR_SYSTEM: str = "__jump_to_star_system__"
    SEARCH_STAR_SYSTEM: str = "__search_star_system__"


class Configuration(BData):
    """Data structure representing plugin configuration."""

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self) -> None:
        """Initialize the Configuration data structure."""
        # Set default values
        # Example setting
        self._set_data(
            key=_Keys.CONF_EXAMPLE_SETTINGS, value=False, set_default_type=bool
        )

    # #[PUBLIC PROPERTIES]#################################################################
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

    @property
    def window_height(self) -> Optional[int]:
        """Get window height."""
        return self._get_data(key=_Keys.WINDOW_HEIGHT, default_value=None)

    @window_height.setter
    def window_height(self, value: Optional[int]) -> None:
        """Set window height."""
        if value is not None and not isinstance(value, int):
            raise Raise.error(
                f"Configuration.window_height expected int or None, got {type(value)}.",
                TypeError,
                self._c_name,
                currentframe=currentframe(),
            )
        self._set_data(
            key=_Keys.WINDOW_HEIGHT, value=value, set_default_type=Optional[int]
        )

    @property
    def window_width(self) -> Optional[int]:
        """Get window width."""
        return self._get_data(key=_Keys.WINDOW_WIDTH, default_value=None)

    @window_width.setter
    def window_width(self, value: Optional[int]) -> None:
        """Set window width."""
        if value is not None and not isinstance(value, int):
            raise Raise.error(
                f"Configuration.window_width expected int or None, got {type(value)}.",
                TypeError,
                self._c_name,
                currentframe=currentframe(),
            )
        self._set_data(
            key=_Keys.WINDOW_WIDTH, value=value, set_default_type=Optional[int]
        )

    @property
    def window_x(self) -> Optional[int]:
        """Get window X position."""
        return self._get_data(key=_Keys.WINDOW_X, default_value=None)

    @window_x.setter
    def window_x(self, value: Optional[int]) -> None:
        """Set window X position."""
        if value is not None and not isinstance(value, int):
            raise Raise.error(
                f"Configuration.window_x expected int or None, got {type(value)}.",
                TypeError,
                self._c_name,
                currentframe=currentframe(),
            )
        self._set_data(key=_Keys.WINDOW_X, value=value, set_default_type=Optional[int])

    @property
    def window_y(self) -> Optional[int]:
        """Get window Y position."""
        return self._get_data(key=_Keys.WINDOW_Y, default_value=None)

    @window_y.setter
    def window_y(self, value: Optional[int]) -> None:
        """Set window Y position."""
        if value is not None and not isinstance(value, int):
            raise Raise.error(
                f"Configuration.window_y expected int or None, got {type(value)}.",
                TypeError,
                self._c_name,
                currentframe=currentframe(),
            )
        self._set_data(key=_Keys.WINDOW_Y, value=value, set_default_type=Optional[int])


class StarSystem(BData):
    """Data structure representing a star system."""

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self) -> None:
        """Initialize the StarSystem data structure."""
        # Set default values
        # Star System Name
        self._set_data(
            key=_Keys.STAR_SYSTEM, value=None, set_default_type=Optional[str]
        )
        # Star Class
        self._set_data(key=_Keys.STAR_CLASS, value=None, set_default_type=Optional[str])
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
        # Body Count
        self._set_data(key=_Keys.BODY_COUNT, value=None, set_default_type=Optional[int])
        # Body ID
        self._set_data(key=_Keys.BODY_ID, value=None, set_default_type=Optional[int])
        # Body Name
        self._set_data(key=_Keys.BODY_NAME, value=None, set_default_type=Optional[str])
        # Scanned Body Count
        self._set_data(
            key=_Keys.SCANNED_BODY_COUNT, value=None, set_default_type=Optional[int]
        )
        # Data dictionary for storing additional data related to the star system
        self._set_data(key=_Keys.DATA_DICT, value={}, set_default_type=Dict)

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def body_count(self) -> Optional[int]:
        """Get the body count."""
        return self._get_data(key=_Keys.BODY_COUNT)

    @body_count.setter
    def body_count(self, value: Optional[int]) -> None:
        """Set the body count."""
        self._set_data(key=_Keys.BODY_COUNT, value=value)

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

    @property
    def star_system_data_dict(self) -> Dict:
        """Get the data dictionary for storing additional star system data."""
        data: Optional[Dict] = self._get_data(key=_Keys.DATA_DICT)
        if data is None:
            data = {}
            self._set_data(key=_Keys.DATA_DICT, value=data, set_default_type=Dict)
        return data

    @star_system_data_dict.setter
    def star_system_data_dict(self, value: Dict) -> None:
        """Set the data dictionary for storing additional star system data."""
        self._clear_data(key=_Keys.DATA_DICT)
        self._set_data(key=_Keys.DATA_DICT, value=value)

    @property
    def is_fuel_scoopable(self) -> Optional[bool]:
        """Determine if the star is fuel scoopable based on its class."""
        star_class = self.star_class
        if star_class is None:
            return None
        # List of fuel scoopable star classes based on Elite Dangerous data
        fuel_scoopable_classes: List[str] = [
            "O",
            "B",
            "A",
            "F",
            "G",
            "K",
            "M",
        ]
        return star_class in fuel_scoopable_classes

    @property
    def scanned_body_count(self) -> Optional[int]:
        """Get the scanned body count."""
        return self._get_data(key=_Keys.SCANNED_BODY_COUNT)

    @scanned_body_count.setter
    def scanned_body_count(self, value: Optional[int]) -> None:
        """Set the scanned body count."""
        self._set_data(key=_Keys.SCANNED_BODY_COUNT, value=value)

    @property
    def star_class(self) -> Optional[str]:
        """Get the star class."""
        return self._get_data(key=_Keys.STAR_CLASS)

    @star_class.setter
    def star_class(self, value: Optional[str]) -> None:
        """Set the star class."""
        self._set_data(key=_Keys.STAR_CLASS, value=value)

    @property
    def star_position(self) -> Optional[tuple[float, float, float]]:
        """Get the star position."""
        return self._get_data(key=_Keys.STAR_POSITION)

    @star_position.setter
    def star_position(self, value: Optional[tuple[float, float, float]]) -> None:
        """Set the star position."""
        self._set_data(key=_Keys.STAR_POSITION, value=value)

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

    # #[PUBLIC METHODS]####################################################################
    def clear(self) -> None:
        """Clear the StarSystem data structure."""
        self._clear_data(key=_Keys.STAR_SYSTEM)
        self._clear_data(key=_Keys.STAR_CLASS)
        self._clear_data(key=_Keys.SYSTEM_ADDRESS)
        self._clear_data(key=_Keys.STAR_POSITION)
        self._clear_data(key=_Keys.BODY_ID)
        self._clear_data(key=_Keys.BODY_NAME)
        self._clear_data(key=_Keys.BODY_COUNT)
        self._clear_data(key=_Keys.SCANNED_BODY_COUNT)
        self._clear_data(key=_Keys.DATA_DICT)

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
            EDEventNames.LOCATION,
            EDEventNames.FSD_TARGET,
            EDEventNames.CARRIER_JUMP_REQUEST,
        ):
            self.clear()

        star_system = event.get(
            EDKeys.STAR_SYSTEM,
            event.get(EDKeys.NAME, event.get(EDKeys.SYSTEM_NAME, None)),
        )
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

        star_class = event.get(EDKeys.STAR_CLASS, None)
        if star_class is not None:
            self.star_class = star_class

        body_id = event.get(EDKeys.BODY_ID, None)
        if body_id is not None:
            self.body_id = body_id

        body_name = event.get(EDKeys.BODY_NAME, event.get(EDKeys.BODY, None))
        if body_name is not None:
            self.body_name = body_name

        if event.get(EDKeys.EVENT) in (
            EDEventNames.LEAVE_BODY,
            EDEventNames.SUPERCRUISE_ENTRY,
        ):
            self.body_id = None
            self.body_name = None

    # #[PRIVATE METHODS]###################################################################
    def __str__(self) -> str:
        """String representation of the StarSystem data structure."""
        return (
            f"{self._c_name}(star_system={self.star_system}, star_class={self.star_class}, "
            f"system_address={self.system_address}, star_position={self.star_position}"
        )


class CurrentStarSystem(StarSystem):
    """Data structure representing the current star system, extending StarSystem."""

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self) -> None:
        """Initialize the CurrentStarSystem data structure."""
        super().__init__()


class CurrentStarSystemMixin(BData):
    """Mixin class for components that need to manage current star system data."""

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def current_star_system(self) -> CurrentStarSystem:
        """Get the current star system data structure.

        ### Returns:
        CurrentStarSystem - The current star system data structure instance.

        ### Raises:
        * RuntimeError: If current star system is not initialized.
        """
        css: Optional[CurrentStarSystem] = self._get_data(
            key=_Keys.CURRENT_STAR_SYSTEM, default_value=None
        )
        if css is None:
            css = CurrentStarSystem()
            self._set_data(
                key=_Keys.CURRENT_STAR_SYSTEM,
                value=css,
                set_default_type=CurrentStarSystem,
            )
        return css

    @current_star_system.setter
    def current_star_system(self, value: CurrentStarSystem) -> None:
        """Set the current star system data structure.

        ### Arguments:
        * value: CurrentStarSystem - The current star system data structure instance.

        ### Raises:
        * ValueError: If value is not a CurrentStarSystem instance.
        """
        if value is None or not isinstance(value, CurrentStarSystem):
            raise Raise.error(
                f"Invalid current star system: '{value}: type {type(value)}'",
                ValueError,
                self._c_name,
                currentframe(),
            )

        self._set_data(key=_Keys.CURRENT_STAR_SYSTEM, value=value)


class JumpToStarSystem(StarSystem):
    """Data structure representing a star system being jumped to, extending StarSystem."""

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self) -> None:
        """Initialize the JumpToStarSystem data structure."""
        super().__init__()


class JumpToStarSystemMixin(BData):
    """Mixin class for components that need to manage jump-to star system data."""

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def jump_to_star_system(self) -> JumpToStarSystem:
        """Get the jump-to star system data structure.

        ### Returns:
        JumpToStarSystem - The jump-to star system data structure instance.

        ### Raises:
        * RuntimeError: If jump-to star system is not initialized.
        """
        jt_ss: Optional[JumpToStarSystem] = self._get_data(
            key=_Keys.JUMP_TO_STAR_SYSTEM, default_value=None
        )
        if jt_ss is None:
            jt_ss = JumpToStarSystem()
            self._set_data(
                key=_Keys.JUMP_TO_STAR_SYSTEM,
                value=jt_ss,
                set_default_type=JumpToStarSystem,
            )
        return jt_ss

    @jump_to_star_system.setter
    def jump_to_star_system(self, value: JumpToStarSystem) -> None:
        """Set the jump-to star system data structure.

        ### Arguments:
        * value: JumpToStarSystem - The jump-to star system data structure instance.

        ### Raises:
        * ValueError: If value is not a JumpToStarSystem instance.
        """
        if value is None or not isinstance(value, JumpToStarSystem):
            raise Raise.error(
                f"Invalid jump-to star system: '{value}: type {type(value)}'",
                ValueError,
                self._c_name,
                currentframe(),
            )

        self._set_data(key=_Keys.JUMP_TO_STAR_SYSTEM, value=value)


class SearchStarSystem(StarSystem):
    """Data structure representing the search star system, extending StarSystem."""

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self) -> None:
        """Initialize the SearchStarSystem data structure."""
        super().__init__()


class SearchStarSystemMixin(BData):
    """Mixin class for components that need to manage search star system data."""

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def search_star_system_data(self) -> SearchStarSystem:
        """Get the search star system data structure.

        ### Returns:
        SearchStarSystem - The search star system data structure instance.
        """
        ss: Optional[SearchStarSystem] = self._get_data(
            key=_Keys.SEARCH_STAR_SYSTEM, default_value=None
        )
        if ss is None:
            ss = SearchStarSystem()
            self._set_data(
                key=_Keys.SEARCH_STAR_SYSTEM,
                value=ss,
                set_default_type=SearchStarSystem,
            )
        return ss

    @search_star_system_data.setter
    def search_star_system_data(self, value: SearchStarSystem) -> None:
        """Set the search star system data structure.

        ### Arguments:
        * value: SearchStarSystem - The search star system data structure instance.

        ### Raises:
        * ValueError: If value is not a SearchStarSystem instance.
        """
        if value is None or not isinstance(value, SearchStarSystem):
            raise Raise.error(
                f"Invalid search star system: '{value}: type {type(value)}'",
                ValueError,
                self._c_name,
                currentframe(),
            )

        self._set_data(key=_Keys.SEARCH_STAR_SYSTEM, value=value)


# #[EOF]#######################################################################
