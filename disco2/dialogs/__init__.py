# -*- coding: utf-8 -*-
"""disco2.dialogs package - dialog windows and UI containers for the disco2 plugin.

Re-exports all public symbols for backward-compatible imports:
    from disco2.dialogs import Disco2MainDialog, FormContainer
"""

from disco2.dialogs.form_container import FormContainer
from disco2.dialogs.main_dialog import Disco2MainDialog

__all__ = [
    "Disco2MainDialog",
    "FormContainer",
]

# #[EOF]#######################################################################
