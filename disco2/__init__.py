"""
__init__.py
Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2025-03-22

Purpose: Package initialization for disco2 EDMC plugin.

This module provides lazy loading exports for core disco2 components,
enabling clean import syntax while maintaining efficient module initialization.
Exports App, Disco2, and Dispatcher classes.
"""

from importlib import import_module
from types import ModuleType
from typing import TYPE_CHECKING, Any, Dict, Tuple, List

__author__: str = "Jacek 'Szumak' Kotlarski"
__author_email__: str = "szumak@virthost.pl"
__plugin_name__: str = "Disco2"
__version_info__: Tuple[int, int, int] = (0, 9, 63)
__version_string__: str = ".".join(map(str, __version_info__))


if TYPE_CHECKING:
    from .core import App
    from .core import Disco2
    from .comm.dispatcher import Dispatcher

__all__: List[str] = [
    "App",
    "Disco2",
    "Dispatcher",
]


_EXPORT_MAP: Dict[str, Tuple[str, str]] = {
    "App": ("core", "App"),
    "Disco2": ("core", "Disco2"),
    "Dispatcher": ("comm.dispatcher", "Dispatcher"),
}


def __getattr__(name: str) -> Any:
    """Resolve configured Tk toolkit exports on demand.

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
