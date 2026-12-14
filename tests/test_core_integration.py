# -*- coding: utf-8 -*-
"""
test_engines.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-10-15

Purpose: Unit tests for engines module.

Provides comprehensive test coverage for App, Disco2, and EdJournalDispatcher
classes, including lifecycle management, queue operations, and integration tests.
"""
import unittest
import tempfile
import shutil
import time
import queue
import os
import tkinter as tk
from typing import Dict, Any
from pathlib import Path
from unittest.mock import MagicMock, patch, PropertyMock

from disco2.core import App, Disco2
from disco2.data import Configuration, JumpToStarSystem
from disco2.comm.dispatcher import Dispatcher
from disco2.jsktoolbox.edmctool.logs2 import LoggingServer
from disco2.comm.messages import (
    RawJournalMessage,
    SystemSearchMessage,
)


class TestApp(unittest.TestCase):
    """Tests for App class."""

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
        logs_dir = Path(os.path.join(self.plugin_dir, "logs"))
        if not logs_dir.exists():
            logs_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir = logs_dir
        filename = Path(os.path.join(self.logs_dir, f"{self.app.plugin_name}.log"))
        filename.touch(exist_ok=True)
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
            self.app.stop()

        # Remove temporary directory
        if hasattr(self, "temp_dir") and Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)

    def test_app_initialization(self) -> None:
        """Test App object initialization."""
        app = App()

        # Check that default values are set
        self.assertEqual(app.plugin_dir, "/tmp")  # Default placeholder value
        self.assertEqual(app.plugin_name, "Disco2")
        self.assertFalse(app.debug)

    def test_app_plugin_dir_property(self) -> None:
        """Test plugin_dir property setter and getter."""
        app = App()

        # Set plugin directory
        app.plugin_dir = self.plugin_dir

        # Verify it was set correctly
        self.assertEqual(app.plugin_dir, self.plugin_dir)

    def test_app_debug_property(self) -> None:
        """Test debug property setter and getter."""
        app = App()

        # Test default value
        self.assertFalse(app.debug)

        # Set debug mode
        app.debug = True
        self.assertTrue(app.debug)

        # Unset debug mode
        app.debug = False
        self.assertFalse(app.debug)

    def test_app_commit_creates_logging_server(self) -> None:
        """Test that commit() initializes logging server."""
        app = App()
        app.plugin_dir = self.plugin_dir

        # Before commit, logging server should raise error
        with self.assertRaises(Exception):
            _ = app.logging_server

        # Commit should create logging server
        app.commit()

        # After commit, logging server should be available
        self.assertIsInstance(app.logging_server, LoggingServer)

    def test_app_start_and_stop(self) -> None:
        """Test App start() and stop() methods."""
        app = App()
        app.plugin_dir = self.plugin_dir
        app.commit()

        # Start should not raise exception
        app.start()

        # Stop should cleanup logging server
        app.stop()

        # After stop, logging server should be None
        with self.assertRaises(Exception):
            _ = app.logging_server


