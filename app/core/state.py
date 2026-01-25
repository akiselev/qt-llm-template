"""State management with observable state slices."""

import logging
from typing import Any, Dict, Generic, Optional, Type, TypeVar

from pydantic import BaseModel
from PySide6.QtCore import QObject, Signal

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)


def clamp_state_value(
    value: int, min_val: int, max_val: int, component: str, field: str
) -> int:
    """Clamp a state value to a valid range with logging.

    Args:
        value: Value to clamp
        min_val: Minimum allowed value
        max_val: Maximum allowed value
        component: Component name for logging
        field: Field name for logging

    Returns:
        Clamped value within [min_val, max_val]
    """
    clamped = max(min_val, min(value, max_val))
    if clamped != value:
        logger.warning(
            f"{component} {field} clamped from {value} to {clamped}"
        )
    return clamped


class StateSlice(QObject, Generic[T]):
    """Observable state slice backed by Pydantic model.

    Usage:
        # Define state model
        class WindowState(BaseModel):
            width: int = 1200
            height: int = 800

        # Create state slice
        slice = StateSlice(WindowState())

        # Read state
        width = slice.state.width

        # Update state
        slice.update(width=1400)

        # Listen to changes
        slice.changed.connect(lambda k, v: print(f"{k} = {v}"))
    """

    changed = Signal(str, object)  # property_name, new_value
    replaced = Signal(object)  # entire new state

    def __init__(self, initial: T, parent: Optional[QObject] = None):
        super().__init__(parent)
        self._state = initial

    @property
    def state(self) -> T:
        """Get current state (immutable)."""
        return self._state

    def update(self, **changes: Any) -> None:
        """Update state properties.

        Args:
            **changes: Property names and new values
        """
        new_state = self._state.model_copy(update=changes)
        old_state = self._state
        self._state = new_state

        for key, value in changes.items():
            if getattr(old_state, key, None) != value:
                self.changed.emit(key, value)

    def replace(self, new_state: T) -> None:
        """Replace entire state.

        Args:
            new_state: New state instance
        """
        self._state = new_state
        self.replaced.emit(new_state)

    def get(self, key: str, default: Any = None) -> Any:
        """Get a state property.

        Args:
            key: Property name
            default: Default value if property doesn't exist

        Returns:
            Property value or default
        """
        return getattr(self._state, key, default)


class StateManager:
    """Manages application state with multiple slices.

    Usage:
        manager = StateManager()

        # Create state slice
        window_state = manager.create_slice("window", WindowState, WindowState())

        # Access state
        width = window_state.state.width
    """

    def __init__(self) -> None:
        self._slices: Dict[str, StateSlice] = {}

    def create_slice(
        self, name: str, model: Type[T], initial: Optional[T] = None
    ) -> StateSlice[T]:
        """Create or get a state slice.

        Args:
            name: Unique name for the slice
            model: Pydantic model class
            initial: Initial state (or create default)

        Returns:
            StateSlice instance
        """
        if name in self._slices:
            return self._slices[name]  # type: ignore

        if initial is None:
            initial = model()

        slice_obj: StateSlice[T] = StateSlice(initial)
        self._slices[name] = slice_obj

        return slice_obj

    def get_slice(self, name: str) -> Optional[StateSlice]:
        """Get an existing state slice by name.

        Args:
            name: Slice name

        Returns:
            StateSlice or None if not found
        """
        return self._slices.get(name)
