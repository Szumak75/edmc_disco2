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
import queue
import os
from pathlib import Path
from queue import Queue
from typing import Dict, Any, Optional
from unittest.mock import MagicMock, patch, PropertyMock

from disco2.core import App
from disco2.comm.messages import StatusMessage
from disco2.mixins import StatusClientMixin
from disco2.modules import (
    PicConverter,
    _PCKeys,
    ScreenshotProcessor,
    StarSystemProcessor,
    StatusProcessor,
)
from disco2.data import Configuration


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

    def test_status_message_initialization(self):
        """Test StatusMessage creation and properties."""
        msg = StatusMessage("Test message", timeout=5.0)
        self.assertEqual(msg.message, "Test message")
        self.assertEqual(msg.timeout, 5.0)

        # Test defaults
        msg_default = StatusMessage("")
        self.assertEqual(msg_default.message, "")
        self.assertEqual(msg_default.timeout, 3.0)

    def test_status_processor_initialization(self):
        """Test StatusProcessor initialization."""
        processor = StatusProcessor(self.app)

        # Check queues
        self.assertIsInstance(processor.client_queue, Queue)
        self.assertIsInstance(processor.dialog_queue, Queue)

        # Check logger
        self.assertIsNotNone(processor.logger)

    def test_status_client_mixin(self):
        """Test StatusClientMixin functionality."""

        # Create a dummy class using the mixin
        class TestClient(StatusClientMixin):

            def __init__(self):
                pass

        client = TestClient()
        queue_obj = Queue()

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
        processor.client_queue.put(msg)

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

    def test_processor_initialization(self):
        """Test ScreenshotProcessor initialization."""
        event_queue = Queue()
        processor = ScreenshotProcessor(self.app, event_queue)

        self.assertIsNotNone(processor.dialog_queue)
        self.assertIsNotNone(processor.logger)

    def test_filename_extraction(self):
        """Test private __filename method."""
        event_queue = Queue()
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
        event_queue = Queue()
        processor = ScreenshotProcessor(self.app, event_queue)

        # Access private method
        time_method = getattr(processor, f"_{processor.__class__.__name__}__str_time")

        # ED timestamp: 2023-01-01T12:00:00Z
        # Game time is roughly +1286 years
        # 2023 + 1286 = 3309
        ed_time = "2023-01-01T12:00:00Z"
        game_time_str = time_method(ed_time)

        self.assertTrue(game_time_str.startswith("3309"))

    def test_process_entry(self):
        """Test processing of a journal entry."""
        event_queue = Queue()
        processor = ScreenshotProcessor(self.app, event_queue)

        journal_entry = {
            "timestamp": "2023-01-01T12:00:00Z",
            "Filename": "\\Path\\To\\Shot.bmp",
            "Width": 1920,
            "Height": 1080,
            "System": "Sol",
            "Body": "Earth",
        }

        # Run process entry
        processor._process_entry("CmdrName", journal_entry)

        # Verify dialog queue has processed data
        self.assertEqual(processor.dialog_queue.qsize(), 1)
        data = processor.dialog_queue.get()

        self.assertEqual(data[_PCKeys.SYSTEM], "Sol")
        self.assertEqual(data[_PCKeys.FILENAME], "Shot.bmp")
        self.assertTrue(data[_PCKeys.TIMESTAMP].startswith("3309"))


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

    def test_initialization(self):
        """Test PicConverter initialization."""
        dialog_queue = Queue()
        converter = PicConverter(self.app, dialog_queue)

        # Check initial config defaults
        self.assertEqual(converter.type, "jpg")
        self.assertFalse(converter.move)
        self.assertFalse(converter.convert)

    def test_config_setter(self):
        """Test configuration setters."""
        dialog_queue = Queue()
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
        dialog_queue = Queue()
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


class TestStarSystemProcessor(TestModulesBase):
    """Tests for StarSystemProcessor."""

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

    def test_initialization(self):
        """Test initialization."""
        event_queue = Queue()
        processor = StarSystemProcessor(self.app, event_queue)

        self.assertIsNotNone(processor.dialog_queue)
        self.assertIsNotNone(processor.logger)

    def test_run_loop(self):
        """Test run loop processing."""
        event_queue = Queue()
        processor = StarSystemProcessor(self.app, event_queue)

        # Add event
        event_queue.put(("CmdrName", {"event": "FSDJump"}))

        # Mock process entry
        with patch.object(processor, "_process_entry") as mock_process:
            # Mock stopped property
            with patch.object(
                type(processor), "stopped", new_callable=PropertyMock
            ) as mock_stopped:
                mock_stopped.side_effect = [False, True]
                processor._run()

                mock_process.assert_called_once()
