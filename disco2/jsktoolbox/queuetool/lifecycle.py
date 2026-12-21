"""Worker lifecycle policies.

Author:  Jacek 'Szumak' Kotlarski --<szumak@virthost.pl>
Created: 2026-12-19

Purpose: Make shutdown behavior explicit and inspectable.
"""

from abc import abstractmethod
from enum import Enum
from inspect import currentframe
from threading import Lock
from typing import Dict, List, Optional, Protocol, Sequence, Tuple, runtime_checkable

from ..attribtool import ReadOnlyClass
from ..basetool import BData
from ..raisetool import Raise
from .control import Deadline
from .errors import LifecycleError, WorkerStateError


class LifecycleState(str, Enum):
    """Describe the observable state of a lifecycle-managed component."""

    # #[CONSTANTS]##############################################################
    CREATED = "created"
    FAILED = "failed"
    RUNNING = "running"
    STARTING = "starting"
    STOPPED = "stopped"
    STOPPING = "stopping"


class ShutdownPolicy(str, Enum):
    """Define how accepted messages are handled during worker shutdown.

    ``DRAIN`` rejects new messages and processes items already accepted.
    ``DISCARD`` rejects new messages and removes pending items without
    processing them. ``REJECT_AND_DRAIN`` documents the same queue behavior as
    ``DRAIN`` while making the rejection policy explicit to callers.
    """

    # #[CONSTANTS]##############################################################
    DISCARD = "discard"
    DRAIN = "drain"
    REJECT_AND_DRAIN = "reject_and_drain"


@runtime_checkable
class LifecycleProtocol(Protocol):
    """Define the minimal lifecycle contract for managed components."""

    # #[PUBLIC PROPERTIES]######################################################
    @property
    @abstractmethod
    def state(self) -> LifecycleState:
        """Return the current lifecycle state.

        ### Returns:
        LifecycleState - Current component state.
        """
        ...

    # #[PUBLIC METHODS]#########################################################
    @abstractmethod
    def join(self, timeout: float | None = None) -> None:
        """Wait for component termination.

        ### Arguments:
        * timeout: float | None - Maximum wait in seconds.
        """
        ...

    @abstractmethod
    def request_stop(self) -> None:
        """Request an idempotent component shutdown."""
        ...

    @abstractmethod
    def start(self) -> None:
        """Start the component."""
        ...


