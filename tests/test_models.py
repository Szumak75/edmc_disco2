# -*- coding: utf-8 -*-
"""
test_models.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-10-21

Purpose: Unit tests for Pony ORM database models.

Validates entity definitions, relationships, and data operations for Elite
Dangerous exploration data models including systems, bodies, signals,
biological discoveries, and codex entries.
"""

import sys
import unittest
from pathlib import Path
from typing import Tuple

# Add project root to path
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# Setup pony312 module aliases
import disco2.pony312

sys.modules["pony"] = disco2.pony312
import disco2.pony312.orm
import disco2.pony312.orm.dbproviders

sys.modules["pony.orm"] = disco2.pony312.orm
sys.modules["pony.orm.dbproviders"] = disco2.pony312.orm.dbproviders

from disco2.pony312.orm import Database, db_session
from disco2.models import define_entities_star_system
from disco2.tools import DateTimeHelper
from disco2.jsktoolbox.edmctool.ed_keys import EDKeys


class TestDatabaseModels(unittest.TestCase):
    """Test cases for Pony ORM database models."""

    @classmethod
    def setUpClass(cls):
        """Set up test database."""
        cls.db = Database()
        cls.entities = define_entities_star_system(cls.db)
        (
            cls.TSystem,
            cls.TSystemFeatures,
            cls.TSystemFactions,
            cls.TBody,
            cls.TBodyFeatures,
            cls.TSignal,
            cls.TBodySignals,
            cls.TGenusScan,
            cls.TGenus,
            cls.TBodyGenuses,
            cls.TBodyRings,
            cls.TBodyMaterials,
            cls.TBodyParents,
            cls.TBodyComposition,
            cls.TBodyAtmosphereComposition,
            cls.TSystemCodex,
            cls.TBodyCodex,
            cls.TNotes,
            cls.TBodyNotes,
            cls.TSystemNotes,
            cls.TProbes,
            cls.TSystemBookmark,
        ) = cls.entities

        # Use in-memory database for tests (no production data modification)
        cls.db.bind(provider="sqlite", filename=":memory:", create_db=True)
        cls.db.generate_mapping(create_tables=True)

    def test_timestamp_formatter_int(self):
        """Test timestamp formatter with integer input."""
        ts = 1234567890
        result = DateTimeHelper.timestamp_formatter(ts)
        self.assertEqual(result, ts)

    def test_timestamp_formatter_string(self):
        """Test timestamp formatter with string input."""
        ts_str = "2023-01-30T12:00:00Z"
        result = DateTimeHelper.timestamp_formatter(ts_str)
        self.assertIsInstance(result, int)
        self.assertGreater(result, 0)

    def test_create_system(self):
        """Test creating a system entity."""
        with db_session:
            system = self.TSystem(
                system_address=123456789,
                name="Test System",
                pos_x=100.5,
                pos_y=200.5,
                pos_z=300.5,
                body_count=10,
                non_body_count=5,
                create_timestamp=1234567890,
            )
            self.assertEqual(system.name, "Test System")
            self.assertEqual(system.system_address, 123456789)

    def test_system_update_from_event(self):
        """Test system update - method removed, test simple field updates."""
        with db_session:
            system = self.TSystem(
                system_address=987654321,
                name="Old Name",
                pos_x=0.0,
                pos_y=0.0,
                pos_z=0.0,
                create_timestamp=1234567890,
            )

            # Direct field updates (update_from_event method no longer exists)
            system.name = "New Name"
            system.pos_x = 10.0
            system.pos_y = 20.0
            system.pos_z = 30.0
            system.body_count = 15
            system.non_body_count = 3

            self.assertEqual(system.name, "New Name")
            self.assertEqual(system.pos_x, 10.0)
            self.assertEqual(system.body_count, 15)

    def test_system_features(self):
        """Test system features entity."""
        with db_session:
            system = self.TSystem(
                system_address=111222333,
                name="Feature Test",
                pos_x=1.0,
                pos_y=2.0,
                pos_z=3.0,
                create_timestamp=1234567890,
            )

            features = self.TSystemFeatures(
                system=system,
                allegiance="Federation",
                security="High",
                population=1000000,
            )

            self.assertEqual(features.allegiance, "Federation")
            self.assertEqual(features.population, 1000000)

    def test_create_body(self):
        """Test creating a body entity."""
        with db_session:
            system = self.TSystem(
                system_address=444555666,
                name="Body Test System",
                pos_x=1.0,
                pos_y=2.0,
                pos_z=3.0,
                create_timestamp=1234567890,
            )

            body = self.TBody(
                system=system,
                body_name="Test Planet A",
                body_id=1,
                create_timestamp=1234567890,
            )

            self.assertEqual(body.body_name, "Test Planet A")
            self.assertEqual(body.body_id, 1)
            self.assertEqual(len(system.bodies), 1)

    def test_system_get_body(self):
        """Test getting body by ID."""
        with db_session:
            system = self.TSystem(
                system_address=777888999,
                name="Get Body Test",
                pos_x=1.0,
                pos_y=2.0,
                pos_z=3.0,
                create_timestamp=1234567890,
            )

            body1 = self.TBody(
                system=system,
                body_name="Body 1",
                body_id=1,
                create_timestamp=1234567890,
            )
            body2 = self.TBody(
                system=system,
                body_name="Body 2",
                body_id=2,
                create_timestamp=1234567890,
            )

            found = system.get_body(2)
            self.assertIsNotNone(found)
            self.assertEqual(found.body_name, "Body 2")

            not_found = system.get_body(999)
            self.assertIsNone(not_found)

    def test_system_get_systems_in_cube(self):
        """Test selecting systems by cube bounds."""
        with db_session:
            self.TSystem(
                system_address=900001,
                name="Cube Inside A",
                pos_x=1.0,
                pos_y=1.0,
                pos_z=1.0,
                create_timestamp=1234567890,
            )
            self.TSystem(
                system_address=900002,
                name="Cube Inside B",
                pos_x=10.0,
                pos_y=10.0,
                pos_z=10.0,
                create_timestamp=1234567890,
            )
            self.TSystem(
                system_address=900003,
                name="Cube Outside",
                pos_x=11.0,
                pos_y=11.0,
                pos_z=11.0,
                create_timestamp=1234567890,
            )
            self.TSystem(
                system_address=900004,
                name="Cube Missing Coords",
                create_timestamp=1234567890,
            )

            systems = self.TSystem.get_systems_in_cube(
                point_a=(10.0, 10.0, 10.0),
                point_b=(0.0, 0.0, 0.0),
            )
            names = {system.name for system in systems}

            self.assertIn("Cube Inside A", names)
            self.assertIn("Cube Inside B", names)
            self.assertNotIn("Cube Outside", names)
            self.assertNotIn("Cube Missing Coords", names)

    def test_system_get_systems_in_sphere(self):
        """Test selecting systems by sphere radius from center system."""
        with db_session:
            self.TSystem(
                system_address=910001,
                name="Sphere Center",
                pos_x=0.0,
                pos_y=0.0,
                pos_z=0.0,
                create_timestamp=1234567890,
            )
            self.TSystem(
                system_address=910002,
                name="Sphere Inside",
                pos_x=3.0,
                pos_y=4.0,
                pos_z=0.0,
                create_timestamp=1234567890,
            )
            self.TSystem(
                system_address=910003,
                name="Sphere Outside",
                pos_x=6.0,
                pos_y=0.0,
                pos_z=0.0,
                create_timestamp=1234567890,
            )
            self.TSystem(
                system_address=910004,
                name="Sphere Missing Coords",
                create_timestamp=1234567890,
            )

            systems = self.TSystem.get_systems_in_sphere(
                center_system_address=910001,
                radius=5.0,
            )
            names = {system.name for system in systems}

            self.assertIn("Sphere Inside", names)
            self.assertNotIn("Sphere Outside", names)
            self.assertNotIn("Sphere Center", names)
            self.assertNotIn("Sphere Missing Coords", names)

            systems_with_center = self.TSystem.get_systems_in_sphere(
                center_system_address=910001,
                radius=5.0,
                include_center=True,
            )
            names_with_center = {system.name for system in systems_with_center}
            self.assertIn("Sphere Center", names_with_center)

    def test_system_get_systems_in_sphere_center_without_coords(self):
        """Test sphere query with center system missing coordinates."""
        with db_session:
            self.TSystem(
                system_address=920001,
                name="Sphere Null Center",
                create_timestamp=1234567890,
            )
            self.TSystem(
                system_address=920002,
                name="Sphere Nearby",
                pos_x=1.0,
                pos_y=1.0,
                pos_z=1.0,
                create_timestamp=1234567890,
            )

            systems = self.TSystem.get_systems_in_sphere(
                center_system_address=920001,
                radius=10.0,
            )
            self.assertEqual(systems, [])

    def test_system_get_systems_in_sphere_by_position(self):
        """Test selecting systems around coordinates without a stored center."""
        with db_session:
            self.TSystem(
                system_address=930001,
                name="Position Sphere Inside",
                pos_x=1003.0,
                pos_y=1004.0,
                pos_z=1000.0,
                create_timestamp=1234567890,
            )
            self.TSystem(
                system_address=930002,
                name="Position Sphere Outside",
                pos_x=1006.0,
                pos_y=1000.0,
                pos_z=1000.0,
                create_timestamp=1234567890,
            )

            systems = self.TSystem.get_systems_in_sphere_by_position(
                center_position=(1000.0, 1000.0, 1000.0),
                radius=5.0,
            )
            names = {system.name for system in systems}
            self.assertEqual(names, {"Position Sphere Inside"})

    def test_body_features(self):
        """Test body features entity."""
        with db_session:
            system = self.TSystem(
                system_address=123123123,
                name="Features System",
                pos_x=1.0,
                pos_y=2.0,
                pos_z=3.0,
                create_timestamp=1234567890,
            )

            body = self.TBody(
                system=system,
                body_name="Test Planet",
                body_id=1,
                create_timestamp=1234567890,
            )

            features = self.TBodyFeatures(
                body=body,
                body_type="Planet",
                planet_class="Earth-like world",
                radius=6371000.0,
                landable=False,
                was_discovered=True,
            )

            self.assertEqual(features.body_type, "Planet")
            self.assertEqual(features.planet_class, "Earth-like world")
            self.assertTrue(features.was_discovered)

    def test_body_signals(self):
        """Test body signals entity."""
        with db_session:
            system = self.TSystem(
                system_address=456456456,
                name="Signals System",
                pos_x=1.0,
                pos_y=2.0,
                pos_z=3.0,
                create_timestamp=1234567890,
            )

            body = self.TBody(
                system=system,
                body_name="Bio World",
                body_id=1,
                create_timestamp=1234567890,
            )
            body_signals = self.TBodySignals(body=body)

            signal = self.TSignal(
                body_signals=body_signals,
                type="$SAA_SignalType_Biological;",
                type_localised="Biological",
                count=5,
            )

            self.assertEqual(len(body_signals.signals), 1)
            self.assertEqual(body_signals.count_bio_signals, 5)
            self.assertEqual(body_signals.count_geo_signals, 0)

    def test_body_genuses(self):
        """Test body genuses entity."""
        with db_session:
            system = self.TSystem(
                system_address=789789789,
                name="Genus System",
                pos_x=1.0,
                pos_y=2.0,
                pos_z=3.0,
                create_timestamp=1234567890,
            )

            body = self.TBody(
                system=system,
                body_name="Bio Planet",
                body_id=1,
                create_timestamp=1234567890,
            )
            body_genuses = self.TBodyGenuses(body=body)

            genus = self.TGenus(
                body_genuses=body_genuses,
                genus="$Codex_Ent_Bacteria;",
                genus_localised="Bacteria",
            )

            scan = self.TGenusScan(
                genus=genus,
                species="$Codex_Ent_Bacterial_01;",
                species_localised="Bacterium Aureum",
                count=2,
                done=False,
            )

            self.assertEqual(len(body_genuses.genuses), 1)
            self.assertEqual(len(genus.scans), 1)
            self.assertEqual(scan.count, 2)
            self.assertFalse(scan.done)

    def test_body_codexes(self):
        """Test body codexes entity."""
        with db_session:
            system = self.TSystem(
                system_address=321321321,
                name="Codex System",
                pos_x=1.0,
                pos_y=2.0,
                pos_z=3.0,
                create_timestamp=1234567890,
            )

            body = self.TBody(
                system=system,
                body_name="Interesting Planet",
                body_id=1,
                create_timestamp=1234567890,
            )

            # TBodyCodex is now directly related to TBody
            codex = self.TBodyCodex(
                body=body,
                entry_id=1234,
                name="$Codex_Ent_Test;",
                name_localised="Test Discovery",
                category="Biology",
                category_localised="Biology",
                sub_category="Organic",
                sub_category_localised="Organic",
                latitude=45.5,
                longitude=-120.3,
            )

            # Verify body has codex entries
            self.assertEqual(len(body.codexes), 1)
            self.assertEqual(codex.name_localised, "Test Discovery")
            self.assertEqual(codex.latitude, 45.5)

    def test_star_pos_property(self):
        """Test star_pos property."""
        with db_session:
            system = self.TSystem(
                system_address=555666777,
                name="Pos Test",
                pos_x=100.0,
                pos_y=200.0,
                pos_z=300.0,
                create_timestamp=1234567890,
            )

            star_pos = system.star_pos
            self.assertEqual(star_pos, [100.0, 200.0, 300.0])

    def test_scanned_body_count(self):
        """Test scanned body count property."""
        with db_session:
            system = self.TSystem(
                system_address=888999000,
                name="Count Test",
                pos_x=1.0,
                pos_y=2.0,
                pos_z=3.0,
                body_count=5,
                create_timestamp=1234567890,
            )

            # Body with star type
            body1 = self.TBody(
                system=system, body_name="Star", body_id=1, create_timestamp=1234567890
            )
            features1 = self.TBodyFeatures(body=body1, star_type="G")

            # Body with planet type
            body2 = self.TBody(
                system=system,
                body_name="Planet",
                body_id=2,
                create_timestamp=1234567890,
            )
            features2 = self.TBodyFeatures(body=body2, planet_class="Test planet")

            # Body without features
            body3 = self.TBody(
                system=system,
                body_name="Unknown",
                body_id=3,
                create_timestamp=1234567890,
            )

            self.assertEqual(system.scanned_body_count, 2)
            self.assertEqual(system.progress, "2/5")

    def test_probes_estimate_no_data(self):
        """Test probe count estimation returns fallback 6 when database is empty."""
        with db_session:
            result = self.TProbes.estimate_count_for_radius(5_000_000.0)
            self.assertEqual(result, 6)

    def test_probes_estimate_invalid_radius(self):
        """Test probe count estimation returns 1 for non-positive radius."""
        with db_session:
            self.assertEqual(self.TProbes.estimate_count_for_radius(0.0), 1)
            self.assertEqual(self.TProbes.estimate_count_for_radius(-100.0), 1)

    def test_probes_estimate_single_point(self):
        """Test that estimation does not crash when only one valid data point exists.

        Note: this test shares the in-memory DB with other test methods.
        The assertion only verifies a sensible (>= 1) integer is returned,
        regardless of how many records are present at execution time.
        """
        with db_session:
            self.TProbes(count=7, radius=6_500_000.0)

        with db_session:
            result = self.TProbes.estimate_count_for_radius(6_500_000.0)
            self.assertIsInstance(result, int)
            self.assertGreaterEqual(result, 1)

    def test_probes_estimate_power_law(self):
        """Test power-law estimation with sample data from real observations."""
        sample_data = [
            (2, 520671.6875),
            (4, 1171215.625),
            (7, 6462793.5),
            (7, 6295236.5),
            (7, 6964413.5),
            (7, 9362989.0),
            (7, 7194294.5),
            (7, 10166799.0),
            (16, 40226652.0),
            (4, 1452248.25),
        ]
        with db_session:
            for count, radius in sample_data:
                self.TProbes(count=count, radius=radius)

        with db_session:
            # Known radii should produce plausible counts.
            result_small = self.TProbes.estimate_count_for_radius(520_000.0)
            result_mid = self.TProbes.estimate_count_for_radius(7_000_000.0)
            result_large = self.TProbes.estimate_count_for_radius(40_000_000.0)

            self.assertGreaterEqual(result_small, 1)
            self.assertLess(result_small, result_mid)
            self.assertLess(result_mid, result_large)

    def test_probes_estimate_returns_int(self):
        """Test that estimate_count_for_radius always returns an int."""
        with db_session:
            result = self.TProbes.estimate_count_for_radius(1_000_000.0)
            self.assertIsInstance(result, int)


if __name__ == "__main__":
    unittest.main()
