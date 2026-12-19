# -*- coding: utf-8 -*-
"""
test_modules.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-02-08

Purpose: Unit tests for disco2 modules (status, screenshot, starsystem).
"""

import unittest
import tempfile
import shutil
import time
import os
import tkinter as tk
from tkinter import ttk
from pathlib import Path
from typing import Any, Dict, List, Optional
from unittest.mock import MagicMock, patch, PropertyMock, call

from disco2.core import App
from disco2.comm.queuetool_adapter import DiscoMessageQueue
from disco2.comm.messages import (
    CapiDataMessage,
    CommanderDataMessage,
    DbResponseMessage,
    FleetCarrierDataMessage,
    LocationMessage,
    RawJournalMessage,
    StatusMessage,
    VesselMessage,
)
from disco2.keys import EDCapiEventNames, ResponseDbQueryStatusKeys
from disco2.modules import StarSystemGui, StatusClientMixin, SystemSearchGui
from disco2.modules import (
    PicConverter,
    _PCKeys,
    ScreenshotProcessor,
    StatusProcessor,
    VesselGui,
    VesselProcessor,
)
from disco2.modules import CapiDiagnosticProcessor
from disco2.modules import capi as capi_module
from disco2.modules.frame_mixin import ModuleFrameMixin
from disco2.modules.starsystem import _SSGuiKeys
from disco2.data import (
    Configuration,
    CurrentStarSystem,
    InventoryData,
    JumpToStarSystem,
    SearchStarSystem,
    VesselData,
)
from disco2.widgets import LabeledLabel, NotesDisplay
from disco2.jsktoolbox.queuetool import MessageQueue
from tests.test_support import prepare_test_log_file, stop_test_app


class TestModuleFrameMixin(unittest.TestCase):
    """Tests for shared module tab frame layout."""

    def test_create_inner_frame_sets_standard_shell(self) -> None:
        """Test the mixin creates and grids the standard grooved frame."""
        try:
            root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk unavailable in test environment: {exc}")
        root.withdraw()

        class TestFrame(ModuleFrameMixin, ttk.Frame):
            pass

        try:
            frame = TestFrame(root)
            inner_frame = frame._create_inner_frame()

            self.assertIsInstance(inner_frame, tk.Frame)
            self.assertEqual(str(inner_frame.cget("relief")), str(tk.GROOVE))
            self.assertEqual(int(inner_frame.cget("borderwidth")), 2)
            self.assertEqual(int(frame.grid_columnconfigure(0)["weight"]), 1)
            self.assertEqual(int(frame.grid_rowconfigure(0)["weight"]), 1)
            self.assertEqual(inner_frame.grid_info()["row"], 0)
            self.assertEqual(inner_frame.grid_info()["column"], 0)
        finally:
            root.destroy()


class TestModulesBase(unittest.TestCase):
    """Base class for module tests with common setup."""

    def setUp(self) -> None:
        """Set up test fixtures."""
        # Create temporary directory for tests
        self.temp_dir = "/tmp/disco2_test"
        self.plugin_dir = str(Path(self.temp_dir) / "test_plugin")
        Path(self.plugin_dir).mkdir(parents=True, exist_ok=True)

        # Create data directory for database
        Path(self.plugin_dir, "data").mkdir(parents=True, exist_ok=True)

        # Create App instance
        self.app = App()
        self.logs_dir = prepare_test_log_file(
            self.plugin_dir, self.app.plugin_name
        ).parent
        self.app.plugin_dir = self.plugin_dir
        self.app.logger_engine_config.console.levels = "INFO"
        self.app.logger_engine_config.debug = False
        self.app.debug = False
        self.app.commit()
        self.app.start()

        # Create Configuration instance
        self.config = Configuration()

    def tearDown(self) -> None:
        """Clean up test fixtures."""
        # Stop app
        if hasattr(self, "app"):
            stop_test_app(self.app)

        # Remove temporary directory
        if hasattr(self, "temp_dir") and Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)


