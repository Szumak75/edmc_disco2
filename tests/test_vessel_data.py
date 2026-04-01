# -*- coding: utf-8 -*-
"""
test_vessel_data.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-04-01

Purpose: Unit tests for disco2.data.vessel module.
"""

import unittest

from disco2.data import (
    EngineeringData,
    FuelCapacityData,
    InventoryData,
    ModifiersData,
    ModulesData,
    TransfersData,
    VesselData,
)


class TestVesselData(unittest.TestCase):
    """Test cases for VesselData and nested helpers."""

    def test_update_from_loadout_event(self) -> None:
        """Test nested `Loadout` event mapping."""
        event = {
            "timestamp": "2025-12-10T20:53:33Z",
            "event": "Loadout",
            "Ship": "panthermkii",
            "ShipID": 59,
            "ShipName": "Silesia",
            "ShipIdent": "GWE-59",
            "ModulesValue": 1148960,
            "HullHealth": 1.0,
            "UnladenMass": 1703.880005,
            "CargoCapacity": 1265,
            "MaxJumpRange": 33.481663,
            "FuelCapacity": {
                "Main": 128.0,
                "Reserve": 1.11,
            },
            "Rebuy": 57448,
            "Modules": [
                {
                    "Slot": "MediumHardpoint1",
                    "Item": "hpt_multicannon_turret_medium",
                    "On": True,
                    "Priority": 0,
                    "AmmoInClip": 90,
                    "AmmoInHopper": 2100,
                    "Health": 1.0,
                    "Engineering": {
                        "Engineer": "Marsha Hicks",
                        "EngineerID": 300150,
                        "BlueprintID": 128673495,
                        "BlueprintName": "Weapon_LongRange",
                        "Level": 1,
                        "Quality": 1.0,
                        "ExperimentalEffect": "special_test_effect",
                        "Modifiers": [
                            {
                                "Label": "Mass",
                                "Value": 4.4,
                                "OriginalValue": 4.0,
                                "LessIsGood": 1,
                            }
                        ],
                    },
                    "UserField": "kept",
                }
            ],
            "FutureField": "retained",
        }

        data = VesselData()
        data.update_from_event(event)

        self.assertEqual(data.timestamp, "2025-12-10T20:53:33Z")
        self.assertEqual(data.event, "Loadout")
        self.assertEqual(data.ship, "panthermkii")
        self.assertEqual(data.ship_id, 59)
        self.assertEqual(data.ship_name, "Silesia")
        self.assertEqual(data.ship_ident, "GWE-59")
        self.assertEqual(data.modules_value, 1148960)
        self.assertEqual(data.cargo_capacity, 1265)
        self.assertAlmostEqual(data.max_jump_range or 0.0, 33.481663)
        self.assertEqual(data.extra_data_dict["FutureField"], "retained")

        self.assertIsInstance(data.fuel_capacity, FuelCapacityData)
        self.assertAlmostEqual(data.fuel_capacity.main or 0.0, 128.0)
        self.assertAlmostEqual(data.fuel_capacity.reserve or 0.0, 1.11)

        self.assertEqual(len(data.modules), 1)
        module = data.modules[0]
        self.assertIsInstance(module, ModulesData)
        self.assertEqual(module.slot, "MediumHardpoint1")
        self.assertEqual(module.item, "hpt_multicannon_turret_medium")
        self.assertEqual(module.ammo_in_clip, 90)
        self.assertEqual(module.ammo_in_hopper, 2100)
        self.assertEqual(module.extra_data_dict["UserField"], "kept")

        self.assertIsInstance(module.engineering, EngineeringData)
        self.assertEqual(module.engineering.engineer, "Marsha Hicks")
        self.assertEqual(module.engineering.blueprint_name, "Weapon_LongRange")
        self.assertEqual(len(module.engineering.modifiers), 1)

        modifier = module.engineering.modifiers[0]
        self.assertIsInstance(modifier, ModifiersData)
        self.assertEqual(modifier.label, "Mass")
        self.assertTrue(modifier.less_is_good)
        self.assertAlmostEqual(modifier.value or 0.0, 4.4)
        self.assertAlmostEqual(modifier.original_value or 0.0, 4.0)

    def test_update_from_non_loadout_event_is_ignored(self) -> None:
        """Test that non-Loadout events do not replace vessel state."""
        data = VesselData()
        data.ship = "panthermkii"

        data.update_from_event({"event": "FSDJump", "Ship": "anaconda"})

        self.assertEqual(data.ship, "panthermkii")

    def test_update_from_cargo_event_populates_inventory(self) -> None:
        """Test that `Cargo` event maps inventory entries."""
        event = {
            "timestamp": "2025-12-16T18:13:10Z",
            "event": "Cargo",
            "Vessel": "Ship",
            "Count": 133,
            "Inventory": [
                {
                    "Name": "tritium",
                    "Count": 133,
                    "Stolen": 0,
                }
            ],
        }

        data = VesselData()
        data.update_from_event(event)

        self.assertEqual(data.event, "Cargo")
        self.assertEqual(data.vessel, "Ship")
        self.assertEqual(len(data.inventory), 1)

        inventory = data.inventory[0]
        self.assertIsInstance(inventory, InventoryData)
        self.assertEqual(inventory.name, "tritium")
        self.assertEqual(inventory.count, 133)
        self.assertEqual(inventory.stolen, 0)

    def test_update_from_cargo_transfer_increments_inventory(self) -> None:
        """Test that `CargoTransfer` increments existing inventory entries."""
        data = VesselData()
        data.update_from_event(
            {
                "timestamp": "2025-12-16T18:13:10Z",
                "event": "Cargo",
                "Vessel": "Ship",
                "Count": 133,
                "Inventory": [
                    {
                        "Name": "tritium",
                        "Count": 133,
                        "Stolen": 0,
                    }
                ],
            }
        )

        data.update_from_event(
            {
                "timestamp": "2025-12-15T22:38:01Z",
                "event": "CargoTransfer",
                "Transfers": [
                    {
                        "Type": "tritium",
                        "Count": 193,
                        "Direction": "toship",
                    },
                    {
                        "Type": "gold",
                        "Count": 10,
                        "Direction": "toship",
                    },
                ],
            }
        )

        self.assertEqual(data.event, "CargoTransfer")
        self.assertEqual(len(data.transfers), 2)
        self.assertIsInstance(data.transfers[0], TransfersData)

        inventory_by_name = {item.name: item for item in data.inventory}
        self.assertEqual(inventory_by_name["tritium"].count, 326)
        self.assertEqual(inventory_by_name["gold"].count, 10)
        self.assertEqual(inventory_by_name["gold"].stolen, 0)

    def test_update_from_cargo_transfer_to_carrier_decrements_inventory(self) -> None:
        """Test that `CargoTransfer` with `tocarrier` decrements inventory."""
        data = VesselData()
        data.update_from_event(
            {
                "timestamp": "2025-12-16T18:13:10Z",
                "event": "Cargo",
                "Vessel": "Ship",
                "Count": 1365,
                "Inventory": [
                    {"Name": "polymers", "Count": 243, "Stolen": 0},
                    {"Name": "foodcartridges", "Count": 37, "Stolen": 0},
                    {"Name": "waterpurifiers", "Count": 19, "Stolen": 0},
                    {"Name": "liquidoxygen", "Count": 600, "Stolen": 0},
                    {"Name": "insulatingmembrane", "Count": 200, "Stolen": 0},
                    {"Name": "powergenerators", "Count": 13, "Stolen": 0},
                    {"Name": "computercomponents", "Count": 31, "Stolen": 0},
                    {"Name": "copper", "Count": 130, "Stolen": 0},
                    {"Name": "militarygradefabrics", "Count": 19, "Stolen": 0},
                ],
            }
        )

        data.update_from_event(
            {
                "timestamp": "2025-12-16T18:26:30Z",
                "event": "CargoTransfer",
                "Transfers": [
                    {"Type": "polymers", "Count": 243, "Direction": "tocarrier"},
                    {
                        "Type": "foodcartridges",
                        "Type_Localised": "Food Cartridges",
                        "Count": 37,
                        "Direction": "tocarrier",
                    },
                    {
                        "Type": "waterpurifiers",
                        "Type_Localised": "Water Purifiers",
                        "Count": 19,
                        "Direction": "tocarrier",
                    },
                    {
                        "Type": "liquidoxygen",
                        "Type_Localised": "Liquid oxygen",
                        "Count": 598,
                        "Direction": "tocarrier",
                    },
                    {
                        "Type": "insulatingmembrane",
                        "Type_Localised": "Insulating Membrane",
                        "Count": 183,
                        "Direction": "tocarrier",
                    },
                    {
                        "Type": "powergenerators",
                        "Type_Localised": "Power Generators",
                        "Count": 13,
                        "Direction": "tocarrier",
                    },
                    {
                        "Type": "computercomponents",
                        "Type_Localised": "Computer Components",
                        "Count": 31,
                        "Direction": "tocarrier",
                    },
                    {"Type": "copper", "Count": 122, "Direction": "tocarrier"},
                    {
                        "Type": "militarygradefabrics",
                        "Type_Localised": "Military Grade Fabrics",
                        "Count": 19,
                        "Direction": "tocarrier",
                    },
                ],
            }
        )

        inventory_by_name = {item.name: item for item in data.inventory}
        self.assertNotIn("polymers", inventory_by_name)
        self.assertNotIn("foodcartridges", inventory_by_name)
        self.assertNotIn("waterpurifiers", inventory_by_name)
        self.assertNotIn("powergenerators", inventory_by_name)
        self.assertNotIn("computercomponents", inventory_by_name)
        self.assertNotIn("militarygradefabrics", inventory_by_name)
        self.assertEqual(inventory_by_name["liquidoxygen"].count, 2)
        self.assertEqual(inventory_by_name["insulatingmembrane"].count, 17)
        self.assertEqual(inventory_by_name["copper"].count, 8)

    def test_update_from_market_sell_decrements_inventory(self) -> None:
        """Test that `MarketSell` decrements inventory entries."""
        data = VesselData()
        data.update_from_event(
            {
                "timestamp": "2025-12-16T18:13:10Z",
                "event": "Cargo",
                "Vessel": "Ship",
                "Count": 20,
                "Inventory": [
                    {"Name": "methaneclathrate", "Count": 20, "Stolen": 0},
                    {"Name": "gold", "Count": 5, "Stolen": 0},
                ],
            }
        )

        data.update_from_event(
            {
                "timestamp": "2025-02-09T00:09:36Z",
                "event": "MarketSell",
                "MarketID": 128778961,
                "Type": "methaneclathrate",
                "Type_Localised": "Methane Clathrate",
                "Count": 9,
                "SellPrice": 425,
                "TotalSale": 3825,
                "AvgPricePaid": 0,
            }
        )

        self.assertEqual(data.event, "MarketSell")
        inventory_by_name = {item.name: item for item in data.inventory}
        self.assertEqual(inventory_by_name["methaneclathrate"].count, 11)
        self.assertEqual(inventory_by_name["gold"].count, 5)

    def test_update_from_market_buy_increments_inventory(self) -> None:
        """Test that `MarketBuy` increments inventory entries."""
        data = VesselData()
        data.update_from_event(
            {
                "timestamp": "2025-12-16T18:13:10Z",
                "event": "Cargo",
                "Vessel": "Ship",
                "Count": 20,
                "Inventory": [
                    {"Name": "tritium", "Count": 5, "Stolen": 0},
                ],
            }
        )

        data.update_from_event(
            {
                "timestamp": "2025-02-14T22:49:37Z",
                "event": "MarketBuy",
                "MarketID": 128780753,
                "Type": "tritium",
                "Count": 12,
                "BuyPrice": 56491,
                "TotalCost": 677892,
            }
        )

        self.assertEqual(data.event, "MarketBuy")
        inventory_by_name = {item.name: item for item in data.inventory}
        self.assertEqual(inventory_by_name["tritium"].count, 17)


# #[EOF]#######################################################################
