# -*- coding: utf-8 -*-
"""
test_engines.py
Author : Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 15.10.2025, 19:30:06
Updated: 19.10.2025, 14:15:00

Purpose: Tests for engines module.
"""
import unittest
import tempfile
import shutil
from typing import Dict, Any
from pathlib import Path
from unittest.mock import MagicMock, patch, PropertyMock

from disco2.engines import App, Disco2, EdJournalDispatcher, _Keys
from disco2.jsktoolbox.edmctool.logs2 import LoggingServer


class TestApp(unittest.TestCase):
    """Tests for App class."""

    def setUp(self) -> None:
        """Set up test fixtures."""
        # Create temporary directory for tests
        self.temp_dir = tempfile.mkdtemp()
        self.plugin_dir = str(Path(self.temp_dir) / "test_plugin")
        Path(self.plugin_dir).mkdir(exist_ok=True)

    def tearDown(self) -> None:
        """Clean up test fixtures."""
        # Remove temporary directory
        if hasattr(self, 'temp_dir') and Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)

    def test_app_initialization(self) -> None:
        """Test App object initialization."""
        app = App()
        
        # Check that default values are set
        self.assertIsNone(app.plugin_dir)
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
        
        # Create App instance
        self.app = App()
        self.app.plugin_dir = self.plugin_dir
        self.app.commit()
        self.app.start()

    def tearDown(self) -> None:
        """Clean up test fixtures."""
        # Stop app
        if hasattr(self, 'app'):
            self.app.stop()
        
        # Remove temporary directory
        if hasattr(self, 'temp_dir') and Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)

    def test_disco2_initialization(self) -> None:
        """Test Disco2 object initialization."""
        disco = Disco2(server=self.app.logging_server)
        
        # Check that logger is attached
        self.assertIsNotNone(disco.logger)

    def test_journal_dispatcher_puts_item_on_queue(self) -> None:
        """Test if journal_dispatcher correctly adds an item to the queue."""
        # Setup
        disco = Disco2(server=self.app.logging_server)
        dispatcher: EdJournalDispatcher = disco._get_data(_Keys.EJD)
        
        self.assertEqual(dispatcher.queue.qsize(), 0)
        
        cmdr: str = "TestCmdr"
        journal: Dict[str, Any] = {"event": "FSDJump", "StarSystem": "Sol"}

        # Call
        disco.journal_dispatcher(cmdr, journal)

        # Assert
        self.assertEqual(dispatcher.queue.qsize(), 1)
        item = dispatcher.queue.get()
        self.assertEqual(item, (cmdr, journal))

    def test_journal_dispatcher_multiple_entries(self) -> None:
        """Test journal_dispatcher with multiple entries."""
        disco = Disco2(server=self.app.logging_server)
        dispatcher: EdJournalDispatcher = disco._get_data(_Keys.EJD)
        
        entries = [
            ("Cmdr1", {"event": "FSDJump", "StarSystem": "Sol"}),
            ("Cmdr2", {"event": "Scan", "BodyName": "Earth"}),
            ("Cmdr1", {"event": "Docked", "StationName": "Abraham Lincoln"}),
        ]
        
        # Add all entries
        for cmdr, journal in entries:
            disco.journal_dispatcher(cmdr, journal)
        
        # Check queue size
        self.assertEqual(dispatcher.queue.qsize(), len(entries))
        
        # Verify entries are in order
        for expected_cmdr, expected_journal in entries:
            cmdr, journal = dispatcher.queue.get()
            self.assertEqual(cmdr, expected_cmdr)
            self.assertEqual(journal, expected_journal)