class TestCapiDiagnosticProcessor(TestModulesBase):
    """Tests for CAPI persistence and typed GUI fan-out."""

    def test_process_entry_emits_typed_display_message_after_persistence(self) -> None:
        """Persisted CAPI snapshots are routed to their dedicated GUI queue."""
        processor = CapiDiagnosticProcessor(self.app)
        payload = {"commander": {"name": "Szumak"}}

        with patch.object(capi_module, "_LOG_DIR", self.temp_dir):
            processor._process_entry(
                CapiDataMessage(
                    event=EDCapiEventNames.CMDR_DATA,
                    data=payload,
                )
            )

        output = processor.commander_queue.get(timeout=1.0)
        self.assertIsInstance(output, CommanderDataMessage)
        self.assertEqual(output.data, payload)
        self.assertTrue(Path(self.temp_dir, "edmc_disco2_cmdr_data.jsonl").exists())

        carrier_payload = {"name": {"callsign": "V1K-33K"}}
        with patch.object(capi_module, "_LOG_DIR", self.temp_dir):
            processor._process_entry(
                CapiDataMessage(
                    event=EDCapiEventNames.FC_DATA,
                    data=carrier_payload,
                )
            )

        carrier_output = processor.fleet_carrier_queue.get(timeout=1.0)
        self.assertIsInstance(carrier_output, FleetCarrierDataMessage)
        self.assertEqual(carrier_output.data, carrier_payload)


class TestStatusProcessor(TestModulesBase):
    """Tests for StatusProcessor and related classes."""

    def setUp(self) -> None:
        """Set up test fixtures."""
        # Create temporary directory for tests
        self.temp_dir = "/tmp/disco2_test"
        self.plugin_dir = str(Path(self.temp_dir) / "test_plugin")
        Path(self.plugin_dir).mkdir(parents=True, exist_ok=True)

        # Create data directory for database
        Path(self.plugin_dir, "data").mkdir(parents=True, exist_ok=True)

        # Create App instance
        self.app = App()
        self.logs_dir = prepare_test_log_file(
            self.plugin_dir, self.app.plugin_name
        ).parent
        self.app.plugin_dir = self.plugin_dir
        self.app.logger_engine_config.console.levels = "INFO"
        self.app.logger_engine_config.debug = False
        self.app.debug = False
        self.app.commit()
        self.app.start()

        # Create Configuration instance
        self.config = Configuration()

    def tearDown(self) -> None:
        """Clean up test fixtures."""
        # Stop app
        if hasattr(self, "app"):
            stop_test_app(self.app)

        # Remove temporary directory
        if hasattr(self, "temp_dir") and Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)

    def test_status_message_initialization(self):
        """Test StatusMessage creation and properties."""
        msg = StatusMessage("Test message", timeout=3.0)
        self.assertEqual(msg.message, "Test message")
        self.assertEqual(msg.timeout, 3.0)

        # Test defaults
        msg_default = StatusMessage("")
        self.assertEqual(msg_default.message, "")
        self.assertEqual(msg_default.timeout, 5.0)

    def test_status_processor_initialization(self):
        """Test StatusProcessor initialization."""
        processor = StatusProcessor(self.app)

        # Check queues
        self.assertIsInstance(processor.input_queue, MessageQueue)

        # Check logger
        self.assertIsNotNone(processor.logger)

    def test_status_client_mixin(self):
        """Test StatusClientMixin functionality."""

        # Create a dummy class using the mixin
        class TestClient(StatusClientMixin):

            def __init__(self):
                pass

        client = TestClient()
        queue_obj = DiscoMessageQueue()

        # Attach queue
        client.attach_status_queue(queue_obj)

        # Send message
        client.send_status_message("Hello", timeout=2.0)

        # Verify message in queue
        self.assertEqual(queue_obj.qsize(), 1)
        msg = queue_obj.get()
        self.assertIsInstance(msg, StatusMessage)
        self.assertEqual(msg.message, "Hello")
        self.assertEqual(msg.timeout, 2.0)

    def test_status_client_mixin_uninitialized(self):
        """Test StatusClientMixin raises error when queue not attached."""

        class TestClient(StatusClientMixin):
            pass

        client = TestClient()
        # No attach_status_queue

        with self.assertRaises(RuntimeError):
            client.send_status_message("Fail")

    def test_status_processor_run_loop(self):
        """Test StatusProcessor run loop processing."""
        processor = StatusProcessor(self.app)

        # Prepare test message
        msg = StatusMessage("Test", 1.0)
        processor.input_queue.put(msg)

        # Mock _process_entry to verify it's called
        with patch.object(processor, "_process_entry") as mock_process:
            # Mock stopped property to run once then stop
            with patch.object(
                type(processor), "stopped", new_callable=PropertyMock
            ) as mock_stopped:
                mock_stopped.side_effect = [False, True]
                processor._run()

                mock_process.assert_called_once_with(msg)


