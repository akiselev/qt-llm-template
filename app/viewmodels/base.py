"""MVVM base classes: BaseViewModel, observable properties, commands, and bindings.

This module provides the foundation for the Model-View-ViewModel pattern:

- **ObservableProperty**: Descriptor that emits signals on value change
- **observable()**: Factory for creating observable properties
- **computed()**: Decorator for read-only derived properties
- **command()**: Decorator for executable actions with can_execute guard
- **BaseViewModel**: Base class with property change notification and error signals
- **CollectionViewModel**: ViewModel for managing observable collections

Usage:
    class MyViewModel(BaseViewModel):
        count = observable(int, default=0)
        name = observable(str, default="")

        @computed("count")
        def doubled(self) -> int:
            return self.count * 2

        @command(can_execute=lambda self: self.count > 0)
        def decrement(self) -> None:
            self.count -= 1

    # In widget code:
    vm = MyViewModel()
    vm.bind("count", lambda c: label.setText(str(c)))
    vm.count = 5  # triggers property_changed signal and bound callbacks
"""

import logging
from typing import (
    Any,
    Callable,
    Generic,
    List,
    Optional,
    Sequence,
    Type,
    TypeVar,
    Union,
)

from PySide6.QtCore import QObject, Signal

logger = logging.getLogger(__name__)

T = TypeVar("T")


# ---------------------------------------------------------------------------
# ObservableProperty descriptor
# ---------------------------------------------------------------------------


class ObservableProperty(Generic[T]):
    """Descriptor for observable ViewModel properties.

    Emits ``property_changed(name, value)`` on the owning :class:`BaseViewModel`
    whenever the value changes.  Equality is checked before emitting so that
    setting the same value twice does not produce a spurious notification.

    Usage:
        class MyViewModel(BaseViewModel):
            count = ObservableProperty(int, default=0)
            name = ObservableProperty(str, default="")

    You will usually use the :func:`observable` factory instead of
    instantiating this class directly.
    """

    def __init__(self, type_: Type[T], default: T = None) -> None:  # type: ignore[assignment]
        self.type_ = type_
        self.default = default
        self.name: str = ""
        self.attr_name: str = ""

    def __set_name__(self, owner: type, name: str) -> None:
        self.name = name
        self.attr_name = f"_prop_{name}"

    def __get__(self, obj: Optional["BaseViewModel"], objtype: type = None) -> Any:
        if obj is None:
            return self
        return getattr(obj, self.attr_name, self.default)

    def __set__(self, obj: "BaseViewModel", value: T) -> None:
        old_value = getattr(obj, self.attr_name, self.default)
        if old_value != value:
            setattr(obj, self.attr_name, value)
            obj.property_changed.emit(self.name, value)


def observable(type_: Type[T], default: T = None) -> Any:  # type: ignore[assignment]
    """Create an observable property on a ViewModel.

    Args:
        type_: The expected value type (used for documentation/tooling).
        default: Default value when the property has not been set.

    Returns:
        An :class:`ObservableProperty` descriptor.

    Usage:
        class CounterViewModel(BaseViewModel):
            count = observable(int, default=0)
            name = observable(str, default="")
    """
    return ObservableProperty(type_, default)


# ---------------------------------------------------------------------------
# Computed property decorator
# ---------------------------------------------------------------------------


