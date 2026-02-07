# -*- coding: utf-8 -*-
"""
test_tabbed_form.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2024-11-24

Purpose: Unit tests for TabbedForm widget from disco2.widgets module.
"""

import sys
import unittest
import tkinter as tk
from typing import Optional
from unittest.mock import MagicMock

# Mock EDMC modules before importing disco2.widgets
sys.modules["myNotebook"] = MagicMock()
sys.modules["theme"] = MagicMock()

from disco2.widgets import TabbedForm


class TestTabbedForm(unittest.TestCase):
    """Test suite for TabbedForm widget."""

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

    def test_initialization(self) -> None:
        """Test TabbedForm initialization."""
        tabbed = TabbedForm(self.root)

        # Check widget is created
        self.assertIsNotNone(tabbed)
        self.assertIsInstance(tabbed, TabbedForm)

        # Check initial tab count is zero
        self.assertEqual(tabbed.get_tab_count(), 0)

    def test_add_single_tab(self) -> None:
        """Test adding a single tab."""
        tabbed = TabbedForm(self.root)

        idx, frame = tabbed.add_tab("First Tab")

        # Check index
        self.assertEqual(idx, 0)

        # Check frame is created
        self.assertIsNotNone(frame)
        self.assertIsInstance(frame, tk.Frame)

        # Check tab count
        self.assertEqual(tabbed.get_tab_count(), 1)

    def test_add_multiple_tabs(self) -> None:
        """Test adding multiple tabs."""
        tabbed = TabbedForm(self.root)

        idx1, frame1 = tabbed.add_tab("Tab 1")
        idx2, frame2 = tabbed.add_tab("Tab 2")
        idx3, frame3 = tabbed.add_tab("Tab 3")

        # Check indices
        self.assertEqual(idx1, 0)
        self.assertEqual(idx2, 1)
        self.assertEqual(idx3, 2)

        # Check frames are different
        self.assertIsNot(frame1, frame2)
        self.assertIsNot(frame2, frame3)

        # Check tab count
        self.assertEqual(tabbed.get_tab_count(), 3)

    def test_get_tab_frame_valid_index(self) -> None:
        """Test retrieving tab frame by valid index."""
        tabbed = TabbedForm(self.root)

        idx1, frame1 = tabbed.add_tab("Tab 1")
        idx2, frame2 = tabbed.add_tab("Tab 2")

        # Retrieve frames
        retrieved1 = tabbed.get_tab_frame(idx1)
        retrieved2 = tabbed.get_tab_frame(idx2)

        # Check frames match
        self.assertIs(retrieved1, frame1)
        self.assertIs(retrieved2, frame2)

    def test_get_tab_frame_invalid_index_negative(self) -> None:
        """Test retrieving tab frame with negative index raises error."""
        tabbed = TabbedForm(self.root)
        tabbed.add_tab("Tab 1")

        with self.assertRaises(IndexError):
            tabbed.get_tab_frame(-1)

    def test_get_tab_frame_invalid_index_too_large(self) -> None:
        """Test retrieving tab frame with out-of-range index raises error."""
        tabbed = TabbedForm(self.root)
        tabbed.add_tab("Tab 1")

        with self.assertRaises(IndexError):
            tabbed.get_tab_frame(5)

    def test_get_tab_titles_empty(self) -> None:
        """Test getting tab titles when no tabs exist."""
        tabbed = TabbedForm(self.root)

        titles = tabbed.get_tab_titles()

        self.assertEqual(titles, [])
        self.assertIsInstance(titles, list)

    def test_get_tab_titles_single(self) -> None:
        """Test getting tab titles with single tab."""
        tabbed = TabbedForm(self.root)
        tabbed.add_tab("Personal Info")

        titles = tabbed.get_tab_titles()

        self.assertEqual(titles, ["Personal Info"])

    def test_get_tab_titles_multiple(self) -> None:
        """Test getting tab titles with multiple tabs."""
        tabbed = TabbedForm(self.root)
        tabbed.add_tab("Personal Info")
        tabbed.add_tab("Settings")
        tabbed.add_tab("Advanced")

        titles = tabbed.get_tab_titles()

        self.assertEqual(titles, ["Personal Info", "Settings", "Advanced"])
        self.assertEqual(len(titles), 3)

    def test_tab_content_isolation(self) -> None:
        """Test that tab contents are isolated from each other."""
        tabbed = TabbedForm(self.root)

        idx1, frame1 = tabbed.add_tab("Tab 1")
        idx2, frame2 = tabbed.add_tab("Tab 2")

        # Add widgets to each tab
        label1 = tk.Label(frame1, text="Label in Tab 1")
        label1.pack()

        label2 = tk.Label(frame2, text="Label in Tab 2")
        label2.pack()

        # Check labels have different parents
        self.assertIs(label1.master, frame1)
        self.assertIs(label2.master, frame2)

    def test_tab_title_special_characters(self) -> None:
        """Test tab titles with special characters."""
        tabbed = TabbedForm(self.root)

        special_titles = [
            "Tab with spaces",
            "Tab_with_underscores",
            "Tab-with-dashes",
            "Tab (with parentheses)",
            "Tab: with colon",
        ]

        for title in special_titles:
            tabbed.add_tab(title)

        titles = tabbed.get_tab_titles()
        self.assertEqual(titles, special_titles)

    def test_tab_title_unicode(self) -> None:
        """Test tab titles with Unicode characters."""
        tabbed = TabbedForm(self.root)

        unicode_titles = ["Настройки", "设置", "Paramètres", "日本語"]

        for title in unicode_titles:
            tabbed.add_tab(title)

        titles = tabbed.get_tab_titles()
        self.assertEqual(titles, unicode_titles)

    def test_tab_frame_widget_operations(self) -> None:
        """Test adding and interacting with widgets in tab frames."""
        tabbed = TabbedForm(self.root)
        idx, frame = tabbed.add_tab("Form Tab")

        # Add various widgets
        label = tk.Label(frame, text="Name:")
        label.pack()

        entry = tk.Entry(frame)
        entry.pack()

        entry.insert(0, "Test Value")

        # Verify widgets work
        self.assertEqual(entry.get(), "Test Value")

    def test_multiple_tabbedforms_independent(self) -> None:
        """Test that multiple TabbedForm instances are independent."""
        tabbed1 = TabbedForm(self.root)
        tabbed2 = TabbedForm(self.root)

        tabbed1.add_tab("Tab 1A")
        tabbed1.add_tab("Tab 1B")

        tabbed2.add_tab("Tab 2A")

        # Check independence
        self.assertEqual(tabbed1.get_tab_count(), 2)
        self.assertEqual(tabbed2.get_tab_count(), 1)

        self.assertEqual(tabbed1.get_tab_titles(), ["Tab 1A", "Tab 1B"])
        self.assertEqual(tabbed2.get_tab_titles(), ["Tab 2A"])

    def test_empty_tab_title(self) -> None:
        """Test adding tab with empty title."""
        tabbed = TabbedForm(self.root)
        idx, frame = tabbed.add_tab("")

        # Should work, tab with empty title
        self.assertEqual(tabbed.get_tab_count(), 1)
        self.assertEqual(tabbed.get_tab_titles(), [""])

    def test_bdata_storage_integrity(self) -> None:
        """Test that BData storage maintains integrity."""
        tabbed = TabbedForm(self.root)

        # Add tabs
        idx1, frame1 = tabbed.add_tab("Tab 1")
        idx2, frame2 = tabbed.add_tab("Tab 2")

        # Verify storage through get_tab_frame
        retrieved1 = tabbed.get_tab_frame(0)
        retrieved2 = tabbed.get_tab_frame(1)

        # Check references are preserved
        self.assertIs(retrieved1, frame1)
        self.assertIs(retrieved2, frame2)

    # Tests for Tab Selection API
    def test_select_tab_valid_index(self) -> None:
        """Test selecting a tab by valid index."""
        tabbed = TabbedForm(self.root)
        idx1, _ = tabbed.add_tab("Tab 1")
        idx2, _ = tabbed.add_tab("Tab 2")
        idx3, _ = tabbed.add_tab("Tab 3")

        tabbed.select_tab(idx2)

        self.assertEqual(tabbed.get_selected_tab_index(), idx2)

    def test_select_tab_invalid_index(self) -> None:
        """Test selecting tab with invalid index raises error."""
        tabbed = TabbedForm(self.root)
        tabbed.add_tab("Tab 1")

        with self.assertRaises(IndexError):
            tabbed.select_tab(5)

    def test_get_selected_tab_index_no_tabs(self) -> None:
        """Test getting selected tab index when no tabs exist."""
        tabbed = TabbedForm(self.root)

        # Should return -1 when no tabs
        index = tabbed.get_selected_tab_index()
        self.assertEqual(index, -1)

    def test_get_selected_tab_index_after_add(self) -> None:
        """Test getting selected tab index after adding tabs."""
        tabbed = TabbedForm(self.root)
        idx1, _ = tabbed.add_tab("Tab 1")

        # First tab should be selected automatically
        index = tabbed.get_selected_tab_index()
        self.assertEqual(index, idx1)

    # Tests for Tab State Management
    def test_set_tab_state_disabled(self) -> None:
        """Test disabling a tab."""
        tabbed = TabbedForm(self.root)
        idx, _ = tabbed.add_tab("Settings")

        tabbed.set_tab_state(idx, "disabled")

        self.assertFalse(tabbed.is_tab_enabled(idx))

    def test_set_tab_state_normal(self) -> None:
        """Test setting tab to normal state."""
        tabbed = TabbedForm(self.root)
        idx, _ = tabbed.add_tab("Settings")

        tabbed.set_tab_state(idx, "disabled")
        tabbed.set_tab_state(idx, "normal")

        self.assertTrue(tabbed.is_tab_enabled(idx))

    def test_set_tab_state_invalid_state(self) -> None:
        """Test setting invalid tab state raises error."""
        tabbed = TabbedForm(self.root)
        idx, _ = tabbed.add_tab("Settings")

        with self.assertRaises(ValueError):
            tabbed.set_tab_state(idx, "invalid")

    def test_is_tab_enabled_default(self) -> None:
        """Test that tabs are enabled by default."""
        tabbed = TabbedForm(self.root)
        idx, _ = tabbed.add_tab("Tab 1")

        self.assertTrue(tabbed.is_tab_enabled(idx))

    # Tests for Tab Title Updates
    def test_set_tab_title(self) -> None:
        """Test updating a tab title."""
        tabbed = TabbedForm(self.root)
        idx, _ = tabbed.add_tab("Original Title")

        tabbed.set_tab_title(idx, "New Title")

        self.assertEqual(tabbed.get_tab_title(idx), "New Title")

    def test_get_tab_title(self) -> None:
        """Test getting a specific tab title."""
        tabbed = TabbedForm(self.root)
        idx, _ = tabbed.add_tab("Test Title")

        title = tabbed.get_tab_title(idx)

        self.assertEqual(title, "Test Title")

    def test_set_tab_title_invalid_index(self) -> None:
        """Test setting title with invalid index raises error."""
        tabbed = TabbedForm(self.root)
        tabbed.add_tab("Tab 1")

        with self.assertRaises(IndexError):
            tabbed.set_tab_title(10, "New Title")

    # Tests for Tab Removal API
    def test_remove_tab_valid_index(self) -> None:
        """Test removing a tab by valid index."""
        tabbed = TabbedForm(self.root)
        tabbed.add_tab("Tab 1")
        tabbed.add_tab("Tab 2")
        tabbed.add_tab("Tab 3")

        tabbed.remove_tab(1)

        self.assertEqual(tabbed.get_tab_count(), 2)
        self.assertEqual(tabbed.get_tab_titles(), ["Tab 1", "Tab 3"])

    def test_remove_tab_first(self) -> None:
        """Test removing first tab."""
        tabbed = TabbedForm(self.root)
        tabbed.add_tab("First")
        tabbed.add_tab("Second")

        tabbed.remove_tab(0)

        self.assertEqual(tabbed.get_tab_count(), 1)
        self.assertEqual(tabbed.get_tab_titles(), ["Second"])

    def test_remove_tab_last(self) -> None:
        """Test removing last tab."""
        tabbed = TabbedForm(self.root)
        tabbed.add_tab("First")
        tabbed.add_tab("Last")

        tabbed.remove_tab(1)

        self.assertEqual(tabbed.get_tab_count(), 1)
        self.assertEqual(tabbed.get_tab_titles(), ["First"])

    def test_remove_tab_invalid_index(self) -> None:
        """Test removing tab with invalid index raises error."""
        tabbed = TabbedForm(self.root)
        tabbed.add_tab("Tab 1")

        with self.assertRaises(IndexError):
            tabbed.remove_tab(5)

    # Tests for Tab Change Callbacks
    def test_on_tab_change_callback_fired(self) -> None:
        """Test tab change callback is invoked."""
        tabbed = TabbedForm(self.root)
        tabbed.add_tab("Tab 1")
        tabbed.add_tab("Tab 2")

        callback_fired = []

        def callback(index: int) -> None:
            callback_fired.append(index)

        tabbed.on_tab_change(callback)
        tabbed.select_tab(1)

        # Wait for event processing
        self.root.update()

        self.assertIn(1, callback_fired)

    def test_on_tab_change_multiple_callbacks(self) -> None:
        """Test multiple callbacks are invoked."""
        tabbed = TabbedForm(self.root)
        tabbed.add_tab("Tab 1")
        tabbed.add_tab("Tab 2")

        callback1_fired = []
        callback2_fired = []

        def callback1(index: int) -> None:
            callback1_fired.append(index)

        def callback2(index: int) -> None:
            callback2_fired.append(index)

        tabbed.on_tab_change(callback1)
        tabbed.on_tab_change(callback2)
        tabbed.select_tab(1)

        # Wait for event processing
        self.root.update()

        self.assertIn(1, callback1_fired)
        self.assertIn(1, callback2_fired)

    # Tests for Tab Metadata Storage
    def test_add_tab_with_metadata(self) -> None:
        """Test adding tab with metadata."""
        tabbed = TabbedForm(self.root)
        metadata = {"validated": True, "endpoint": "/api/users"}

        idx, _ = tabbed.add_tab("Tab 1", metadata=metadata)

        retrieved = tabbed.get_tab_metadata(idx)
        self.assertEqual(retrieved, metadata)

    def test_add_tab_without_metadata(self) -> None:
        """Test adding tab without metadata gets empty dict."""
        tabbed = TabbedForm(self.root)

        idx, _ = tabbed.add_tab("Tab 1")

        metadata = tabbed.get_tab_metadata(idx)
        self.assertEqual(metadata, {})

    def test_set_tab_metadata(self) -> None:
        """Test setting metadata for a tab."""
        tabbed = TabbedForm(self.root)
        idx, _ = tabbed.add_tab("Tab 1")

        tabbed.set_tab_metadata(idx, "status", "complete")
        tabbed.set_tab_metadata(idx, "score", 95)

        metadata = tabbed.get_tab_metadata(idx)
        self.assertEqual(metadata["status"], "complete")
        self.assertEqual(metadata["score"], 95)

    def test_get_tab_metadata_invalid_index(self) -> None:
        """Test getting metadata with invalid index raises error."""
        tabbed = TabbedForm(self.root)
        tabbed.add_tab("Tab 1")

        with self.assertRaises(IndexError):
            tabbed.get_tab_metadata(10)

    def test_metadata_persists_after_removal(self) -> None:
        """Test metadata consistency after tab removal."""
        tabbed = TabbedForm(self.root)
        idx1, _ = tabbed.add_tab("Tab 1", metadata={"id": 1})
        idx2, _ = tabbed.add_tab("Tab 2", metadata={"id": 2})
        idx3, _ = tabbed.add_tab("Tab 3", metadata={"id": 3})

        tabbed.remove_tab(1)

        # Tab 3 is now at index 1
        metadata = tabbed.get_tab_metadata(1)
        self.assertEqual(metadata["id"], 3)


if __name__ == "__main__":
    unittest.main()
