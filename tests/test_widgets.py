# -*- coding: utf-8 -*-
"""
test_widgets.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2024-11-24

Purpose: Unit tests for disco2.widgets module.
"""

import sys
import unittest
import tkinter as tk
from typing import Optional
from unittest.mock import MagicMock

# Mock EDMC modules before importing disco2.widgets
sys.modules["myNotebook"] = MagicMock()
sys.modules["theme"] = MagicMock()

from disco2.widgets import LabeledEntry, LabeledLabel, NotesDisplay


class TestLabeledEntry(unittest.TestCase):
    """Test suite for LabeledEntry widget."""

    root: tk.Tk = None  # type: ignore

    def setUp(self) -> None:
        """Set up test fixtures before each test method."""
        try:
            self.root = tk.Tk()
            self.root.withdraw()  # Hide the root window
        except tk.TclError:
            self.root = None  # type: ignore
            # Skip tests if no display is available
            self.skipTest("No display available for Tkinter tests")

    def tearDown(self) -> None:
        """Clean up after each test method."""
        if self.root:
            try:
                self.root.destroy()
            except tk.TclError:
                pass
            finally:
                self.root = None  # type: ignore

    def test_initialization(self) -> None:
        """Test LabeledEntry widget initialization."""
        widget = LabeledEntry(self.root, label_text="Test Label", entry_width=30)

        # Verify widget is created
        self.assertIsNotNone(widget)
        self.assertIsInstance(widget, tk.Frame)

    def test_label_property(self) -> None:
        """Test label property returns tk.Label widget."""
        widget = LabeledEntry(self.root, label_text="Username:")

        # Verify label property
        self.assertIsNotNone(widget.label)
        self.assertIsInstance(widget.label, tk.Label)
        self.assertEqual(widget.label["text"], "Username:")

    def test_entry_property(self) -> None:
        """Test entry property returns tk.Entry widget."""
        widget = LabeledEntry(self.root, label_text="Password:", entry_width=25)

        # Verify entry property
        self.assertIsNotNone(widget.entry)
        self.assertIsInstance(widget.entry, tk.Entry)
        self.assertEqual(widget.entry["width"], 25)

    def test_get_method_empty(self) -> None:
        """Test get() method returns empty string on empty entry."""
        widget = LabeledEntry(self.root, label_text="Input:")

        # Entry should be empty initially
        result = widget.get()
        self.assertEqual(result, "")
        self.assertIsInstance(result, str)

    def test_set_method(self) -> None:
        """Test set() method sets entry text correctly."""
        widget = LabeledEntry(self.root, label_text="Name:")

        # Set text
        test_text = "John Doe"
        widget.set(test_text)

        # Verify text is set
        self.assertEqual(widget.get(), test_text)

    def test_set_and_get_roundtrip(self) -> None:
        """Test set() and get() methods work together correctly."""
        widget = LabeledEntry(self.root, label_text="Email:")

        # Test multiple set/get cycles
        test_values = [
            "user@example.com",
            "another@test.org",
            "",
            "third@domain.net",
        ]

        for value in test_values:
            widget.set(value)
            self.assertEqual(widget.get(), value)

    def test_set_overwrites_existing_text(self) -> None:
        """Test set() overwrites existing entry text."""
        widget = LabeledEntry(self.root, label_text="City:")

        # Set initial text
        widget.set("New York")
        self.assertEqual(widget.get(), "New York")

        # Overwrite with new text
        widget.set("Los Angeles")
        self.assertEqual(widget.get(), "Los Angeles")

    def test_read_only_entry(self) -> None:
        """Test read-only entry mode and programmatic updates."""
        widget = LabeledEntry(
            self.root,
            label_text="Status:",
            read_only=True,
            label_width=12,
            entry_fill=True,
        )

        self.assertEqual(str(widget.entry.cget("state")), "readonly")
        widget.set("Online")
        self.assertEqual(widget.get(), "Online")
        self.assertEqual(str(widget.entry.cget("state")), "readonly")

        widget.set_read_only(False)
        self.assertEqual(str(widget.entry.cget("state")), "normal")

    def test_entry_width_parameter(self) -> None:
        """Test entry_width parameter sets entry widget width."""
        # Test default width
        widget1 = LabeledEntry(self.root, label_text="Default:")
        self.assertEqual(widget1.entry["width"], 20)

        # Test custom width
        widget2 = LabeledEntry(self.root, label_text="Custom:", entry_width=50)
        self.assertEqual(widget2.entry["width"], 50)

    def test_multiple_instances_independent(self) -> None:
        """Test multiple LabeledEntry instances are independent."""
        widget1 = LabeledEntry(self.root, label_text="Widget 1:")
        widget2 = LabeledEntry(self.root, label_text="Widget 2:")

        # Set different values
        widget1.set("Value 1")
        widget2.set("Value 2")

        # Verify independence
        self.assertEqual(widget1.get(), "Value 1")
        self.assertEqual(widget2.get(), "Value 2")

        # Verify labels are different
        self.assertEqual(widget1.label["text"], "Widget 1:")
        self.assertEqual(widget2.label["text"], "Widget 2:")

    def test_bdata_storage(self) -> None:
        """Test BData properly stores widget references."""
        widget = LabeledEntry(self.root, label_text="Test:")

        # Verify widgets are stored in BData
        # Access via property should return same instance
        label1 = widget.label
        label2 = widget.label
        self.assertIs(label1, label2)

        entry1 = widget.entry
        entry2 = widget.entry
        self.assertIs(entry1, entry2)

    def test_widget_hierarchy(self) -> None:
        """Test widget parent-child hierarchy is correct."""
        widget = LabeledEntry(self.root, label_text="Parent Test:")

        # Verify widget is child of root
        self.assertEqual(widget.master, self.root)

        # Verify label and entry are children of widget
        self.assertEqual(widget.label.master, widget)
        self.assertEqual(widget.entry.master, widget)

    def test_special_characters_in_text(self) -> None:
        """Test set()/get() handles special characters correctly."""
        widget = LabeledEntry(self.root, label_text="Special:")

        # Test special characters
        special_texts = [
            "Hello, World!",
            "Test@#$%^&*()",
            "Unicode: ąćęłńóśźż",
            "Newline\nTab\tTest",
            'Quote\'s and "Quotes"',
        ]

        for text in special_texts:
            widget.set(text)
            self.assertEqual(widget.get(), text)

    def test_empty_label_text(self) -> None:
        """Test widget creation with empty label text."""
        widget = LabeledEntry(self.root, label_text="")

        self.assertIsNotNone(widget.label)
        self.assertEqual(widget.label["text"], "")

    def test_frame_kwargs_passed_through(self) -> None:
        """Test additional kwargs are passed to tk.Frame."""
        widget = LabeledEntry(
            self.root, label_text="Test:", entry_width=20, relief=tk.RAISED, bd=2
        )

        # Verify Frame attributes
        self.assertEqual(widget["relief"], tk.RAISED)
        self.assertEqual(widget["bd"], 2)