class LifecycleCoordinator(BData):
    """Coordinate independent lifecycle components as one resource."""

    # #[CONSTANTS]##############################################################
    class __Keys(object, metaclass=ReadOnlyClass):
        """Immutable keys for coordinator state."""

        COMPONENTS: str = "__components__"
        LOCK: str = "__lock__"
        ROLLBACK: str = "__rollback__"
        STATE: str = "__state__"

    # #[CONSTRUCTOR]############################################################
    def __init__(
        self,
        components: Sequence[LifecycleProtocol],
        rollback_on_failure: bool = True,
    ) -> None:
        """Initialise a lifecycle coordinator.

        ### Arguments:
        * components: Sequence[LifecycleProtocol] - Components in start order.
        * rollback_on_failure: bool - Whether to stop started components when
          a later component fails to start.
        """
        component_list = list(components)
        if not all(
            isinstance(component, LifecycleProtocol) for component in component_list
        ):
            raise Raise.error(
                "All lifecycle components must implement LifecycleProtocol",
                TypeError,
                self.__class__.__name__,
                currentframe(),
            )
        self._set_data(
            key=self.__Keys.COMPONENTS,
            value=component_list,
            set_default_type=None,
        )
        self._set_data(
            key=self.__Keys.LOCK,
            value=Lock(),
            set_default_type=None,
        )
        self._set_data(
            key=self.__Keys.ROLLBACK,
            value=rollback_on_failure,
            set_default_type=bool,
        )
        self._set_data(
            key=self.__Keys.STATE,
            value=LifecycleState.CREATED,
            set_default_type=LifecycleState,
        )

    # #[PROTECTED PROPERTIES]###################################################
    @property
    def _components(self) -> list[LifecycleProtocol]:
        """Return the ordered lifecycle components.

        ### Returns:
        list[LifecycleProtocol] - Components managed by the coordinator.
        """
        components: Optional[list[LifecycleProtocol]] = self._get_data(
            key=self.__Keys.COMPONENTS
        )
        if components is None:
            raise Raise.error(
                "Lifecycle components are not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return components

    @property
    def _lock(self) -> Lock:
        """Return the coordinator state lock.

        ### Returns:
        Lock - Lock protecting coordinator state transitions.
        """
        lock: Optional[Lock] = self._get_data(key=self.__Keys.LOCK)
        if lock is None:
            raise Raise.error(
                "Lifecycle coordinator lock is not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return lock

    # #[PUBLIC PROPERTIES]######################################################
    @property
    def state(self) -> LifecycleState:
        """Return the aggregate state of all coordinated components.

        ### Returns:
        LifecycleState - Current aggregate lifecycle state.
        """
        with self._lock:
            stored_state: Optional[LifecycleState] = self._get_data(
                key=self.__Keys.STATE
            )
            if stored_state is LifecycleState.FAILED:
                return stored_state
            states = [component.state for component in self._components]
            if not states or all(state is LifecycleState.CREATED for state in states):
                return LifecycleState.CREATED
            if all(state is LifecycleState.STOPPED for state in states):
                return LifecycleState.STOPPED
            if any(state is LifecycleState.STOPPING for state in states):
                return LifecycleState.STOPPING
            if any(state is LifecycleState.STARTING for state in states):
                return LifecycleState.STARTING
            return LifecycleState.RUNNING

    # #[PUBLIC METHODS]#########################################################
    def join(self, timeout: float | None = None) -> None:
        """Wait for all components in declaration order.

        ### Arguments:
        * timeout: float | None - Shared maximum wait duration.

        ### Raises:
        * LifecycleError: If one or more components fail while joining.
        """
        deadline = Deadline(timeout)
        failures: list[tuple[object, BaseException]] = []
        for component in self._components:
            try:
                component.join(deadline.timeout())
            except Exception as error:
                failures.append((component, error))
        if failures:
            self._set_data(key=self.__Keys.STATE, value=LifecycleState.FAILED)
            raise LifecycleError(failures)

    def request_stop(self) -> None:
        """Stop all components in reverse start order.

        ### Raises:
        * LifecycleError: If one or more components reject the stop request.
        """
        failures: list[tuple[object, BaseException]] = []
        for component in reversed(self._components):
            try:
                component.request_stop()
            except Exception as error:
                failures.append((component, error))
        if failures:
            self._set_data(key=self.__Keys.STATE, value=LifecycleState.FAILED)
            raise LifecycleError(failures)

    def start(self) -> None:
        """Start all components in declaration order.

        A failed startup optionally rolls back already-started components in
        reverse order and reports all failures together.

        ### Raises:
        * LifecycleError: If one or more components fail to start or roll back.
        * WorkerStateError: If the coordinator is not in ``CREATED`` state.
        """
        with self._lock:
            current_state: Optional[LifecycleState] = self._get_data(
                key=self.__Keys.STATE
            )
            if current_state is not LifecycleState.CREATED:
                raise Raise.error(
                    "Lifecycle coordinator has already been started",
                    WorkerStateError,
                    self._c_name,
                    currentframe(),
                )
            self._set_data(key=self.__Keys.STATE, value=LifecycleState.STARTING)
        started: list[LifecycleProtocol] = []
        failures: list[tuple[object, BaseException]] = []
        for component in self._components:
            try:
                component.start()
                started.append(component)
            except Exception as error:
                failures.append((component, error))
                rollback: Optional[bool] = self._get_data(key=self.__Keys.ROLLBACK)
                if rollback:
                    for started_component in reversed(started):
                        try:
                            started_component.request_stop()
                            started_component.join()
                        except Exception as rollback_error:
                            failures.append((started_component, rollback_error))
                break
        if failures:
            self._set_data(key=self.__Keys.STATE, value=LifecycleState.FAILED)
            raise LifecycleError(failures)
        self._set_data(key=self.__Keys.STATE, value=LifecycleState.RUNNING)


class LifecycleRegistry(BData):
    """Register named lifecycle components and coordinate their dependencies."""

    # #[CONSTANTS]##############################################################
    class __Keys(object, metaclass=ReadOnlyClass):
        """Immutable keys for registry state."""

        COMPONENTS: str = "__components__"
        COORDINATOR: str = "__coordinator__"
        DEPENDENCIES: str = "__dependencies__"

    # #[CONSTRUCTOR]############################################################
    def __init__(self) -> None:
        """Initialise an empty lifecycle registry."""
        self._set_data(
            key=self.__Keys.COMPONENTS,
            value={},
            set_default_type=None,
        )
        self._set_data(
            key=self.__Keys.COORDINATOR,
            value=None,
            set_default_type=None,
        )
        self._set_data(
            key=self.__Keys.DEPENDENCIES,
            value={},
            set_default_type=None,
        )

    # #[PROTECTED PROPERTIES]###################################################
    @property
    def _components(self) -> Dict[str, LifecycleProtocol]:
        """Return the registered component map."""
        components: Optional[Dict[str, LifecycleProtocol]] = self._get_data(
            key=self.__Keys.COMPONENTS
        )
        if components is None:
            raise Raise.error(
                "Lifecycle registry components are not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return components

    @property
    def _dependencies(self) -> Dict[str, Tuple[str, ...]]:
        """Return the component dependency map."""
        dependencies: Optional[Dict[str, Tuple[str, ...]]] = self._get_data(
            key=self.__Keys.DEPENDENCIES
        )
        if dependencies is None:
            raise Raise.error(
                "Lifecycle registry dependencies are not initialized",
                ValueError,
                self._c_name,
                currentframe(),
            )
        return dependencies

    # #[PUBLIC PROPERTIES]######################################################
    @property
    def names(self) -> Tuple[str, ...]:
        """Return registered component names in insertion order.

        ### Returns:
        Tuple[str, ...] - Registered names.
        """
        return tuple(self._components)

    @property
    def state(self) -> LifecycleState:
        """Return the aggregate state of registered components.

        ### Returns:
        LifecycleState - Current registry state.
        """
        coordinator: Optional[LifecycleCoordinator] = self._get_data(
            key=self.__Keys.COORDINATOR
        )
        if coordinator is None:
            return LifecycleState.CREATED
        return coordinator.state

    # #[PUBLIC METHODS]#########################################################
    def component(self, name: str) -> LifecycleProtocol:
        """Return a registered component by name.

        ### Arguments:
        * name: str - Registered component name.

        ### Returns:
        LifecycleProtocol - Registered component.

        ### Raises:
        * WorkerStateError: If the name is not registered.
        """
        if name not in self._components:
            raise Raise.error(
                f"Lifecycle component is not registered: {name}",
                WorkerStateError,
                self._c_name,
                currentframe(),
            )
        return self._components[name]

    def join(self, timeout: float | None = None) -> None:
        """Wait for all registered components to finish.

        ### Arguments:
        * timeout: float | None - Shared maximum wait duration.
        """
        coordinator: Optional[LifecycleCoordinator] = self._get_data(
            key=self.__Keys.COORDINATOR
        )
        if coordinator is not None:
            coordinator.join(timeout)

    def register(
        self,
        name: str,
        component: LifecycleProtocol,
        depends_on: Sequence[str] = (),
    ) -> None:
        """Register one uniquely named lifecycle component.

        ### Arguments:
        * name: str - Non-empty component name.
        * component: LifecycleProtocol - Component to register.
        * depends_on: Sequence[str] - Names that must start first.

        ### Raises:
        * TypeError: If the component does not implement the protocol.
        * ValueError: If the name is empty or duplicated in dependencies.
        * WorkerStateError: If registration occurs after startup.
        """
        if self.state is not LifecycleState.CREATED:
            raise Raise.error(
                "Cannot register components after startup",
                WorkerStateError,
                self._c_name,
                currentframe(),
            )
        if not name:
            raise Raise.error(
                "Lifecycle component name must not be empty",
                ValueError,
                self._c_name,
                currentframe(),
            )
        if name in self._components:
            raise Raise.error(
                f"Lifecycle component is already registered: {name}",
                WorkerStateError,
                self._c_name,
                currentframe(),
            )
        dependency_names = tuple(depends_on)
        if len(set(dependency_names)) != len(dependency_names):
            raise Raise.error(
                f"Lifecycle component dependencies contain duplicates: {name}",
                ValueError,
                self._c_name,
                currentframe(),
            )
        if not isinstance(component, LifecycleProtocol):
            raise Raise.error(
                "Lifecycle component does not implement LifecycleProtocol",
                TypeError,
                self._c_name,
                currentframe(),
            )
        self._components[name] = component
        self._dependencies[name] = dependency_names

    def request_stop(self) -> None:
        """Request shutdown of all registered components."""
        coordinator: Optional[LifecycleCoordinator] = self._get_data(
            key=self.__Keys.COORDINATOR
        )
        if coordinator is not None:
            coordinator.request_stop()

    def start(self) -> None:
        """Start registered components according to their dependencies.

        ### Raises:
        * LifecycleError: If startup or rollback fails.
        * WorkerStateError: If dependencies are invalid or startup repeats.
        """
        if self.state is not LifecycleState.CREATED:
            raise Raise.error(
                "Lifecycle registry has already been started",
                WorkerStateError,
                self._c_name,
                currentframe(),
            )
        ordered_names = self._ordered_names()
        coordinator = LifecycleCoordinator(
            [self._components[name] for name in ordered_names]
        )
        self._set_data(key=self.__Keys.COORDINATOR, value=coordinator)
        coordinator.start()

    def unregister(self, name: str) -> None:
        """Remove a component before the registry starts.

        ### Arguments:
        * name: str - Registered component name.

        ### Raises:
        * WorkerStateError: If removal is invalid.
        """
        if self.state is not LifecycleState.CREATED:
            raise Raise.error(
                "Cannot unregister components after startup",
                WorkerStateError,
                self._c_name,
                currentframe(),
            )
        if name not in self._components:
            raise Raise.error(
                f"Lifecycle component is not registered: {name}",
                WorkerStateError,
                self._c_name,
                currentframe(),
            )
        if any(name in dependencies for dependencies in self._dependencies.values()):
            raise Raise.error(
                f"Lifecycle component is still required by another component: {name}",
                WorkerStateError,
                self._c_name,
                currentframe(),
            )
        del self._components[name]
        del self._dependencies[name]

    # #[PRIVATE METHODS]########################################################
    def _ordered_names(self) -> List[str]:
        """Return names in dependency-first topological order."""
        ordered: List[str] = []
        visiting: set[str] = set()
        visited: set[str] = set()

        def visit(name: str) -> None:
            if name in visited:
                return
            if name in visiting:
                raise Raise.error(
                    f"Lifecycle dependency cycle detected at: {name}",
                    WorkerStateError,
                    self._c_name,
                    currentframe(),
                )
            if name not in self._components:
                raise Raise.error(
                    f"Lifecycle dependency is not registered: {name}",
                    WorkerStateError,
                    self._c_name,
                    currentframe(),
                )
            visiting.add(name)
            for dependency in self._dependencies.get(name, ()):
                visit(dependency)
            visiting.remove(name)
            visited.add(name)
            ordered.append(name)

        for name in self._components:
            visit(name)
        return ordered


# #[EOF]########################################################################
