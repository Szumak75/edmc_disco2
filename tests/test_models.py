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
from disco2.models import define_entities_star_system, timestamp_formatter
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
            cls.TBody,
            cls.TBodyFeatures,
            cls.TSignal,
            cls.TBodySignals,
            cls.TGenusScan,
            cls.TGenus,
            cls.TBodyGenuses,
            cls.TCodex,
            cls.TBodyCodexes,
        ) = cls.entities

        cls.db.bind(provider="sqlite", filename=":memory:", create_db=True)
        cls.db.generate_mapping(create_tables=True)

    def test_timestamp_formatter_int(self):
        """Test timestamp formatter with integer input."""
        ts = 1234567890
        result = timestamp_formatter(ts)
        self.assertEqual(result, ts)

    def test_timestamp_formatter_string(self):
        """Test timestamp formatter with string input."""
        ts_str = "2023-01-30T12:00:00Z"
        result = timestamp_formatter(ts_str)
        self.assertIsInstance(result, int)
        self.assertGreater(result, 0)

    def test_create_system(self):
        """Test creating a system entity."""
        with db_session:
            system = self.TSystem(
                systemaddress=123456789,
                name="Test System",
                pos_x=100.5,
                pos_y=200.5,
                pos_z=300.5,
                bodycount=10,
                nonbodycount=5,
            )
            self.assertEqual(system.name, "Test System")
            self.assertEqual(system.systemaddress, 123456789)
            self.assertEqual(system.total_bodies, 15)

    def test_system_update_from_event(self):
        """Test system update from journal event."""
        with db_session:
            system = self.TSystem(
                systemaddress=987654321,
                name="Old Name",
                pos_x=0.0,
                pos_y=0.0,
                pos_z=0.0,
            )

            event = {
                EDKeys.STAR_SYSTEM: "New Name",
                EDKeys.STAR_POS: [10.0, 20.0, 30.0],
                EDKeys.BODY_COUNT: 15,
                EDKeys.NON_BODY_COUNT: 3,
            }

            result = system.update_from_event(event)
            self.assertTrue(result)
            self.assertEqual(system.name, "New Name")
            self.assertEqual(system.pos_x, 10.0)
            self.assertEqual(system.bodycount, 15)

    def test_system_features(self):
        """Test system features entity."""
        with db_session:
            system = self.TSystem(
                systemaddress=111222333,
                name="Feature Test",
                pos_x=1.0,
                pos_y=2.0,
                pos_z=3.0,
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
                systemaddress=444555666,
                name="Body Test System",
                pos_x=1.0,
                pos_y=2.0,
                pos_z=3.0,
            )

            body = self.TBody(system=system, name="Test Planet A", bodyid=1, parentid=0)

            self.assertEqual(body.name, "Test Planet A")
            self.assertEqual(body.bodyid, 1)
            self.assertEqual(len(system.bodies), 1)

    def test_system_get_body(self):
        """Test getting body by ID."""
        with db_session:
            system = self.TSystem(
                systemaddress=777888999,
                name="Get Body Test",
                pos_x=1.0,
                pos_y=2.0,
                pos_z=3.0,
            )

            body1 = self.TBody(system=system, name="Body 1", bodyid=1)
            body2 = self.TBody(system=system, name="Body 2", bodyid=2)

            found = system.get_body(2)
            self.assertIsNotNone(found)
            self.assertEqual(found.name, "Body 2")

            not_found = system.get_body(999)
            self.assertIsNone(not_found)

    def test_body_features(self):
        """Test body features entity."""
        with db_session:
            system = self.TSystem(
                systemaddress=123123123,
                name="Features System",
                pos_x=1.0,
                pos_y=2.0,
                pos_z=3.0,
            )

            body = self.TBody(system=system, name="Test Planet", bodyid=1)

            features = self.TBodyFeatures(
                body=body,
                body_type="Planet",
                planet_class="Earth-like world",
                radius=6371000.0,
                landable=False,
                discovered=True,
            )

            self.assertEqual(features.body_type, "Planet")
            self.assertEqual(features.planet_class, "Earth-like world")
            self.assertTrue(features.discovered)

    def test_body_signals(self):
        """Test body signals entity."""
        with db_session:
            system = self.TSystem(
                systemaddress=456456456,
                name="Signals System",
                pos_x=1.0,
                pos_y=2.0,
                pos_z=3.0,
            )

            body = self.TBody(system=system, name="Bio World", bodyid=1)
            body_signals = self.TBodySignals(body=body)

            signal = self.TSignal(
                body_signals=body_signals,
                signal_type="$SAA_SignalType_Biological;",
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
                systemaddress=789789789,
                name="Genus System",
                pos_x=1.0,
                pos_y=2.0,
                pos_z=3.0,
            )

            body = self.TBody(system=system, name="Bio Planet", bodyid=1)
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
                systemaddress=321321321,
                name="Codex System",
                pos_x=1.0,
                pos_y=2.0,
                pos_z=3.0,
            )

            body = self.TBody(system=system, name="Interesting Planet", bodyid=1)
            body_codexes = self.TBodyCodexes(body=body)

            codex = self.TCodex(
                body_codexes=body_codexes,
                name="$Codex_Ent_Test;",
                name_localised="Test Discovery",
                category="Biology",
                category_localised="Biology",
                subcategory="Organic",
                subcategory_localised="Organic",
                latitude=45.5,
                longitude=-120.3,
            )

            self.assertEqual(len(body_codexes.codexes), 1)
            self.assertEqual(codex.name_localised, "Test Discovery")
            self.assertEqual(codex.latitude, 45.5)

    def test_star_pos_property(self):
        """Test star_pos property."""
        with db_session:
            system = self.TSystem(
                systemaddress=555666777,
                name="Pos Test",
                pos_x=100.0,
                pos_y=200.0,
                pos_z=300.0,
            )

            star_pos = system.star_pos
            self.assertEqual(star_pos, [100.0, 200.0, 300.0])

    def test_scanned_body_count(self):
        """Test scanned body count property."""
        with db_session:
            system = self.TSystem(
                systemaddress=888999000,
                name="Count Test",
                pos_x=1.0,
                pos_y=2.0,
                pos_z=3.0,
                bodycount=5,
            )

            # Body with star type
            body1 = self.TBody(system=system, name="Star", bodyid=1)
            features1 = self.TBodyFeatures(body=body1, star_type="G")

            # Body with planet type
            body2 = self.TBody(system=system, name="Planet", bodyid=2)
            features2 = self.TBodyFeatures(body=body2, body_type="Planet")

            # Body without features
            body3 = self.TBody(system=system, name="Unknown", bodyid=3)

            self.assertEqual(system.scanned_body_count, 2)
            self.assertEqual(system.progress, "2/5")


if __name__ == "__main__":
    unittest.main()
