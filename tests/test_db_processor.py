# -*- coding: utf-8 -*-
"""
test_db_processor.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-02-28

Purpose: Unit tests for DbProcessor query behavior.
"""

import os
import shutil
import unittest
from pathlib import Path
from typing import Dict, List

from disco2.comm.db_processor import DbProcessor, db_session
from disco2.comm.messages import (
    DbArchivalMessage,
    DbQueryMessage,
    DbResponseMessage,
    SystemSearchMessage,
)
from disco2.core import App
from disco2.keys import EDEventNames, EDKeys, ResponseDbQueryStatusKeys
from disco2.jsktoolbox.queuetool import MessageQueue
from tests.test_support import prepare_test_log_file, stop_test_app


class TestDbProcessorQueries(unittest.TestCase):
    """Tests for DbProcessor query behavior."""

    # #[CONSTRUCTOR]#######################################################################
    def setUp(self) -> None:
        """Set up test fixtures."""
        self.temp_dir: str = "/tmp/disco2_test_db_processor"
        self.plugin_dir: str = str(Path(self.temp_dir) / "test_plugin")
        Path(self.plugin_dir).mkdir(parents=True, exist_ok=True)
        Path(self.plugin_dir, "data").mkdir(parents=True, exist_ok=True)

        self.app = App()
        prepare_test_log_file(self.plugin_dir, self.app.plugin_name)

        self.app.plugin_dir = self.plugin_dir
        self.app.logger_engine_config.console.levels = "INFO"
        self.app.logger_engine_config.debug = False
        self.app.debug = False
        self.app.commit()
        self.app.start()

        self.db_path: str = str(Path(self.plugin_dir) / "data" / "test_db.sqlite")
        self.processor: DbProcessor = DbProcessor(app=self.app, db_path=self.db_path)

        with db_session:
            ESystem = self.processor.entities.ESystem
            ESystem(
                system_address=1,
                name="Sol",
                pos_x=0.0,
                pos_y=0.0,
                pos_z=0.0,
                create_timestamp=1000,
            )
            ESystem(
                system_address=2,
                name="Sochi",
                pos_x=1.0,
                pos_y=2.0,
                pos_z=3.0,
                create_timestamp=1001,
            )
            ESystem(
                system_address=3,
                name="Achenar",
                pos_x=4.0,
                pos_y=5.0,
                pos_z=6.0,
                create_timestamp=1002,
            )

    def tearDown(self) -> None:
        """Clean up test fixtures."""
        if hasattr(self, "app"):
            stop_test_app(self.app)
        if hasattr(self, "temp_dir") and Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)

    # #[PUBLIC METHODS]####################################################################
    def test_archival_fsd_jump_updates_existing_timestamp(self) -> None:
        """Verify exploration events update the system timestamp."""
        event = {
            EDKeys.EVENT: EDEventNames.FSD_JUMP,
            EDKeys.SYSTEM_ADDRESS: 1,
            EDKeys.TIMESTAMP: 3000,
        }
        self.processor._handle_archival(DbArchivalMessage(data=event))

        with db_session:
            star_system = self.processor.entities.ESystem.get(system_address=1)
            self.assertIsNotNone(star_system)
            assert star_system is not None
            self.assertEqual(star_system.timestamp, 3000)

    def test_archival_jump_creates_system_with_create_timestamp(self) -> None:
        """Verify jump events preserve their first event timestamp."""
        for system_address, event_name in (
            (998, EDEventNames.FSD_JUMP),
            (997, EDEventNames.CARRIER_JUMP_REQUEST),
        ):
            event = {
                EDKeys.EVENT: event_name,
                EDKeys.SYSTEM_ADDRESS: system_address,
                EDKeys.STAR_SYSTEM: f"System {system_address}",
                EDKeys.TIMESTAMP: 3000,
            }
            self.processor._handle_archival(DbArchivalMessage(data=event))

        for system_address in (998, 997):
            self.processor._handle_archival(
                DbArchivalMessage(
                    data={
                        EDKeys.EVENT: EDEventNames.FSD_JUMP,
                        EDKeys.SYSTEM_ADDRESS: system_address,
                        EDKeys.TIMESTAMP: 4000,
                    }
                )
            )

        with db_session:
            for system_address in (998, 997):
                star_system = self.processor.entities.ESystem.get(
                    system_address=system_address
                )
                self.assertIsNotNone(star_system)
                assert star_system is not None
                self.assertEqual(star_system.create_timestamp, 3000)

    def test_archival_fsd_target_creates_missing_system(self) -> None:
        """Verify targeting an unknown system initializes its timestamp."""
        event = {
            EDKeys.EVENT: EDEventNames.FSD_TARGET,
            EDKeys.SYSTEM_ADDRESS: 999,
            EDKeys.NAME: "New System",
            EDKeys.TIMESTAMP: 3000,
        }
        self.processor._handle_archival(DbArchivalMessage(data=event))

        with db_session:
            star_system = self.processor.entities.ESystem.get(system_address=999)
            self.assertIsNotNone(star_system)
            assert star_system is not None
            self.assertEqual(star_system.timestamp, 3000)
            self.assertEqual(star_system.create_timestamp, 3000)

    def test_archival_fsd_target_does_not_update_existing_system(self) -> None:
        """Verify targeting a known system does not change its timestamp."""
        with db_session:
            star_system = self.processor.entities.ESystem.get(system_address=1)
            self.assertIsNotNone(star_system)
            assert star_system is not None
            star_system.timestamp = 2000

        event = {
            EDKeys.EVENT: EDEventNames.FSD_TARGET,
            EDKeys.SYSTEM_ADDRESS: 1,
            EDKeys.NAME: "Sol",
            EDKeys.TIMESTAMP: 3000,
        }
        self.processor._handle_archival(DbArchivalMessage(data=event))

        with db_session:
            star_system = self.processor.entities.ESystem.get(system_address=1)
            self.assertIsNotNone(star_system)
            assert star_system is not None
            self.assertEqual(star_system.timestamp, 2000)

    def test_fss_body_signals_preserves_planetary_mining_data(self) -> None:
        """Store planetary mining signal data and include it in enrichment."""
        self.processor._handle_archival(
            DbArchivalMessage(
                data={
                    EDKeys.EVENT: EDEventNames.FSS_BODY_SIGNALS,
                    EDKeys.SYSTEM_ADDRESS: 1,
                    EDKeys.BODY_ID: 12,
                    EDKeys.BODY_NAME: "Sol 9",
                    EDKeys.TIMESTAMP: 3000,
                    EDKeys.SIGNALS: [
                        {
                            EDKeys.TYPE: "$PlanetaryMiningLocation_Name;",
                            EDKeys.TYPE_LOCALISED: "Planetary Mining Location",
                            EDKeys.COUNT: 28,
                        }
                    ],
                }
            )
        )

        with db_session:
            result = self.processor._query_system_enrichment_full({"system_address": 1})
            self.assertIsNotNone(result)
            assert result is not None
            body_data = next(body for body in result["bodies"] if body["body_id"] == 12)

        self.assertEqual(
            body_data["signals"]["signals"],
            [
                {
                    "type": "$PlanetaryMiningLocation_Name;",
                    "type_localised": "Planetary Mining Location",
                    "count": 28,
                }
            ],
        )

    def test_query_system_enrichment_full_is_case_insensitive(self) -> None:
        """Verify full system query by name is case-insensitive.

        ### Returns:
        None - Verifies query result using mixed-case input.
        """
        query: Dict = {"system_name": "  sOL  "}
        with db_session:
            result = self.processor._query_system_enrichment_full(query)

        self.assertIsNotNone(result)
        assert result is not None
        self.assertEqual(result.get("name"), "Sol")
        self.assertEqual(result.get("system_address"), 1)

    def test_query_system_name_search_is_case_insensitive(self) -> None:
        """Verify autocomplete query is case-insensitive.

        ### Returns:
        None - Verifies autocomplete names for lower-case prefix.
        """
        query: Dict = {"prefix": "so", "limit": 15}
        with db_session:
            result = self.processor._query_system_name_search(query)

        names: List[str] = result.get("names", [])
        self.assertIn("Sol", names)
        self.assertIn("Sochi", names)

    def test_system_bookmark_toggle_and_pinned_search_results(self) -> None:
        """Verify bookmarks toggle by address and remain pinned without a prefix."""
        reply_queue: MessageQueue = MessageQueue()
        self.processor._handle_query(
            DbQueryMessage(
                query_object={
                    "type": "system_bookmark_toggle",
                    "system_address": 1,
                },
                reply_queue=reply_queue,
            )
        )
        response = reply_queue.get(timeout=0)

        self.assertEqual(response.status, ResponseDbQueryStatusKeys.OK)
        self.assertEqual(response.data, {"is_bookmarked": True})

        with db_session:
            system_data = self.processor._query_system_enrichment_full(
                {"system_address": 1}
            )
            result = self.processor._query_system_name_search(
                {"prefix": "", "limit": 15}
            )
        self.assertIsNotNone(system_data)
        assert system_data is not None
        self.assertTrue(system_data["is_bookmarked"])
        self.assertEqual(result["systems"], [])
        self.assertEqual(
            result["bookmarks"],
            [{"name": "Sol", "system_address": 1, "coords": [0.0, 0.0, 0.0]}],
        )

        reply_queue = MessageQueue()
        self.processor._handle_query(
            DbQueryMessage(
                query_object={
                    "type": "system_bookmark_toggle",
                    "system_address": 1,
                },
                reply_queue=reply_queue,
            )
        )
        response = reply_queue.get(timeout=0)
        self.assertEqual(response.status, ResponseDbQueryStatusKeys.OK)
        self.assertEqual(response.data, {"is_bookmarked": False})

    def test_bookmarked_system_is_excluded_from_regular_suggestions(self) -> None:
        """Avoid listing a saved system twice in autocomplete results."""
        with db_session:
            system = self.processor.entities.ESystem.get(system_address=1)
            self.assertIsNotNone(system)
            assert system is not None
            self.processor.entities.ESystem_Bookmark(system=system)
            result = self.processor._query_system_name_search(
                {"prefix": "so", "limit": 15}
            )

        self.assertEqual(result["names"], ["Sochi"])
        self.assertEqual(
            [item["system_address"] for item in result["systems"]],
            [2],
        )
        self.assertEqual(
            [item["system_address"] for item in result["bookmarks"]],
            [1],
        )

    def test_system_search_returns_unknown_and_partial_scans(self) -> None:
        """Include unknown totals and partial scans, but omit complete systems."""
        with db_session:
            entities = self.processor.entities
            partial = entities.ESystem.get(system_address=2)
            complete = entities.ESystem.get(system_address=3)
            unknown_count = entities.ESystem.get(system_address=1)
            self.assertIsNotNone(partial)
            self.assertIsNotNone(complete)
            self.assertIsNotNone(unknown_count)
            assert (
                partial is not None
                and complete is not None
                and unknown_count is not None
            )
            partial.body_count = 2
            complete.body_count = 1

            unknown_count_body = entities.EBody(
                system=unknown_count,
                body_name="Sol",
                body_id=0,
                create_timestamp=1000,
            )
            entities.EBody_Features(body=unknown_count_body, star_type="G")
            partial_body = entities.EBody(
                system=partial,
                body_name="Sochi 1",
                body_id=1,
                create_timestamp=1001,
            )
            entities.EBody_Features(body=partial_body, planet_class="Test planet")
            complete_body = entities.EBody(
                system=complete,
                body_name="Achenar 1",
                body_id=1,
                create_timestamp=1002,
            )
            entities.EBody_Features(body=complete_body, planet_class="Test planet")

            entities.ESystem(
                system_address=4,
                name="Route Target",
                create_timestamp=1003,
            )

            local_result = self.processor._query_system_search(
                SystemSearchMessage(
                    center_position=(0.0, 0.0, 0.0),
                    radius_ly=5.0,
                    search_all=False,
                    page=1,
                    page_size=10,
                    reply_queue=MessageQueue(),
                )
            )
            all_result = self.processor._query_system_search(
                SystemSearchMessage(
                    center_position=None,
                    radius_ly=100.0,
                    search_all=True,
                    page=1,
                    page_size=10,
                    reply_queue=MessageQueue(),
                )
            )

        local_rows = local_result["items"]
        self.assertEqual(
            [row["system_address"] for row in local_rows],
            [1, 2],
        )
        self.assertEqual(local_rows[0]["body_count"], None)
        self.assertEqual(local_rows[0]["scanned_body_count"], 1)
        self.assertEqual(local_rows[0]["star_pos"], [0.0, 0.0, 0.0])
        self.assertEqual(local_rows[1]["body_count"], 2)
        self.assertEqual(local_rows[1]["scanned_body_count"], 1)
        self.assertEqual(local_rows[1]["star_pos"], [1.0, 2.0, 3.0])

        all_rows = all_result["items"]
        self.assertEqual(
            [row["system_address"] for row in all_rows],
            [1, 2, 4],
        )
        self.assertEqual(all_result["total_count"], 3)
        self.assertIsNone(all_rows[-1]["distance_ly"])
        self.assertIsNone(all_rows[-1]["star_pos"])

    def test_system_search_returns_paginated_reply(self) -> None:
        """Return one-shot database responses with the requested page metadata."""
        reply_queue = MessageQueue()
        message = SystemSearchMessage(
            center_position=None,
            radius_ly=100.0,
            search_all=True,
            page=1,
            page_size=1,
            reply_queue=reply_queue,
        )

        self.processor._handle_system_search(message)

        response = reply_queue.get(timeout=0)
        self.assertIsInstance(response, DbResponseMessage)
        self.assertEqual(response.status, ResponseDbQueryStatusKeys.OK)
        self.assertEqual(response.data["total_count"], 3)
        self.assertEqual(response.data["page"], 1)
        self.assertEqual(len(response.data["items"]), 1)


# #[EOF]#######################################################################