class TestDisco2(unittest.TestCase):
    """Tests for Disco2 class."""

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
        logs_dir = Path(os.path.join(self.plugin_dir, "logs"))
        if not logs_dir.exists():
            logs_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir = logs_dir
        filename = Path(os.path.join(self.logs_dir, f"{self.app.plugin_name}.log"))
        filename.touch(exist_ok=True)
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
            self.app.stop()

        # Remove temporary directory
        if hasattr(self, "temp_dir") and Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)

    def test_disco2_initialization(self) -> None:
        """Test Disco2 object initialization."""
        disco = Disco2(app=self.app, config=self.config)

        # Check that logger is attached
        self.assertIsNotNone(disco.logger)

        # Check that status processor is initialized
        self.assertIsNotNone(disco._status_processor)

        # Cleanup
        disco.stop()

    def test_plugin_panel_displays_and_clears_remaining_jumps(self) -> None:
        """Display route jump counts, including zero, and clear them on route reset."""
        try:
            root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk unavailable in test environment: {exc}")
        root.withdraw()

        disco = Disco2(app=self.app, config=self.config)
        try:
            frame = disco.edmc_plugin_app(root)
            jumps_label = frame.grid_slaves(row=2, column=1)[0]

            target = JumpToStarSystem()
            target.update_from_event(
                {
                    "event": "FSDTarget",
                    "StarSystem": "Synuefe HD-Y b47-1",
                    "RemainingJumpsInRoute": 2,
                }
            )
            disco._Disco2__update_location(target)
            self.assertEqual(jumps_label.cget("text"), "2")

            target.update_from_event(
                {
                    "event": "FSDTarget",
                    "StarSystem": "HIP 17260",
                    "RemainingJumpsInRoute": 0,
                }
            )
            disco._Disco2__update_location(target)
            self.assertEqual(jumps_label.cget("text"), "0")

            disco._Disco2__update_location(JumpToStarSystem())
            self.assertEqual(jumps_label.cget("text"), "")
        finally:
            disco.stop()
            root.destroy()

    def test_journal_dispatcher_puts_item_on_queue(self) -> None:
        """Test if journal_dispatcher correctly adds an item to the queue."""
        # Setup
        disco = Disco2(app=self.app, config=self.config)
        dispatcher: Dispatcher = disco._dispatcher

        self.assertEqual(dispatcher.input_dispatcher.input_queue.qsize(), 0)

        cmdr: str = "TestCmdr"
        journal: Dict[str, Any] = {"event": "FSDJump", "StarSystem": "Sol"}

        # Call
        disco.journal_dispatcher(cmdr, journal)

        # Assert
        self.assertEqual(dispatcher.input_dispatcher.input_queue.qsize(), 1)
        item = dispatcher.input_dispatcher.input_queue.get()
        self.assertIsInstance(item, RawJournalMessage)
        self.assertEqual(item.cmdr, cmdr)
        self.assertEqual(item.raw_data, journal)

        # Cleanup
        disco.stop()

    def test_journal_dispatcher_multiple_entries(self) -> None:
        """Test journal_dispatcher with multiple entries and count retrieval."""
        disco = Disco2(app=self.app, config=self.config)
        dispatcher: Dispatcher = disco._dispatcher

        entries = [
            ("Cmdr1", {"event": "FSDJump", "StarSystem": "Sol"}),
            ("Cmdr2", {"event": "Scan", "BodyName": "Earth"}),
            ("Cmdr1", {"event": "Docked", "StationName": "Abraham Lincoln"}),
        ]

        # Add all entries
        for cmdr, journal in entries:
            disco.journal_dispatcher(cmdr, journal)

        # Verify entries are in order
        retrieved: list[RawJournalMessage] = []
        for expected_cmdr, expected_journal in entries:
            try:
                item = dispatcher.input_dispatcher.input_queue.get(timeout=0.2)
            except queue.Empty:
                break
            self.assertIsInstance(item, RawJournalMessage)
            self.assertEqual(item.cmdr, expected_cmdr)
            self.assertEqual(item.raw_data, expected_journal)
            retrieved.append(item)

        # Check retrieved count
        self.assertEqual(len(retrieved), len(entries))

        # Cleanup
        disco.stop()

    def test_vessel_processor_queue_is_registered_for_output_broadcast(self) -> None:
        """Test that VesselProcessor input queue is registered in OutputDispatcher."""
        disco = Disco2(app=self.app, config=self.config)

        gui_queues = disco._dispatcher.output_dispatcher._get_data(  # type: ignore[attr-defined]
            key="__gui_queues__"
        )

        self.assertIsNotNone(gui_queues)
        self.assertIn(disco._vessel_processor.input_queue, gui_queues)

        disco.stop()


