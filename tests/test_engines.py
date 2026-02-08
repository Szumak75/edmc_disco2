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
from typing import Dict, Any
from pathlib import Path
from unittest.mock import MagicMock, patch, PropertyMock

from disco2.core import App, Disco2
from disco2.data import Configuration
from disco2.engines import EdJournalDispatcher, _Keys
from disco2.jsktoolbox.edmctool.logs2 import LoggingServer


class TestApp(unittest.TestCase):
    """Tests for App class."""

    def setUp(self) -> None:
        """Set up test fixtures."""
        # Create temporary directory for tests
        self.temp_dir = tempfile.mkdtemp()
        self.plugin_dir = str(Path(self.temp_dir) / "test_plugin")
        Path(self.plugin_dir).mkdir(exist_ok=True)
        
        # Create logs directory in /tmp with unique name for this test
        self.logs_dir = Path(tempfile.mkdtemp(prefix="disco2_logs_", dir="/tmp"))
        self.logs_dir.chmod(0o755)
        
        # Create symlink from plugin_dir/logs to /tmp/disco2_logs_*
        plugin_logs = Path(self.plugin_dir) / "logs"
        if plugin_logs.exists() and plugin_logs.is_symlink():
            plugin_logs.unlink()
        elif plugin_logs.exists():
            shutil.rmtree(plugin_logs)
        plugin_logs.symlink_to(self.logs_dir)
        
        # Small delay to ensure symlink is ready
        time.sleep(0.01)

    def tearDown(self) -> None:
        """Clean up test fixtures."""
        # Remove temporary directory (includes symlink)
        if hasattr(self, "temp_dir") and Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)
        
        # Remove temporary logs directory from /tmp
        if hasattr(self, "logs_dir") and self.logs_dir.exists():
            shutil.rmtree(self.logs_dir)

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
        self.temp_dir = tempfile.mkdtemp()
        self.plugin_dir = str(Path(self.temp_dir) / "test_plugin")
        Path(self.plugin_dir).mkdir(exist_ok=True)
        
        # Create data directory for database
        Path(self.plugin_dir, "data").mkdir(exist_ok=True)
        
        # Create logs directory in /tmp with unique name for this test
        self.logs_dir = Path(tempfile.mkdtemp(prefix="disco2_logs_", dir="/tmp"))
        self.logs_dir.chmod(0o755)
        
        # Create symlink from plugin_dir/logs to /tmp/disco2_logs_*
        plugin_logs = Path(self.plugin_dir) / "logs"
        if plugin_logs.exists() and plugin_logs.is_symlink():
            plugin_logs.unlink()
        elif plugin_logs.exists():
            shutil.rmtree(plugin_logs)
        plugin_logs.symlink_to(self.logs_dir)
        
        # Small delay to ensure symlink is ready
        time.sleep(0.01)
        
        # Small delay to ensure symlink is ready
        time.sleep(0.01)

        # Create App instance
        self.app = App()
        self.app.plugin_dir = self.plugin_dir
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
        
        # Remove temporary logs directory from /tmp
        if hasattr(self, "logs_dir") and self.logs_dir.exists():
            shutil.rmtree(self.logs_dir)

    def test_disco2_initialization(self) -> None:
        """Test Disco2 object initialization."""
        disco = Disco2(app=self.app, config=self.config)

        # Check that logger is attached
        self.assertIsNotNone(disco.logger)

        # Check that status processor is initialized
        self.assertIsNotNone(disco._status_processor)

        # Cleanup
        disco.stop()

    def test_journal_dispatcher_puts_item_on_queue(self) -> None:
        """Test if journal_dispatcher correctly adds an item to the queue."""
        # Setup
        disco = Disco2(app=self.app, config=self.config)
        dispatcher: EdJournalDispatcher = disco._journal_dispatcher

        self.assertEqual(dispatcher.journal_dispatch_queue.qsize(), 0)

        cmdr: str = "TestCmdr"
        journal: Dict[str, Any] = {"event": "FSDJump", "StarSystem": "Sol"}

        # Call
        disco.journal_dispatcher(cmdr, journal)

        # Assert
        self.assertEqual(dispatcher.journal_dispatch_queue.qsize(), 1)
        item = dispatcher.journal_dispatch_queue.get()
        self.assertEqual(item, (cmdr, journal))
        
        # Cleanup
        disco.stop()

    def test_journal_dispatcher_multiple_entries(self) -> None:
        """Test journal_dispatcher with multiple entries."""
        disco = Disco2(app=self.app, config=self.config)
        dispatcher: EdJournalDispatcher = disco._journal_dispatcher

        entries = [
            ("Cmdr1", {"event": "FSDJump", "StarSystem": "Sol"}),
            ("Cmdr2", {"event": "Scan", "BodyName": "Earth"}),
            ("Cmdr1", {"event": "Docked", "StationName": "Abraham Lincoln"}),
        ]

        # Add all entries
        for cmdr, journal in entries:
            disco.journal_dispatcher(cmdr, journal)

        # Check queue size
        self.assertEqual(dispatcher.journal_dispatch_queue.qsize(), len(entries))

        # Verify entries are in order
        for expected_cmdr, expected_journal in entries:
            cmdr, journal = dispatcher.journal_dispatch_queue.get()
            self.assertEqual(cmdr, expected_cmdr)
            self.assertEqual(journal, expected_journal)
        
        # Cleanup
        disco.stop()