class TestScreenshotProcessor(TestModulesBase):
    """Tests for ScreenshotProcessor and PicConverter."""

    def setUp(self) -> None:
        """Set up test fixtures."""
        # Create temporary directory for tests
        self.temp_dir = "/tmp/disco2_test"
        self.plugin_dir = str(Path(self.temp_dir) / "test_plugin")
        Path(self.plugin_dir).mkdir(parents=True, exist_ok=True)

        # Create data directory for database
        Path(self.plugin_dir, "data").mkdir(parents=True, exist_ok=True)

        # Create App instance
        self.app = App()
        self.logs_dir = prepare_test_log_file(
            self.plugin_dir, self.app.plugin_name
        ).parent
        self.app.plugin_dir = self.plugin_dir
        self.app.logger_engine_config.console.levels = "INFO"
        self.app.logger_engine_config.debug = False
        self.app.debug = False
        self.app.commit()
        self.app.start()

        # Create Configuration instance
        self.config = Configuration()

    def tearDown(self) -> None:
        """Clean up test fixtures."""
        # Stop app
        if hasattr(self, "app"):
            stop_test_app(self.app)

        # Remove temporary directory
        if hasattr(self, "temp_dir") and Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)

    def test_processor_initialization(self):
        """Test ScreenshotProcessor initialization."""
        event_queue = DiscoMessageQueue()
        processor = ScreenshotProcessor(self.app, event_queue)

        self.assertIsNotNone(processor.dialog_queue)
        self.assertIsNotNone(processor.logger)

    def test_filename_extraction(self):
        """Test private __filename method."""
        event_queue = DiscoMessageQueue()
        processor = ScreenshotProcessor(self.app, event_queue)

        # Access private method
        filename_method = getattr(
            processor, f"_{processor.__class__.__name__}__filename"
        )

        self.assertEqual(filename_method("C:\\Images\\test.bmp"), "test.bmp")
        # Ensure Windows-style path handling (as implemented in module)
        self.assertEqual(
            filename_method("D:\\Games\\Elite Dangerous\\test.png"), "test.png"
        )

    def test_time_conversion(self):
        """Test private __str_time method."""
        event_queue = DiscoMessageQueue()
        processor = ScreenshotProcessor(self.app, event_queue)

        # Access private method
        time_method = getattr(processor, f"_{processor.__class__.__name__}__str_time")

        # ED timestamp: 2023-01-01T12:00:00Z
        # Game time is roughly +1286 years
        # 2023 + 1286 = 3309
        ed_time = "2023-01-01T12:00:00Z"
        game_time_str = time_method(ed_time)

        self.assertTrue(game_time_str.startswith("3309"))


