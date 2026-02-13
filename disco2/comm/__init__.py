# -*- coding: utf-8 -*-
"""
__init__.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-02-10

Purpose: Lazy-loading exports for disco2 communication modules.
"""

from importlib import import_module
from types import ModuleType
from typing import TYPE_CHECKING, Any, Dict, Tuple, List

if TYPE_CHECKING:
    from .db_processor import DbProcessor, Disco2Entities, ScanOrganic
    from .dispatcher import Dispatcher, InputDispatcher, OutputDispatcher
    from .messages import (
        DbArchivalMessage,
        DbQueryMessage,
        DbResponseMessage,
        DiscoMessage,
        GuiUpdateMessage,
        RawJournalMessage,
        ScanMessage,
        ScreenshotProcessingMessage,
        StatusMessage,
    )
    from .mixins import MessageConsumerMixin, MessageProducerMixin, QueryableMixin
    from .widgets import TkConsumerMixin, TkQueryableMixin
    from .wrappers import ScreenshotProcessorAdapter, StarSystemProcessorAdapter

__all__: List[str] = [
    "DbProcessor",
    "Disco2Entities",
    "Dispatcher",
    "InputDispatcher",
    "OutputDispatcher",
    "ScanOrganic",
    "DiscoMessage",
    "RawJournalMessage",
    "DbArchivalMessage",
    "ScreenshotProcessingMessage",
    "GuiUpdateMessage",
    "DbQueryMessage",
    "DbResponseMessage",
    "ScanMessage",
    "StatusMessage",
    "MessageConsumerMixin",
    "MessageProducerMixin",
    "QueryableMixin",
    "TkConsumerMixin",
    "TkQueryableMixin",
    "ScreenshotProcessorAdapter",
    "StarSystemProcessorAdapter",
]

_EXPORT_MAP: Dict[str, Tuple[str, str]] = {
    "DbProcessor": ("db_processor", "DbProcessor"),
    "Disco2Entities": ("db_processor", "Disco2Entities"),
    "ScanOrganic": ("db_processor", "ScanOrganic"),
    "Dispatcher": ("dispatcher", "Dispatcher"),
    "InputDispatcher": ("dispatcher", "InputDispatcher"),
    "OutputDispatcher": ("dispatcher", "OutputDispatcher"),
    "DiscoMessage": ("messages", "DiscoMessage"),
    "RawJournalMessage": ("messages", "RawJournalMessage"),
    "DbArchivalMessage": ("messages", "DbArchivalMessage"),
    "ScreenshotProcessingMessage": ("messages", "ScreenshotProcessingMessage"),
    "GuiUpdateMessage": ("messages", "GuiUpdateMessage"),
    "DbQueryMessage": ("messages", "DbQueryMessage"),
    "DbResponseMessage": ("messages", "DbResponseMessage"),
    "ScanMessage": ("messages", "ScanMessage"),
    "StatusMessage": ("messages", "StatusMessage"),
    "MessageConsumerMixin": ("mixins", "MessageConsumerMixin"),
    "MessageProducerMixin": ("mixins", "MessageProducerMixin"),
    "QueryableMixin": ("mixins", "QueryableMixin"),
    "TkConsumerMixin": ("widgets", "TkConsumerMixin"),
    "TkQueryableMixin": ("widgets", "TkQueryableMixin"),
    "ScreenshotProcessorAdapter": ("wrappers", "ScreenshotProcessorAdapter"),
    "StarSystemProcessorAdapter": ("wrappers", "StarSystemProcessorAdapter"),
}


def __getattr__(name: str) -> Any:
    """Resolve configured exports on demand.

    ### Arguments:
    * name: str - Requested attribute name.

    ### Returns:
    [Any] - Resolved attribute from the target submodule.

    ### Raises:
    * AttributeError: Raised when the attribute is not registered.
    """
    if name not in _EXPORT_MAP:
        raise AttributeError(f"module '{__name__}' has no attribute '{name}'")
    module_name, attr_name = _EXPORT_MAP[name]
    module: ModuleType = import_module(f"{__name__}.{module_name}")
    value: Any = getattr(module, attr_name)
    globals()[name] = value
    return value


def __dir__() -> List[str]:
    """Expose lazy exports to dir()."""
    return sorted(__all__)


# #[EOF]#######################################################################
