# -*- coding: utf-8 -*-
"""
test_comm_messages.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-02-15

Purpose: Unit tests for disco2.comm.messages module.
"""

import unittest
from datetime import datetime

from disco2.comm.messages import (
    DiscoMessage,
    DbQueryMessage,
    DbResponseMessage,
    CommanderDataMessage,
    FleetCarrierDataMessage,
    ScreenshotProcessingMessage,
    SystemSearchMessage,
    VesselMessage,
)
from disco2.data import JumpToStarSystem, StarSystem, StarSystemData, VesselData
from disco2.keys import ResponseDbQueryStatusKeys
from disco2.jsktoolbox.queuetool import MessageQueue
from disco2.jsktoolbox.queuetool import Message


class TestDiscoMessage(unittest.TestCase):
    """Test cases for DiscoMessage base class."""

    def test_initialization(self):
        """Test message initialization."""
        msg = DiscoMessage()
        self.assertIsNotNone(msg)

    def test_inheritance(self):
        """Test that DiscoMessage can be subclassed."""

        class CustomMessage(DiscoMessage):
            def __init__(self, data):
                super().__init__()
                # Use BData storage instead of direct attribute
                self._set_data(key="data", value=data, set_default_type=str)

            @property
            def data(self) -> str:
                return self._get_data(key="data") or ""

        custom = CustomMessage(data="test")
        self.assertIsInstance(custom, DiscoMessage)
        self.assertEqual(custom.data, "test")

    def test_is_queue_tool_message(self):
        """Expose domain messages as QueueTool application messages."""
        self.assertIsInstance(DiscoMessage(), Message)


class TestCapiDisplayMessages(unittest.TestCase):
    """Test typed CAPI display message contracts."""

    def test_commander_message_preserves_snapshot_and_beta_flag(self):
        """Commander snapshots are carried by a dedicated message type."""
        payload = {"commander": {"name": "Szumak", "credits": 10}}
        message = CommanderDataMessage(data=payload, is_beta=True)

        self.assertIsInstance(message, DiscoMessage)
        self.assertEqual(message.data, payload)
        self.assertTrue(message.is_beta)

    def test_fleet_carrier_message_preserves_snapshot_and_beta_flag(self):
        """Fleet-carrier snapshots are carried by a dedicated message type."""
        payload = {"name": {"callsign": "V1K-33K"}, "state": "normalOperation"}
        message = FleetCarrierDataMessage(data=payload)

        self.assertIsInstance(message, DiscoMessage)
        self.assertEqual(message.data, payload)
        self.assertFalse(message.is_beta)


class TestDbQueryMessage(unittest.TestCase):
    """Test cases for DbQueryMessage."""

    def test_initialization_with_query_object(self):
        """Test initialization with query object."""
        query_obj = {"action": "get_system", "name": "Sol"}
        reply_queue = MessageQueue()

        msg = DbQueryMessage(query_object=query_obj, reply_queue=reply_queue)

        self.assertEqual(msg.query_object, query_obj)
        self.assertEqual(msg.reply_queue, reply_queue)

    def test_is_disco_message(self):
        """Test that DbQueryMessage is a DiscoMessage."""
        reply_queue = MessageQueue()
        msg = DbQueryMessage(query_object={}, reply_queue=reply_queue)
        self.assertIsInstance(msg, DiscoMessage)

    def test_accepts_queue_tool_reply_queue(self):
        """Accept a QueueTool reply queue for migrated request paths."""
        reply_queue = MessageQueue()
        msg = DbQueryMessage(query_object={}, reply_queue=reply_queue)
        self.assertIs(msg.reply_queue, reply_queue)


class TestSystemSearchMessage(unittest.TestCase):
    """Test cases for typed system-search requests."""

    def test_initialization_and_validation(self):
        """Store search scope and one-shot reply queue."""
        reply_queue = MessageQueue()
        msg = SystemSearchMessage(
            center_position=(1.0, 2.0, 3.0),
            radius_ly=100.0,
            search_all=False,
            page=2,
            page_size=50,
            reply_queue=reply_queue,
        )

        self.assertEqual(msg.center_position, (1.0, 2.0, 3.0))
        self.assertEqual(msg.radius_ly, 100.0)
        self.assertFalse(msg.search_all)
        self.assertEqual(msg.page, 2)
        self.assertEqual(msg.page_size, 50)
        self.assertIs(msg.reply_queue, reply_queue)
        self.assertIsInstance(msg, DiscoMessage)

    def test_radius_search_requires_center_position(self):
        """Reject a local search without current coordinates."""
        with self.assertRaises(ValueError):
            SystemSearchMessage(
                center_position=None,
                radius_ly=100.0,
                search_all=False,
                page=1,
                page_size=100,
                reply_queue=MessageQueue(),
            )

    def test_accepts_queue_tool_reply_queue(self):
        """Accept a QueueTool reply queue for typed system searches."""
        reply_queue = MessageQueue()
        msg = SystemSearchMessage(
            center_position=None,
            radius_ly=100.0,
            search_all=True,
            page=1,
            page_size=100,
            reply_queue=reply_queue,
        )
        self.assertIs(msg.reply_queue, reply_queue)


