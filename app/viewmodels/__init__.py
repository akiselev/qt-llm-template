"""MVVM ViewModel base classes for panel business logic.

This module provides the foundation for separating business logic from UI
using the Model-View-ViewModel pattern.

Usage:
    from app.viewmodels.base import BaseViewModel, observable, computed, command

    class CounterViewModel(BaseViewModel):
        count = observable(int, default=0)
        name = observable(str, default="")

        @computed("count")
        def doubled(self) -> int:
            return self.count * 2

        @command(can_execute=lambda self: self.count > 0)
        def decrement(self) -> None:
            self.count -= 1
"""

from app.viewmodels.base import (
    BaseViewModel,
    CollectionViewModel,
    Command,
    ObservableProperty,
    computed,
    observable,
    command,
)

__all__ = [
    "BaseViewModel",
    "CollectionViewModel",
    "Command",
    "ObservableProperty",
    "computed",
    "observable",
    "command",
]
