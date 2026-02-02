"""Tests for MVVM base classes: BaseViewModel, observable, computed, command, CollectionViewModel."""

import pytest
from PySide6.QtCore import QObject

from app.core.events import Event, EventBus
from app.viewmodels.base import (
    BaseViewModel,
    CollectionViewModel,
    Command,
    ObservableProperty,
    _ComputedProperty,
    computed,
    command,
    observable,
)
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


class CounterViewModel(BaseViewModel):
    """Simple ViewModel used in tests."""

    count = observable(int, default=0)
    name = observable(str, default="")

    @computed("count")
    def doubled(self) -> int:
        return self.count * 2

    @computed("count", "name")
    def summary(self) -> str:
        return f"{self.name}: {self.count}"

    @command(can_execute=lambda self: self.count > 0)
    def decrement(self) -> None:
        self.count -= 1

    @command
    def increment(self) -> None:
        self.count += 1


@dataclass(frozen=True)
class CountChanged(Event):
    value: int


class EventPublishingViewModel(BaseViewModel):
    count = observable(int, default=0)

    def bump(self) -> None:
        self.count += 1
        self.publish_event(CountChanged(value=self.count))


# ---------------------------------------------------------------------------
# ObservableProperty tests
# ---------------------------------------------------------------------------


class TestObservableProperty:
    def test_default_value(self, qapp):
        vm = CounterViewModel()
        assert vm.count == 0
        assert vm.name == ""

    def test_set_emits_property_changed(self, qapp):
        vm = CounterViewModel()
        received = []
        vm.property_changed.connect(lambda n, v: received.append((n, v)))
        vm.count = 5
        assert ("count", 5) in received

    def test_no_emit_on_same_value(self, qapp):
        vm = CounterViewModel()
        vm.count = 0  # same as default
        received = []
        vm.property_changed.connect(lambda n, v: received.append((n, v)))
        vm.count = 0
        assert len(received) == 0

    def test_multiple_properties(self, qapp):
        vm = CounterViewModel()
        received = []
        vm.property_changed.connect(lambda n, v: received.append((n, v)))
        vm.count = 3
        vm.name = "hello"
        assert ("count", 3) in received
        assert ("name", "hello") in received

    def test_class_access_returns_descriptor(self, qapp):
        prop = CounterViewModel.count
        assert isinstance(prop, ObservableProperty)


# ---------------------------------------------------------------------------
# Computed property tests
# ---------------------------------------------------------------------------


class TestComputedProperty:
    def test_computed_value(self, qapp):
        vm = CounterViewModel()
        assert vm.doubled == 0
        vm.count = 5
        assert vm.doubled == 10

    def test_computed_emits_on_dependency_change(self, qapp):
        vm = CounterViewModel()
        received = []
        vm.property_changed.connect(lambda n, v: received.append((n, v)))
        vm.count = 3
        # Should have both "count" and "doubled" notifications
        names = [r[0] for r in received]
        assert "count" in names
        assert "doubled" in names
        doubled_val = [r[1] for r in received if r[0] == "doubled"][0]
        assert doubled_val == 6

    def test_computed_multi_dependency(self, qapp):
        vm = CounterViewModel()
        received = []
        vm.property_changed.connect(lambda n, v: received.append((n, v)))
        vm.name = "Alice"
        summary_vals = [r[1] for r in received if r[0] == "summary"]
        assert summary_vals[-1] == "Alice: 0"
        received.clear()
        vm.count = 7
        summary_vals = [r[1] for r in received if r[0] == "summary"]
        assert summary_vals[-1] == "Alice: 7"

    def test_computed_read_only(self, qapp):
        vm = CounterViewModel()
        with pytest.raises(AttributeError, match="Cannot set computed property"):
            vm.doubled = 99

    def test_computed_no_spurious_emit(self, qapp):
        """Computed should not emit if the derived value hasn't changed."""
        vm = CounterViewModel()
        vm.count = 0  # still 0
        received = []
        vm.property_changed.connect(lambda n, v: received.append((n, v)))
        # Setting count to 0 shouldn't trigger because old == new
        vm.count = 0
        assert len(received) == 0

    def test_class_access_returns_descriptor(self, qapp):
        prop = CounterViewModel.doubled
        assert isinstance(prop, _ComputedProperty)


# ---------------------------------------------------------------------------
# Command tests
# ---------------------------------------------------------------------------


class TestCommand:
    def test_command_executes(self, qapp):
        vm = CounterViewModel()
        vm.count = 5
        vm.decrement()
        assert vm.count == 4

    def test_command_blocked_by_can_execute(self, qapp):
        vm = CounterViewModel()
        assert vm.count == 0
        result = vm.decrement()
        assert result is None
        assert vm.count == 0  # unchanged

    def test_command_without_guard(self, qapp):
        vm = CounterViewModel()
        vm.increment()
        assert vm.count == 1

    def test_can_execute_check(self, qapp):
        vm = CounterViewModel()
        assert not vm.decrement.can_execute()
        vm.count = 1
        assert vm.decrement.can_execute()

    def test_can_execute_changed_signal(self, qapp):
        vm = CounterViewModel()
        received = []
        vm.can_execute_changed.connect(lambda name: received.append(name))
        vm.count = 1
        assert "decrement" in received
        assert "increment" in received

    def test_class_access_returns_descriptor(self, qapp):
        cmd = CounterViewModel.decrement
        assert isinstance(cmd, Command)


