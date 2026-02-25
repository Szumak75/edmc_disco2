# -*- coding: utf-8 -*-
"""
test_rotating_label.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2024-11-24

Purpose: Unit tests for RotatingLabel widget from disco2.widgets module.
"""

import sys
import unittest
import tkinter as tk
from typing import Optional
from unittest.mock import MagicMock

# Mock EDMC modules before importing disco2.widgets
sys.modules["myNotebook"] = MagicMock()
sys.modules["theme"] = MagicMock()

from disco2.widgets import RotatingLabel  # noqa: E402


class TestRotatingLabel(unittest.TestCase):
    """Test suite for RotatingLabel widget."""

    root: tk.Tk = None  # type: ignore

    def setUp(self) -> None:
        """Set up test fixtures before each test method."""
        try:
            self.root = tk.Tk()
            self.root.withdraw()  # Hide the root window
        except tk.TclError:
            self.root = None  # type: ignore
            self.skipTest("No display available for Tkinter tests")

    def tearDown(self) -> None:
        """Clean up after each test method."""
        if self.root:
            self.root.destroy()
            self.root = None  # type: ignore

    # Initialization tests
    def test_initialization_default(self) -> None:
        """Test RotatingLabel initialization with defaults."""
        rotating = RotatingLabel(self.root)

        self.assertIsNotNone(rotating)
        self.assertIsInstance(rotating, RotatingLabel)
        self.assertEqual(rotating.capacity, 5)
        self.assertEqual(rotating.direction, "newest_first")

    def test_initialization_custom_capacity(self) -> None:
        """Test initialization with custom capacity."""
        rotating = RotatingLabel(self.root, capacity=10)

        self.assertEqual(rotating.capacity, 10)

    def test_initialization_custom_direction(self) -> None:
        """Test initialization with custom direction."""
        rotating = RotatingLabel(self.root, direction="oldest_first")

        self.assertEqual(rotating.direction, "oldest_first")

    def test_initialization_invalid_capacity(self) -> None:
        """Test initialization with invalid capacity raises error."""
        with self.assertRaises(ValueError):
            RotatingLabel(self.root, capacity=0)

        with self.assertRaises(ValueError):
            RotatingLabel(self.root, capacity=-5)

    def test_initialization_invalid_direction(self) -> None:
        """Test initialization with invalid direction raises error."""
        with self.assertRaises(ValueError):
            RotatingLabel(self.root, direction="invalid")

    # String assignment tests
    def test_set_single_string(self) -> None:
        """Test setting a single string."""
        rotating = RotatingLabel(self.root, capacity=3)
        rotating.set("First message")

        history = rotating.get_history()
        self.assertEqual(history, ["First message"])

    def test_set_multiple_strings(self) -> None:
        """Test setting multiple strings."""
        rotating = RotatingLabel(self.root, capacity=3)
        rotating.set("First")
        rotating.set("Second")
        rotating.set("Third")

        history = rotating.get_history()
        self.assertEqual(len(history), 3)

    def test_set_empty_string_ignored(self) -> None:
        """Test that empty strings are ignored."""
        rotating = RotatingLabel(self.root, capacity=3)
        rotating.set("Valid")
        rotating.set("")
        rotating.set("Another valid")

        history = rotating.get_history()
        self.assertEqual(history, ["Another valid", "Valid"])

    # Rotation direction tests
    def test_newest_first_rotation(self) -> None:
        """Test newest_first rotation direction (FIFO)."""
        rotating = RotatingLabel(self.root, capacity=3, direction="newest_first")
        rotating.set("First")
        rotating.set("Second")
        rotating.set("Third")

        history = rotating.get_history()
        self.assertEqual(history, ["Third", "Second", "First"])

    def test_oldest_first_rotation(self) -> None:
        """Test oldest_first rotation direction (LIFO)."""
        rotating = RotatingLabel(self.root, capacity=3, direction="oldest_first")
        rotating.set("First")
        rotating.set("Second")
        rotating.set("Third")

        history = rotating.get_history()
        self.assertEqual(history, ["First", "Second", "Third"])

    def test_newest_first_overflow(self) -> None:
        """Test newest_first removes oldest when capacity exceeded."""
        rotating = RotatingLabel(self.root, capacity=3, direction="newest_first")
        rotating.set("1")
        rotating.set("2")
        rotating.set("3")
        rotating.set("4")  # Should remove "1"

        history = rotating.get_history()
        self.assertEqual(history, ["4", "3", "2"])

    def test_oldest_first_overflow(self) -> None:
        """Test oldest_first removes newest when capacity exceeded."""
        rotating = RotatingLabel(self.root, capacity=3, direction="oldest_first")
        rotating.set("1")
        rotating.set("2")
        rotating.set("3")
        rotating.set("4")  # Should remove "4" (newest)

        history = rotating.get_history()
        self.assertEqual(history, ["2", "3", "4"])

    # Capacity management tests
    def test_capacity_property_getter(self) -> None:
        """Test capacity property getter."""
        rotating = RotatingLabel(self.root, capacity=7)

        self.assertEqual(rotating.capacity, 7)

    def test_capacity_property_setter(self) -> None:
        """Test capacity property setter."""
        rotating = RotatingLabel(self.root, capacity=5)
        rotating.capacity = 10

        self.assertEqual(rotating.capacity, 10)

    def test_capacity_reduction_trims_history(self) -> None:
        """Test reducing capacity trims history."""
        rotating = RotatingLabel(self.root, capacity=5, direction="newest_first")
        rotating.set("1")
        rotating.set("2")
        rotating.set("3")
        rotating.set("4")
        rotating.set("5")

        rotating.capacity = 3

        history = rotating.get_history()
        self.assertEqual(len(history), 3)
        self.assertEqual(history, ["5", "4", "3"])  # Keeps newest 3

    def test_capacity_reduction_trims_oldest_first(self) -> None:
        """Test reducing capacity with oldest_first direction."""
        rotating = RotatingLabel(self.root, capacity=5, direction="oldest_first")
        rotating.set("1")
        rotating.set("2")
        rotating.set("3")
        rotating.set("4")
        rotating.set("5")

        rotating.capacity = 3

        history = rotating.get_history()
        self.assertEqual(len(history), 3)
        self.assertEqual(history, ["3", "4", "5"])  # Keeps oldest 3

    def test_capacity_invalid_value(self) -> None:
        """Test setting invalid capacity raises error."""
        rotating = RotatingLabel(self.root, capacity=5)

        with self.assertRaises(ValueError):
            rotating.capacity = 0

        with self.assertRaises(ValueError):
            rotating.capacity = -1

    # Direction management tests
    def test_direction_property_getter(self) -> None:
        """Test direction property getter."""
        rotating = RotatingLabel(self.root, direction="oldest_first")

        self.assertEqual(rotating.direction, "oldest_first")

    def test_direction_property_setter(self) -> None:
        """Test direction property setter."""
        rotating = RotatingLabel(self.root, direction="newest_first")
        rotating.direction = "oldest_first"

        self.assertEqual(rotating.direction, "oldest_first")

    def test_direction_change_affects_future_additions(self) -> None:
        """Test changing direction affects future additions."""
        rotating = RotatingLabel(self.root, capacity=5, direction="newest_first")
        rotating.set("1")
        rotating.set("2")

        # History now: ["2", "1"]
        rotating.direction = "oldest_first"
        rotating.set("3")

        # "3" should be added at end (oldest_first)
        history = rotating.get_history()
        self.assertEqual(history, ["2", "1", "3"])

    def test_direction_change_does_not_reorder_existing(self) -> None:
        """Test direction change does not reorder existing history."""
        rotating = RotatingLabel(self.root, capacity=5, direction="newest_first")
        rotating.set("1")
        rotating.set("2")

        rotating.direction = "oldest_first"

        history = rotating.get_history()
        self.assertEqual(history, ["2", "1"])

    def test_direction_invalid_value(self) -> None:
        """Test setting invalid direction raises error."""
        rotating = RotatingLabel(self.root)

        with self.assertRaises(ValueError):
            rotating.direction = "invalid_direction"

    # StringVar tests
    def test_stringvar_initialization(self) -> None:
        """Test initialization with StringVar."""
        var = tk.StringVar()
        rotating = RotatingLabel(self.root, capacity=3, textvariable=var)

        self.assertIsNotNone(rotating)

    def test_stringvar_automatic_update(self) -> None:
        """Test StringVar automatically updates history."""
        var = tk.StringVar()
        rotating = RotatingLabel(self.root, capacity=3, textvariable=var)

        var.set("Message 1")
        self.root.update()  # Process pending events

        history = rotating.get_history()
        self.assertIn("Message 1", history)

    def test_stringvar_multiple_updates(self) -> None:
        """Test multiple StringVar updates."""
        var = tk.StringVar()
        rotating = RotatingLabel(self.root, capacity=3, textvariable=var)

        var.set("First")
        self.root.update()
        var.set("Second")
        self.root.update()
        var.set("Third")
        self.root.update()

        history = rotating.get_history()
        self.assertEqual(len(history), 3)

    def test_stringvar_empty_string_ignored(self) -> None:
        """Test empty StringVar values are ignored."""
        var = tk.StringVar()
        rotating = RotatingLabel(self.root, capacity=3, textvariable=var)

        var.set("")
        self.root.update()

        self.assertEqual(rotating.get_history(), [])

    def test_set_with_stringvar_argument(self) -> None:
        """Test calling set() with StringVar argument."""
        var = tk.StringVar(value="Test message")
        rotating = RotatingLabel(self.root, capacity=3)

        rotating.set(var)

        history = rotating.get_history()
        self.assertIn("Test message", history)

    # Display tests
    def test_display_empty_history(self) -> None:
        """Test display text is empty when history is empty."""
        rotating = RotatingLabel(self.root, capacity=3)

        text = rotating.get_current_text()
        self.assertEqual(text, "")

    def test_display_update_single_string(self) -> None:
        """Test display updates with single string."""
        rotating = RotatingLabel(self.root, capacity=3)
        rotating.set("Display test")

        text = rotating.get_current_text()
        self.assertEqual(text, "Display test")

    def test_display_update_multiple_strings(self) -> None:
        """Test display updates with multiple strings."""
        rotating = RotatingLabel(self.root, capacity=3, direction="newest_first")
        rotating.set("Line 1")
        rotating.set("Line 2")
        rotating.set("Line 3")

        text = rotating.get_current_text()
        expected = "Line 3\nLine 2\nLine 1"
        self.assertEqual(text, expected)

    def test_label_property_access(self) -> None:
        """Test accessing internal label widget."""
        rotating = RotatingLabel(self.root)

        label = rotating.label
        self.assertIsInstance(label, tk.Label)

    def test_label_configuration(self) -> None:
        """Test configuring internal label widget."""
        rotating = RotatingLabel(self.root)
        rotating.set("Test")

        rotating.label.config(fg="blue", font=("Arial", 12))

        # Verify configuration applied
        self.assertEqual(rotating.label.cget("fg"), "blue")

    # History management tests
    def test_get_history_returns_copy(self) -> None:
        """Test get_history returns a copy, not reference."""
        rotating = RotatingLabel(self.root, capacity=3)
        rotating.set("Test")

        history1 = rotating.get_history()
        history2 = rotating.get_history()

        self.assertIsNot(history1, history2)
        self.assertEqual(history1, history2)

    def test_clear_history(self) -> None:
        """Test clearing history."""
        rotating = RotatingLabel(self.root, capacity=3)
        rotating.set("1")
        rotating.set("2")
        rotating.set("3")

        rotating.clear()

        history = rotating.get_history()
        self.assertEqual(history, [])
        self.assertEqual(rotating.get_current_text(), "")

    def test_clear_empty_history(self) -> None:
        """Test clearing already empty history."""
        rotating = RotatingLabel(self.root, capacity=3)

        rotating.clear()

        history = rotating.get_history()
        self.assertEqual(history, [])

    # Integration tests
    def test_multiple_instances_independent(self) -> None:
        """Test multiple RotatingLabel instances are independent."""
        rotating1 = RotatingLabel(self.root, capacity=2)
        rotating2 = RotatingLabel(self.root, capacity=3)

        rotating1.set("R1-1")
        rotating1.set("R1-2")

        rotating2.set("R2-1")

        self.assertEqual(rotating1.get_history(), ["R1-2", "R1-1"])
        self.assertEqual(rotating2.get_history(), ["R2-1"])

    def test_unicode_strings(self) -> None:
        """Test handling Unicode strings."""
        rotating = RotatingLabel(self.root, capacity=3)

        unicode_strings = ["Привет", "世界", "مرحبا"]
        for s in unicode_strings:
            rotating.set(s)

        history = rotating.get_history()
        self.assertEqual(len(history), 3)
        self.assertIn("Привет", history)

    def test_special_characters(self) -> None:
        """Test handling special characters."""
        rotating = RotatingLabel(self.root, capacity=3)

        special_strings = ["Line\nbreak", "Tab\there", 'Quote"test']
        for s in special_strings:
            rotating.set(s)

        history = rotating.get_history()
        self.assertEqual(len(history), 3)

    def test_long_strings(self) -> None:
        """Test handling very long strings."""
        rotating = RotatingLabel(self.root, capacity=2)

        long_string = "A" * 1000
        rotating.set(long_string)

        history = rotating.get_history()
        self.assertEqual(len(history[0]), 1000)

    def test_capacity_increase_preserves_history(self) -> None:
        """Test increasing capacity preserves all history."""
        rotating = RotatingLabel(self.root, capacity=3)
        rotating.set("1")
        rotating.set("2")
        rotating.set("3")

        rotating.capacity = 10

        history = rotating.get_history()
        self.assertEqual(len(history), 3)
        self.assertEqual(history, ["3", "2", "1"])

    def test_direction_constants(self) -> None:
        """Test Direction class constants."""
        self.assertEqual(RotatingLabel.Direction.NEWEST_FIRST, "newest_first")
        self.assertEqual(RotatingLabel.Direction.OLDEST_FIRST, "oldest_first")


if __name__ == "__main__":
    unittest.main()