class _ComputedProperty:
    """Descriptor for computed (derived) read-only properties.

    The decorated method is re-evaluated and the result emitted via
    ``property_changed`` whenever any of its dependency properties change.
    The value is cached and only recomputed when a dependency changes.

    Usage:
        class MyViewModel(BaseViewModel):
            count = observable(int, default=0)

            @computed("count")
            def doubled(self) -> int:
                return self.count * 2
    """

    def __init__(self, deps: Sequence[str], func: Callable[..., Any]) -> None:
        self.deps = tuple(deps)
        self.func = func
        self.name: str = ""
        self.cache_attr: str = ""
        self.dirty_attr: str = ""

    def __set_name__(self, owner: type, name: str) -> None:
        self.name = name
        self.cache_attr = f"_computed_cache_{name}"
        self.dirty_attr = f"_computed_dirty_{name}"
        # Register this computed property on the class so BaseViewModel.__init__
        # can wire up dependency tracking.
        if not hasattr(owner, "_computed_properties"):
            owner._computed_properties = {}
        owner._computed_properties[name] = self

    def __get__(self, obj: Optional["BaseViewModel"], objtype: type = None) -> Any:
        if obj is None:
            return self
        if getattr(obj, self.dirty_attr, True):
            value = self.func(obj)
            setattr(obj, self.cache_attr, value)
            setattr(obj, self.dirty_attr, False)
            return value
        return getattr(obj, self.cache_attr)

    def __set__(self, obj: Any, value: Any) -> None:
        raise AttributeError(
            f"Cannot set computed property '{self.name}'. "
            "Computed properties are read-only."
        )

    def invalidate(self, obj: "BaseViewModel") -> None:
        """Mark as dirty, recompute, and emit if changed."""
        old_value = getattr(obj, self.cache_attr, _SENTINEL)
        setattr(obj, self.dirty_attr, True)
        new_value = self.__get__(obj)
        if old_value is _SENTINEL or old_value != new_value:
            obj.property_changed.emit(self.name, new_value)


_SENTINEL = object()


def computed(*deps: str) -> Callable:
    """Decorator to create a computed (derived) read-only property.

    Args:
        *deps: Names of observable properties this computed value depends on.
            When any dependency changes, the computed value is recalculated.

    Returns:
        A descriptor that caches and auto-updates.

    Usage:
        class MyViewModel(BaseViewModel):
            count = observable(int, default=0)

            @computed("count")
            def doubled(self) -> int:
                return self.count * 2
    """

    def decorator(func: Callable) -> _ComputedProperty:
        return _ComputedProperty(deps, func)

    return decorator


# ---------------------------------------------------------------------------
# Command pattern
# ---------------------------------------------------------------------------


class Command:
    """Wraps a ViewModel method with an optional ``can_execute`` guard.

    When called, checks ``can_execute`` first.  The ``can_execute_changed``
    signal on the owning ViewModel is emitted whenever a property changes,
    so that UI can re-evaluate button enabled states.

    Usage:
        class MyViewModel(BaseViewModel):
            count = observable(int, default=0)

            @command(can_execute=lambda self: self.count > 0)
            def decrement(self) -> None:
                self.count -= 1

        # In widget code:
        vm.decrement()           # executes if can_execute is True
        vm.decrement.can_execute(vm)  # check if executable
    """

    def __init__(
        self,
        func: Callable,
        can_execute: Optional[Callable[..., bool]] = None,
    ) -> None:
        self.func = func
        self._can_execute = can_execute
        self.name: str = ""

    def __set_name__(self, owner: type, name: str) -> None:
        self.name = name
        if not hasattr(owner, "_commands"):
            owner._commands = {}
        owner._commands[name] = self

    def __get__(self, obj: Optional["BaseViewModel"], objtype: type = None) -> Any:
        if obj is None:
            return self
        return BoundCommand(self, obj)

    def can_execute(self, obj: "BaseViewModel") -> bool:
        """Check whether the command can currently execute.

        Args:
            obj: The ViewModel instance.

        Returns:
            True if the command can execute.
        """
        if self._can_execute is None:
            return True
        return self._can_execute(obj)


class BoundCommand:
    """A Command bound to a specific ViewModel instance.

    Returned by ``Command.__get__`` so that ``vm.my_command()`` works
    naturally as a method call.
    """

    def __init__(self, command: Command, obj: "BaseViewModel") -> None:
        self._command = command
        self._obj = obj

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        """Execute the command if ``can_execute`` permits.

        Returns:
            The return value of the wrapped function, or ``None`` if
            execution was blocked.
        """
        if not self._command.can_execute(self._obj):
            logger.debug(
                "Command '%s' blocked by can_execute", self._command.name
            )
            return None
        return self._command.func(self._obj, *args, **kwargs)

    def can_execute(self) -> bool:
        """Check whether this command can currently execute.

        Returns:
            True if executable.
        """
        return self._command.can_execute(self._obj)


