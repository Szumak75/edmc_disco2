# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-02-07

Purpose: Screenshot converter configuration panel for EDMC plugin_prefs interface.

Provides a standalone configuration panel for screenshot converter settings
that works independently of runtime components. All settings are persisted
via EDMC config API (config.get_*/set).
"""

import tkinter as tk
from inspect import currentframe
from tkinter import ttk, filedialog
from typing import List, Optional

from config import config
import myNotebook as nb
from theme import theme

from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.raisetool import Raise


class ScreenshotConfigPanel(BData):
    """Standalone configuration panel for Screenshot Converter settings.

    This panel is used in plugin_prefs() and operates independently
    of the PicConverter runtime class. All settings are persisted
    via EDMC config API (config.get_*/config.set).

    The panel provides UI for:
    - Source directory (screenshots location)
    - Destination directory (converted files location)
    - Move flag (move vs copy)
    - Convert flag (enable/disable conversion)
    - Conversion type (jpg/png/tiff)

    ### Usage:
    ```python
    # In plugin_prefs()
    config_panel = ScreenshotConfigPanel(parent_notebook)
    tabbed_form.add_tab("Screenshot Converter", frame=config_panel.frame)

    # In prefs_changed()
    config_panel.save()
    ```
    """

    class __Keys(object, metaclass=ReadOnlyClass):
        """Keys for ScreenshotConfigPanel storage."""

        PARENT: str = "__parent__"
        FRAME: str = "__frame__"
        SRC_ENTRY: str = "__src_entry__"
        DST_ENTRY: str = "__dst_entry__"
        MOVE_VAR: str = "__move_var__"
        CONVERT_VAR: str = "__convert_var__"
        TYPE_VAR: str = "__type_var__"

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, parent: ttk.Notebook) -> None:
        """Initialize the configuration panel.

        ### Arguments:
        * parent: ttk.Notebook - Parent notebook widget.
        """
        # Store parent and create frame
        self._set_data(
            key=self.__Keys.PARENT, value=parent, set_default_type=ttk.Notebook
        )

        frame: nb.Frame = nb.Frame(parent)
        self._set_data(key=self.__Keys.FRAME, value=frame, set_default_type=nb.Frame)

        self.__setup_ui()
        self._load_from_config()

    # #[PUBLIC METHODS]####################################################################
    def save(self) -> None:
        """Save settings via EDMC config API."""
        src_entry: Optional[tk.Entry] = self._get_data(
            key=self.__Keys.SRC_ENTRY, default_value=None
        )
        if src_entry:
            config.set("disco2.screenshot.src_dir", src_entry.get())

        dst_entry: Optional[tk.Entry] = self._get_data(
            key=self.__Keys.DST_ENTRY, default_value=None
        )
        if dst_entry:
            config.set("disco2.screenshot.dst_dir", dst_entry.get())

        move_var: Optional[tk.BooleanVar] = self._get_data(
            key=self.__Keys.MOVE_VAR, default_value=None
        )
        if move_var:
            config.set("disco2.screenshot.move", move_var.get())

        convert_var: Optional[tk.BooleanVar] = self._get_data(
            key=self.__Keys.CONVERT_VAR, default_value=None
        )
        if convert_var:
            config.set("disco2.screenshot.convert", convert_var.get())

        type_var: Optional[tk.StringVar] = self._get_data(
            key=self.__Keys.TYPE_VAR, default_value=None
        )
        if type_var:
            config.set("disco2.screenshot.type", type_var.get())

    # #[PROTECTED METHODS]#################################################################
    def _browse_directory(self, entry: tk.Entry, title: str) -> None:
        """Open directory selection dialog.

        ### Arguments:
        * entry: tk.Entry - Entry widget to update with selected path.
        * title: str - Dialog title.
        """
        initial_dir: str = entry.get() or "/"
        directory: str = filedialog.askdirectory(title=title, initialdir=initial_dir)
        if directory:
            entry.delete(0, tk.END)
            entry.insert(0, directory)

    def _load_from_config(self) -> None:
        """Load settings from EDMC config API."""
        src_entry: Optional[tk.Entry] = self._get_data(
            key=self.__Keys.SRC_ENTRY, default_value=None
        )
        if src_entry:
            src: str = config.get_str("disco2.screenshot.src_dir") or ""
            src_entry.delete(0, tk.END)
            src_entry.insert(0, src)

        dst_entry: Optional[tk.Entry] = self._get_data(
            key=self.__Keys.DST_ENTRY, default_value=None
        )
        if dst_entry:
            dst: str = config.get_str("disco2.screenshot.dst_dir") or ""
            dst_entry.delete(0, tk.END)
            dst_entry.insert(0, dst)

        move_var: Optional[tk.BooleanVar] = self._get_data(
            key=self.__Keys.MOVE_VAR, default_value=None
        )
        if move_var:
            move: bool = config.get_bool("disco2.screenshot.move", default=False)
            move_var.set(move)

        convert_var: Optional[tk.BooleanVar] = self._get_data(
            key=self.__Keys.CONVERT_VAR, default_value=None
        )
        if convert_var:
            convert: bool = config.get_bool("disco2.screenshot.convert", default=False)
            convert_var.set(convert)

        type_var: Optional[tk.StringVar] = self._get_data(
            key=self.__Keys.TYPE_VAR, default_value=None
        )
        if type_var:
            file_type: str = config.get_str("disco2.screenshot.type") or "jpg"
            type_var.set(file_type)

    # #[PRIVATE METHODS]###################################################################
    def __setup_ui(self) -> None:
        """Create the configuration UI."""
        frame: nb.Frame = self.frame

        # Configure grid weights
        frame.columnconfigure(1, weight=1)

        # Source directory
        row: int = 0
        nb.Label(frame, text="Source Directory:").grid(
            row=row, column=0, sticky=tk.W, padx=5, pady=5
        )

        src_entry: tk.Entry = tk.Entry(frame)
        src_entry.grid(row=row, column=1, sticky=tk.EW, padx=5, pady=5)
        self._set_data(
            key=self.__Keys.SRC_ENTRY, value=src_entry, set_default_type=tk.Entry
        )

        src_button: tk.Button = tk.Button(
            frame,
            text="Browse...",
            command=lambda: self._browse_directory(
                src_entry, "Select Source Directory"
            ),
        )
        src_button.grid(row=row, column=2, padx=5, pady=5)

        # Destination directory
        row += 1
        nb.Label(frame, text="Destination Directory:").grid(
            row=row, column=0, sticky=tk.W, padx=5, pady=5
        )

        dst_entry: tk.Entry = tk.Entry(frame)
        dst_entry.grid(row=row, column=1, sticky=tk.EW, padx=5, pady=5)
        self._set_data(
            key=self.__Keys.DST_ENTRY, value=dst_entry, set_default_type=tk.Entry
        )

        dst_button: tk.Button = tk.Button(
            frame,
            text="Browse...",
            command=lambda: self._browse_directory(
                dst_entry, "Select Destination Directory"
            ),
        )
        dst_button.grid(row=row, column=2, padx=5, pady=5)

        # Move checkbox
        row += 1
        move_var: tk.BooleanVar = tk.BooleanVar(value=False)
        self._set_data(
            key=self.__Keys.MOVE_VAR, value=move_var, set_default_type=tk.BooleanVar
        )
        move_check: nb.Checkbutton = nb.Checkbutton(
            frame,
            text="Move files (instead of copy)",
            variable=move_var,
        )
        move_check.grid(row=row, column=0, columnspan=3, sticky=tk.W, padx=5, pady=5)

        # Convert checkbox
        row += 1
        convert_var: tk.BooleanVar = tk.BooleanVar(value=False)
        self._set_data(
            key=self.__Keys.CONVERT_VAR,
            value=convert_var,
            set_default_type=tk.BooleanVar,
        )
        convert_check: nb.Checkbutton = nb.Checkbutton(
            frame,
            text="Enable screenshot conversion",
            variable=convert_var,
        )
        convert_check.grid(row=row, column=0, columnspan=3, sticky=tk.W, padx=5, pady=5)

        # Conversion type (radio buttons)
        row += 1
        nb.Label(frame, text="Conversion Type:").grid(
            row=row, column=0, sticky=tk.W, padx=5, pady=5
        )

        # Type radio buttons frame
        type_frame: ttk.Frame = ttk.Frame(frame)
        type_frame.grid(row=row, column=1, columnspan=2, sticky=tk.W, padx=5, pady=5)

        type_var: tk.StringVar = tk.StringVar(value="jpg")
        self._set_data(
            key=self.__Keys.TYPE_VAR, value=type_var, set_default_type=tk.StringVar
        )

        available_types: List[str] = ["jpg", "png", "tiff"]
        for file_type in available_types:
            radio: nb.Radiobutton = nb.Radiobutton(
                type_frame,
                text=file_type.upper(),
                variable=type_var,
                value=file_type,
            )
            radio.pack(side=tk.LEFT, padx=10)

        # Apply theme
        theme.update(frame)

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def frame(self) -> nb.Frame:
        """Get the frame widget.

        ### Returns:
        nb.Frame - The frame widget instance.

        ### Raises:
        * RuntimeError: Frame not properly initialized.
        """
        obj: Optional[nb.Frame] = self._get_data(key=self.__Keys.FRAME)
        if obj is None:
            raise Raise.error(
                "Frame not properly initialized",
                RuntimeError,
                self._c_name,
                currentframe(),
            )
        return obj


# #[EOF]#######################################################################