class TestEdJournalDispatcher(unittest.TestCase):
    """Tests for EdJournalDispatcher class."""

    def setUp(self) -> None:
        """Set up test fixtures."""
        # Create temporary directory for tests
        self.temp_dir = tempfile.mkdtemp()
        self.plugin_dir = str(Path(self.temp_dir) / "test_plugin")
        Path(self.plugin_dir).mkdir(exist_ok=True)
        
        # Create App instance
        self.app = App()
        self.app.plugin_dir = self.plugin_dir
        self.app.commit()
        self.app.start()

    def tearDown(self) -> None:
        """Clean up test fixtures."""
        # Stop app
        if hasattr(self, 'app'):
            self.app.stop()
        
        # Remove temporary directory
        if hasattr(self, 'temp_dir') and Path(self.temp_dir).exists():
            shutil.rmtree(self.temp_dir)

    def test_dispatcher_initialization(self) -> None:
        """Test EdJournalDispatcher initialization."""
        dispatcher = EdJournalDispatcher(server=self.app.logging_server)
        
        # Check that queue is initialized
        self.assertIsNotNone(dispatcher.queue)
        self.assertEqual(dispatcher.queue.qsize(), 0)
        
        # Check that logger is attached
        self.assertIsNotNone(dispatcher.logger)

    def test_dispatcher_queue_property(self) -> None:
        """Test dispatcher queue property."""
        dispatcher = EdJournalDispatcher(server=self.app.logging_server)
        
        # Queue should be empty initially
        self.assertEqual(dispatcher.queue.qsize(), 0)
        
        # Add item to queue
        dispatcher.queue.put(("TestCmdr", {"event": "Test"}))
        
        # Queue should have one item
        self.assertEqual(dispatcher.queue.qsize(), 1)

    def test_run_method_processes_queue_item(self) -> None:
        """Test if the run method correctly processes an item from the queue."""
        dispatcher = EdJournalDispatcher(server=self.app.logging_server)

        # Add a fake entry to the queue
        fake_cmdr = "TestCmdr"
        fake_journal = {"event": "TestEvent"}
        dispatcher.queue.put((fake_cmdr, fake_journal))

        # Mock the processing method
        with patch.object(dispatcher, '_process_entry', MagicMock()) as mock_process_entry:
            # Mock the 'stopped' property to control the run loop
            with patch.object(
                type(dispatcher), "stopped", new_callable=PropertyMock
            ) as mock_stopped:
                # First call returns False (don't stop), subsequent calls return True (stop)
                mock_stopped.side_effect = [False, True]

                # Call the run method
                dispatcher.run()

            # Assert that our processing method was called once with the correct arguments
            mock_process_entry.assert_called_once_with(fake_cmdr, fake_journal)

    def test_process_entry_method_exists(self) -> None:
        """Test that _process_entry method exists."""
        dispatcher = EdJournalDispatcher(server=self.app.logging_server)
        
        # Method should exist
        self.assertTrue(hasattr(dispatcher, '_process_entry'))
        
        # Should be callable
        self.assertTrue(callable(getattr(dispatcher, '_process_entry')))


class TestIntegration(unittest.TestCase):
    """Integration tests for App, Disco2, and EdJournalDispatcher."""

    def setUp(self) -> None:
        """Set up test fixtures."""
        # Create temporary directory for tests
        self.temp_dir = tempfile.mkdtemp()
        self.plugin_dir = str(Path(self.temp_dir) / "test_plugin")
        Path(self.plugin_dir).mkdir(exist_ok=True)

    def tearDown(self) -> None:
        """Clean up test fixtures."""
        # Remove temporary directory
        if hasattr(self, 'temp_dir') and Path(self.temp_dir).exists():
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
        disco = Disco2(server=app.logging_server)
        
        # Use journal dispatcher
        disco.journal_dispatcher("TestCmdr", {"event": "FSDJump"})
        
        # Get dispatcher
        dispatcher: EdJournalDispatcher = disco._get_data(_Keys.EJD)
        
        # Verify entry was queued
        self.assertEqual(dispatcher.queue.qsize(), 1)
        
        # Stop app
        app.stop()
        
        # After stop, logging server should be cleaned up
        with self.assertRaises(Exception):
            _ = app.logging_server


# #[EOF]#######################################################################