def command(
    func: Optional[Callable] = None,
    *,
    can_execute: Optional[Callable[..., bool]] = None,
) -> Any:
    """Decorator to create a command on a ViewModel.

    Can be used with or without arguments::

        @command
        def save(self) -> None: ...

        @command(can_execute=lambda self: self.is_dirty)
        def save(self) -> None: ...

    Args:
        func: The method to wrap (when used without parentheses).
        can_execute: Optional guard predicate receiving the ViewModel instance.

    Returns:
        A :class:`Command` descriptor.
    """
    if func is not None:
        # @command without parentheses
        return Command(func)
    # @command(...) with arguments
    def decorator(fn: Callable) -> Command:
        return Command(fn, can_execute=can_execute)
    return decorator


# ---------------------------------------------------------------------------
# BaseViewModel
# ---------------------------------------------------------------------------


class BaseViewModel(QObject):
    """Base class for all ViewModels.

    Provides:
    - ``property_changed(name, value)`` signal for observable properties
    - ``error_occurred(title, message)`` signal for error reporting
    - ``can_execute_changed(command_name)`` signal for command state updates
    - ``bind()`` for subscribing to property changes
    - ``publish_event()`` for EventBus integration
    - Automatic wiring of computed property dependencies

    Usage:
        class CounterViewModel(BaseViewModel):
            count = observable(int, default=0)

            @computed("count")
            def doubled(self) -> int:
                return self.count * 2

            @command(can_execute=lambda self: self.count > 0)
            def decrement(self) -> None:
                self.count -= 1

        vm = CounterViewModel()
        vm.bind("count", lambda v: print(f"count={v}"))
        vm.count = 5  # prints "count=5"
        print(vm.doubled)  # prints 10
    """

    property_changed = Signal(str, object)  # property_name, new_value
    error_occurred = Signal(str, str)  # title, message
    can_execute_changed = Signal(str)  # command_name

    def __init__(
        self,
        parent: Optional[QObject] = None,
        event_bus: Optional[Any] = None,
    ) -> None:
        super().__init__(parent)
        self._event_bus = event_bus
        self._bindings: List[Callable[[], None]] = []
        self._wire_computed_properties()
        self._wire_command_notifications()

    # -- Computed property wiring -------------------------------------------

    def _wire_computed_properties(self) -> None:
        """Connect property_changed to invalidate computed properties."""
        computed_props: dict[str, _ComputedProperty] = getattr(
            type(self), "_computed_properties", {}
        )
        if not computed_props:
            return

        def _on_property_changed(name: str, _value: object) -> None:
            for cp in computed_props.values():
                if name in cp.deps:
                    cp.invalidate(self)

        self.property_changed.connect(_on_property_changed)

    # -- Command notification wiring ----------------------------------------

    def _wire_command_notifications(self) -> None:
        """Emit can_execute_changed for commands when properties change."""
        commands: dict[str, Command] = getattr(type(self), "_commands", {})
        if not commands:
            return

        def _on_property_changed_for_commands(
            _name: str, _value: object
        ) -> None:
            for cmd_name in commands:
                self.can_execute_changed.emit(cmd_name)

        self.property_changed.connect(_on_property_changed_for_commands)

    # -- Event bus integration ----------------------------------------------

    def publish_event(self, event: Any) -> None:
        """Publish an event via the EventBus (if available).

        Args:
            event: The event instance to publish.
        """
        if self._event_bus:
            self._event_bus.publish(event)

    # -- Property binding ---------------------------------------------------

    def bind(
        self, property_name: str, callback: Callable[[Any], None]
    ) -> Callable[[], None]:
        """Bind a callback to changes of a specific property.

        The callback is invoked immediately with the current value (so the UI
        is initialised) and then again whenever the property changes.

        Args:
            property_name: Name of the observable or computed property.
            callback: Called with the new value.

        Returns:
            An unbind function.  Call it to remove the binding.

        Usage:
            unbind = vm.bind("count", lambda c: label.setText(str(c)))
            # later:
            unbind()
        """
        # Invoke immediately with current value
        current = getattr(self, property_name, None)
        callback(current)

        def _handler(name: str, value: object) -> None:
            if name == property_name:
                callback(value)

        self.property_changed.connect(_handler)

        def unbind() -> None:
            try:
                self.property_changed.disconnect(_handler)
            except RuntimeError:
                pass  # already disconnected

        self._bindings.append(unbind)
        return unbind

    def bind_many(
        self, bindings: dict[str, Callable[[Any], None]]
    ) -> Callable[[], None]:
        """Bind multiple properties at once.

        Args:
            bindings: Mapping of property names to callbacks.

        Returns:
            An unbind-all function.

        Usage:
            unbind = vm.bind_many({
                "count": lambda c: count_label.setText(str(c)),
                "name": lambda n: name_label.setText(n),
            })
        """
        unbinders = [self.bind(name, cb) for name, cb in bindings.items()]

        def unbind_all() -> None:
            for u in unbinders:
                u()

        return unbind_all

    def dispose(self) -> None:
        """Remove all bindings.  Call when the ViewModel is no longer needed."""
        for unbind in self._bindings:
            unbind()
        self._bindings.clear()


