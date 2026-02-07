# -*- coding: utf-8 -*-
"""
dialogs.py
Author : Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 6.02.2026, 22:03:15

Purpose: Dialog management system for Disco2 plugin UI.

Provides the main application dialog window (Disco2MainDialog) and supporting
classes for managing tabbed forms and UI components. Implements lazy window
initialization to prevent interference with EDMC's main window positioning.
"""

import time
from tkinter import ttk
from disco2 import __author__, __author_email__, __plugin_name__, __version_string__
from disco2.data import Configuration
from disco2.database import DbProcessor
from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool.data import BData
from disco2.jsktoolbox.edmctool.logs2 import (
    LoggerEngineConfig,
    LoggingComponentMixin,
    LoggingServer,
)
from disco2.jsktoolbox.raisetool import Raise


from inspect import currentframe
from typing import Any, Dict, Optional, Tuple, Union, cast, TYPE_CHECKING
import tkinter as tk
from disco2.jsktoolbox.tktool import CreateToolTip, TkBase, StatusBarTkFrame
from theme import theme
import myNotebook as nb


from disco2.jsktoolbox.systemtool import Path, PathChecker

from disco2.widgets import LabeledEntry, TabbedForm, RotatingLabel

if TYPE_CHECKING:
    from disco2.engines import EdJournalDispatcher
    from disco2.modules import ScreenshotProcessor
    from disco2.core import App


class _Keys(object, metaclass=ReadOnlyClass):
    """Class for holding constant keys used in dialogs."""

    MAXSIZE_SET: str = "__maxsize_set__"
    STATUS_BAR: str = "__status_bar__"
    TAB_FORM: str = "__tabbed_form__"
    ROT_LABEL: str = "__rotating_label__"
    PIC_CONVERTER: str = "__pic_converter__"

    # tabbed forms
    STAR_SYSTEM_TAB: str = "__star_system_tab__"
    TEST_TAB: str = "__test_tab__"
    SCREENSHOT_TAB: str = "__screenshot_tab__"

    # FormContainer keys
    IDX: str = "__idx__"
    FORM: str = "__form__"