class TestPicConverter(TestModulesBase):
    """Tests for PicConverter."""

    def setUp(self) -> None:
        """Set up test fixtures."""
        # Create temporary directory for tests
        self.temp_dir = "/tmp/disco2_test"
        self.plugin_dir = str(Path(self.temp_dir) / "test_plugin")
        Path(self.plugin_dir).mkdir(parents=True, exist_ok=True)

        # Create data directory for database
        Path(self.plugin_dir, "data").mkdir(parents=True, exist_ok=True)

        # Create App instance
        self.app = App()
        self.logs_dir = prepare_test_log_file(
            self.plugin_dir, self.app.plugin_name
        ).parent
        self.app.plugin_dir = self.plugin_dir
        self.app.logger_engine_config.console.levels = "INFO"
        self.app.logger_engine_config.debug = False
        self.app.debug = False
        self.app.commit()
        self.app.start()

        # Create Configuration instance
        self.config = Configuration()

    def tearDown(self) -> None:
        """Clean up test fixtures."""
        # Stop app
        if hasattr(self, "app"):
            stop_test_app(self.app)

        # Remove temporary directory
        if hasattr(self, "temp_dir") and Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)

    def test_initialization(self):
        """Test PicConverter initialization."""
        dialog_queue = DiscoMessageQueue()
        converter = PicConverter(self.app, dialog_queue)

        # Check initial config defaults
        self.assertEqual(converter.type, "jpg")
        self.assertFalse(converter.move)
        self.assertFalse(converter.convert)

    def test_config_setter(self):
        """Test configuration setters."""
        dialog_queue = DiscoMessageQueue()
        converter = PicConverter(self.app, dialog_queue)

        converter.src_dir = "/tmp/src"
        self.assertEqual(converter.src_dir, "/tmp/src")

        converter.type = "png"
        self.assertEqual(converter.type, "png")

        with self.assertRaises(ValueError):
            converter.type = "gif"  # Invalid type

    @patch("disco2.modules.screenshot.os.path.isdir")
    @patch("disco2.modules.screenshot.Path")
    @patch("disco2.modules.screenshot.Image")
    def test_process_screenshot_conversion(self, mock_image, mock_path, mock_isdir):
        """Test screenshot conversion logic."""
        dialog_queue = DiscoMessageQueue()
        converter = PicConverter(self.app, dialog_queue)

        # Setup config
        converter.src_dir = "/source"
        converter.dst_dir = "/dest"
        converter.convert = True
        converter.type = "jpg"

        # Mocks
        mock_isdir.return_value = True  # Dirs exist

        # Mock source path existence
        mock_src_path = MagicMock()
        mock_src_path.exists.return_value = True
        mock_dst_path = MagicMock()
        mock_dst_path.exists.return_value = False  # Dest doesn't exist yet

        # Configure Path behavior
        mock_src_root = MagicMock()
        mock_dst_root = MagicMock()

        # When Path() / filename is called, return respective file paths
        mock_src_root.__truediv__.return_value = mock_src_path
        mock_dst_root.__truediv__.return_value = mock_dst_path

        # Path constructor side effects
        def path_side_effect(arg):
            if str(arg) == "/source":
                return mock_src_root
            if str(arg) == "/dest":
                return mock_dst_root
            return MagicMock()

        mock_path.side_effect = path_side_effect

        # Mock Image open/save
        mock_img_instance = MagicMock()
        mock_image.open.return_value.__enter__.return_value = mock_img_instance

        # Test data
        data = {
            _PCKeys.FILENAME: "test.bmp",
            _PCKeys.TIMESTAMP: "33090101",
            _PCKeys.SYSTEM: "Sol",
            _PCKeys.BODY: "Earth",
        }

        # Run processing
        converter._process_screenshot(data)

        # Assertions
        mock_image.open.assert_called_once()
        mock_img_instance.save.assert_called_once()