class TestEdJournalDispatcher(unittest.TestCase):
    """Tests for EdJournalDispatcher class."""

    def setUp(self) -> None:
        """Set up test fixtures."""
        # Create temporary directory for tests
        self.temp_dir = tempfile.mkdtemp()
        self.plugin_dir = str(Path(self.temp_dir) / "test_plugin")
        Path(self.plugin_dir).mkdir(exist_ok=True)
        
        # Create logs directory in /tmp with unique name for this test
        self.logs_dir = Path(tempfile.mkdtemp(prefix="disco2_logs_", dir="/tmp"))
        self.logs_dir.chmod(0o755)
        
        # Create symlink from plugin_dir/logs to /tmp/disco2_logs_*
        plugin_logs = Path(self.plugin_dir) / "logs"
        if plugin_logs.exists() and plugin_logs.is_symlink():
            plugin_logs.unlink()
        elif plugin_logs.exists():
            shutil.rmtree(plugin_logs)
        plugin_logs.symlink_to(self.logs_dir)
        
        # Small delay to ensure symlink is ready
        time.sleep(0.01)

        # Create App instance
        self.app = App()
        self.app.plugin_dir = self.plugin_dir
        self.app.commit()
        self.app.start()

    def tearDown(self) -> None:
        """Clean up test fixtures."""
        # Stop app
        if hasattr(self, "app"):
            self.app.stop()

        # Remove temporary directory
        if hasattr(self, "temp_dir") and Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)
        
        # Remove temporary logs directory from /tmp
        if hasattr(self, "logs_dir") and self.logs_dir.exists():
            shutil.rmtree(self.logs_dir)

    def test_dispatcher_initialization(self) -> None:
        """Test EdJournalDispatcher initialization."""
        dispatcher = EdJournalDispatcher(app=self.app)

        # Check that queue is initialized
        self.assertIsNotNone(dispatcher.journal_dispatch_queue)
        self.assertEqual(dispatcher.journal_dispatch_queue.qsize(), 0)

        # Check that logger is attached
        self.assertIsNotNone(dispatcher.logger)

    def test_dispatcher_queue_property(self) -> None:
        """Test dispatcher queue property."""
        dispatcher = EdJournalDispatcher(app=self.app)

        # Queue should be empty initially
        self.assertEqual(dispatcher.journal_dispatch_queue.qsize(), 0)

        # Add item to queue
        dispatcher.journal_dispatch_queue.put(("TestCmdr", {"event": "Test"}))

        # Queue should have one item
        self.assertEqual(dispatcher.journal_dispatch_queue.qsize(), 1)

    def test_run_method_processes_queue_item(self) -> None:
        """Test if the run method correctly processes an item from the queue."""
        dispatcher = EdJournalDispatcher(app=self.app)

        # Add a fake entry to the queue
        fake_cmdr = "TestCmdr"
        fake_journal = {"event": "TestEvent"}
        dispatcher.journal_dispatch_queue.put((fake_cmdr, fake_journal))

        # Mock the processing method
        with patch.object(
            dispatcher, "_process_entry", MagicMock()
        ) as mock_process_entry:
            # Mock the 'stopped' property to control the run loop
            with patch.object(
                type(dispatcher), "stopped", new_callable=PropertyMock
            ) as mock_stopped:
                # First call returns False (don't stop), subsequent calls return True (stop)
                mock_stopped.side_effect = [False, True]

                # Call the run method
                dispatcher._run()

            # Assert that our processing method was called once with the correct arguments
            mock_process_entry.assert_called_once_with(fake_cmdr, fake_journal)

    def test_process_entry_method_exists(self) -> None:
        """Test that _process_entry method exists."""
        dispatcher = EdJournalDispatcher(app=self.app)

        # Method should exist
        self.assertTrue(hasattr(dispatcher, "_process_entry"))

        # Should be callable
        self.assertTrue(callable(getattr(dispatcher, "_process_entry")))


class TestIntegration(unittest.TestCase):
    """Integration tests for App, Disco2, and EdJournalDispatcher."""

    def setUp(self) -> None:
        """Set up test fixtures."""
        # Create temporary directory for tests
        self.temp_dir = tempfile.mkdtemp()
        self.plugin_dir = str(Path(self.temp_dir) / "test_plugin")
        Path(self.plugin_dir).mkdir(exist_ok=True)
        
        # Create data directory for database
        Path(self.plugin_dir, "data").mkdir(exist_ok=True)
        
        # Create logs directory in /tmp with unique name for this test
        self.logs_dir = Path(tempfile.mkdtemp(prefix="disco2_logs_", dir="/tmp"))
        self.logs_dir.chmod(0o755)
        
        # Create symlink from plugin_dir/logs to /tmp/disco2_logs_*
        plugin_logs = Path(self.plugin_dir) / "logs"
        if plugin_logs.exists() and plugin_logs.is_symlink():
            plugin_logs.unlink()
        elif plugin_logs.exists():
            shutil.rmtree(plugin_logs)
        plugin_logs.symlink_to(self.logs_dir)
        
        # Small delay to ensure symlink is ready
        time.sleep(0.01)

    def tearDown(self) -> None:
        """Clean up test fixtures."""
        # Remove temporary directory
        if hasattr(self, "temp_dir") and Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)
        
        # Remove temporary logs directory from /tmp
        if hasattr(self, "logs_dir") and self.logs_dir.exists():
            shutil.rmtree(self.logs_dir)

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
        dispatcher: EdJournalDispatcher = disco._journal_dispatcher

        # Verify entry was queued
        self.assertEqual(dispatcher.journal_dispatch_queue.qsize(), 1)

        # Stop Disco2
        disco.stop()

        # Stop app
        app.stop()

        # After stop, logging server should be cleaned up
        with self.assertRaises(Exception):
            _ = app.logging_server


# #[EOF]#######################################################################
