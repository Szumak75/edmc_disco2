# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-03-14

Purpose: Star system data structures and mixins for the disco2 plugin.

Provides classes representing Elite Dangerous star system state:
- StarSystemData: Base data structure (name, class, position, bodies).
- CurrentStarSystem / CurrentStarSystemMixin: Currently visited system tracking.
- JumpToStarSystem / JumpToStarSystemMixin: Pending jump target tracking.
- SearchStarSystem / SearchStarSystemMixin: Search query system tracking.
"""

from inspect import currentframe
from typing import Dict, List, Optional, Type

from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.raisetool import Raise
from disco2.keys import EDKeys, EDEventNames


class StarSystemData(BData):
    """Data structure representing a star system."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for StarSystemData BData storage."""

        BODY_COUNT: str = "__body_count__"
        BODY_ID: str = "__body_id__"
        BODY_NAME: str = "__body_name__"
        DATA_DICT: str = "__data_dict__"
        REMAINING_JUMPS_IN_ROUTE: str = "__remaining_jumps_in_route__"
        SCANNED_BODY_COUNT: str = "__scanned_body_count__"
        STAR_CLASS: str = "__star_class__"
        STAR_POSITION: str = "__star_position__"
        STAR_SYSTEM: str = "__star_system__"
        SYSTEM_ADDRESS: str = "__system_address__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self) -> None:
        """Initialize the StarSystemData structure."""
        self._set_data(
            key=self.__Keys.STAR_SYSTEM, value=None, set_default_type=Optional[str]
        )
        self._set_data(
            key=self.__Keys.STAR_CLASS, value=None, set_default_type=Optional[str]
        )
        self._set_data(
            key=self.__Keys.SYSTEM_ADDRESS, value=None, set_default_type=Optional[int]
        )
        self._set_data(
            key=self.__Keys.STAR_POSITION,
            value=None,
            set_default_type=Optional[tuple[float, float, float]],
        )
        self._set_data(
            key=self.__Keys.BODY_COUNT, value=None, set_default_type=Optional[int]
        )
        self._set_data(
            key=self.__Keys.BODY_ID, value=None, set_default_type=Optional[int]
        )
        self._set_data(
            key=self.__Keys.BODY_NAME, value=None, set_default_type=Optional[str]
        )
        self._set_data(
            key=self.__Keys.SCANNED_BODY_COUNT,
            value=None,
            set_default_type=Optional[int],
        )
        self._set_data(
            key=self.__Keys.REMAINING_JUMPS_IN_ROUTE,
            value=None,
            set_default_type=Optional[int],
        )
        self._set_data(key=self.__Keys.DATA_DICT, value={}, set_default_type=Dict)

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def body_count(self) -> Optional[int]:
        """Get the body count.

        ### Returns:
        Optional[int] - Total body count in the system, or None if unknown.
        """
        return self._get_data(key=self.__Keys.BODY_COUNT)

    @body_count.setter
    def body_count(self, value: Optional[int]) -> None:
        """Set the body count.

        ### Arguments:
        * value: Optional[int] - Total body count in the system, or None.
        """
        self._set_data(key=self.__Keys.BODY_COUNT, value=value)

    @property
    def body_id(self) -> Optional[int]:
        """Get the body ID.

        ### Returns:
        Optional[int] - The current body ID, or None if not orbiting a body.
        """
        return self._get_data(key=self.__Keys.BODY_ID)

    @body_id.setter
    def body_id(self, value: Optional[int]) -> None:
        """Set the body ID.

        ### Arguments:
        * value: Optional[int] - The current body ID, or None.
        """
        self._set_data(key=self.__Keys.BODY_ID, value=value)

    @property
    def body_name(self) -> Optional[str]:
        """Get the body name.

        ### Returns:
        Optional[str] - The current body name, or None if not orbiting a body.
        """
        return self._get_data(key=self.__Keys.BODY_NAME)

    @body_name.setter
    def body_name(self, value: Optional[str]) -> None:
        """Set the body name.

        ### Arguments:
        * value: Optional[str] - The current body name, or None.
        """
        self._set_data(key=self.__Keys.BODY_NAME, value=value)

    @property
    def is_fuel_scoopable(self) -> Optional[bool]:
        """Determine if the star is fuel scoopable based on its class.

        ### Returns:
        Optional[bool] - True if scoopable, False if not, None if star class unknown.
        """
        star_class: Optional[str] = self.star_class
        if star_class is None:
            return None
        fuel_scoopable_classes: List[str] = ["O", "B", "A", "F", "G", "K", "M"]
        return star_class in fuel_scoopable_classes

    @property
    def remaining_jumps_in_route(self) -> Optional[int]:
        """Get the number of remaining jumps in the active route.

        ### Returns:
        Optional[int] - Remaining jumps, or None when no route count is available.
        """
        return self._get_data(key=self.__Keys.REMAINING_JUMPS_IN_ROUTE)

    @remaining_jumps_in_route.setter
    def remaining_jumps_in_route(self, value: Optional[int]) -> None:
        """Set the number of remaining jumps in the active route.

        ### Arguments:
        * value: Optional[int] - Remaining jumps, or None when no route count is available.
        """
        self._set_data(key=self.__Keys.REMAINING_JUMPS_IN_ROUTE, value=value)

    @property
    def scanned_body_count(self) -> Optional[int]:
        """Get the scanned body count.

        ### Returns:
        Optional[int] - Number of scanned bodies, or None if unknown.
        """
        return self._get_data(key=self.__Keys.SCANNED_BODY_COUNT)

    @scanned_body_count.setter
    def scanned_body_count(self, value: Optional[int]) -> None:
        """Set the scanned body count.

        ### Arguments:
        * value: Optional[int] - Number of scanned bodies, or None.
        """
        self._set_data(key=self.__Keys.SCANNED_BODY_COUNT, value=value)

    @property
    def star_class(self) -> Optional[str]:
        """Get the star class.

        ### Returns:
        Optional[str] - The stellar classification (e.g. 'G', 'K'), or None.
        """
        return self._get_data(key=self.__Keys.STAR_CLASS)

    @star_class.setter
    def star_class(self, value: Optional[str]) -> None:
        """Set the star class.

        ### Arguments:
        * value: Optional[str] - The stellar classification, or None.
        """
        self._set_data(key=self.__Keys.STAR_CLASS, value=value)

    @property
    def star_position(self) -> Optional[tuple[float, float, float]]:
        """Get the star position.

        ### Returns:
        Optional[tuple[float, float, float]] - The (x, y, z) galactic coordinates, or None.
        """
        return self._get_data(key=self.__Keys.STAR_POSITION)

    @star_position.setter
    def star_position(self, value: Optional[tuple[float, float, float]]) -> None:
        """Set the star position.

        ### Arguments:
        * value: Optional[tuple[float, float, float]] - The (x, y, z) galactic coordinates.
        """
        self._set_data(key=self.__Keys.STAR_POSITION, value=value)

    @property
    def star_system(self) -> Optional[str]:
        """Get the star system name.

        ### Returns:
        Optional[str] - The star system name, or None if not set.
        """
        return self._get_data(key=self.__Keys.STAR_SYSTEM)

    @star_system.setter
    def star_system(self, value: Optional[str]) -> None:
        """Set the star system name.

        ### Arguments:
        * value: Optional[str] - The star system name, or None.
        """
        self._set_data(key=self.__Keys.STAR_SYSTEM, value=value)

    @property
    def star_system_data_dict(self) -> Dict:
        """Get the data dictionary for storing additional star system data.

        ### Returns:
        Dict - The additional data dictionary (never None, auto-initialized).
        """
        data: Optional[Dict] = self._get_data(key=self.__Keys.DATA_DICT)
        if data is None:
            data = {}
            self._set_data(key=self.__Keys.DATA_DICT, value=data, set_default_type=Dict)
        return data

    @star_system_data_dict.setter
    def star_system_data_dict(self, value: Dict) -> None:
        """Set the data dictionary for storing additional star system data.

        ### Arguments:
        * value: Dict - The replacement data dictionary.
        """
        self._clear_data(key=self.__Keys.DATA_DICT)
        self._set_data(key=self.__Keys.DATA_DICT, value=value)

    @property
    def system_address(self) -> Optional[int]:
        """Get the system address.

        ### Returns:
        Optional[int] - The unique system address, or None if not set.
        """
        return self._get_data(key=self.__Keys.SYSTEM_ADDRESS)

    @system_address.setter
    def system_address(self, value: Optional[int]) -> None:
        """Set the system address.

        ### Arguments:
        * value: Optional[int] - The unique system address, or None.
        """
        self._set_data(key=self.__Keys.SYSTEM_ADDRESS, value=value)

    # #[PUBLIC METHODS]####################################################################
    def cast_to(self, target_class: Type["StarSystemData"]) -> "StarSystemData":
        """Create a copy of this object as an instance of target_class.

        Equivalent to a C++ converting copy constructor. All field values are
        copied; the star_system_data_dict is shallow-copied.

        ### Arguments:
        * target_class: Type[StarSystemData] - The target subclass to instantiate.

        ### Returns:
        StarSystemData - A new instance of target_class with data copied from self.
        """
        return target_class.from_star_system(self)

    def clear(self) -> None:
        """Clear the StarSystemData structure."""
        self._clear_data(key=self.__Keys.BODY_COUNT)
        self._clear_data(key=self.__Keys.BODY_ID)
        self._clear_data(key=self.__Keys.BODY_NAME)
        self._clear_data(key=self.__Keys.DATA_DICT)
        self._clear_data(key=self.__Keys.REMAINING_JUMPS_IN_ROUTE)
        self._clear_data(key=self.__Keys.SCANNED_BODY_COUNT)
        self._clear_data(key=self.__Keys.STAR_CLASS)
        self._clear_data(key=self.__Keys.STAR_POSITION)
        self._clear_data(key=self.__Keys.STAR_SYSTEM)
        self._clear_data(key=self.__Keys.SYSTEM_ADDRESS)

    def update_from_event(self, event: Dict) -> None:
        """Update StarSystemData from journal event data.

        ### Arguments:
        * event: Dict - Event data from Elite Dangerous journal.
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

        remaining_jumps = event.get(EDKeys.REMAINING_JUMPS_IN_ROUTE, None)
        if remaining_jumps is not None:
            self.remaining_jumps_in_route = remaining_jumps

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

    # #[STATIC/CLASS METHODS]##############################################################
    @classmethod
    def from_star_system(cls, source: "StarSystemData") -> "StarSystemData":
        """Create a new instance of cls with data copied from source.

        Equivalent to a C++ copy constructor, usable across the StarSystemData
        subclass hierarchy to convert between CurrentStarSystem,
        JumpToStarSystem, SearchStarSystem, and StarSystemData.

        ### Arguments:
        * source: StarSystemData - The source instance to copy data from.

        ### Returns:
        StarSystemData - A new instance of cls (or its subclass) populated with
        all field values from source. star_system_data_dict is shallow-copied.
        """
        target = cls()
        target.body_count = source.body_count
        target.body_id = source.body_id
        target.body_name = source.body_name
        target.remaining_jumps_in_route = source.remaining_jumps_in_route
        target.scanned_body_count = source.scanned_body_count
        target.star_class = source.star_class
        target.star_position = source.star_position
        target.star_system = source.star_system
        target.star_system_data_dict = dict(source.star_system_data_dict)
        target.system_address = source.system_address
        return target

    # #[PRIVATE METHODS]###################################################################
    def __str__(self) -> str:
        """Return string representation of the StarSystemData structure."""
        return (
            f"{self._c_name}(star_system={self.star_system}, star_class={self.star_class}, "
            f"system_address={self.system_address}, star_position={self.star_position}"
        )


StarSystem = StarSystemData


class CurrentStarSystem(StarSystemData):
    """Data structure representing the current star system, extending StarSystemData."""

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self) -> None:
        """Initialize the CurrentStarSystem data structure."""
        super().__init__()


class CurrentStarSystemMixin(BData):
    """Mixin class for components that need to manage current star system data."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for CurrentStarSystemMixin BData storage."""

        CURRENT_STAR_SYSTEM: str = "__current_star_system__"

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def current_star_system(self) -> CurrentStarSystem:
        """Get the current star system data structure.

        ### Returns:
        CurrentStarSystem - The current star system data structure instance.
        """
        css: Optional[CurrentStarSystem] = self._get_data(
            key=self.__Keys.CURRENT_STAR_SYSTEM, default_value=None
        )
        if css is None:
            css = CurrentStarSystem()
            self._set_data(
                key=self.__Keys.CURRENT_STAR_SYSTEM,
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
        self._set_data(key=self.__Keys.CURRENT_STAR_SYSTEM, value=value)


class JumpToStarSystem(StarSystemData):
    """Data structure representing a star system being jumped to, extending StarSystemData."""

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self) -> None:
        """Initialize the JumpToStarSystem data structure."""
        super().__init__()


