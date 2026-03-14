# -*- coding: utf-8 -*-
"""
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-03-14

Purpose: FormContainer data class for holding dialog form references.
"""

from inspect import currentframe
from tkinter import ttk
from typing import Optional, Tuple, Union
import tkinter as tk

from disco2.jsktoolbox.attribtool import ReadOnlyClass
from disco2.jsktoolbox.basetool import BData
from disco2.jsktoolbox.raisetool import Raise


class FormContainer(BData):
    """Container for holding references to dialog forms and widgets."""

    class _Keys(object, metaclass=ReadOnlyClass):
        """Internal keys for FormContainer BData storage."""

        FORM: str = '__form__'
        IDX: str = '__idx__'

    # #[CONSTRUCTOR]#######################################################################
    def __init__(self, idx_form_tuple: Tuple[int, Union[tk.Frame, ttk.Frame]]) -> None:
        """Initialize the FormContainer.

        ### Arguments:
        * idx_form_tuple: Tuple[int, Union[tk.Frame, ttk.Frame]] - A tuple containing
          the index of the form and the form frame widget.
        """
        idx, form = idx_form_tuple
        self._set_data(key=self._Keys.IDX, value=idx, set_default_type=int)
        self._set_data(
            key=self._Keys.FORM,
            value=form,
            set_default_type=Union[tk.Frame, ttk.Frame],
        )

    # #[PUBLIC PROPERTIES]#################################################################
    @property
    def form(self) -> Union[tk.Frame, ttk.Frame]:
        """Get the form frame widget.

        ### Returns:
        Union[tk.Frame, ttk.Frame] - The form frame widget.

        ### Raises:
        * RuntimeError: If form is None.
        """
        data: Optional[Union[tk.Frame, ttk.Frame]] = self._get_data(
            key=self._Keys.FORM, default_value=None
        )
        if data is None:
            raise Raise.error(
                'FormContainer form is None, expected tk.Frame or ttk.Frame.',
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return data

    @property
    def idx(self) -> int:
        """Get the index of the form.

        ### Returns:
        int - The index of the form.

        ### Raises:
        * RuntimeError: If idx is None.
        """
        data: Optional[int] = self._get_data(key=self._Keys.IDX, default_value=None)
        if data is None:
            raise Raise.error(
                'FormContainer idx is None, expected int.',
                RuntimeError,
                self._c_name,
                currentframe=currentframe(),
            )
        return data


# #[EOF]#######################################################################