class TestDispatcher(unittest.TestCase):
    """Tests for Dispatcher class."""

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
        logs_dir = Path(os.path.join(self.plugin_dir, "logs"))
        if not logs_dir.exists():
            logs_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir = logs_dir
        filename = Path(os.path.join(self.logs_dir, f"{self.app.plugin_name}.log"))
        filename.touch(exist_ok=True)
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
            self.app.stop()

        # Remove temporary directory
        if hasattr(self, "temp_dir") and Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)

    def test_dispatcher_initialization(self) -> None:
        """Test Dispatcher initialization."""
        dispatcher = Dispatcher(app=self.app)

        # Check that queue is initialized
        self.assertIsNotNone(dispatcher.input_dispatcher.input_queue)
        self.assertEqual(dispatcher.input_dispatcher.input_queue.qsize(), 0)

        # Check that logger is attached
        self.assertIsNotNone(dispatcher.logger)

    def test_dispatcher_queue_property(self) -> None:
        """Test dispatcher queue property."""
        dispatcher = Dispatcher(app=self.app)

        # Queue should be empty initially
        self.assertEqual(dispatcher.input_dispatcher.input_queue.qsize(), 0)

        # Add item to queue
        dispatcher.journal_dispatcher("TestCmdr", {"event": "Test"})

        # Queue should have one item
        self.assertEqual(dispatcher.input_dispatcher.input_queue.qsize(), 1)

    def test_run_method_processes_queue_item(self) -> None:
        """Test if the run method correctly processes an item from the queue."""
        dispatcher = Dispatcher(app=self.app)

        # Access InputDispatcher
        input_dispatcher = dispatcher.input_dispatcher

        # Add a fake entry to the queue
        fake_cmdr = "TestCmdr"
        fake_journal = {"event": "TestEvent"}
        fake_msg = RawJournalMessage(
            cmdr=fake_cmdr, is_beta=False, raw_data=fake_journal
        )

        input_dispatcher.input_queue.put(fake_msg)

        # Mock the processing method on InputDispatcher
        with patch.object(
            input_dispatcher, "process_message", MagicMock()
        ) as mock_process_message:
            # Mock the 'stopped' property to control the run loop
            with patch.object(
                type(input_dispatcher), "stopped", new_callable=PropertyMock
            ) as mock_stopped:
                # First call returns False (don't stop), subsequent calls return True (stop)
                mock_stopped.side_effect = [False, True]

                # Call the run method
                input_dispatcher._run()

            # Assert that our processing method was called once with the correct arguments
            mock_process_message.assert_called_once_with(fake_msg)

    def test_process_entry_method_exists(self) -> None:
        """Test that process_message method exists."""
        dispatcher = Dispatcher(app=self.app)

        # Method should exist on InputDispatcher
        self.assertTrue(hasattr(dispatcher.input_dispatcher, "process_message"))

        # Should be callable
        self.assertTrue(
            callable(getattr(dispatcher.input_dispatcher, "process_message"))
        )

    def test_system_search_message_is_routed_to_database(self) -> None:
        """Route typed system searches through the existing DB queue."""
        dispatcher = Dispatcher(app=self.app)
        db_queue = queue.Queue()
        dispatcher.register_db_queue(db_queue)
        message = SystemSearchMessage(
            center_position=(0.0, 0.0, 0.0),
            radius_ly=100.0,
            search_all=False,
            page=1,
            page_size=100,
            reply_queue=queue.Queue(),
        )

        dispatcher.input_dispatcher.process_message(message)

        self.assertIs(db_queue.get_nowait(), message)

    def test_nav_beacon_scan_is_not_archived(self) -> None:
        """Ignore NavBeaconScan instead of analyzing its unreliable NumBodies."""
        dispatcher = Dispatcher(app=self.app)
        db_queue = queue.Queue()
        dispatcher.register_db_queue(db_queue)
        message = RawJournalMessage(
            cmdr="TestCmdr",
            is_beta=False,
            raw_data={
                "event": "NavBeaconScan",
                "SystemAddress": 5071147705745,
                "NumBodies": 33,
            },
        )

        dispatcher.input_dispatcher._handle_raw_journal(message)

        self.assertTrue(db_queue.empty())


class TestIntegration(unittest.TestCase):
    """Integration tests for App, Disco2, and Dispatcher."""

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
        logs_dir = Path(os.path.join(self.plugin_dir, "logs"))
        if not logs_dir.exists():
            logs_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir = logs_dir
        filename = Path(os.path.join(self.logs_dir, f"{self.app.plugin_name}.log"))
        filename.touch(exist_ok=True)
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
            self.app.stop()

        # Remove temporary directory
        if hasattr(self, "temp_dir") and Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)

    def test_full_plugin_lifecycle(self) -> None:
        """Test complete plugin lifecycle: init → start → use → stop."""
        # Initialize App
        app = App()
        app.plugin_dir = self.plugin_dir
        app.debug = True

        # Commit and start
        app.commit()
        app.start()

        # Create Disco2 instance
        config = Configuration()
        disco = Disco2(app=app, config=config)

        # Use journal dispatcher
        disco.journal_dispatcher("TestCmdr", {"event": "FSDJump"})

        # Get dispatcher
        dispatcher: Dispatcher = disco._dispatcher

        # Verify entry was queued
        self.assertEqual(dispatcher.input_dispatcher.input_queue.qsize(), 1)

        # Stop Disco2
        disco.stop()

        # Stop app
        app.stop()

        # After stop, logging server should be cleaned up
        with self.assertRaises(Exception):
            _ = app.logging_server


# #[EOF]#######################################################################