class FormContainer(BData):
    """Container for holding references to dialog forms and widgets."""

    def __init__(self, idx_form_tuple: Tuple[int, Union[tk.Frame, ttk.Frame]]) -> None:
        """Initialize the FormContainer.

        ### Arguments:
        * idx: int - The index of the form in the tabbed interface.
        * form: Union[tk.Frame, ttk.Frame] - The frame widget representing the form.
        """
        idx, form = idx_form_tuple
        self._set_data(key=_Keys.IDX, value=idx, set_default_type=int)
        self._set_data(
            key=_Keys.FORM, value=form, set_default_type=Union[tk.Frame, ttk.Frame]
        )

    @property
    def idx(self) -> int:
        """Get the index of the form."""
        data: Optional[int] = self._get_data(key=_Keys.IDX, default_value=None)
        if data is None:
            raise Raise.error(
                f"FormContainer idx is None, expected int.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return data

    @property
    def form(self) -> Union[tk.Frame, ttk.Frame]:
        """Get the form frame widget."""
        data: Optional[Union[tk.Frame, ttk.Frame]] = self._get_data(
            key=_Keys.FORM, default_value=None
        )
        if data is None:
            raise Raise.error(
                f"FormContainer form is None, expected tk.Frame or ttk.Frame.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return data


class Disco2MainDialog(tk.Toplevel, TkBase, LoggingComponentMixin):
    """Main dialog for the Disco2 plugin."""

    def __init__(
        self,
        master: Optional[tk.Widget] = None,
        app: Optional["App"] = None,
        screenshot_processor: Optional["ScreenshotProcessor"] = None,
    ) -> None:
        """Initialize the main dialog.

        Creates a hidden window that can be shown later with show() method.

        ### Arguments:
        * master: Optional[tk.Widget] - Parent widget. Defaults to None.
        * app: Optional[App] - Application instance for logging. Defaults to None.
        * screenshot_processor: Optional[ScreenshotProcessor] - Screenshot processor (for accessing dialog_queue). Defaults to None.
        """
        super().__init__(master=master)

        # Store app reference
        self._set_data(key="__app__", value=app, set_default_type=object)

        # Create PicConverter if we have required dependencies
        if app and screenshot_processor:
            from disco2.modules import PicConverter

            # Get dialog_queue from processor (loose coupling via property)
            pic_converter = PicConverter(app, screenshot_processor.dialog_queue)
            pic_converter.load_config()  # Load from EDMC config
            self._set_data(
                key=_Keys.PIC_CONVERTER,
                value=pic_converter,
                set_default_type=PicConverter,
            )

        self._setup_ui()
        self.withdraw()

    def _setup_ui(self) -> None:
        """Set up the user interface components."""
        self.title(f"{__plugin_name__} v{__version_string__}")
        self.minsize(640, 480)

        # Don't query screen dimensions during init - can affect parent window
        # Will be set when window is shown

        self.protocol("WM_DELETE_WINDOW", self.hide)

        # Create TabbedForm for main content
        tabbed_form = TabbedForm(self)
        tabbed_form.pack(expand=True, fill=tk.BOTH)
        self._set_data(
            key=_Keys.TAB_FORM, value=tabbed_form, set_default_type=TabbedForm
        )

        # Create tabs and store references in FormContainer
        self._set_data(
            key=_Keys.STAR_SYSTEM_TAB,
            value=FormContainer(self.tabbed_form.add_tab("Star System")),
            set_default_type=FormContainer,
        )

        self._set_data(
            key=_Keys.TEST_TAB,
            value=FormContainer(self.tabbed_form.add_tab("Test")),
            set_default_type=FormContainer,
        )

        # Create Screenshot Converter tab if PicConverter is available
        pic_converter = self._get_data(key=_Keys.PIC_CONVERTER, default_value=None)
        if pic_converter:
            screenshot_frame = tk.Frame(self.tabbed_form)
            # Create simple status label (runtime UI placeholder)
            tk.Label(
                screenshot_frame,
                text="Screenshot Converter\n\nStatus: Running\n\n"
                f"Source: {pic_converter.src_dir}\n"
                f"Destination: {pic_converter.dst_dir}\n"
                f"Convert: {pic_converter.convert}\n"
                f"Type: {pic_converter.type}\n"
                f"Move: {pic_converter.move}",
                justify=tk.LEFT,
                anchor=tk.NW,
            ).pack(padx=10, pady=10)

            self._set_data(
                key=_Keys.SCREENSHOT_TAB,
                value=FormContainer(
                    self.tabbed_form.add_tab(
                        "Screenshot Converter", frame=screenshot_frame
                    )
                ),
                set_default_type=FormContainer,
            )

        # Create status bar
        status_bar = StatusBarTkFrame(self)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        self._set_data(
            key=_Keys.STATUS_BAR, value=status_bar, set_default_type=StatusBarTkFrame
        )
        self.status_bar.clear()

    def show(self) -> None:
        """Show the dialog window."""
        # Set maxsize on first show (querying screen size during __init__ can affect parent)
        maxsize_set: Optional[bool] = self._get_data(
            key=_Keys.MAXSIZE_SET, default_value=False
        )
        if not maxsize_set:
            screen_width: int = self.winfo_screenwidth()
            screen_height: int = self.winfo_screenheight()
            self.maxsize(screen_width, screen_height)
            self._set_data(key=_Keys.MAXSIZE_SET, value=True, set_default_type=bool)

        self.deiconify()
        self.lift()
        self.focus_force()
        self.logger.message_debug = (
            f"Main dialog shown at {self.winfo_x()}x{self.winfo_y()}"
        )
        self.logger.message_debug = (
            f"Main dialog size: {self.winfo_width()}x{self.winfo_height()}"
        )
        self.logger.message_debug = (
            f"Screen size: {self.winfo_screenwidth()}x{self.winfo_screenheight()}"
        )
        self.logger.message_info = "Main dialog shown"

    def hide(self) -> None:
        """Hide the dialog window without destroying it."""
        self.withdraw()
        self.logger.message_info = "Main dialog hidden"

    def close(self) -> None:
        """Close the dialog window."""
        self.logger.message_info = "Main dialog closed"
        self.destroy()

    @property
    def status_bar(self) -> StatusBarTkFrame:
        """Get the status bar widget."""
        data: Optional[StatusBarTkFrame] = self._get_data(
            key=_Keys.STATUS_BAR, default_value=None
        )
        if data is None:
            raise Raise.error(
                f"Main dialog status_bar is None, expected StatusBarTkFrame.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return data

    @property
    def tabbed_form(self) -> TabbedForm:
        """Get the tabbed form widget."""
        data: Optional[TabbedForm] = self._get_data(
            key=_Keys.TAB_FORM, default_value=None
        )
        if data is None:
            raise Raise.error(
                f"Main dialog tabbed_form is None, expected TabbedForm.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return data

    # #[PROTECTED PROPERTIES]####################################################################

    @property
    def _star_system_tab(self) -> FormContainer:
        """Get the star system tab widget."""
        data: Optional[FormContainer] = self._get_data(
            key=_Keys.STAR_SYSTEM_TAB, default_value=None
        )
        if data is None:
            raise Raise.error(
                f"Main dialog star_system_tab is None, expected FormContainer.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return data

    @property
    def _test_tab(self) -> FormContainer:
        """Get the test tab widget."""
        data: Optional[FormContainer] = self._get_data(
            key=_Keys.TEST_TAB, default_value=None
        )
        if data is None:
            raise Raise.error(
                f"Main dialog test_tab is None, expected FormContainer.",
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return data


# #[EOF]#######################################################################