class TestLabeledLabel(unittest.TestCase):
    """Test suite for LabeledLabel widget."""

    root: tk.Tk = None  # type: ignore

    def setUp(self) -> None:
        """Set up test fixtures with a hidden Tk root."""
        try:
            self.root = tk.Tk()
            self.root.withdraw()
        except tk.TclError:
            self.root = None  # type: ignore
            self.skipTest("No display available for Tkinter tests")

    def tearDown(self) -> None:
        """Clean up the Tk root."""
        if self.root:
            try:
                self.root.destroy()
            except tk.TclError:
                pass
            finally:
                self.root = None  # type: ignore

    def test_initialization_and_properties(self) -> None:
        """Test labels and initial value are created."""
        widget = LabeledLabel(
            self.root,
            label_text="Status:",
            value_text="Online",
            label_width=12,
            value_width=20,
        )

        self.assertIsInstance(widget, tk.Frame)
        self.assertEqual(widget.label["text"], "Status:")
        self.assertEqual(widget.value_label["text"], "Online")
        self.assertEqual(str(widget.label["width"]), "12")
        self.assertEqual(str(widget.value_label["width"]), "20")

    def test_set_and_get_roundtrip(self) -> None:
        """Test value updates and retrieval."""
        widget = LabeledLabel(self.root, label_text="Name:")

        widget.set("Silesia")
        self.assertEqual(widget.get(), "Silesia")
        widget.set("ZX-1")
        self.assertEqual(widget.get(), "ZX-1")

    def test_widget_hierarchy_and_independence(self) -> None:
        """Test widget hierarchy and independent instances."""
        first = LabeledLabel(self.root, label_text="First:", value_text="A")
        second = LabeledLabel(self.root, label_text="Second:", value_text="B")

        self.assertEqual(first.label.master, first)
        self.assertEqual(first.value_label.master, first)
        first.set("Changed")
        self.assertEqual(first.get(), "Changed")
        self.assertEqual(second.get(), "B")

    def test_frame_kwargs_passed_through(self) -> None:
        """Test additional Frame options are passed through."""
        widget = LabeledLabel(
            self.root,
            label_text="Test:",
            value_text="Value",
            relief=tk.RAISED,
            bd=2,
        )

        self.assertEqual(widget["relief"], tk.RAISED)
        self.assertEqual(widget["bd"], 2)


