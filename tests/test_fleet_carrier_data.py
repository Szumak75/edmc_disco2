# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-20

Purpose: Tests for fleet-carrier cargo data containers.
"""

import unittest

from disco2.data import FleetCarrierCargoData, FleetCarrierCargoItemData


class TestFleetCarrierCargoData(unittest.TestCase):
    """Test typed fleet-carrier cargo storage."""

    def test_item_formats_display_text(self) -> None:
        """Cargo item string contains presentation and calculation fields."""
        item = FleetCarrierCargoItemData(
            loc_name="Tritium",
            category_name="Chemicals",
            stock=777,
            buy_price=12345,
        )

        self.assertIn("Tritium", str(item))
        self.assertIn("stock: 777", str(item))
        self.assertIn("buy price: 12,345", str(item))
        self.assertIn("Chemicals", str(item))

    def test_update_replaces_the_current_list(self) -> None:
        """Each CAPI update replaces stale cargo entries."""
        cargo = FleetCarrierCargoData()
        cargo.update_from_capi(
            [
                {
                    "locName": "Tritium",
                    "categoryname": "Chemicals",
                    "stock": "777",
                    "buyPrice": "12345",
                }
            ]
        )
        self.assertEqual(len(cargo.items), 1)
        self.assertEqual(cargo.items[0].loc_name, "Tritium")
        self.assertEqual(cargo.items[0].stock, 777)

        cargo.update_from_capi([])
        self.assertEqual(cargo.items, [])

    def test_grouped_items_are_sorted_by_category_and_name(self) -> None:
        """Cargo groups and entries use deterministic alphabetical ordering."""
        cargo = FleetCarrierCargoData()
        cargo.update_from_capi(
            [
                {"locName": "Zinc", "categoryname": "Metals", "stock": 1},
                {"locName": "Gold", "categoryname": "Metals", "stock": 2},
                {"locName": "Coffee", "categoryname": "Foods", "stock": 3},
            ]
        )

        self.assertEqual(list(cargo.grouped_items), ["Foods", "Metals"])
        self.assertEqual(
            [item.loc_name for item in cargo.grouped_items["Metals"]],
            ["Gold", "Zinc"],
        )
