"""Typed result and controlled-failure values.

Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Represent successful values and controlled failures without
transport-specific dictionaries.
"""

from dataclasses import dataclass
from inspect import currentframe
from typing import Generic, TypeAlias, TypeVar, Union

from ..raisetool import Raise

T = TypeVar("T")
E = TypeVar("E")


class Result(Generic[T, E]):
    """Define the common interface for successful and failed results."""

    # #[PUBLIC PROPERTIES]######################################################
    @property
    def is_failure(self) -> bool:
        """Return whether this result contains a controlled failure.

        ### Returns:
        bool - ``True`` for ``Failure`` values.
        """
        raise NotImplementedError

    @property
    def is_success(self) -> bool:
        """Return whether this result contains a successful value.

        ### Returns:
        bool - ``True`` for ``Success`` values.
        """
        raise NotImplementedError

    # #[PUBLIC METHODS]#########################################################
    def unwrap(self) -> T:
        """Return the successful value.

        ### Returns:
        T - Stored successful value.

        ### Raises:
        * ValueError: If this is a failure result.
        """
        raise NotImplementedError

    def unwrap_error(self) -> E:
        """Return the controlled failure value.

        ### Returns:
        E - Stored failure value.

        ### Raises:
        * ValueError: If this is a successful result.
        """
        raise NotImplementedError


@dataclass(frozen=True, slots=True)
class Success(Result[T, E], Generic[T, E]):
    """Contain a successful operation value."""

    value: T

    # #[PUBLIC PROPERTIES]######################################################
    @property
    def is_failure(self) -> bool:
        """Return whether this result contains a controlled failure.

        ### Returns:
        bool - Always ``False`` for ``Success``.
        """
        return False

    @property
    def is_success(self) -> bool:
        """Return whether this result contains a successful value.

        ### Returns:
        bool - Always ``True`` for ``Success``.
        """
        return True

    # #[PUBLIC METHODS]#########################################################
    def unwrap(self) -> T:
        """Return the successful value.

        ### Returns:
        T - Stored value.
        """
        return self.value

    def unwrap_error(self) -> E:
        """Reject access to a failure value on success.

        ### Raises:
        * ValueError: Always, because this result is successful.
        """
        raise Raise.error(
            "Successful result does not contain a failure",
            ValueError,
            self.__class__.__name__,
            currentframe(),
        )


@dataclass(frozen=True, slots=True)
class Failure(Result[T, E], Generic[T, E]):
    """Contain a controlled operation failure."""

    error: E

    # #[PUBLIC PROPERTIES]######################################################
    @property
    def is_failure(self) -> bool:
        """Return whether this result contains a controlled failure.

        ### Returns:
        bool - Always ``True`` for `Failure`.
        """
        return True

    @property
    def is_success(self) -> bool:
        """Return whether this result contains a successful value.

        ### Returns:
        bool - Always ``False`` for `Failure`.
        """
        return False

    # #[PUBLIC METHODS]#########################################################
    def unwrap(self) -> T:
        """Reject access to a successful value on failure.

        ### Raises:
        * ValueError: Always, because this result contains a failure.
        """
        raise Raise.error(
            "Failed result does not contain a successful value",
            ValueError,
            self.__class__.__name__,
            currentframe(),
        )

    def unwrap_error(self) -> E:
        """Return the controlled failure value.

        ### Returns:
        E - Stored failure.
        """
        return self.error


ResultValue: TypeAlias = Union[Success[T, E], Failure[T, E]]


# #[EOF]########################################################################
