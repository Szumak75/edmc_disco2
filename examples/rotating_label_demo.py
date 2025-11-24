#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
rotating_label_demo.py

Demonstration of the RotatingLabel widget from disco2.widgets module.

This script shows various usage patterns and features of RotatingLabel:
- Basic string rotation
- Different rotation directions
- Dynamic capacity adjustment
- StringVar integration
- Real-time updates

Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2024-11-24
"""

import tkinter as tk
from tkinter import ttk
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from disco2.widgets import RotatingLabel


class RotatingLabelDemo:
    """Demo application for RotatingLabel widget."""

    def __init__(self, root: tk.Tk):
        """Initialize the demo application.

        ### Arguments:
        * root: tk.Tk - The root window.
        """
        self.root = root
        self.root.title("RotatingLabel Widget Demo")
        self.root.geometry("800x600")

        # Message counter
        self.message_counter = 0

        # Create main container
        main_frame = ttk.Frame(root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Configure grid weights
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)

        # Title
        title = ttk.Label(
            main_frame,
            text="RotatingLabel Widget Demonstration",
            font=("Arial", 16, "bold"),
        )
        title.grid(row=0, column=0, pady=(0, 20))

        # Demo 1: Newest First (FIFO)
        self._create_demo1(main_frame)

        # Demo 2: Oldest First (LIFO)
        self._create_demo2(main_frame)

        # Demo 3: StringVar Integration
        self._create_demo3(main_frame)

        # Demo 4: Dynamic Capacity
        self._create_demo4(main_frame)

    def _create_demo1(self, parent: ttk.Frame) -> None:
        """Create Demo 1: Newest First rotation.

        ### Arguments:
        * parent: ttk.Frame - Parent frame.
        """
        frame = ttk.LabelFrame(parent, text="Demo 1: Newest First (FIFO)", padding="10")
        frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=5)

        # Description
        desc = ttk.Label(
            frame,
            text="New messages appear at the top, oldest are removed from bottom",
            foreground="gray",
        )
        desc.grid(row=0, column=0, columnspan=2, sticky=tk.W)

        # RotatingLabel widget
        self.rotating1 = RotatingLabel(
            frame, capacity=5, direction=RotatingLabel.Direction.NEWEST_FIRST
        )
        self.rotating1.label.config(
            relief=tk.SUNKEN, bg="white", fg="black", font=("Courier", 10), anchor=tk.W
        )
        self.rotating1.grid(row=1, column=0, sticky=(tk.W, tk.E), padx=(0, 10))

        # Control buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=1, column=1, sticky=tk.N)

        ttk.Button(
            btn_frame, text="Add Message", command=lambda: self._add_message(1)
        ).pack(pady=2)
        ttk.Button(
            btn_frame, text="Clear", command=lambda: self.rotating1.clear()
        ).pack(pady=2)

        frame.columnconfigure(0, weight=1)

    def _create_demo2(self, parent: ttk.Frame) -> None:
        """Create Demo 2: Oldest First rotation.

        ### Arguments:
        * parent: ttk.Frame - Parent frame.
        """
        frame = ttk.LabelFrame(parent, text="Demo 2: Oldest First (LIFO)", padding="10")
        frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=5)

        # Description
        desc = ttk.Label(
            frame,
            text="New messages appear at the bottom, newest are removed from top",
            foreground="gray",
        )
        desc.grid(row=0, column=0, columnspan=2, sticky=tk.W)

        # RotatingLabel widget
        self.rotating2 = RotatingLabel(
            frame, capacity=5, direction=RotatingLabel.Direction.OLDEST_FIRST
        )
        self.rotating2.label.config(
            relief=tk.SUNKEN, bg="white", fg="blue", font=("Courier", 10), anchor=tk.W
        )
        self.rotating2.grid(row=1, column=0, sticky=(tk.W, tk.E), padx=(0, 10))

        # Control buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=1, column=1, sticky=tk.N)

        ttk.Button(
            btn_frame, text="Add Message", command=lambda: self._add_message(2)
        ).pack(pady=2)
        ttk.Button(
            btn_frame, text="Clear", command=lambda: self.rotating2.clear()
        ).pack(pady=2)

        frame.columnconfigure(0, weight=1)

    def _create_demo3(self, parent: ttk.Frame) -> None:
        """Create Demo 3: StringVar integration.

        ### Arguments:
        * parent: ttk.Frame - Parent frame.
        """
        frame = ttk.LabelFrame(
            parent, text="Demo 3: StringVar Integration", padding="10"
        )
        frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=5)

        # Description
        desc = ttk.Label(
            frame,
            text="Type a message and press Enter - automatically updates via StringVar",
            foreground="gray",
        )
        desc.grid(row=0, column=0, columnspan=2, sticky=tk.W)

        # StringVar
        self.string_var = tk.StringVar()

        # RotatingLabel with StringVar
        self.rotating3 = RotatingLabel(frame, capacity=4, textvariable=self.string_var)
        self.rotating3.label.config(
            relief=tk.SUNKEN, bg="white", fg="green", font=("Courier", 10), anchor=tk.W
        )
        self.rotating3.grid(row=2, column=0, sticky=(tk.W, tk.E), padx=(0, 10))

        # Entry field
        entry_frame = ttk.Frame(frame)
        entry_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)

        ttk.Label(entry_frame, text="Message:").pack(side=tk.LEFT, padx=(0, 5))
        entry = ttk.Entry(entry_frame, textvariable=self.string_var)
        entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        entry.bind("<Return>", lambda e: self._on_entry_return())

        frame.columnconfigure(0, weight=1)

    def _create_demo4(self, parent: ttk.Frame) -> None:
        """Create Demo 4: Dynamic capacity adjustment.

        ### Arguments:
        * parent: ttk.Frame - Parent frame.
        """
        frame = ttk.LabelFrame(
            parent, text="Demo 4: Dynamic Capacity Control", padding="10"
        )
        frame.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=5)

        # Description
        desc = ttk.Label(
            frame,
            text="Adjust capacity slider to change how many messages are displayed",
            foreground="gray",
        )
        desc.grid(row=0, column=0, columnspan=2, sticky=tk.W)

        # RotatingLabel widget
        self.rotating4 = RotatingLabel(frame, capacity=3)
        self.rotating4.label.config(
            relief=tk.SUNKEN, bg="white", fg="red", font=("Courier", 10), anchor=tk.W
        )
        self.rotating4.grid(row=2, column=0, sticky=(tk.W, tk.E), padx=(0, 10))

        # Control frame
        ctrl_frame = ttk.Frame(frame)
        ctrl_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)

        # Capacity slider
        ttk.Label(ctrl_frame, text="Capacity:").pack(side=tk.LEFT, padx=(0, 5))
        self.capacity_var = tk.IntVar(value=3)
        self.capacity_label = ttk.Label(ctrl_frame, text="3")
        self.capacity_label.pack(side=tk.RIGHT, padx=(5, 0))

        capacity_slider = ttk.Scale(
            ctrl_frame,
            from_=1,
            to=10,
            orient=tk.HORIZONTAL,
            variable=self.capacity_var,
            command=self._on_capacity_changed,
        )
        capacity_slider.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=2, column=1, sticky=tk.N)

        ttk.Button(
            btn_frame, text="Add Message", command=lambda: self._add_message(4)
        ).pack(pady=2)
        ttk.Button(
            btn_frame, text="Clear", command=lambda: self.rotating4.clear()
        ).pack(pady=2)

        frame.columnconfigure(0, weight=1)

    def _add_message(self, demo_num: int) -> None:
        """Add a message to specified demo widget.

        ### Arguments:
        * demo_num: int - Demo number (1-4).
        """
        self.message_counter += 1
        message = f"Message #{self.message_counter}"

        if demo_num == 1:
            self.rotating1.set(message)
        elif demo_num == 2:
            self.rotating2.set(message)
        elif demo_num == 4:
            self.rotating4.set(message)

    def _on_entry_return(self) -> None:
        """Handle Enter key in entry field."""
        # StringVar automatically updates the widget via trace
        # Clear the entry for next message
        self.root.after(100, lambda: self.string_var.set(""))

    def _on_capacity_changed(self, value: str) -> None:
        """Handle capacity slider change.

        ### Arguments:
        * value: str - New capacity value from slider.
        """
        capacity = int(float(value))
        self.capacity_label.config(text=str(capacity))
        self.rotating4.capacity = capacity


def main():
    """Run the demo application."""
    root = tk.Tk()
    app = RotatingLabelDemo(root)
    root.mainloop()


if __name__ == "__main__":
    main()