class TestVesselModule(TestModulesBase):
    """Tests for VesselProcessor and VesselGui."""

    def test_vessel_gui_merges_updates_and_generates_title(self) -> None:
        """Test VesselGui merge logic and dynamic tab title."""
        gui = VesselGui(self.app, DiscoMessageQueue())

        loadout = VesselData()
        loadout.ship_name = "Nomad"
        loadout.ship_ident = "ZX-1"
        loadout.reload_all = True

        gui.process_message(VesselMessage(vessel_data=loadout))

        update = VesselData()
        update.inventory = []

        inv = InventoryData()
        inv.name = "tritium"
        inv.count = 12
        update.inventory.append(inv)
        gui.process_message(VesselMessage(vessel_data=update))

        self.assertEqual(gui.vessel_data.ship_name, "Nomad")
        self.assertEqual(gui.vessel_data.inventory[0].count, 12)
        self.assertEqual(gui.tab_title, "Nomad [ZX-1]")

    def test_vessel_processor_emits_vessel_message(self) -> None:
        """Test VesselProcessor transformation from RawJournalMessage."""
        processor = VesselProcessor(self.app)
        msg = RawJournalMessage(
            cmdr="TestCmdr",
            is_beta=False,
            raw_data={
                "timestamp": "2025-12-16T18:13:10Z",
                "event": "Cargo",
                "Vessel": "Ship",
                "Count": 133,
                "Inventory": [{"Name": "tritium", "Count": 133, "Stolen": 0}],
            },
        )

        processor.process_message(msg)

        out = processor.dialog_queue.get_nowait()
        self.assertIsInstance(out, VesselMessage)
        self.assertEqual(out.vessel_data.event, "Cargo")
        self.assertEqual(out.vessel_data.inventory[0].name, "tritium")

    def test_vessel_gui_create_frame_initializes_details_panel(self) -> None:
        """Test VesselGui frame creation with initialized details panel."""
        try:
            root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk unavailable in test environment: {exc}")
        root.withdraw()
        parent = tk.Frame(root)
        parent.pack()

        try:
            gui = VesselGui(self.app, DiscoMessageQueue())
            frame = gui.create_frame(parent=parent)
            self.assertIsNotNone(frame)
            overview_widgets = frame._VesselFrame__overview_vars
            self.assertIn("Ship Name", overview_widgets)
            self.assertEqual(
                str(overview_widgets["Ship Name"].entry.cget("state")),
                "readonly",
            )
        finally:
            root.destroy()