class TestDbResponseMessage(unittest.TestCase):
    """Test cases for DbResponseMessage."""

    def test_initialization_with_result(self):
        """Test initialization with result."""
        result = {"id": 1, "name": "Sol", "x": 0, "y": 0, "z": 0}

        msg = DbResponseMessage(status=ResponseDbQueryStatusKeys.OK, data=result)

        self.assertEqual(msg.data, result)
        self.assertEqual(msg.status, ResponseDbQueryStatusKeys.OK)
        self.assertIsNone(msg.error_msg)

    def test_initialization_with_error(self):
        """Test initialization with error."""
        error = "Database connection failed"

        msg = DbResponseMessage(status=ResponseDbQueryStatusKeys.ERROR, error_msg=error)

        self.assertIsNone(msg.data)
        self.assertEqual(msg.error_msg, error)
        self.assertEqual(msg.status, ResponseDbQueryStatusKeys.ERROR)

    def test_initialization_with_both(self):
        """Test initialization with both data and error."""
        result = {"data": "value"}
        error = "Warning message"

        msg = DbResponseMessage(
            status=ResponseDbQueryStatusKeys.WARNING, data=result, error_msg=error
        )

        self.assertEqual(msg.data, result)
        self.assertEqual(msg.error_msg, error)
        self.assertEqual(msg.status, ResponseDbQueryStatusKeys.WARNING)

    def test_is_disco_message(self):
        """Test that DbResponseMessage is a DiscoMessage."""
        msg = DbResponseMessage(status=ResponseDbQueryStatusKeys.OK)
        self.assertIsInstance(msg, DiscoMessage)


class TestScreenshotProcessingMessage(unittest.TestCase):
    """Test cases for ScreenshotProcessingMessage."""

    def test_initialization_full(self):
        """Test initialization with all required fields."""
        timestamp = "2026-02-15T12:00:00Z"
        filename = "screenshot.bmp"
        width = 3840
        height = 2160
        system = "Sol"
        body = "Earth"
        cmdr = "Test Commander"

        msg = ScreenshotProcessingMessage(
            timestamp=timestamp,
            filename=filename,
            width=width,
            height=height,
            system=system,
            body=body,
            cmdr=cmdr,
        )

        self.assertEqual(msg.event_timestamp, timestamp)
        self.assertEqual(msg.filename, filename)
        self.assertEqual(msg.width, width)
        self.assertEqual(msg.height, height)
        self.assertEqual(msg.system, system)
        self.assertEqual(msg.body, body)
        self.assertEqual(msg.cmdr, cmdr)

    def test_is_disco_message(self):
        """Test that ScreenshotProcessingMessage is a DiscoMessage."""
        msg = ScreenshotProcessingMessage(
            timestamp="2026-02-15T12:00:00Z",
            filename="test.bmp",
            width=1920,
            height=1080,
            system="Sol",
            body="Earth",
            cmdr="Test Commander",
        )
        self.assertIsInstance(msg, DiscoMessage)

    def test_fields_are_accessible(self):
        """Test that all fields are accessible as attributes."""
        msg = ScreenshotProcessingMessage(
            timestamp="2026-02-15T12:00:00Z",
            filename="test.bmp",
            width=1920,
            height=1080,
            system="Colonia",
            body="Colonia 1",
            cmdr="Test Commander",
        )

        # All fields should be accessible
        self.assertTrue(hasattr(msg, "event_timestamp"))
        self.assertTrue(hasattr(msg, "filename"))
        self.assertTrue(hasattr(msg, "width"))
        self.assertTrue(hasattr(msg, "height"))
        self.assertTrue(hasattr(msg, "system"))
        self.assertTrue(hasattr(msg, "body"))
        self.assertTrue(hasattr(msg, "cmdr"))


class TestStarSystemDataAlias(unittest.TestCase):
    """Test backward-compatible StarSystem alias."""

    def test_star_system_alias_points_to_star_system_data(self) -> None:
        """Test that StarSystem remains an alias of StarSystemData."""
        self.assertIs(StarSystem, StarSystemData)
        self.assertIsInstance(StarSystemData(), StarSystem)

    def test_remaining_jumps_are_loaded_copied_and_cleared(self) -> None:
        """Track route jump counts from FSDTarget and clear them with route data."""
        target = JumpToStarSystem()
        target.update_from_event(
            {
                "event": "FSDTarget",
                "StarSystem": "Synuefe HD-Y b47-1",
                "RemainingJumpsInRoute": 2,
            }
        )

        self.assertEqual(target.remaining_jumps_in_route, 2)
        copied_target = target.cast_to(JumpToStarSystem)
        self.assertEqual(copied_target.remaining_jumps_in_route, 2)

        target.clear()
        self.assertIsNone(target.remaining_jumps_in_route)


class TestVesselMessage(unittest.TestCase):
    """Test cases for VesselMessage."""

    def test_initialization_with_vessel_data(self) -> None:
        """Test VesselMessage initialization."""
        vessel_data = VesselData()
        vessel_data.ship_name = "Nomad"
        msg = VesselMessage(vessel_data=vessel_data)

        self.assertIs(msg.vessel_data, vessel_data)
        self.assertEqual(msg.vessel_data.ship_name, "Nomad")
        self.assertIsInstance(msg, DiscoMessage)


# #[EOF]#############################################################################
