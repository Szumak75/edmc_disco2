# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-12

Purpose: Shared layout helpers for module tab frames.
"""

# #[MODULES]###########################################################################
import tkinter as tk
from tkinter import ttk


# #[CLASSES]###########################################################################
class ModuleFrameMixin:
    """Provide shared outer-frame layout for module tab views."""

    # #[PROTECTED METHODS]#################################################################
    def _create_inner_frame(self: ttk.Frame) -> tk.Frame: # type: ignore
        """Create the standard grooved inner frame for a module tab.

        ### Returns:
        tk.Frame - The configured frame for module-specific content.
        """
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        inner_frame = tk.Frame(
            self,
            relief=tk.GROOVE,
            borderwidth=2,
        )
        inner_frame.grid(row=0, column=0, sticky=tk.NSEW, padx=0, pady=0)
        return inner_frame


# #[EOF]#######################################################################
