"""
__init__.py
Author : Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 22.03.2025, 14:52:06

Purpose:
"""

__author__: str = "Jacek 'Szumak' Kotlarski"
__author_email__: str = "szumak@virthost.pl"
__plugin_name__: str = "Disco2"
__version_info__: tuple[int, int, int] = (0, 1, 0)
__version_string__: str = ".".join(map(str, __version_info__))

from importlib import import_module
from types import ModuleType
from typing import TYPE_CHECKING, Any, Dict, Tuple


if TYPE_CHECKING:
    from .engines import App
    from .engines import Disco2
    from .engines import EdJournalDispatcher

__all__: list[str] = [
    "App",
    "Disco2",
    "EdJournalDispatcher",
]


_EXPORT_MAP: Dict[str, Tuple[str, str]] = {
    "App": ("engines", "App"),
    "Disco2": ("engines", "Disco2"),
    "EdJournalDispatcher": ("engines", "EdJournalDispatcher"),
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


def __dir__() -> list[str]:
    """Expose lazy exports to dir()."""
    return sorted(__all__)


# #[EOF]#######################################################################
