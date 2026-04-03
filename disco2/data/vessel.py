# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-04-01

Purpose: Vessel and ship cargo/loadout/transfer/market sync data structures for the disco2 plugin.

Provides data containers for Elite Dangerous `Loadout` and `Cargo` journal
records, including nested fuel capacity, engineering, module, modifier,
cargo inventory, cargo transfer data, and market sale synchronization.
"""

from typing import Any, Dict, List, Optional

from disco2.jsktoolbox.attribtool import NoNewAttributes, ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.keys import EDKeys, EDEventNames


class _BaseKeys(object, metaclass=ReadOnlyClass):
    """Shared keys for vessel-related BData containers."""

    EXTRA_DATA: str = "__extra_data__"


class VesselDataHelper(NoNewAttributes):
    """Shared helper for vessel-related data containers."""

    @staticmethod
    def build_extra_data(
        source: Dict[str, Any], known_keys: List[str]
    ) -> Dict[str, Any]:
        """Return unmapped keys from a journal dictionary."""
        return {key: value for key, value in source.items() if key not in known_keys}


class _BaseVesselData(BData):
    """Shared helper for vessel-related data containers."""

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self) -> None:
        """Initialize shared vessel container state."""
        self._set_data(key=_BaseKeys.EXTRA_DATA, value={}, set_default_type=Dict)

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def extra_data_dict(self) -> Dict[str, Any]:
        """Get unmapped journal data stored for forward compatibility.

        ### Returns:
        Dict[str, Any] - Unmapped journal fields.
        """
        out: Optional[Dict[str, Any]] = self._get_data(key=_BaseKeys.EXTRA_DATA)
        if out is None:
            out = {}
            self._set_data(key=_BaseKeys.EXTRA_DATA, value=out, set_default_type=Dict)
        return out

    @extra_data_dict.setter
    def extra_data_dict(self, value: Dict[str, Any]) -> None:
        """Set unmapped journal data stored for forward compatibility.

        ### Arguments:
        * value: Dict[str, Any] - Unmapped journal fields.
        """
        self._clear_data(key=_BaseKeys.EXTRA_DATA)
        self._set_data(key=_BaseKeys.EXTRA_DATA, value=value, set_default_type=Dict)

    # #[PROTECTED METHODS]#################################################################
    def _update_extra_data(self, source: Dict[str, Any], known_keys: List[str]) -> None:
        """Store unmapped keys from a journal dictionary.

        ### Arguments:
        * source: Dict[str, Any] - Source journal dictionary.
        * known_keys: List[str] - Keys already mapped to typed properties.
        """
        self.extra_data_dict = VesselDataHelper.build_extra_data(
            source=source, known_keys=known_keys
        )


class FuelCapacityData(_BaseVesselData):
    """Data container for `FuelCapacity` journal data."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for FuelCapacityData storage."""

        MAIN: str = "__main__"
        RESERVE: str = "__reserve__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self) -> None:
        """Initialize FuelCapacityData."""
        super().__init__()
        self._set_data(
            key=self.__Keys.MAIN, value=None, set_default_type=Optional[float]
        )
        self._set_data(
            key=self.__Keys.RESERVE,
            value=None,
            set_default_type=Optional[float],
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def main(self) -> Optional[float]:
        """Get the main fuel tank capacity.

        ### Returns:
        Optional[float] - Main fuel tank capacity.
        """
        return self._get_data(key=self.__Keys.MAIN)

    @main.setter
    def main(self, value: Optional[float]) -> None:
        """Set the main fuel tank capacity.

        ### Arguments:
        * value: Optional[float] - Main fuel tank capacity.
        """
        self._set_data(key=self.__Keys.MAIN, value=value)

    @property
    def reserve(self) -> Optional[float]:
        """Get the reserve fuel capacity.

        ### Returns:
        Optional[float] - Reserve fuel capacity.
        """
        return self._get_data(key=self.__Keys.RESERVE)

    @reserve.setter
    def reserve(self, value: Optional[float]) -> None:
        """Set the reserve fuel capacity.

        ### Arguments:
        * value: Optional[float] - Reserve fuel capacity.
        """
        self._set_data(key=self.__Keys.RESERVE, value=value)

    # #[PUBLIC METHODS]####################################################################
    def clear(self) -> None:
        """Clear FuelCapacityData state."""
        self._clear_data(key=_BaseKeys.EXTRA_DATA)
        self._clear_data(key=self.__Keys.MAIN)
        self._clear_data(key=self.__Keys.RESERVE)

    def update_from_event(self, event: Dict[str, Any]) -> None:
        """Update FuelCapacityData from a journal dictionary.

        ### Arguments:
        * event: Dict[str, Any] - `FuelCapacity` journal dictionary.
        """
        if not isinstance(event, dict):
            return

        self.clear()
        if EDKeys.MAIN in event:
            self.main = float(event[EDKeys.MAIN])
        if EDKeys.RESERVE in event:
            self.reserve = float(event[EDKeys.RESERVE])
        self._update_extra_data(source=event, known_keys=[EDKeys.MAIN, EDKeys.RESERVE])


class ModifiersData(_BaseVesselData):
    """Data container for engineering modifier entries."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for ModifiersData storage."""

        LABEL: str = "__label__"
        LESS_IS_GOOD: str = "__less_is_good__"
        ORIGINAL_VALUE: str = "__original_value__"
        VALUE: str = "__value__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self) -> None:
        """Initialize ModifiersData."""
        super().__init__()
        self._set_data(
            key=self.__Keys.LABEL, value=None, set_default_type=Optional[str]
        )
        self._set_data(
            key=self.__Keys.LESS_IS_GOOD,
            value=None,
            set_default_type=Optional[bool],
        )
        self._set_data(
            key=self.__Keys.ORIGINAL_VALUE,
            value=None,
            set_default_type=Optional[float],
        )
        self._set_data(
            key=self.__Keys.VALUE, value=None, set_default_type=Optional[float]
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def label(self) -> Optional[str]:
        """Get the modifier label.

        ### Returns:
        Optional[str] - Modifier label.
        """
        return self._get_data(key=self.__Keys.LABEL)

    @label.setter
    def label(self, value: Optional[str]) -> None:
        """Set the modifier label.

        ### Arguments:
        * value: Optional[str] - Modifier label.
        """
        self._set_data(key=self.__Keys.LABEL, value=value)

    @property
    def less_is_good(self) -> Optional[bool]:
        """Get the modifier polarity flag.

        ### Returns:
        Optional[bool] - True when lower values are better.
        """
        return self._get_data(key=self.__Keys.LESS_IS_GOOD)

    @less_is_good.setter
    def less_is_good(self, value: Optional[bool]) -> None:
        """Set the modifier polarity flag.

        ### Arguments:
        * value: Optional[bool] - True when lower values are better.
        """
        self._set_data(key=self.__Keys.LESS_IS_GOOD, value=value)

    @property
    def original_value(self) -> Optional[float]:
        """Get the original pre-engineering value.

        ### Returns:
        Optional[float] - Original value before modification.
        """
        return self._get_data(key=self.__Keys.ORIGINAL_VALUE)

    @original_value.setter
    def original_value(self, value: Optional[float]) -> None:
        """Set the original pre-engineering value.

        ### Arguments:
        * value: Optional[float] - Original value before modification.
        """
        self._set_data(key=self.__Keys.ORIGINAL_VALUE, value=value)

    @property
    def value(self) -> Optional[float]:
        """Get the engineered value.

        ### Returns:
        Optional[float] - Engineered value.
        """
        return self._get_data(key=self.__Keys.VALUE)

    @value.setter
    def value(self, value: Optional[float]) -> None:
        """Set the engineered value.

        ### Arguments:
        * value: Optional[float] - Engineered value.
        """
        self._set_data(key=self.__Keys.VALUE, value=value)

    # #[PUBLIC METHODS]####################################################################
    def clear(self) -> None:
        """Clear ModifiersData state."""
        self._clear_data(key=_BaseKeys.EXTRA_DATA)
        self._clear_data(key=self.__Keys.LABEL)
        self._clear_data(key=self.__Keys.LESS_IS_GOOD)
        self._clear_data(key=self.__Keys.ORIGINAL_VALUE)
        self._clear_data(key=self.__Keys.VALUE)

    def update_from_event(self, event: Dict[str, Any]) -> None:
        """Update ModifiersData from a journal dictionary.

        ### Arguments:
        * event: Dict[str, Any] - Engineering modifier journal dictionary.
        """
        if not isinstance(event, dict):
            return

        self.clear()
        if EDKeys.LABEL in event:
            self.label = event[EDKeys.LABEL]
        if EDKeys.LESS_IS_GOOD in event:
            self.less_is_good = bool(event[EDKeys.LESS_IS_GOOD])
        if EDKeys.ORIGINAL_VALUE in event:
            self.original_value = float(event[EDKeys.ORIGINAL_VALUE])
        if EDKeys.VALUE in event:
            self.value = float(event[EDKeys.VALUE])
        self._update_extra_data(
            source=event,
            known_keys=[
                EDKeys.LABEL,
                EDKeys.LESS_IS_GOOD,
                EDKeys.ORIGINAL_VALUE,
                EDKeys.VALUE,
            ],
        )


class EngineeringData(_BaseVesselData):
    """Data container for module engineering journal data."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for EngineeringData storage."""

        BLUEPRINT_ID: str = "__blueprint_id__"
        BLUEPRINT_NAME: str = "__blueprint_name__"
        ENGINEER: str = "__engineer__"
        ENGINEER_ID: str = "__engineer_id__"
        EXPERIMENTAL_EFFECT: str = "__experimental_effect__"
        EXPERIMENTAL_EFFECT_LOCALISED: str = "__experimental_effect_localised__"
        LEVEL: str = "__level__"
        MODIFIERS: str = "__modifiers__"
        QUALITY: str = "__quality__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self) -> None:
        """Initialize EngineeringData."""
        super().__init__()
        self._set_data(
            key=self.__Keys.BLUEPRINT_ID,
            value=None,
            set_default_type=Optional[int],
        )
        self._set_data(
            key=self.__Keys.BLUEPRINT_NAME,
            value=None,
            set_default_type=Optional[str],
        )
        self._set_data(
            key=self.__Keys.ENGINEER,
            value=None,
            set_default_type=Optional[str],
        )
        self._set_data(
            key=self.__Keys.ENGINEER_ID,
            value=None,
            set_default_type=Optional[int],
        )
        self._set_data(
            key=self.__Keys.EXPERIMENTAL_EFFECT,
            value=None,
            set_default_type=Optional[str],
        )
        self._set_data(
            key=self.__Keys.EXPERIMENTAL_EFFECT_LOCALISED,
            value=None,
            set_default_type=Optional[str],
        )
        self._set_data(
            key=self.__Keys.LEVEL, value=None, set_default_type=Optional[int]
        )
        self._set_data(
            key=self.__Keys.MODIFIERS,
            value=[],
            set_default_type=List[ModifiersData],
        )
        self._set_data(
            key=self.__Keys.QUALITY,
            value=None,
            set_default_type=Optional[float],
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def blueprint_id(self) -> Optional[int]:
        """Get the engineering blueprint identifier.

        ### Returns:
        Optional[int] - Blueprint identifier.
        """
        return self._get_data(key=self.__Keys.BLUEPRINT_ID)

    @blueprint_id.setter
    def blueprint_id(self, value: Optional[int]) -> None:
        """Set the engineering blueprint identifier.

        ### Arguments:
        * value: Optional[int] - Blueprint identifier.
        """
        self._set_data(key=self.__Keys.BLUEPRINT_ID, value=value)

    @property
    def blueprint_name(self) -> Optional[str]:
        """Get the engineering blueprint name.

        ### Returns:
        Optional[str] - Blueprint internal name.
        """
        return self._get_data(key=self.__Keys.BLUEPRINT_NAME)

    @blueprint_name.setter
    def blueprint_name(self, value: Optional[str]) -> None:
        """Set the engineering blueprint name.

        ### Arguments:
        * value: Optional[str] - Blueprint internal name.
        """
        self._set_data(key=self.__Keys.BLUEPRINT_NAME, value=value)

    @property
    def engineer(self) -> Optional[str]:
        """Get the engineer name.

        ### Returns:
        Optional[str] - Engineer name.
        """
        return self._get_data(key=self.__Keys.ENGINEER)

    @engineer.setter
    def engineer(self, value: Optional[str]) -> None:
        """Set the engineer name.

        ### Arguments:
        * value: Optional[str] - Engineer name.
        """
        self._set_data(key=self.__Keys.ENGINEER, value=value)

    @property
    def engineer_id(self) -> Optional[int]:
        """Get the engineer identifier.

        ### Returns:
        Optional[int] - Engineer identifier.
        """
        return self._get_data(key=self.__Keys.ENGINEER_ID)

    @engineer_id.setter
    def engineer_id(self, value: Optional[int]) -> None:
        """Set the engineer identifier.

        ### Arguments:
        * value: Optional[int] - Engineer identifier.
        """
        self._set_data(key=self.__Keys.ENGINEER_ID, value=value)

    @property
    def experimental_effect(self) -> Optional[str]:
        """Get the engineering experimental effect key.

        ### Returns:
        Optional[str] - Experimental effect key.
        """
        return self._get_data(key=self.__Keys.EXPERIMENTAL_EFFECT)

    @experimental_effect.setter
    def experimental_effect(self, value: Optional[str]) -> None:
        """Set the engineering experimental effect key.

        ### Arguments:
        * value: Optional[str] - Experimental effect key.
        """
        self._set_data(key=self.__Keys.EXPERIMENTAL_EFFECT, value=value)

    @property
    def experimental_effect_localised(self) -> Optional[str]:
        """Get the localized experimental effect label.

        ### Returns:
        Optional[str] - Localized experimental effect label.
        """
        return self._get_data(key=self.__Keys.EXPERIMENTAL_EFFECT_LOCALISED)

    @experimental_effect_localised.setter
    def experimental_effect_localised(self, value: Optional[str]) -> None:
        """Set the localized experimental effect label.

        ### Arguments:
        * value: Optional[str] - Localized experimental effect label.
        """
        self._set_data(key=self.__Keys.EXPERIMENTAL_EFFECT_LOCALISED, value=value)

    @property
    def level(self) -> Optional[int]:
        """Get the engineering level.

        ### Returns:
        Optional[int] - Engineering level.
        """
        return self._get_data(key=self.__Keys.LEVEL)

    @level.setter
    def level(self, value: Optional[int]) -> None:
        """Set the engineering level.

        ### Arguments:
        * value: Optional[int] - Engineering level.
        """
        self._set_data(key=self.__Keys.LEVEL, value=value)

    @property
    def modifiers(self) -> List[ModifiersData]:
        """Get engineering modifier entries.

        ### Returns:
        List[ModifiersData] - Engineering modifier entries.
        """
        out: Optional[List[ModifiersData]] = self._get_data(key=self.__Keys.MODIFIERS)
        if out is None:
            out = []
            self._set_data(
                key=self.__Keys.MODIFIERS,
                value=out,
                set_default_type=List[ModifiersData],
            )
        return out

    @modifiers.setter
    def modifiers(self, value: List[ModifiersData]) -> None:
        """Set engineering modifier entries.

        ### Arguments:
        * value: List[ModifiersData] - Engineering modifier entries.
        """
        self._clear_data(key=self.__Keys.MODIFIERS)
        self._set_data(
            key=self.__Keys.MODIFIERS,
            value=value,
            set_default_type=List[ModifiersData],
        )

    @property
    def quality(self) -> Optional[float]:
        """Get the engineering quality.

        ### Returns:
        Optional[float] - Engineering quality.
        """
        return self._get_data(key=self.__Keys.QUALITY)

    @quality.setter
    def quality(self, value: Optional[float]) -> None:
        """Set the engineering quality.

        ### Arguments:
        * value: Optional[float] - Engineering quality.
        """
        self._set_data(key=self.__Keys.QUALITY, value=value)

    # #[PUBLIC METHODS]####################################################################
    def clear(self) -> None:
        """Clear EngineeringData state."""
        self._clear_data(key=_BaseKeys.EXTRA_DATA)
        self._clear_data(key=self.__Keys.BLUEPRINT_ID)
        self._clear_data(key=self.__Keys.BLUEPRINT_NAME)
        self._clear_data(key=self.__Keys.ENGINEER)
        self._clear_data(key=self.__Keys.ENGINEER_ID)
        self._clear_data(key=self.__Keys.EXPERIMENTAL_EFFECT)
        self._clear_data(key=self.__Keys.EXPERIMENTAL_EFFECT_LOCALISED)
        self._clear_data(key=self.__Keys.LEVEL)
        self._clear_data(key=self.__Keys.MODIFIERS)
        self._clear_data(key=self.__Keys.QUALITY)

    def update_from_event(self, event: Dict[str, Any]) -> None:
        """Update EngineeringData from a journal dictionary.

        ### Arguments:
        * event: Dict[str, Any] - Module engineering journal dictionary.
        """
        if not isinstance(event, dict):
            return

        self.clear()
        if EDKeys.BLUEPRINT_ID in event:
            self.blueprint_id = int(event[EDKeys.BLUEPRINT_ID])
        if EDKeys.BLUEPRINT_NAME in event:
            self.blueprint_name = event[EDKeys.BLUEPRINT_NAME]
        if EDKeys.ENGINEER in event:
            self.engineer = event[EDKeys.ENGINEER]
        if EDKeys.ENGINEER_ID in event:
            self.engineer_id = int(event[EDKeys.ENGINEER_ID])
        if EDKeys.EXPERIMENTAL_EFFECT in event:
            self.experimental_effect = event[EDKeys.EXPERIMENTAL_EFFECT]
        if EDKeys.EXPERIMENTAL_EFFECT_LOCALISED in event:
            self.experimental_effect_localised = event[
                EDKeys.EXPERIMENTAL_EFFECT_LOCALISED
            ]
        if EDKeys.LEVEL in event:
            self.level = int(event[EDKeys.LEVEL])
        if EDKeys.MODIFIERS in event and isinstance(event[EDKeys.MODIFIERS], list):
            self.modifiers = []
            for item in event[EDKeys.MODIFIERS]:
                if isinstance(item, dict):
                    modifier = ModifiersData()
                    modifier.update_from_event(item)
                    self.modifiers.append(modifier)
        if EDKeys.QUALITY in event:
            self.quality = float(event[EDKeys.QUALITY])
        self._update_extra_data(
            source=event,
            known_keys=[
                EDKeys.BLUEPRINT_ID,
                EDKeys.BLUEPRINT_NAME,
                EDKeys.ENGINEER,
                EDKeys.ENGINEER_ID,
                EDKeys.EXPERIMENTAL_EFFECT,
                EDKeys.EXPERIMENTAL_EFFECT_LOCALISED,
                EDKeys.LEVEL,
                EDKeys.MODIFIERS,
                EDKeys.QUALITY,
            ],
        )


class ModulesData(_BaseVesselData):
    """Data container for fitted ship module journal entries."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for ModulesData storage."""

        AMMO_IN_CLIP: str = "__ammo_in_clip__"
        AMMO_IN_HOPPER: str = "__ammo_in_hopper__"
        ENGINEERING: str = "__engineering__"
        HEALTH: str = "__health__"
        ITEM: str = "__item__"
        ITEM_LOCALISED: str = "__item_localised__"
        ON: str = "__on__"
        PRIORITY: str = "__priority__"
        SLOT: str = "__slot__"
        VALUE: str = "__value__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self) -> None:
        """Initialize ModulesData."""
        super().__init__()
        self._set_data(
            key=self.__Keys.AMMO_IN_CLIP,
            value=None,
            set_default_type=Optional[int],
        )
        self._set_data(
            key=self.__Keys.AMMO_IN_HOPPER,
            value=None,
            set_default_type=Optional[int],
        )
        self._set_data(
            key=self.__Keys.ENGINEERING,
            value=None,
            set_default_type=Optional[EngineeringData],
        )
        self._set_data(
            key=self.__Keys.HEALTH,
            value=None,
            set_default_type=Optional[float],
        )
        self._set_data(key=self.__Keys.ITEM, value=None, set_default_type=Optional[str])
        self._set_data(
            key=self.__Keys.ITEM_LOCALISED,
            value=None,
            set_default_type=Optional[str],
        )
        self._set_data(key=self.__Keys.ON, value=None, set_default_type=Optional[bool])
        self._set_data(
            key=self.__Keys.PRIORITY,
            value=None,
            set_default_type=Optional[int],
        )
        self._set_data(key=self.__Keys.SLOT, value=None, set_default_type=Optional[str])
        self._set_data(
            key=self.__Keys.VALUE,
            value=None,
            set_default_type=Optional[int],
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def ammo_in_clip(self) -> Optional[int]:
        """Get the ammo currently loaded in clip.

        ### Returns:
        Optional[int] - Ammo currently loaded in clip.
        """
        return self._get_data(key=self.__Keys.AMMO_IN_CLIP)

    @ammo_in_clip.setter
    def ammo_in_clip(self, value: Optional[int]) -> None:
        """Set the ammo currently loaded in clip.

        ### Arguments:
        * value: Optional[int] - Ammo currently loaded in clip.
        """
        self._set_data(key=self.__Keys.AMMO_IN_CLIP, value=value)

    @property
    def ammo_in_hopper(self) -> Optional[int]:
        """Get the reserve ammo in hopper.

        ### Returns:
        Optional[int] - Reserve ammo in hopper.
        """
        return self._get_data(key=self.__Keys.AMMO_IN_HOPPER)

    @ammo_in_hopper.setter
    def ammo_in_hopper(self, value: Optional[int]) -> None:
        """Set the reserve ammo in hopper.

        ### Arguments:
        * value: Optional[int] - Reserve ammo in hopper.
        """
        self._set_data(key=self.__Keys.AMMO_IN_HOPPER, value=value)

    @property
    def engineering(self) -> Optional[EngineeringData]:
        """Get engineering data for this module.

        ### Returns:
        Optional[EngineeringData] - Engineering data for this module.
        """
        return self._get_data(key=self.__Keys.ENGINEERING)

    @engineering.setter
    def engineering(self, value: Optional[EngineeringData]) -> None:
        """Set engineering data for this module.

        ### Arguments:
        * value: Optional[EngineeringData] - Engineering data for this module.
        """
        self._set_data(key=self.__Keys.ENGINEERING, value=value)

    @property
    def health(self) -> Optional[float]:
        """Get the module health.

        ### Returns:
        Optional[float] - Module health.
        """
        return self._get_data(key=self.__Keys.HEALTH)

    @health.setter
    def health(self, value: Optional[float]) -> None:
        """Set the module health.

        ### Arguments:
        * value: Optional[float] - Module health.
        """
        self._set_data(key=self.__Keys.HEALTH, value=value)

    @property
    def item(self) -> Optional[str]:
        """Get the module internal item name.

        ### Returns:
        Optional[str] - Module internal item name.
        """
        return self._get_data(key=self.__Keys.ITEM)

    @item.setter
    def item(self, value: Optional[str]) -> None:
        """Set the module internal item name.

        ### Arguments:
        * value: Optional[str] - Module internal item name.
        """
        self._set_data(key=self.__Keys.ITEM, value=value)

    @property
    def item_localised(self) -> Optional[str]:
        """Get the localized module item name.

        ### Returns:
        Optional[str] - Localized module item name.
        """
        return self._get_data(key=self.__Keys.ITEM_LOCALISED)

    @item_localised.setter
    def item_localised(self, value: Optional[str]) -> None:
        """Set the localized module item name.

        ### Arguments:
        * value: Optional[str] - Localized module item name.
        """
        self._set_data(key=self.__Keys.ITEM_LOCALISED, value=value)

    @property
    def on(self) -> Optional[bool]:
        """Get module power state.

        ### Returns:
        Optional[bool] - Module power state.
        """
        return self._get_data(key=self.__Keys.ON)

    @on.setter
    def on(self, value: Optional[bool]) -> None:
        """Set module power state.

        ### Arguments:
        * value: Optional[bool] - Module power state.
        """
        self._set_data(key=self.__Keys.ON, value=value)

    @property
    def priority(self) -> Optional[int]:
        """Get module power priority.

        ### Returns:
        Optional[int] - Module power priority.
        """
        return self._get_data(key=self.__Keys.PRIORITY)

    @priority.setter
    def priority(self, value: Optional[int]) -> None:
        """Set module power priority.

        ### Arguments:
        * value: Optional[int] - Module power priority.
        """
        self._set_data(key=self.__Keys.PRIORITY, value=value)

    @property
    def slot(self) -> Optional[str]:
        """Get the module slot identifier.

        ### Returns:
        Optional[str] - Module slot identifier.
        """
        return self._get_data(key=self.__Keys.SLOT)

    @slot.setter
    def slot(self, value: Optional[str]) -> None:
        """Set the module slot identifier.

        ### Arguments:
        * value: Optional[str] - Module slot identifier.
        """
        self._set_data(key=self.__Keys.SLOT, value=value)

    @property
    def value(self) -> Optional[int]:
        """Get the module value if present.

        ### Returns:
        Optional[int] - Module value if present.
        """
        return self._get_data(key=self.__Keys.VALUE)

    @value.setter
    def value(self, value: Optional[int]) -> None:
        """Set the module value if present.

        ### Arguments:
        * value: Optional[int] - Module value if present.
        """
        self._set_data(key=self.__Keys.VALUE, value=value)

    # #[PUBLIC METHODS]####################################################################
    def clear(self) -> None:
        """Clear ModulesData state."""
        self._clear_data(key=_BaseKeys.EXTRA_DATA)
        self._clear_data(key=self.__Keys.AMMO_IN_CLIP)
        self._clear_data(key=self.__Keys.AMMO_IN_HOPPER)
        self._clear_data(key=self.__Keys.ENGINEERING)
        self._clear_data(key=self.__Keys.HEALTH)
        self._clear_data(key=self.__Keys.ITEM)
        self._clear_data(key=self.__Keys.ITEM_LOCALISED)
        self._clear_data(key=self.__Keys.ON)
        self._clear_data(key=self.__Keys.PRIORITY)
        self._clear_data(key=self.__Keys.SLOT)
        self._clear_data(key=self.__Keys.VALUE)

    def update_from_event(self, event: Dict[str, Any]) -> None:
        """Update ModulesData from a journal dictionary.

        ### Arguments:
        * event: Dict[str, Any] - Single module journal dictionary.
        """
        if not isinstance(event, dict):
            return

        self.clear()
        if EDKeys.AMMO_IN_CLIP in event:
            self.ammo_in_clip = int(event[EDKeys.AMMO_IN_CLIP])
        if EDKeys.AMMO_IN_HOPPER in event:
            self.ammo_in_hopper = int(event[EDKeys.AMMO_IN_HOPPER])
        if EDKeys.ENGINEERING in event and isinstance(event[EDKeys.ENGINEERING], dict):
            engineering = EngineeringData()
            engineering.update_from_event(event[EDKeys.ENGINEERING])
            self.engineering = engineering
        if EDKeys.HEALTH in event:
            self.health = float(event[EDKeys.HEALTH])
        if EDKeys.ITEM in event:
            self.item = event[EDKeys.ITEM]
        if EDKeys.ITEM_LOCALISED in event:
            self.item_localised = event[EDKeys.ITEM_LOCALISED]
        if EDKeys.ON in event:
            self.on = bool(event[EDKeys.ON])
        if EDKeys.PRIORITY in event:
            self.priority = int(event[EDKeys.PRIORITY])
        if EDKeys.SLOT in event:
            self.slot = event[EDKeys.SLOT]
        if EDKeys.VALUE in event:
            self.value = int(event[EDKeys.VALUE])
        self._update_extra_data(
            source=event,
            known_keys=[
                EDKeys.AMMO_IN_CLIP,
                EDKeys.AMMO_IN_HOPPER,
                EDKeys.ENGINEERING,
                EDKeys.HEALTH,
                EDKeys.ITEM,
                EDKeys.ITEM_LOCALISED,
                EDKeys.ON,
                EDKeys.PRIORITY,
                EDKeys.SLOT,
                EDKeys.VALUE,
            ],
        )


class InventoryData(_BaseVesselData):
    """Data container for cargo inventory entries."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for InventoryData storage."""

        COUNT: str = "__count__"
        NAME: str = "__name__"
        STOLEN: str = "__stolen__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self) -> None:
        """Initialize InventoryData."""
        super().__init__()
        self._set_data(
            key=self.__Keys.COUNT,
            value=None,
            set_default_type=Optional[int],
        )
        self._set_data(key=self.__Keys.NAME, value=None, set_default_type=Optional[str])
        self._set_data(
            key=self.__Keys.STOLEN,
            value=None,
            set_default_type=Optional[int],
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def count(self) -> Optional[int]:
        """Get inventory item count.

        ### Returns:
        Optional[int] - Inventory item count.
        """
        return self._get_data(key=self.__Keys.COUNT)

    @count.setter
    def count(self, value: Optional[int]) -> None:
        """Set inventory item count.

        ### Arguments:
        * value: Optional[int] - Inventory item count.
        """
        self._set_data(key=self.__Keys.COUNT, value=value)

    @property
    def name(self) -> Optional[str]:
        """Get inventory item name.

        ### Returns:
        Optional[str] - Inventory item name.
        """
        return self._get_data(key=self.__Keys.NAME)

    @name.setter
    def name(self, value: Optional[str]) -> None:
        """Set inventory item name.

        ### Arguments:
        * value: Optional[str] - Inventory item name.
        """
        self._set_data(key=self.__Keys.NAME, value=value)

    @property
    def stolen(self) -> Optional[int]:
        """Get stolen item count.

        ### Returns:
        Optional[int] - Stolen item count.
        """
        return self._get_data(key=self.__Keys.STOLEN)

    @stolen.setter
    def stolen(self, value: Optional[int]) -> None:
        """Set stolen item count.

        ### Arguments:
        * value: Optional[int] - Stolen item count.
        """
        self._set_data(key=self.__Keys.STOLEN, value=value)

    # #[PUBLIC METHODS]####################################################################
    def clear(self) -> None:
        """Clear InventoryData state."""
        self._clear_data(key=_BaseKeys.EXTRA_DATA)
        self._clear_data(key=self.__Keys.COUNT)
        self._clear_data(key=self.__Keys.NAME)
        self._clear_data(key=self.__Keys.STOLEN)

    def update_from_event(self, event: Dict[str, Any]) -> None:
        """Update InventoryData from a journal dictionary.

        ### Arguments:
        * event: Dict[str, Any] - Single cargo inventory journal dictionary.
        """
        if not isinstance(event, dict):
            return

        self.clear()
        if EDKeys.COUNT in event:
            self.count = int(event[EDKeys.COUNT])
        if EDKeys.NAME in event:
            self.name = event[EDKeys.NAME]
        if EDKeys.STOLEN in event:
            self.stolen = int(event[EDKeys.STOLEN])
        self._update_extra_data(
            source=event,
            known_keys=[EDKeys.COUNT, EDKeys.NAME, EDKeys.STOLEN],
        )


class TransfersData(_BaseVesselData):
    """Data container for cargo transfer entries."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for TransfersData storage."""

        COUNT: str = "__count__"
        DIRECTION: str = "__direction__"
        TYPE: str = "__type__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self) -> None:
        """Initialize TransfersData."""
        super().__init__()
        self._set_data(
            key=self.__Keys.COUNT,
            value=None,
            set_default_type=Optional[int],
        )
        self._set_data(
            key=self.__Keys.DIRECTION,
            value=None,
            set_default_type=Optional[str],
        )
        self._set_data(key=self.__Keys.TYPE, value=None, set_default_type=Optional[str])

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def count(self) -> Optional[int]:
        """Get transferred item count.

        ### Returns:
        Optional[int] - Transferred item count.
        """
        return self._get_data(key=self.__Keys.COUNT)

    @count.setter
    def count(self, value: Optional[int]) -> None:
        """Set transferred item count.

        ### Arguments:
        * value: Optional[int] - Transferred item count.
        """
        self._set_data(key=self.__Keys.COUNT, value=value)

    @property
    def direction(self) -> Optional[str]:
        """Get transfer direction.

        ### Returns:
        Optional[str] - Transfer direction.
        """
        return self._get_data(key=self.__Keys.DIRECTION)

    @direction.setter
    def direction(self, value: Optional[str]) -> None:
        """Set transfer direction.

        ### Arguments:
        * value: Optional[str] - Transfer direction.
        """
        self._set_data(key=self.__Keys.DIRECTION, value=value)

    @property
    def item_type(self) -> Optional[str]:
        """Get transferred inventory type.

        ### Returns:
        Optional[str] - Transferred inventory type.
        """
        return self._get_data(key=self.__Keys.TYPE)

    @item_type.setter
    def item_type(self, value: Optional[str]) -> None:
        """Set transferred inventory type.

        ### Arguments:
        * value: Optional[str] - Transferred inventory type.
        """
        self._set_data(key=self.__Keys.TYPE, value=value)

    # #[PUBLIC METHODS]####################################################################
    def clear(self) -> None:
        """Clear TransfersData state."""
        self._clear_data(key=_BaseKeys.EXTRA_DATA)
        self._clear_data(key=self.__Keys.COUNT)
        self._clear_data(key=self.__Keys.DIRECTION)
        self._clear_data(key=self.__Keys.TYPE)

    def update_from_event(self, event: Dict[str, Any]) -> None:
        """Update TransfersData from a journal dictionary.

        ### Arguments:
        * event: Dict[str, Any] - Single cargo transfer journal dictionary.
        """
        if not isinstance(event, dict):
            return

        self.clear()
        if EDKeys.COUNT in event:
            self.count = int(event[EDKeys.COUNT])
        if EDKeys.DIRECTION in event:
            self.direction = event[EDKeys.DIRECTION]
        if EDKeys.TYPE in event:
            self.item_type = event[EDKeys.TYPE]
        self._update_extra_data(
            source=event,
            known_keys=[EDKeys.COUNT, EDKeys.DIRECTION, EDKeys.TYPE],
        )


class LockerItemData(_BaseVesselData):
    """Data container for ShipLocker entries."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for LockerItemData storage."""

        CATEGORY: str = "__category__"
        COUNT: str = "__count__"
        NAME: str = "__name__"
        NAME_LOCALISED: str = "__name_localised__"
        OWNER_ID: str = "__owner_id__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self) -> None:
        """Initialize LockerItemData."""
        super().__init__()
        self._set_data(
            key=self.__Keys.CATEGORY,
            value=None,
            set_default_type=Optional[str],
        )
        self._set_data(
            key=self.__Keys.COUNT,
            value=None,
            set_default_type=Optional[int],
        )
        self._set_data(key=self.__Keys.NAME, value=None, set_default_type=Optional[str])
        self._set_data(
            key=self.__Keys.NAME_LOCALISED,
            value=None,
            set_default_type=Optional[str],
        )
        self._set_data(
            key=self.__Keys.OWNER_ID,
            value=None,
            set_default_type=Optional[int],
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def category(self) -> Optional[str]:
        """Get the ShipLocker section category."""

        return self._get_data(key=self.__Keys.CATEGORY)

    @category.setter
    def category(self, value: Optional[str]) -> None:
        """Set the ShipLocker section category.

        ### Arguments:
        * value: Optional[str] - Section category.
        """
        self._set_data(key=self.__Keys.CATEGORY, value=value)

    @property
    def count(self) -> Optional[int]:
        """Get item count."""

        return self._get_data(key=self.__Keys.COUNT)

    @count.setter
    def count(self, value: Optional[int]) -> None:
        """Set item count.

        ### Arguments:
        * value: Optional[int] - Item count.
        """
        self._set_data(key=self.__Keys.COUNT, value=value)

    @property
    def name(self) -> Optional[str]:
        """Get internal item name."""

        return self._get_data(key=self.__Keys.NAME)

    @name.setter
    def name(self, value: Optional[str]) -> None:
        """Set internal item name.

        ### Arguments:
        * value: Optional[str] - Internal item name.
        """
        self._set_data(key=self.__Keys.NAME, value=value)

    @property
    def name_localised(self) -> Optional[str]:
        """Get localized item name."""

        return self._get_data(key=self.__Keys.NAME_LOCALISED)

    @name_localised.setter
    def name_localised(self, value: Optional[str]) -> None:
        """Set localized item name.

        ### Arguments:
        * value: Optional[str] - Localized item name.
        """
        self._set_data(key=self.__Keys.NAME_LOCALISED, value=value)

    @property
    def owner_id(self) -> Optional[int]:
        """Get owner identifier."""

        return self._get_data(key=self.__Keys.OWNER_ID)

    @owner_id.setter
    def owner_id(self, value: Optional[int]) -> None:
        """Set owner identifier.

        ### Arguments:
        * value: Optional[int] - Owner identifier.
        """
        self._set_data(key=self.__Keys.OWNER_ID, value=value)

    # #[PUBLIC METHODS]####################################################################
    def clear(self) -> None:
        """Clear LockerItemData state."""
        self._clear_data(key=_BaseKeys.EXTRA_DATA)
        self._clear_data(key=self.__Keys.CATEGORY)
        self._clear_data(key=self.__Keys.COUNT)
        self._clear_data(key=self.__Keys.NAME)
        self._clear_data(key=self.__Keys.NAME_LOCALISED)
        self._clear_data(key=self.__Keys.OWNER_ID)

    def update_from_event(self, event: Dict[str, Any]) -> None:
        """Update LockerItemData from a journal dictionary.

        ### Arguments:
        * event: Dict[str, Any] - Single ShipLocker item dictionary.
        """
        if not isinstance(event, dict):
            return

        self.clear()
        if EDKeys.COUNT in event:
            self.count = int(event[EDKeys.COUNT])
        if EDKeys.NAME in event:
            self.name = event[EDKeys.NAME]
        if EDKeys.NAME_LOCALISED in event:
            self.name_localised = event[EDKeys.NAME_LOCALISED]
        if EDKeys.OWNER_ID in event:
            self.owner_id = int(event[EDKeys.OWNER_ID])
        self._update_extra_data(
            source=event,
            known_keys=[
                EDKeys.COUNT,
                EDKeys.NAME,
                EDKeys.NAME_LOCALISED,
                EDKeys.OWNER_ID,
            ],
        )


class VesselData(_BaseVesselData):
    """Data container for ship loadout, cargo, and market journal data."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for VesselData storage."""

        CARGO_CAPACITY: str = "__cargo_capacity__"
        EVENT: str = "__event__"
        FUEL_CAPACITY: str = "__fuel_capacity__"
        HULL_HEALTH: str = "__hull_health__"
        INVENTORY: str = "__inventory__"
        ITEMS: str = "__items__"
        MAX_JUMP_RANGE: str = "__max_jump_range__"
        MODULES: str = "__modules__"
        MODULES_VALUE: str = "__modules_value__"
        REBUY: str = "__rebuy__"
        RELOAD_ALL: str = "__reload_all__"
        RELOAD_INVENTORY: str = "__reload_inventory__"
        RELOAD_ITEMS: str = "__reload_items__"
        SHIP: str = "__ship__"
        SHIP_ID: str = "__ship_id__"
        SHIP_IDENT: str = "__ship_ident__"
        SHIP_LOCALISED: str = "__ship_localised__"
        SHIP_NAME: str = "__ship_name__"
        TIMESTAMP: str = "__timestamp__"
        TO_CARRIER: str = "tocarrier"
        TO_SHIP: str = "toship"
        TRANSFERS: str = "__transfers__"
        UNLADEN_MASS: str = "__unladen_mass__"
        VESSEL: str = "__vessel__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self) -> None:
        """Initialize VesselData."""
        super().__init__()
        self._set_data(
            key=self.__Keys.CARGO_CAPACITY,
            value=None,
            set_default_type=Optional[int],
        )
        self._set_data(
            key=self.__Keys.EVENT, value=None, set_default_type=Optional[str]
        )
        self._set_data(
            key=self.__Keys.FUEL_CAPACITY,
            value=None,
            set_default_type=Optional[FuelCapacityData],
        )
        self._set_data(
            key=self.__Keys.HULL_HEALTH,
            value=None,
            set_default_type=Optional[float],
        )
        self._set_data(
            key=self.__Keys.INVENTORY,
            value=[],
            set_default_type=List[InventoryData],
        )
        self._set_data(
            key=self.__Keys.ITEMS,
            value=[],
            set_default_type=List[LockerItemData],
        )
        self._set_data(
            key=self.__Keys.MAX_JUMP_RANGE,
            value=None,
            set_default_type=Optional[float],
        )
        self._set_data(
            key=self.__Keys.MODULES,
            value=[],
            set_default_type=List[ModulesData],
        )
        self._set_data(
            key=self.__Keys.MODULES_VALUE,
            value=None,
            set_default_type=Optional[int],
        )
        self._set_data(
            key=self.__Keys.RELOAD_ALL,
            value=False,
            set_default_type=bool,
        )
        self._set_data(
            key=self.__Keys.RELOAD_INVENTORY,
            value=False,
            set_default_type=bool,
        )
        self._set_data(
            key=self.__Keys.RELOAD_ITEMS,
            value=False,
            set_default_type=bool,
        )
        self._set_data(
            key=self.__Keys.REBUY, value=None, set_default_type=Optional[int]
        )
        self._set_data(key=self.__Keys.SHIP, value=None, set_default_type=Optional[str])
        self._set_data(
            key=self.__Keys.SHIP_ID,
            value=None,
            set_default_type=Optional[int],
        )
        self._set_data(
            key=self.__Keys.SHIP_IDENT,
            value=None,
            set_default_type=Optional[str],
        )
        self._set_data(
            key=self.__Keys.SHIP_LOCALISED,
            value=None,
            set_default_type=Optional[str],
        )
        self._set_data(
            key=self.__Keys.SHIP_NAME,
            value=None,
            set_default_type=Optional[str],
        )
        self._set_data(
            key=self.__Keys.TIMESTAMP,
            value=None,
            set_default_type=Optional[str],
        )
        self._set_data(
            key=self.__Keys.TRANSFERS,
            value=[],
            set_default_type=List[TransfersData],
        )
        self._set_data(
            key=self.__Keys.UNLADEN_MASS,
            value=None,
            set_default_type=Optional[float],
        )
        self._set_data(
            key=self.__Keys.VESSEL,
            value=None,
            set_default_type=Optional[str],
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def cargo_capacity(self) -> Optional[int]:
        """Get cargo capacity.

        ### Returns:
        Optional[int] - Cargo capacity.
        """
        return self._get_data(key=self.__Keys.CARGO_CAPACITY)

    @cargo_capacity.setter
    def cargo_capacity(self, value: Optional[int]) -> None:
        """Set cargo capacity.

        ### Arguments:
        * value: Optional[int] - Cargo capacity.
        """
        self._set_data(key=self.__Keys.CARGO_CAPACITY, value=value)

    @property
    def event(self) -> Optional[str]:
        """Get the journal event name.

        ### Returns:
        Optional[str] - Journal event name.
        """
        return self._get_data(key=self.__Keys.EVENT)

    @event.setter
    def event(self, value: Optional[str]) -> None:
        """Set the journal event name.

        ### Arguments:
        * value: Optional[str] - Journal event name.
        """
        self._set_data(key=self.__Keys.EVENT, value=value)

    @property
    def fuel_capacity(self) -> Optional[FuelCapacityData]:
        """Get fuel capacity data.

        ### Returns:
        Optional[FuelCapacityData] - Fuel capacity data.
        """
        return self._get_data(key=self.__Keys.FUEL_CAPACITY)

    @fuel_capacity.setter
    def fuel_capacity(self, value: Optional[FuelCapacityData]) -> None:
        """Set fuel capacity data.

        ### Arguments:
        * value: Optional[FuelCapacityData] - Fuel capacity data.
        """
        self._set_data(key=self.__Keys.FUEL_CAPACITY, value=value)

    @property
    def hull_health(self) -> Optional[float]:
        """Get hull health.

        ### Returns:
        Optional[float] - Hull health.
        """
        return self._get_data(key=self.__Keys.HULL_HEALTH)

    @hull_health.setter
    def hull_health(self, value: Optional[float]) -> None:
        """Set hull health.

        ### Arguments:
        * value: Optional[float] - Hull health.
        """
        self._set_data(key=self.__Keys.HULL_HEALTH, value=value)

    @property
    def inventory(self) -> List[InventoryData]:
        """Get cargo inventory entries.

        ### Returns:
        List[InventoryData] - Cargo inventory entries.
        """
        out: Optional[List[InventoryData]] = self._get_data(key=self.__Keys.INVENTORY)
        if out is None:
            out = []
            self._set_data(
                key=self.__Keys.INVENTORY,
                value=out,
                set_default_type=List[InventoryData],
            )
        return out

    @inventory.setter
    def inventory(self, value: List[InventoryData]) -> None:
        """Set cargo inventory entries.

        ### Arguments:
        * value: List[InventoryData] - Cargo inventory entries.
        """
        self._clear_data(key=self.__Keys.INVENTORY)
        self._set_data(
            key=self.__Keys.INVENTORY,
            value=value,
            set_default_type=List[InventoryData],
        )

    @property
    def max_jump_range(self) -> Optional[float]:
        """Get maximum jump range.

        ### Returns:
        Optional[float] - Maximum jump range.
        """
        return self._get_data(key=self.__Keys.MAX_JUMP_RANGE)

    @max_jump_range.setter
    def max_jump_range(self, value: Optional[float]) -> None:
        """Set maximum jump range.

        ### Arguments:
        * value: Optional[float] - Maximum jump range.
        """
        self._set_data(key=self.__Keys.MAX_JUMP_RANGE, value=value)

    @property
    def items(self) -> List[LockerItemData]:
        """Get ShipLocker items."""
        out: Optional[List[LockerItemData]] = self._get_data(key=self.__Keys.ITEMS)
        if out is None:
            out = []
            self._set_data(
                key=self.__Keys.ITEMS,
                value=out,
                set_default_type=List[LockerItemData],
            )
        return out

    @items.setter
    def items(self, value: List[LockerItemData]) -> None:
        """Set ShipLocker items.

        ### Arguments:
        * value: List[LockerItemData] - ShipLocker items.
        """
        self._clear_data(key=self.__Keys.ITEMS)
        self._set_data(
            key=self.__Keys.ITEMS,
            value=value,
            set_default_type=List[LockerItemData],
        )

    @property
    def modules(self) -> List[ModulesData]:
        """Get fitted module entries.

        ### Returns:
        List[ModulesData] - Fitted module entries.
        """
        out: Optional[List[ModulesData]] = self._get_data(key=self.__Keys.MODULES)
        if out is None:
            out = []
            self._set_data(
                key=self.__Keys.MODULES,
                value=out,
                set_default_type=List[ModulesData],
            )
        return out

    @modules.setter
    def modules(self, value: List[ModulesData]) -> None:
        """Set fitted module entries.

        ### Arguments:
        * value: List[ModulesData] - Fitted module entries.
        """
        self._clear_data(key=self.__Keys.MODULES)
        self._set_data(
            key=self.__Keys.MODULES,
            value=value,
            set_default_type=List[ModulesData],
        )

    @property
    def modules_value(self) -> Optional[int]:
        """Get modules value.

        ### Returns:
        Optional[int] - Total modules value.
        """
        return self._get_data(key=self.__Keys.MODULES_VALUE)

    @modules_value.setter
    def modules_value(self, value: Optional[int]) -> None:
        """Set modules value.

        ### Arguments:
        * value: Optional[int] - Total modules value.
        """
        self._set_data(key=self.__Keys.MODULES_VALUE, value=value)

    @property
    def rebuy(self) -> Optional[int]:
        """Get rebuy cost.

        ### Returns:
        Optional[int] - Rebuy cost.
        """
        return self._get_data(key=self.__Keys.REBUY)

    @rebuy.setter
    def rebuy(self, value: Optional[int]) -> None:
        """Set rebuy cost.

        ### Arguments:
        * value: Optional[int] - Rebuy cost.
        """
        self._set_data(key=self.__Keys.REBUY, value=value)

    @property
    def reload_all(self) -> bool:
        """Get the full-reload merge flag.

        ### Returns:
        bool - True when merge should replace the whole object.
        """
        out: Optional[bool] = self._get_data(key=self.__Keys.RELOAD_ALL)
        return bool(out)

    @reload_all.setter
    def reload_all(self, value: bool) -> None:
        """Set the full-reload merge flag.

        ### Arguments:
        * value: bool - True when merge should replace the whole object.
        """
        self._set_data(key=self.__Keys.RELOAD_ALL, value=value)

    @property
    def reload_inventory(self) -> bool:
        """Get the inventory-reload merge flag.

        ### Returns:
        bool - True when merge should replace inventory before applying updates.
        """
        out: Optional[bool] = self._get_data(key=self.__Keys.RELOAD_INVENTORY)
        return bool(out)

    @reload_inventory.setter
    def reload_inventory(self, value: bool) -> None:
        """Set the inventory-reload merge flag.

        ### Arguments:
        * value: bool - True when merge should replace inventory before applying updates.
        """
        self._set_data(key=self.__Keys.RELOAD_INVENTORY, value=value)

    @property
    def reload_items(self) -> bool:
        """Get the items-reload merge flag."""
        out: Optional[bool] = self._get_data(key=self.__Keys.RELOAD_ITEMS)
        return bool(out)

    @reload_items.setter
    def reload_items(self, value: bool) -> None:
        """Set the items-reload merge flag.

        ### Arguments:
        * value: bool - True when merge should replace `.items`.
        """
        self._set_data(key=self.__Keys.RELOAD_ITEMS, value=value)

    @property
    def ship(self) -> Optional[str]:
        """Get the internal ship type.

        ### Returns:
        Optional[str] - Internal ship type.
        """
        return self._get_data(key=self.__Keys.SHIP)

    @ship.setter
    def ship(self, value: Optional[str]) -> None:
        """Set the internal ship type.

        ### Arguments:
        * value: Optional[str] - Internal ship type.
        """
        self._set_data(key=self.__Keys.SHIP, value=value)

    @property
    def ship_id(self) -> Optional[int]:
        """Get the Frontier ship identifier.

        ### Returns:
        Optional[int] - Frontier ship identifier.
        """
        return self._get_data(key=self.__Keys.SHIP_ID)

    @ship_id.setter
    def ship_id(self, value: Optional[int]) -> None:
        """Set the Frontier ship identifier.

        ### Arguments:
        * value: Optional[int] - Frontier ship identifier.
        """
        self._set_data(key=self.__Keys.SHIP_ID, value=value)

    @property
    def ship_ident(self) -> Optional[str]:
        """Get the commander-assigned ship identifier.

        ### Returns:
        Optional[str] - Commander-assigned ship identifier.
        """
        return self._get_data(key=self.__Keys.SHIP_IDENT)

    @ship_ident.setter
    def ship_ident(self, value: Optional[str]) -> None:
        """Set the commander-assigned ship identifier.

        ### Arguments:
        * value: Optional[str] - Commander-assigned ship identifier.
        """
        self._set_data(key=self.__Keys.SHIP_IDENT, value=value)

    @property
    def ship_localised(self) -> Optional[str]:
        """Get the localized ship name if available.

        ### Returns:
        Optional[str] - Localized ship name.
        """
        return self._get_data(key=self.__Keys.SHIP_LOCALISED)

    @ship_localised.setter
    def ship_localised(self, value: Optional[str]) -> None:
        """Set the localized ship name if available.

        ### Arguments:
        * value: Optional[str] - Localized ship name.
        """
        self._set_data(key=self.__Keys.SHIP_LOCALISED, value=value)

    @property
    def ship_name(self) -> Optional[str]:
        """Get the commander-assigned ship name.

        ### Returns:
        Optional[str] - Commander-assigned ship name.
        """
        return self._get_data(key=self.__Keys.SHIP_NAME)

    @ship_name.setter
    def ship_name(self, value: Optional[str]) -> None:
        """Set the commander-assigned ship name.

        ### Arguments:
        * value: Optional[str] - Commander-assigned ship name.
        """
        self._set_data(key=self.__Keys.SHIP_NAME, value=value)

    @property
    def timestamp(self) -> Optional[str]:
        """Get the journal timestamp string.

        ### Returns:
        Optional[str] - Journal timestamp string.
        """
        return self._get_data(key=self.__Keys.TIMESTAMP)

    @timestamp.setter
    def timestamp(self, value: Optional[str]) -> None:
        """Set the journal timestamp string.

        ### Arguments:
        * value: Optional[str] - Journal timestamp string.
        """
        self._set_data(key=self.__Keys.TIMESTAMP, value=value)

    @property
    def transfers(self) -> List[TransfersData]:
        """Get cargo transfer entries.

        ### Returns:
        List[TransfersData] - Cargo transfer entries.
        """
        out: Optional[List[TransfersData]] = self._get_data(key=self.__Keys.TRANSFERS)
        if out is None:
            out = []
            self._set_data(
                key=self.__Keys.TRANSFERS,
                value=out,
                set_default_type=List[TransfersData],
            )
        return out

    @transfers.setter
    def transfers(self, value: List[TransfersData]) -> None:
        """Set cargo transfer entries.

        ### Arguments:
        * value: List[TransfersData] - Cargo transfer entries.
        """
        self._clear_data(key=self.__Keys.TRANSFERS)
        self._set_data(
            key=self.__Keys.TRANSFERS,
            value=value,
            set_default_type=List[TransfersData],
        )

    @property
    def unladen_mass(self) -> Optional[float]:
        """Get unladen ship mass.

        ### Returns:
        Optional[float] - Unladen ship mass.
        """
        return self._get_data(key=self.__Keys.UNLADEN_MASS)

    @unladen_mass.setter
    def unladen_mass(self, value: Optional[float]) -> None:
        """Set unladen ship mass.

        ### Arguments:
        * value: Optional[float] - Unladen ship mass.
        """
        self._set_data(key=self.__Keys.UNLADEN_MASS, value=value)

    @property
    def vessel(self) -> Optional[str]:
        """Get the cargo event vessel scope.

        ### Returns:
        Optional[str] - Cargo event vessel scope.
        """
        return self._get_data(key=self.__Keys.VESSEL)

    @vessel.setter
    def vessel(self, value: Optional[str]) -> None:
        """Set the cargo event vessel scope.

        ### Arguments:
        * value: Optional[str] - Cargo event vessel scope.
        """
        self._set_data(key=self.__Keys.VESSEL, value=value)

    # #[PUBLIC METHODS]####################################################################
    def clear(self) -> None:
        """Clear VesselData state."""
        self._clear_data(key=_BaseKeys.EXTRA_DATA)
        self._clear_data(key=self.__Keys.CARGO_CAPACITY)
        self._clear_data(key=self.__Keys.EVENT)
        self._clear_data(key=self.__Keys.FUEL_CAPACITY)
        self._clear_data(key=self.__Keys.HULL_HEALTH)
        self._clear_data(key=self.__Keys.INVENTORY)
        self._clear_data(key=self.__Keys.ITEMS)
        self._clear_data(key=self.__Keys.MAX_JUMP_RANGE)
        self._clear_data(key=self.__Keys.MODULES)
        self._clear_data(key=self.__Keys.MODULES_VALUE)
        self._clear_data(key=self.__Keys.RELOAD_ALL)
        self._clear_data(key=self.__Keys.RELOAD_INVENTORY)
        self._clear_data(key=self.__Keys.RELOAD_ITEMS)
        self._clear_data(key=self.__Keys.REBUY)
        self._clear_data(key=self.__Keys.SHIP)
        self._clear_data(key=self.__Keys.SHIP_ID)
        self._clear_data(key=self.__Keys.SHIP_IDENT)
        self._clear_data(key=self.__Keys.SHIP_LOCALISED)
        self._clear_data(key=self.__Keys.SHIP_NAME)
        self._clear_data(key=self.__Keys.TIMESTAMP)
        self._clear_data(key=self.__Keys.TRANSFERS)
        self._clear_data(key=self.__Keys.UNLADEN_MASS)
        self._clear_data(key=self.__Keys.VESSEL)

    def update_from_event(self, event: Dict[str, Any]) -> None:
        """Update VesselData from supported ship cargo/loadout journal records.

        ### Arguments:
        * event: Dict[str, Any] - Supported ship cargo/loadout journal dictionary.
        """
        if not isinstance(event, dict):
            return

        event_name: Optional[str] = event.get(EDKeys.EVENT)
        if event_name is not None and event_name not in (
            EDEventNames.CARGO,
            EDEventNames.CARGO_TRANSFER,
            EDEventNames.LOADOUT,
            EDEventNames.MARKET_BUY,
            EDEventNames.MARKET_SELL,
            EDEventNames.SHIP_LOCKER,
        ):
            return

        if event_name == EDEventNames.SHIP_LOCKER:
            self.clear()
            if EDKeys.EVENT in event:
                self.event = event[EDKeys.EVENT]
            if EDKeys.TIMESTAMP in event:
                self.timestamp = event[EDKeys.TIMESTAMP]
            self.items = []
            self.__append_locker_items(category=EDKeys.COMPONENTS, event=event)
            self.__append_locker_items(category=EDKeys.CONSUMABLES, event=event)
            self.__append_locker_items(category=EDKeys.DATA, event=event)
            self.__append_locker_items(category=EDKeys.ITEMS, event=event)
            self.reload_items = True
            self._update_extra_data(
                source=event,
                known_keys=[
                    EDKeys.COMPONENTS,
                    EDKeys.CONSUMABLES,
                    EDKeys.DATA,
                    EDKeys.EVENT,
                    EDKeys.ITEMS,
                    EDKeys.TIMESTAMP,
                ],
            )
            return

        if event_name == EDEventNames.MARKET_BUY:
            self.clear()
            if EDKeys.EVENT in event:
                self.event = event[EDKeys.EVENT]
            if EDKeys.TIMESTAMP in event:
                self.timestamp = event[EDKeys.TIMESTAMP]
            if EDKeys.TYPE in event and EDKeys.COUNT in event:
                self.__add_inventory_delta(
                    item_type=event[EDKeys.TYPE],
                    count=int(event[EDKeys.COUNT]),
                )
            self._update_extra_data(
                source=event,
                known_keys=[
                    EDKeys.BUY_PRICE,
                    EDKeys.COUNT,
                    EDKeys.EVENT,
                    EDKeys.MARKET_ID,
                    EDKeys.TIMESTAMP,
                    EDKeys.TOTAL_COST,
                    EDKeys.TYPE,
                ],
            )
            return

        if event_name == EDEventNames.MARKET_SELL:
            self.clear()
            if EDKeys.EVENT in event:
                self.event = event[EDKeys.EVENT]
            if EDKeys.TIMESTAMP in event:
                self.timestamp = event[EDKeys.TIMESTAMP]
            if EDKeys.TYPE in event and EDKeys.COUNT in event:
                self.__add_inventory_delta(
                    item_type=event[EDKeys.TYPE],
                    count=-int(event[EDKeys.COUNT]),
                )
            self._update_extra_data(
                source=event,
                known_keys=[
                    EDKeys.AVG_PRICE_PAID,
                    EDKeys.COUNT,
                    EDKeys.EVENT,
                    EDKeys.MARKET_ID,
                    EDKeys.SELL_PRICE,
                    EDKeys.TIMESTAMP,
                    EDKeys.TOTAL_SALE,
                    EDKeys.TYPE,
                ],
            )
            return

        if event_name == EDEventNames.CARGO_TRANSFER:
            self.clear()
            if EDKeys.EVENT in event:
                self.event = event[EDKeys.EVENT]
            if EDKeys.TIMESTAMP in event:
                self.timestamp = event[EDKeys.TIMESTAMP]
            if EDKeys.TRANSFERS in event and isinstance(event[EDKeys.TRANSFERS], list):
                self.transfers = []
                for item in event[EDKeys.TRANSFERS]:
                    if isinstance(item, dict):
                        transfer_item = TransfersData()
                        transfer_item.update_from_event(item)
                        self.transfers.append(transfer_item)
                        self.__build_inventory_delta_from_transfer(transfer_item)
            self._update_extra_data(
                source=event,
                known_keys=[EDKeys.EVENT, EDKeys.TIMESTAMP, EDKeys.TRANSFERS],
            )
            return

        if event_name == EDEventNames.CARGO and EDKeys.INVENTORY not in event:
            return

        self.clear()
        if EDKeys.CARGO_CAPACITY in event:
            self.cargo_capacity = int(event[EDKeys.CARGO_CAPACITY])
        if EDKeys.EVENT in event:
            self.event = event[EDKeys.EVENT]
        if EDKeys.FUEL_CAPACITY in event and isinstance(
            event[EDKeys.FUEL_CAPACITY], dict
        ):
            fuel_capacity = FuelCapacityData()
            fuel_capacity.update_from_event(event[EDKeys.FUEL_CAPACITY])
            self.fuel_capacity = fuel_capacity
        if EDKeys.HULL_HEALTH in event:
            self.hull_health = float(event[EDKeys.HULL_HEALTH])
        if EDKeys.INVENTORY in event and isinstance(event[EDKeys.INVENTORY], list):
            self.inventory = []
            for item in event[EDKeys.INVENTORY]:
                if isinstance(item, dict):
                    inventory_item = InventoryData()
                    inventory_item.update_from_event(item)
                    self.inventory.append(inventory_item)
        if EDKeys.MAX_JUMP_RANGE in event:
            self.max_jump_range = float(event[EDKeys.MAX_JUMP_RANGE])
        if EDKeys.MODULES in event and isinstance(event[EDKeys.MODULES], list):
            self.modules = []
            for item in event[EDKeys.MODULES]:
                if isinstance(item, dict):
                    module = ModulesData()
                    module.update_from_event(item)
                    self.modules.append(module)
        if EDKeys.MODULES_VALUE in event:
            self.modules_value = int(event[EDKeys.MODULES_VALUE])
        if event_name == EDEventNames.CARGO:
            self.reload_inventory = True
        if EDKeys.REBUY in event:
            self.rebuy = int(event[EDKeys.REBUY])
        if EDKeys.SHIP in event:
            self.ship = event[EDKeys.SHIP]
        if EDKeys.SHIP_ID in event:
            self.ship_id = int(event[EDKeys.SHIP_ID])
        if EDKeys.SHIP_IDENT in event:
            self.ship_ident = event[EDKeys.SHIP_IDENT]
        if EDKeys.SHIP_LOCALISED in event:
            self.ship_localised = event[EDKeys.SHIP_LOCALISED]
        if EDKeys.SHIP_NAME in event:
            self.ship_name = event[EDKeys.SHIP_NAME]
        if EDKeys.TIMESTAMP in event:
            self.timestamp = event[EDKeys.TIMESTAMP]
        if EDKeys.UNLADEN_MASS in event:
            self.unladen_mass = float(event[EDKeys.UNLADEN_MASS])
        if EDKeys.VESSEL in event:
            self.vessel = event[EDKeys.VESSEL]
        if event_name == EDEventNames.LOADOUT:
            self.reload_all = True
        self._update_extra_data(
            source=event,
            known_keys=[
                EDKeys.CARGO_CAPACITY,
                EDKeys.EVENT,
                EDKeys.FUEL_CAPACITY,
                EDKeys.HULL_HEALTH,
                EDKeys.INVENTORY,
                EDKeys.MAX_JUMP_RANGE,
                EDKeys.MODULES,
                EDKeys.MODULES_VALUE,
                EDKeys.REBUY,
                EDKeys.SHIP,
                EDKeys.SHIP_ID,
                EDKeys.SHIP_IDENT,
                EDKeys.SHIP_LOCALISED,
                EDKeys.SHIP_NAME,
                EDKeys.TIMESTAMP,
                EDKeys.TRANSFERS,
                EDKeys.UNLADEN_MASS,
                EDKeys.VESSEL,
            ],
        )

    def update_from_vessel(self, vessel_data: "VesselData") -> None:
        """Merge another VesselData object into the current object.

        Non-None scalar/object properties replace current values. Inventory
        entries are merged additively using positive or negative `count`
        values from the incoming object.

        ### Arguments:
        * vessel_data: VesselData - Source vessel data to merge.
        """
        if not isinstance(vessel_data, VesselData):
            return

        if vessel_data.reload_all:
            self.__replace_from_vessel(vessel_data)
            self.reload_all = False
            self.reload_inventory = False
            self.reload_items = False
            return

        if vessel_data.reload_inventory:
            self.inventory = []
        if vessel_data.reload_items:
            self.items = list(vessel_data.items)

        if vessel_data.cargo_capacity is not None:
            self.cargo_capacity = vessel_data.cargo_capacity
        if vessel_data.event is not None:
            self.event = vessel_data.event
        if vessel_data.fuel_capacity is not None:
            self.fuel_capacity = vessel_data.fuel_capacity
        if vessel_data.hull_health is not None:
            self.hull_health = vessel_data.hull_health
        if vessel_data.inventory:
            for inventory_item in vessel_data.inventory:
                self.__add_inventory_delta(
                    item_type=inventory_item.name,
                    count=inventory_item.count,
                    stolen=inventory_item.stolen,
                )
        if vessel_data.max_jump_range is not None:
            self.max_jump_range = vessel_data.max_jump_range
        if vessel_data.items and not vessel_data.reload_items:
            self.items = vessel_data.items
        if vessel_data.modules:
            self.modules = vessel_data.modules
        if vessel_data.modules_value is not None:
            self.modules_value = vessel_data.modules_value
        if vessel_data.rebuy is not None:
            self.rebuy = vessel_data.rebuy
        if vessel_data.ship is not None:
            self.ship = vessel_data.ship
        if vessel_data.ship_id is not None:
            self.ship_id = vessel_data.ship_id
        if vessel_data.ship_ident is not None:
            self.ship_ident = vessel_data.ship_ident
        if vessel_data.ship_localised is not None:
            self.ship_localised = vessel_data.ship_localised
        if vessel_data.ship_name is not None:
            self.ship_name = vessel_data.ship_name
        if vessel_data.timestamp is not None:
            self.timestamp = vessel_data.timestamp
        if vessel_data.transfers:
            self.transfers = vessel_data.transfers
        if vessel_data.unladen_mass is not None:
            self.unladen_mass = vessel_data.unladen_mass
        if vessel_data.vessel is not None:
            self.vessel = vessel_data.vessel
        if vessel_data.extra_data_dict:
            merged_extra: Dict[str, Any] = dict(self.extra_data_dict)
            merged_extra.update(vessel_data.extra_data_dict)
            self.extra_data_dict = merged_extra
        self.reload_all = False
        self.reload_inventory = False
        self.reload_items = False

    # #[PRIVATE METHODS]###################################################################
    def __add_inventory_delta(
        self, item_type: Optional[str], count: Optional[int], stolen: Optional[int] = 0
    ) -> None:
        """Add a signed inventory delta for a specific commodity.

        ### Arguments:
        * item_type: Optional[str] - Inventory commodity internal name.
        * count: Optional[int] - Signed quantity delta.
        * stolen: Optional[int] - Stolen flag or count for new entries.
        """
        if item_type is None or count is None:
            return

        for inventory_item in self.inventory:
            if inventory_item.name == item_type:
                current_count: int = inventory_item.count or 0
                inventory_item.count = current_count + count
                return

        inventory_item = InventoryData()
        inventory_item.name = item_type
        inventory_item.count = count
        inventory_item.stolen = stolen or 0
        self.inventory.append(inventory_item)

    def __build_inventory_delta_from_transfer(
        self, transfer_item: TransfersData
    ) -> None:
        """Convert a transfer entry into an inventory delta entry.

        ### Arguments:
        * transfer_item: TransfersData - Cargo transfer entry to convert.
        """
        if transfer_item.item_type is None or transfer_item.count is None:
            return

        if transfer_item.direction == self.__Keys.TO_SHIP:
            self.__add_inventory_delta(
                item_type=transfer_item.item_type,
                count=transfer_item.count,
            )
            return
        if transfer_item.direction == self.__Keys.TO_CARRIER:
            self.__add_inventory_delta(
                item_type=transfer_item.item_type,
                count=-transfer_item.count,
            )

    def __replace_from_vessel(self, vessel_data: "VesselData") -> None:
        """Replace current object state from another VesselData instance.

        ### Arguments:
        * vessel_data: VesselData - Source vessel data.
        """
        existing_items: List[LockerItemData] = list(self.items)
        self.clear()
        self.cargo_capacity = vessel_data.cargo_capacity
        self.event = vessel_data.event
        self.fuel_capacity = vessel_data.fuel_capacity
        self.hull_health = vessel_data.hull_health
        self.inventory = list(vessel_data.inventory)
        if vessel_data.reload_items or vessel_data.items:
            self.items = list(vessel_data.items)
        else:
            self.items = existing_items
        self.max_jump_range = vessel_data.max_jump_range
        self.modules = list(vessel_data.modules)
        self.modules_value = vessel_data.modules_value
        self.rebuy = vessel_data.rebuy
        self.ship = vessel_data.ship
        self.ship_id = vessel_data.ship_id
        self.ship_ident = vessel_data.ship_ident
        self.ship_localised = vessel_data.ship_localised
        self.ship_name = vessel_data.ship_name
        self.timestamp = vessel_data.timestamp
        self.transfers = list(vessel_data.transfers)
        self.unladen_mass = vessel_data.unladen_mass
        self.vessel = vessel_data.vessel
        self.extra_data_dict = dict(vessel_data.extra_data_dict)

    def __append_locker_items(self, category: str, event: Dict[str, Any]) -> None:
        """Append ShipLocker items from a specific category.

        ### Arguments:
        * category: str - ShipLocker category key.
        * event: Dict[str, Any] - ShipLocker journal event.
        """
        values: Any = event.get(category)
        if not isinstance(values, list):
            return
        for item in values:
            if not isinstance(item, dict):
                continue
            locker_item = LockerItemData()
            locker_item.update_from_event(item)
            locker_item.category = category
            self.items.append(locker_item)


# #[EOF]#######################################################################