class TestStarSystemInfoPanel(TestModulesBase):
    """Tests for StarSystem information panel presentation."""

    def test_search_view_stays_frozen_until_target_system_is_reached(self) -> None:
        """Keep the searched system displayed during intermediate jumps."""
        try:
            root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk unavailable in test environment: {exc}")
        root.withdraw()

        try:
            gui = StarSystemGui(self.app, DiscoMessageQueue())
            frame = gui.create_frame(parent=root)
            with (
                patch.object(gui, "_enrich_star_system_from_db") as enrich,
                patch.object(frame, "update_display") as update_display,
            ):
                searched = SearchStarSystem()
                searched.star_system = "Target"
                searched.system_address = 200
                gui.search_star_system_data = searched
                gui._set_data(
                    key=_SSGuiKeys.ACTIVE_SOURCE,
                    value="search",
                )

                intermediate = CurrentStarSystem()
                intermediate.star_system = "Intermediate"
                intermediate.system_address = 100
                gui.process_message(LocationMessage(star_system=intermediate))

                self.assertEqual(gui.active_source, "search")
                enrich.assert_not_called()
                update_display.assert_not_called()
        finally:
            root.destroy()

    def test_search_view_switches_to_current_at_target_system(self) -> None:
        """Switch to live updates when the searched system is reached."""
        try:
            root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk unavailable in test environment: {exc}")
        root.withdraw()

        try:
            gui = StarSystemGui(self.app, DiscoMessageQueue())
            frame = gui.create_frame(parent=root)
            with (
                patch.object(gui, "_enrich_star_system_from_db") as enrich,
                patch.object(frame, "update_display") as update_display,
            ):
                searched = SearchStarSystem()
                searched.star_system = "Target"
                searched.system_address = 200
                gui.search_star_system_data = searched
                gui._set_data(
                    key=_SSGuiKeys.ACTIVE_SOURCE,
                    value="search",
                )

                target = CurrentStarSystem()
                target.star_system = "Target"
                target.system_address = 200
                gui.process_message(LocationMessage(star_system=target))

                self.assertEqual(gui.active_source, "current")
                enrich.assert_called_once_with(target)
                update_display.assert_called_once_with(target)
        finally:
            root.destroy()

    def test_info_panel_row_uses_labeled_label_and_keeps_action(self) -> None:
        """Test info rows use LabeledLabel and preserve optional actions."""
        try:
            root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk unavailable in test environment: {exc}")
        root.withdraw()

        try:
            gui = StarSystemGui(self.app, DiscoMessageQueue())
            frame = gui.create_frame(parent=root)
            callback = MagicMock()

            value_label = gui._StarSystemGui__info_panel_row(
                label_text="Radius",
                value_text="1,234.5 km",
                button_ref=callback,
            )

            self.assertIsInstance(value_label, tk.Label)
            panel = frame.sss_info_panel
            row = panel.interior.winfo_children()[-1]
            self.assertIsInstance(row, LabeledLabel)
            self.assertEqual(row.label["text"], "Radius:")
            self.assertEqual(row.get(), "1,234.5 km")
            self.assertIs(value_label, row.value_label)

            action_button = next(
                child for child in row.winfo_children() if isinstance(child, tk.Button)
            )
            action_button.invoke()
            callback.assert_called_once_with(action_button)
        finally:
            root.destroy()

    def test_bookmark_suggestions_are_pinned_and_select_by_address(self) -> None:
        """Pin bookmarks above search results and resolve selections by address."""
        try:
            root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk unavailable in test environment: {exc}")
        root.withdraw()

        try:
            gui = StarSystemGui(self.app, DiscoMessageQueue())
            frame = gui.create_frame(parent=root)
            gui.search_star_system = MagicMock()

            frame.update_suggestions(
                systems=[
                    {"name": "Sol", "system_address": 101},
                    {"name": "Sol", "system_address": 102},
                    {"name": "Achenar", "system_address": 202},
                ],
                bookmarks=[{"name": "Sol", "system_address": 303}],
            )

            combo = frame.ss_entry
            self.assertEqual(
                combo["values"],
                ("★ Sol", "Sol [101]", "Sol [102]", "Achenar"),
            )
            combo.set("★ Sol")
            root.update()
            frame._StarSystemFrame__on_ss_button_click()
            gui.search_star_system.assert_called_once_with(
                "★ Sol",
                system_address=303,
            )

            combo.set("Sol [102]")
            root.update()
            frame._StarSystemFrame__on_ss_button_click()
            self.assertEqual(
                gui.search_star_system.call_args,
                call("Sol [102]", system_address=102),
            )

            self.assertEqual(
                frame._get_data(key=frame._StarSystemFrame__Keys.BOOKMARKS),
                [{"name": "Sol", "system_address": 303}],
            )
            frame.show_bookmarks_only()
            self.assertEqual(tuple(combo["values"]), ("★ Sol",))
        finally:
            root.destroy()

    def test_system_info_row_toggles_bookmark_state(self) -> None:
        """Show and update the bookmark action for the displayed system."""
        try:
            root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk unavailable in test environment: {exc}")
        root.withdraw()

        try:
            gui = StarSystemGui(self.app, DiscoMessageQueue())
            frame = gui.create_frame(parent=root)
            gui.toggle_system_bookmark = MagicMock()
            star_system = SearchStarSystem()
            star_system.star_system = "Sol"
            star_system.system_address = 404
            star_system.star_system_data_dict = {
                "name": "Sol",
                "system_address": 404,
                "is_bookmarked": False,
            }

            gui._StarSystemGui__update_info_panel(star_system)
            system_row = next(
                widget
                for widget in frame.sss_info_panel.interior.winfo_children()
                if isinstance(widget, LabeledLabel)
                and widget.label["text"] == "System:"
            )
            bookmark_button = next(
                widget
                for widget in system_row.winfo_children()
                if isinstance(widget, tk.Button) and widget["text"] == "☆"
            )
            copy_button = next(
                widget
                for widget in system_row.winfo_children()
                if isinstance(widget, tk.Button) and widget["text"] == "📋"
            )
            self.assertEqual(bookmark_button["text"], "☆")

            with patch("disco2.modules.starsystem.ClipBoard") as clipboard_class:
                copy_button.invoke()
                clipboard_class.return_value.copy.assert_called_once_with("Sol")

            bookmark_button.invoke()
            self.assertEqual(gui.toggle_system_bookmark.call_args.args[0], 404)
            on_result = gui.toggle_system_bookmark.call_args.args[1]
            on_result(True)
            self.assertEqual(bookmark_button["text"], "★")
            self.assertTrue(star_system.star_system_data_dict["is_bookmarked"])
        finally:
            root.destroy()

    def test_planetary_mining_signal_appears_in_body_list_and_info(self) -> None:
        """Show planetary mining counts in the body summary and signal details."""
        try:
            root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk unavailable in test environment: {exc}")
        root.withdraw()

        try:
            gui = StarSystemGui(self.app, DiscoMessageQueue())
            frame = gui.create_frame(parent=root)
            body_data = {
                "body_id": 12,
                "body_name": "Test System 9",
                "features": {"body_type": "Planet"},
                "signals": {
                    "signals": [
                        {
                            "type": "$PlanetaryMiningLocation_Name;",
                            "type_localised": "Planetary Mining Location",
                            "count": 28,
                        }
                    ]
                },
            }

            gui._StarSystemGui__ss_panel_row(frame.sss_panel, body_data, "Test System")
            body_row = frame.sss_panel.interior.winfo_children()[-1]
            mining_icon = next(
                child
                for child in body_row.winfo_children()
                if isinstance(child, tk.Label) and child["text"] == "⛏28"
            )
            self.assertEqual(mining_icon["text"], "⛏28")

            gui._StarSystemGui__signals_toggle_state = True
            gui._StarSystemGui__show_body_in_info_panel(body_data, [], "Test System")
            mining_row = next(
                widget
                for widget in frame.sss_info_panel.interior.winfo_children()
                if isinstance(widget, LabeledLabel)
                and widget.label["text"] == "Planetary Mining Location:"
            )
            self.assertEqual(mining_row.get(), "28")
        finally:
            root.destroy()

    def test_info_panel_note_uses_multiline_display_without_field_label(self) -> None:
        """Test notes are displayed as multiline text without a Note label."""
        try:
            root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk unavailable in test environment: {exc}")
        root.withdraw()

        try:
            gui = StarSystemGui(self.app, DiscoMessageQueue())
            frame = gui.create_frame(parent=root)

            gui._StarSystemGui__info_panel_note("First line\nSecond line")

            panel = frame.sss_info_panel
            note_display = panel.interior.winfo_children()[-1]
            self.assertIsInstance(note_display, NotesDisplay)
            self.assertEqual(note_display.get(), "First line\nSecond line")
            self.assertEqual(
                note_display.winfo_manager(),
                "pack",
            )
        finally:
            root.destroy()

    def test_info_panel_mousewheel_survives_section_expansion(self) -> None:
        """Keep wheel scrolling active after a collapsible section is expanded."""
        try:
            root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk unavailable in test environment: {exc}")

        try:
            root.geometry("640x240")
            gui = StarSystemGui(self.app, DiscoMessageQueue())
            frame = gui.create_frame(parent=root)
            frame.pack(fill=tk.BOTH, expand=True)
            root.update()

            panel = frame.sss_info_panel
            signals = [
                {"type_localised": f"Signal {index}", "count": 1} for index in range(30)
            ]
            gui._StarSystemGui__show_body_in_info_panel(
                {
                    "body_id": 1,
                    "body_name": "Test Body",
                    "features": {"body_type": "Planet"},
                    "signals": {"signals": signals},
                },
                [],
                "Test System",
            )
            root.update()

            signals_header: Optional[tk.Label] = None
            for widget in panel.interior.winfo_children():
                if isinstance(widget, tk.Frame):
                    signals_header = next(
                        (
                            child
                            for child in widget.winfo_children()
                            if isinstance(child, tk.Label)
                            and "Signals" in str(child.cget("text"))
                        ),
                        None,
                    )
                    if signals_header is not None:
                        break

            self.assertIsNotNone(signals_header)
            assert signals_header is not None
            signals_header.event_generate("<Button-1>")
            root.update()

            canvas: tk.Canvas = next(
                child
                for child in panel.winfo_children()
                if isinstance(child, tk.Canvas)
            )
            self.assertLess(canvas.yview()[1] - canvas.yview()[0], 1)

            panel.unbind_all("<MouseWheel>")
            panel.unbind_all("<4>")
            panel.unbind_all("<5>")
            first_row: tk.Widget = panel.interior.winfo_children()[0]
            initial_position: float = canvas.yview()[0]
            first_row.event_generate("<MouseWheel>", delta=-120)
            root.update()
            self.assertGreater(canvas.yview()[0], initial_position)
        finally:
            root.destroy()