# ---------------------------------------------------------------------------
# BaseViewModel tests
# ---------------------------------------------------------------------------


class TestBaseViewModel:
    def test_bind_invokes_immediately(self, qapp):
        vm = CounterViewModel()
        vm.count = 10
        received = []
        vm.bind("count", lambda v: received.append(v))
        assert received == [10]

    def test_bind_tracks_changes(self, qapp):
        vm = CounterViewModel()
        received = []
        vm.bind("count", lambda v: received.append(v))
        assert received == [0]  # immediate
        vm.count = 3
        assert received == [0, 3]
        vm.count = 7
        assert received == [0, 3, 7]

    def test_unbind(self, qapp):
        vm = CounterViewModel()
        received = []
        unbind = vm.bind("count", lambda v: received.append(v))
        assert received == [0]
        unbind()
        vm.count = 99
        assert received == [0]  # no further updates

    def test_bind_many(self, qapp):
        vm = CounterViewModel()
        counts = []
        names = []
        unbind = vm.bind_many({
            "count": lambda v: counts.append(v),
            "name": lambda v: names.append(v),
        })
        assert counts == [0]
        assert names == [""]
        vm.count = 5
        vm.name = "test"
        assert counts == [0, 5]
        assert names == ["", "test"]
        unbind()
        vm.count = 99
        assert counts == [0, 5]

    def test_dispose(self, qapp):
        vm = CounterViewModel()
        received = []
        vm.bind("count", lambda v: received.append(v))
        assert received == [0]
        vm.dispose()
        vm.count = 42
        assert received == [0]

    def test_event_bus_integration(self, qapp):
        bus = EventBus()
        vm = EventPublishingViewModel(event_bus=bus)
        received = []
        bus.subscribe(CountChanged, lambda e: received.append(e.value))
        vm.bump()
        assert received == [1]
        vm.bump()
        assert received == [1, 2]

    def test_publish_event_without_bus(self, qapp):
        vm = EventPublishingViewModel()
        # Should not raise even without an event bus
        vm.bump()
        assert vm.count == 1

    def test_error_occurred_signal(self, qapp):
        vm = BaseViewModel()
        received = []
        vm.error_occurred.connect(lambda t, m: received.append((t, m)))
        vm.error_occurred.emit("Error", "Something went wrong")
        assert received == [("Error", "Something went wrong")]

    def test_parent_qobject(self, qapp):
        parent = QObject()
        vm = CounterViewModel(parent=parent)
        assert vm.parent() is parent


# ---------------------------------------------------------------------------
# CollectionViewModel tests
# ---------------------------------------------------------------------------


class TestCollectionViewModel:
    def test_initial_empty(self, qapp):
        vm = CollectionViewModel()
        assert vm.items == []
        assert vm.count == 0
        assert len(vm) == 0

    def test_add(self, qapp):
        vm = CollectionViewModel[str]()
        changes = []
        vm.items_changed.connect(lambda items: changes.append(list(items)))
        vm.add("a")
        assert vm.items == ["a"]
        assert vm.count == 1
        assert changes == [["a"]]

    def test_add_many(self, qapp):
        vm = CollectionViewModel[int]()
        vm.add_many([1, 2, 3])
        assert vm.items == [1, 2, 3]
        assert vm.count == 3

    def test_remove(self, qapp):
        vm = CollectionViewModel[str]()
        vm.add_many(["a", "b", "c"])
        vm.remove("b")
        assert vm.items == ["a", "c"]

    def test_remove_missing_raises(self, qapp):
        vm = CollectionViewModel[str]()
        with pytest.raises(ValueError):
            vm.remove("missing")

    def test_remove_where(self, qapp):
        vm = CollectionViewModel[int]()
        vm.add_many([1, 2, 3, 4, 5])
        removed = vm.remove_where(lambda x: x % 2 == 0)
        assert removed == 2
        assert vm.items == [1, 3, 5]

    def test_remove_where_no_match(self, qapp):
        vm = CollectionViewModel[int]()
        vm.add_many([1, 3, 5])
        removed = vm.remove_where(lambda x: x % 2 == 0)
        assert removed == 0

    def test_replace(self, qapp):
        vm = CollectionViewModel[str]()
        vm.add("old")
        vm.replace(["new1", "new2"])
        assert vm.items == ["new1", "new2"]

    def test_clear(self, qapp):
        vm = CollectionViewModel[str]()
        vm.add_many(["a", "b"])
        changes = []
        vm.items_changed.connect(lambda items: changes.append(list(items)))
        vm.clear()
        assert vm.items == []
        assert changes == [[]]

    def test_clear_empty_no_emit(self, qapp):
        vm = CollectionViewModel()
        changes = []
        vm.items_changed.connect(lambda items: changes.append(list(items)))
        vm.clear()
        assert len(changes) == 0

    def test_contains(self, qapp):
        vm = CollectionViewModel[str]()
        vm.add("hello")
        assert "hello" in vm
        assert "world" not in vm

    def test_iter(self, qapp):
        vm = CollectionViewModel[int]()
        vm.add_many([10, 20, 30])
        assert list(vm) == [10, 20, 30]

    def test_property_changed_for_items(self, qapp):
        vm = CollectionViewModel[str]()
        received = []
        vm.property_changed.connect(lambda n, v: received.append(n))
        vm.add("x")
        assert "items" in received