# ---------------------------------------------------------------------------
# CollectionViewModel
# ---------------------------------------------------------------------------


class CollectionViewModel(BaseViewModel, Generic[T]):
    """ViewModel for managing an observable collection of items.

    Provides add/remove/clear operations that emit change notifications.
    The ``items`` property is observable and triggers ``property_changed``
    and ``items_changed`` signals.

    Usage:
        class TodoListViewModel(CollectionViewModel[str]):
            pass

        vm = TodoListViewModel()
        vm.items_changed.connect(lambda items: print(len(items)))
        vm.add("Buy milk")
        vm.add("Walk dog")
        vm.remove("Buy milk")
    """

    items_changed = Signal(list)  # emitted with full list after mutations

    items = observable(list, default=[])

    def add(self, item: T) -> None:
        """Append an item to the collection.

        Args:
            item: Item to add.
        """
        new_items = list(self.items) + [item]
        self.items = new_items
        self.items_changed.emit(list(self.items))

    def add_many(self, new_items: Sequence[T]) -> None:
        """Append multiple items to the collection.

        Args:
            new_items: Items to add.
        """
        merged = list(self.items) + list(new_items)
        self.items = merged
        self.items_changed.emit(list(self.items))

    def remove(self, item: T) -> None:
        """Remove the first occurrence of an item.

        Args:
            item: Item to remove.

        Raises:
            ValueError: If the item is not in the collection.
        """
        current = list(self.items)
        current.remove(item)
        self.items = current
        self.items_changed.emit(list(self.items))

    def remove_where(self, predicate: Callable[[T], bool]) -> int:
        """Remove all items matching a predicate.

        Args:
            predicate: Function returning True for items to remove.

        Returns:
            Number of items removed.
        """
        old = list(self.items)
        new = [i for i in old if not predicate(i)]
        removed = len(old) - len(new)
        if removed:
            self.items = new
            self.items_changed.emit(list(self.items))
        return removed

    def replace(self, items: Sequence[T]) -> None:
        """Replace the entire collection.

        Args:
            items: New items list.
        """
        self.items = list(items)
        self.items_changed.emit(list(self.items))

    def clear(self) -> None:
        """Remove all items from the collection."""
        if self.items:
            self.items = []
            self.items_changed.emit([])

    @property
    def count(self) -> int:
        """Number of items in the collection."""
        return len(self.items) if self.items else 0

    def __len__(self) -> int:
        return self.count

    def __iter__(self):
        return iter(self.items or [])

    def __contains__(self, item: T) -> bool:  # type: ignore[override]
        return item in (self.items or [])
