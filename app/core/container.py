"""Dependency injection container."""

from typing import Any, Callable, Dict, Type, TypeVar, get_type_hints

T = TypeVar("T")


class Container:
    """Type-safe dependency injection container.

    Usage:
        container = Container()
        container.register(EventBus, EventBus(), singleton=True)
        event_bus = container.get(EventBus)
    """

    def __init__(self) -> None:
        self._instances: Dict[type, object] = {}
        self._factories: Dict[type, Callable] = {}
        self._singletons: set[type] = set()

    def register(
        self,
        protocol: Type[T],
        implementation: Type[T] | T | Callable[[], T],
        *,
        singleton: bool = True,
    ) -> "Container":
        """Register a service.

        Args:
            protocol: The interface/protocol type
            implementation: Class, instance, or factory
            singleton: If True, only one instance created

        Returns:
            Self for chaining
        """
        if isinstance(implementation, type):
            # Class - create factory
            self._factories[protocol] = implementation
            if singleton:
                self._singletons.add(protocol)
        elif callable(implementation):
            # Factory function
            self._factories[protocol] = implementation
            if singleton:
                self._singletons.add(protocol)
        else:
            # Instance
            self._instances[protocol] = implementation
        return self

    def get(self, protocol: Type[T]) -> T:
        """Get a service instance.

        Args:
            protocol: The interface/protocol type

        Returns:
            Service instance

        Raises:
            KeyError: If service not registered
        """
        # Check for existing instance
        if protocol in self._instances:
            return self._instances[protocol]  # type: ignore

        # Create from factory
        if protocol in self._factories:
            instance = self._construct(self._factories[protocol])
            if protocol in self._singletons:
                self._instances[protocol] = instance
            return instance  # type: ignore

        raise KeyError(
            f"Service not registered: {protocol.__name__}. "
            f"Register with container.register({protocol.__name__}, implementation)"
        )

    def _construct(self, cls_or_factory: type | Callable) -> Any:
        """Construct with auto-wired dependencies."""
        if not isinstance(cls_or_factory, type):
            return cls_or_factory()

        # Inspect constructor
        try:
            hints = get_type_hints(cls_or_factory.__init__)
        except Exception:
            # If type hints fail, just construct without args
            return cls_or_factory()

        kwargs = {}
        for name, hint in hints.items():
            if name == "return":
                continue
            if hint in self._factories or hint in self._instances:
                kwargs[name] = self.get(hint)

        return cls_or_factory(**kwargs)


def create_container() -> Container:
    """Create and configure the application container.

    Returns:
        Configured container with core services
    """
    from app.core.events import EventBus
    from app.core.state import StateManager

    container = Container()

    # Core services
    container.register(EventBus, EventBus(), singleton=True)
    container.register(StateManager, StateManager(), singleton=True)

    return container