class JumpToStarSystemMixin(BData):
    """Mixin class for components that need to manage jump-to star system data."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for JumpToStarSystemMixin BData storage."""

        JUMP_TO_STAR_SYSTEM: str = "__jump_to_star_system__"

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def jump_to_star_system(self) -> JumpToStarSystem:
        """Get the jump-to star system data structure.

        ### Returns:
        JumpToStarSystem - The jump-to star system data structure instance.
        """
        jt_ss: Optional[JumpToStarSystem] = self._get_data(
            key=self.__Keys.JUMP_TO_STAR_SYSTEM, default_value=None
        )
        if jt_ss is None:
            jt_ss = JumpToStarSystem()
            self._set_data(
                key=self.__Keys.JUMP_TO_STAR_SYSTEM,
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
        self._set_data(key=self.__Keys.JUMP_TO_STAR_SYSTEM, value=value)


class SearchStarSystem(StarSystemData):
    """Data structure representing the search star system, extending StarSystemData."""

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self) -> None:
        """Initialize the SearchStarSystem data structure."""
        super().__init__()


class SearchStarSystemMixin(BData):
    """Mixin class for components that need to manage search star system data."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for SearchStarSystemMixin BData storage."""

        SEARCH_STAR_SYSTEM: str = "__search_star_system__"

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def search_star_system_data(self) -> SearchStarSystem:
        """Get the search star system data structure.

        ### Returns:
        SearchStarSystem - The search star system data structure instance.
        """
        ss: Optional[SearchStarSystem] = self._get_data(
            key=self.__Keys.SEARCH_STAR_SYSTEM, default_value=None
        )
        if ss is None:
            ss = SearchStarSystem()
            self._set_data(
                key=self.__Keys.SEARCH_STAR_SYSTEM,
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
        self._set_data(key=self.__Keys.SEARCH_STAR_SYSTEM, value=value)


# #[EOF]#######################################################################
