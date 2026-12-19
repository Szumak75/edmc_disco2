# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-20

Purpose: Typed fleet-carrier cargo data containers.
"""

from inspect import currentframe
from typing import Any, Dict, List, Optional

from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.raisetool import Raise


class FleetCarrierCargoItemData(BData):
    """Store one fleet-carrier commodity entry."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for cargo item storage."""

        CATEGORY_NAME: str = "__fcc_category_name__"
        BUY_PRICE: str = "__fcc_buy_price__"
        LOC_NAME: str = "__fcc_loc_name__"
        STOCK: str = "__fcc_stock__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(
        self,
        loc_name: str = "",
        category_name: str = "",
        stock: int = 0,
        buy_price: int = 0,
    ) -> None:
        """Initialize a fleet-carrier cargo item.

        ### Arguments:
        * loc_name: str - Localized commodity name.
        * category_name: str - Commodity category name.
        * stock: int - Current commodity stock.
        * buy_price: int - Current carrier buy price.
        """
        self._set_data(key=self.__Keys.LOC_NAME, value=loc_name, set_default_type=str)
        self._set_data(
            key=self.__Keys.CATEGORY_NAME,
            value=category_name,
            set_default_type=str,
        )
        self._set_data(key=self.__Keys.STOCK, value=stock, set_default_type=int)
        self._set_data(key=self.__Keys.BUY_PRICE, value=buy_price, set_default_type=int)

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def buy_price(self) -> int:
        """Get the commodity buy price."""
        value: Optional[int] = self._get_data(key=self.__Keys.BUY_PRICE)
        if value is None:
            raise Raise.error(
                "Fleet-carrier cargo buy price is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return value

    @property
    def category_name(self) -> str:
        """Get the commodity category name."""
        value: Optional[str] = self._get_data(key=self.__Keys.CATEGORY_NAME)
        if value is None:
            return ""
        return value

    @property
    def loc_name(self) -> str:
        """Get the localized commodity name."""
        value: Optional[str] = self._get_data(key=self.__Keys.LOC_NAME)
        if value is None:
            return ""
        return value

    @property
    def stock(self) -> int:
        """Get the commodity stock."""
        value: Optional[int] = self._get_data(key=self.__Keys.STOCK)
        if value is None:
            raise Raise.error(
                "Fleet-carrier cargo stock is None",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return value

    # #[PUBLIC METHODS]####################################################################
    def __str__(self) -> str:
        """Format the cargo item for presentation."""
        return (
            f"{self.loc_name} | stock: {self.stock:,} | "
            f"buy price: {self.buy_price:,} | category: {self.category_name}"
        )


class FleetCarrierCargoData(BData):
    """Maintain the current list of fleet-carrier cargo items."""

    class __Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for cargo collection storage."""

        ITEMS: str = "__fcc_items__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self) -> None:
        """Initialize an empty cargo collection."""
        self._set_data(
            key=self.__Keys.ITEMS,
            value=[],
            set_default_type=List[FleetCarrierCargoItemData],
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def items(self) -> List[FleetCarrierCargoItemData]:
        """Get the current cargo item list."""
        value: Optional[List[FleetCarrierCargoItemData]] = self._get_data(
            key=self.__Keys.ITEMS
        )
        if value is None:
            raise Raise.error(
                "Fleet-carrier cargo item list is None",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return value

    @property
    def grouped_items(self) -> Dict[str, List[FleetCarrierCargoItemData]]:
        """Get cargo items grouped and sorted by category and name.

        ### Returns:
        Dict[str, List[FleetCarrierCargoItemData]] - Sorted cargo groups.
        """
        grouped: Dict[str, List[FleetCarrierCargoItemData]] = {}
        for item in self.items:
            category = item.category_name or "other"
            grouped.setdefault(category, []).append(item)
        return {
            category: sorted(
                entries,
                key=lambda entry: entry.loc_name.lower(),
            )
            for category, entries in sorted(
                grouped.items(), key=lambda group: group[0].lower()
            )
        }

    # #[PUBLIC METHODS]####################################################################
    def update_from_capi(self, entries: Any) -> None:
        """Replace cargo items with the latest CAPI commodity list.

        ### Arguments:
        * entries: Any - CAPI commodity entries.
        """
        items: List[FleetCarrierCargoItemData] = []
        if isinstance(entries, list):
            for entry in entries:
                if not isinstance(entry, dict):
                    continue
                items.append(
                    FleetCarrierCargoItemData(
                        loc_name=str(entry.get("locName", "")),
                        category_name=str(entry.get("categoryname", "")),
                        stock=int(entry.get("stock", 0) or 0),
                        buy_price=int(entry.get("buyPrice", 0) or 0),
                    )
                )
        self._set_data(key=self.__Keys.ITEMS, value=items)

    def __str__(self) -> str:
        """Format all cargo items as newline-separated text."""
        return "\n".join(str(item) for item in self.items)


# #[EOF]#######################################################################