class TestNotesDisplay(unittest.TestCase):
    """Test suite for NotesDisplay widget."""

    root: tk.Tk = None  # type: ignore

    def setUp(self) -> None:
        """Set up a hidden Tk root."""
        try:
            self.root = tk.Tk()
            self.root.withdraw()
        except tk.TclError:
            self.root = None  # type: ignore
            self.skipTest("No display available for Tkinter tests")

    def tearDown(self) -> None:
        """Clean up the Tk root."""
        if self.root:
            try:
                self.root.destroy()
            except tk.TclError:
                pass
            finally:
                self.root = None  # type: ignore

    def test_markdown_formatting_preserves_source_text(self) -> None:
        """Render basic Markdown styles and preserve the original note."""
        self.root.geometry("480x260")
        self.root.deiconify()
        parent = tk.Frame(self.root, background="#d8e0e8")
        parent.pack(fill=tk.BOTH, expand=True)
        source = (
            "# Heading\n\n"
            "**bold** and *italic* with `inline code`\n"
            "- bullet\n"
            "2. numbered\n"
            "```python\nprint('code block')\n```"
        )
        note = NotesDisplay(parent, text=source)
        note.pack(fill=tk.X)
        self.root.update()

        text_widget = note._NotesDisplay__text_widget
        rendered = text_widget.get("1.0", "end-1c")
        self.assertEqual(note.get(), source)
        self.assertIn("Heading", rendered)
        self.assertIn("\u2022 bullet", rendered)
        self.assertIn("2. numbered", rendered)
        self.assertIn("print('code block')", rendered)
        self.assertNotIn("**bold**", rendered)
        self.assertNotIn("```", rendered)

        for value, expected_tag in (
            ("Heading", "heading1"),
            ("bold", "bold"),
            ("italic", "italic"),
            ("inline code", "inline_code"),
            ("print('code block')", "code_block"),
        ):
            index = text_widget.search(value, "1.0", stopindex=tk.END)
            self.assertTrue(index)
            self.assertIn(expected_tag, text_widget.tag_names(index))

    def test_heading_height_keeps_following_list_visible(self) -> None:
        """Keep list text visible after a larger Markdown heading."""
        self.root.geometry("480x160")
        self.root.deiconify()
        parent = tk.Frame(self.root, background="#d8e0e8")
        parent.pack(fill=tk.BOTH, expand=True)
        note = NotesDisplay(
            parent,
            text="# Orbital\n- Worlidge Terminal",
        )
        note.pack(fill=tk.X)
        self.root.update()

        text_widget = note._NotesDisplay__text_widget
        line_info = text_widget.dlineinfo("2.0")
        self.assertIsNotNone(line_info)
        assert line_info is not None
        default_line_height: int = int(
            text_widget.tk.call("font", "metrics", "TkDefaultFont", "-linespace")
        )
        self.assertGreaterEqual(line_info[3], default_line_height)
        self.assertIn("\u2022 Worlidge Terminal", text_widget.get("1.0", "end-1c"))

    def test_multiline_text_is_read_only_and_left_aligned(self) -> None:
        """Test note text, wrapping, and read-only presentation."""
        self.root.geometry("480x260")
        self.root.deiconify()
        parent = tk.Frame(self.root, background="#d8e0e8")
        parent.pack(fill=tk.BOTH, expand=True)
        note = NotesDisplay(parent, text="First line\nSecond line\nThird line")
        note.pack(fill=tk.X, padx=5, pady=3)
        self.root.update()

        text_widget = note._NotesDisplay__text_widget
        self.assertEqual(note.get(), "First line\nSecond line\nThird line")
        self.assertEqual(str(text_widget.cget("state")), "disabled")
        self.assertEqual(str(text_widget.cget("wrap")), "word")
        self.assertEqual(
            text_widget.tag_cget("left", "justify"),
            tk.LEFT,
        )
        self.assertEqual(note.cget("background"), parent.cget("background"))
        self.assertEqual(text_widget.cget("background"), parent.cget("background"))
        self.assertGreaterEqual(int(text_widget.cget("height")), 3)

        note.set("wrapped content " * 120)
        self.root.update()
        self.assertGreater(int(text_widget.cget("height")), 3)


if __name__ == "__main__":
    unittest.main()


# #[EOF]#######################################################################