class TestSystemSearchGui(TestModulesBase):
    """Tests for the database-backed system search module."""

    def test_only_current_location_updates_search_center(self) -> None:
        """Ignore jump targets when capturing the current search position."""
        gui = SystemSearchGui(
            app=self.app,
            input_queue=DiscoMessageQueue(),
            on_system_selected=MagicMock(),
        )
        current = CurrentStarSystem()
        current.star_position = (1.0, 2.0, 3.0)
        gui.process_message(LocationMessage(star_system=current))
        self.assertEqual(gui.current_position, (1.0, 2.0, 3.0))

        target = JumpToStarSystem()
        target.star_position = (9.0, 9.0, 9.0)
        gui.process_message(LocationMessage(star_system=target))
        self.assertEqual(gui.current_position, (1.0, 2.0, 3.0))

    def test_create_frame(self) -> None:
        """Build the search controls and results table."""
        try:
            root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk unavailable in test environment: {exc}")
        root.withdraw()
        gui = SystemSearchGui(self.app, DiscoMessageQueue(), MagicMock())
        try:
            frame = gui.create_frame(root)
            frame.pack(fill=tk.BOTH, expand=True)
            root.update()
            self.assertIsInstance(frame, ttk.Frame)
            treeviews = [
                widget
                for widget in frame.winfo_children()
                if isinstance(widget, tk.Frame)
            ]
            self.assertTrue(treeviews)
        finally:
            root.destroy()

    def test_route_optimization_reorders_results_in_background(self) -> None:
        """Sort a page using database coordinates and display its route length."""
        try:
            root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk unavailable in test environment: {exc}")
        root.withdraw()

        gui = SystemSearchGui(
            self.app,
            DiscoMessageQueue(),
            MagicMock(),
            max_jump_range_provider=lambda: 32.5,
        )
        try:
            frame = gui.create_frame(root)
            frame.set_current_position((0.0, 0.0, 0.0))
            frame.show_search_response(
                DbResponseMessage(
                    status=ResponseDbQueryStatusKeys.OK,
                    data={
                        "items": [
                            {
                                "name": "Far",
                                "system_address": 1,
                                "star_pos": [10.0, 0.0, 0.0],
                                "body_count": 1,
                                "scanned_body_count": 0,
                                "distance_ly": 10.0,
                            },
                            {
                                "name": "Near",
                                "system_address": 2,
                                "star_pos": [1.0, 0.0, 0.0],
                                "body_count": 1,
                                "scanned_body_count": 0,
                                "distance_ly": 1.0,
                            },
                        ],
                        "total_count": 2,
                        "page": 1,
                        "page_size": 100,
                    },
                )
            )

            optimizers: List[MagicMock] = []

            def create_optimizer(**kwargs: Any) -> MagicMock:
                optimizer = MagicMock()
                systems = kwargs["systems"]
                optimizer.get_final = [systems[1], systems[0]]
                optimizer.final_distance = 11.0
                optimizers.append(optimizer)
                return optimizer

            with patch(
                "disco2.jsktoolbox.edmctool.math.AlgSimulatedAnnealing",
                side_effect=create_optimizer,
            ) as optimizer_class:
                frame._SystemSearchFrame__optimize_button.invoke()
                deadline = time.monotonic() + 5.0

                def wait_for_route() -> None:
                    if (
                        "Route for page"
                        in frame._SystemSearchFrame__route_label["text"]
                        or time.monotonic() >= deadline
                    ):
                        root.quit()
                    else:
                        root.after(10, wait_for_route)

                root.after(0, wait_for_route)
                root.mainloop()

            self.assertEqual(
                frame._SystemSearchFrame__results.get_children(),
                ("2", "1"),
            )
            self.assertIn(
                "Route for page 1: 11.00 ly (2/2 systems).",
                frame._SystemSearchFrame__route_label["text"],
            )
            self.assertEqual(
                frame._SystemSearchFrame__status_label["text"],
                "2 incomplete system(s) found.",
            )
            optimizer_class.assert_called_once()
            self.assertEqual(optimizer_class.call_args.kwargs["jump_range"], 32)
            optimizers[0].run.assert_called_once()
        finally:
            root.destroy()


# #[EOF]#############################################################################
