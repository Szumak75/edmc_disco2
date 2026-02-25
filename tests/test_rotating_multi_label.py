# -*- coding: utf-8 -*-
"""
test_rotating_multi_label.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-02-25

Purpose: Unit tests for RotatingMultiLabel widget from disco2.widgets module.
"""

import sys
import unittest
import tkinter as tk
from tkinter import font as tkfont
from unittest.mock import MagicMock

# Mock EDMC modules before importing disco2.widgets
sys.modules["myNotebook"] = MagicMock()
sys.modules["theme"] = MagicMock()

from disco2.widgets import RotatingMultiLabel  # noqa: E402


class TestRotatingMultiLabel(unittest.TestCase):
    """Test suite for RotatingMultiLabel widget."""

    root: tk.Tk = None  # type: ignore

    def setUp(self) -> None:
        """Set up test fixtures before each test method."""
        try:
            self.root = tk.Tk()
            self.root.withdraw()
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
        """Test RotatingMultiLabel initialization with defaults."""
        rotating = RotatingMultiLabel(self.root)

        self.assertIsInstance(rotating, RotatingMultiLabel)
        self.assertEqual(rotating.capacity, 5)
        self.assertEqual(rotating.direction, "newest_first")

    def test_initialization_custom(self) -> None:
        """Test initialization with custom capacity and direction."""
        rotating = RotatingMultiLabel(self.root, capacity=10, direction="oldest_first")

        self.assertEqual(rotating.capacity, 10)
        self.assertEqual(rotating.direction, "oldest_first")

    def test_initialization_invalid_capacity(self) -> None:
        """Test initialization with invalid capacity raises error."""
        with self.assertRaises(ValueError):
            RotatingMultiLabel(self.root, capacity=0)

    def test_initialization_invalid_direction(self) -> None:
        """Test initialization with invalid direction raises error."""
        with self.assertRaises(ValueError):
            RotatingMultiLabel(self.root, direction="invalid")

    # History and rendering tests
    def test_set_single_string_creates_label(self) -> None:
        """Test set() creates a label for a single entry."""
        rotating = RotatingMultiLabel(self.root, capacity=3)
        rotating.set("First")

        children = rotating.winfo_children()
        self.assertEqual(len(children), 1)
        self.assertEqual(children[0].cget("text"), "First")

    def test_set_multiple_strings_order_newest_first(self) -> None:
        """Test newest_first order and label text sequence."""
        rotating = RotatingMultiLabel(self.root, capacity=3, direction="newest_first")
        rotating.set("One")
        rotating.set("Two")
        rotating.set("Three")

        history = rotating.get_history()
        self.assertEqual(history, ["Three", "Two", "One"])

        texts = [child.cget("text") for child in rotating.winfo_children()]
        self.assertEqual(texts, ["Three", "Two", "One"])

    def test_set_multiple_strings_order_oldest_first(self) -> None:
        """Test oldest_first order and label text sequence."""
        rotating = RotatingMultiLabel(self.root, capacity=3, direction="oldest_first")
        rotating.set("One")
        rotating.set("Two")
        rotating.set("Three")

        history = rotating.get_history()
        self.assertEqual(history, ["One", "Two", "Three"])

        texts = [child.cget("text") for child in rotating.winfo_children()]
        self.assertEqual(texts, ["One", "Two", "Three"])

    def test_set_empty_string_ignored(self) -> None:
        """Test that empty strings are ignored."""
        rotating = RotatingMultiLabel(self.root, capacity=3)
        rotating.set("")
        rotating.set("Valid")

        self.assertEqual(rotating.get_history(), ["Valid"])
        self.assertEqual(len(rotating.winfo_children()), 1)

    def test_set_with_stringvar_argument(self) -> None:
        """Test calling set() with StringVar argument."""
        var = tk.StringVar(value="Test message")
        rotating = RotatingMultiLabel(self.root, capacity=3)

        rotating.set(var)

        history = rotating.get_history()
        self.assertIn("Test message", history)

    def test_capacity_trim_history(self) -> None:
        """Test history and labels are trimmed when capacity exceeded."""
        rotating = RotatingMultiLabel(self.root, capacity=2, direction="newest_first")
        rotating.set("1")
        rotating.set("2")
        rotating.set("3")

        history = rotating.get_history()
        self.assertEqual(history, ["3", "2"])
        self.assertEqual(len(rotating.winfo_children()), 2)

    def test_clear_history_and_labels(self) -> None:
        """Test clear() removes history and label widgets."""
        rotating = RotatingMultiLabel(self.root, capacity=3)
        rotating.set("1")
        rotating.set("2")

        rotating.clear()

        self.assertEqual(rotating.get_history(), [])
        self.assertEqual(len(rotating.winfo_children()), 0)

    def test_direction_change_affects_future_additions(self) -> None:
        """Test direction change affects only future additions."""
        rotating = RotatingMultiLabel(self.root, capacity=5, direction="newest_first")
        rotating.set("1")
        rotating.set("2")

        rotating.direction = "oldest_first"
        rotating.set("3")

        self.assertEqual(rotating.get_history(), ["2", "1", "3"])

    def test_set_with_style_applies_per_row(self) -> None:
        """Test per-row style options apply to the created label."""
        rotating = RotatingMultiLabel(self.root, capacity=3)
        font = tkfont.Font(family="Arial", size=10, weight="bold")

        rotating.set("Styled", font=font, foreground="red", background="black")

        label = rotating.winfo_children()[0]
        self.assertEqual(label.cget("fg"), "red")
        self.assertEqual(label.cget("bg"), "black")
        self.assertEqual(label.cget("font"), str(font))

    # Property validation tests
    def test_capacity_setter_invalid_value(self) -> None:
        """Test capacity setter rejects invalid values."""
        rotating = RotatingMultiLabel(self.root, capacity=3)

        with self.assertRaises(ValueError):
            rotating.capacity = 0

    def test_direction_setter_invalid_value(self) -> None:
        """Test direction setter rejects invalid values."""
        rotating = RotatingMultiLabel(self.root)

        with self.assertRaises(ValueError):
            rotating.direction = "invalid"


if __name__ == "__main__":
    unittest.main()


# #[EOF]#######################################################################
