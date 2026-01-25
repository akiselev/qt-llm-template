# Testing Strategy

## Overview

The qt-llm-template uses pytest with pytest-qt for testing PySide6 applications. This document describes the testing philosophy, existing test infrastructure, and patterns for writing tests in this codebase.

**Current Status**: Phase 1 testing infrastructure is in place. Test fixtures for all Phase 1 core services (Container, EventBus, StateManager, ThemeManager) are configured and ready to use.

## Prerequisites

**Requires pytest-qt**: Install development dependencies to run tests:

```bash
pip install -e .[dev]
# or
uv sync --dev
```

## Testing Philosophy

The testing strategy follows a three-tier approach aligned with the project's architecture:

### Unit Tests

Test core logic in isolation: services, viewmodels, utilities, and data models.

**Characteristics**:
- Pure Python logic without Qt dependencies
- Fast execution (<1ms per test)
- Mock external dependencies
- Focus on business logic, algorithms, data transformations

**Example**: Testing EventBus subscription/unsubscription logic, Container resolution logic, Pydantic model validation.

### Integration Tests

Test UI components with real dependencies but mock external I/O.

**Characteristics**:
- Use real Phase 1 services (Container, EventBus, StateManager, ThemeManager)
- Test component interactions via events and state
- Mock file I/O, network, and external APIs
- Use pytest-qt for widget testing

**Example**: Testing that a button click publishes the correct event, a widget subscribes to state changes and updates UI, theme switching updates widget styles.

**Phase 1 Focus**: Most Phase 1+ tests will be integration tests, as the core infrastructure is designed for component interaction.

### E2E Tests (Future)

Test full workflows via MCP server interface.

**Characteristics**:
- Test complete user journeys
- Real application instance
- Test across multiple components
- Slower but high confidence

**Status**: Deferred to Phase 11. Phase 2-10 focus on unit and integration tests.

## Test Infrastructure

The test infrastructure is located in `tests/conftest.py` and provides reusable fixtures for all Phase 1 core services.

### Fixtures

All fixtures are imported from `conftest.py` automatically by pytest. Use them by adding parameters to your test functions.

#### `qapp` (session-scoped)

Provides a QApplication instance required for all Qt widget tests.

**Scope**: Session-scoped for performance. QApplication creation has ~50ms overhead, so reusing across tests improves speed.

**Usage**:
```python
def test_widget_creation(qapp):
    """Test that a widget can be created."""
    from PySide6.QtWidgets import QPushButton
    button = QPushButton("Click me")
    assert button.text() == "Click me"
```

**Note**: This fixture uses pytest-qt's `qapp_args` fixture internally.

#### `container` (function-scoped)

Provides a fresh Container with all Phase 1 services registered.

**Scope**: Function-scoped to ensure test isolation. Each test gets a new container with fresh service instances.

**Services registered**:
- EventBus (singleton)
- StateManager (singleton)
- ThemeManager (singleton, with dark and light themes registered)

**Usage**:
```python
def test_service_resolution(container):
    """Test that services can be resolved from container."""
    from app.core.events import EventBus
    event_bus = container.get(EventBus)
    assert event_bus is not None
```

#### `event_bus` (function-scoped)

Provides an EventBus instance from the container.

**Usage**:
```python
def test_event_publishing(event_bus):
    """Test that events can be published and received."""
    from dataclasses import dataclass
    from app.core.events import Event

    @dataclass(frozen=True)
    class TestEvent(Event):
        value: int

    received = []
    event_bus.subscribe(TestEvent, lambda e: received.append(e.value))
    event_bus.publish(TestEvent(value=42))

    assert received == [42]
```

#### `state_manager` (function-scoped)

Provides a StateManager instance from the container.

**Usage**:
```python
def test_state_slice(state_manager):
    """Test that state slices can be created and updated."""
    from pydantic import BaseModel

    class TestState(BaseModel):
        count: int = 0

    slice = state_manager.create_slice("test", TestState, TestState())
    assert slice.state.count == 0

    slice.update(count=5)
    assert slice.state.count == 5
```

#### `theme_manager` (function-scoped)

Provides a ThemeManager instance from the container with dark and light themes registered.

**Default theme**: Dark theme is set by default.

**Usage**:
```python
def test_theme_switching(theme_manager):
    """Test that themes can be switched."""
    assert theme_manager.current_theme_name == "dark"

    theme_manager.set_theme("light")
    assert theme_manager.current_theme_name == "light"

    qss = theme_manager.get_qss()
    assert qss  # QSS string is non-empty
```

## Test Organization

Tests are organized to mirror the application structure:

```
tests/
├── __init__.py
├── conftest.py              # Fixtures and pytest configuration
├── unit/                    # Unit tests (future)
│   ├── test_container.py
│   ├── test_events.py
│   └── test_state.py
├── integration/             # Integration tests (future)
│   ├── test_components.py
│   └── test_panels.py
└── e2e/                     # E2E tests (Phase 11+)
```

## Writing Tests

### Integration Test Example

Here's a complete example showing how to test a widget that uses Phase 1 services:

```python
# tests/integration/test_example_widget.py
import pytest
from PySide6.QtWidgets import QWidget, QPushButton, QVBoxLayout
from dataclasses import dataclass
from app.core.events import Event, EventBus
from app.core.state import StateManager
from pydantic import BaseModel


@dataclass(frozen=True)
class ButtonClicked(Event):
    """Event emitted when button is clicked."""
    button_id: str


class WidgetState(BaseModel):
    """State for example widget."""
    click_count: int = 0


class ExampleWidget(QWidget):
    """Example widget using Phase 1 services."""

    def __init__(self, event_bus: EventBus, state_manager: StateManager):
        super().__init__()
        self.event_bus = event_bus
        self.state = state_manager.create_slice("example", WidgetState, WidgetState())

        # UI
        self.button = QPushButton("Click me")
        layout = QVBoxLayout()
        layout.addWidget(self.button)
        self.setLayout(layout)

        # Connect
        self.button.clicked.connect(self._on_button_clicked)
        self.state.changed.connect(self._on_state_changed)

    def _on_button_clicked(self):
        """Handle button click."""
        self.event_bus.publish(ButtonClicked(button_id="main"))
        self.state.update(click_count=self.state.state.click_count + 1)

    def _on_state_changed(self, key: str, value: any):
        """Handle state change."""
        if key == "click_count":
            self.button.setText(f"Clicked {value} times")


def test_widget_publishes_event_on_click(qapp, event_bus, state_manager):
    """Test that widget publishes event when button is clicked."""
    events_received = []
    event_bus.subscribe(ButtonClicked, lambda e: events_received.append(e))

    widget = ExampleWidget(event_bus, state_manager)
    widget.button.click()

    assert len(events_received) == 1
    assert events_received[0].button_id == "main"


def test_widget_updates_state_on_click(qapp, event_bus, state_manager):
    """Test that widget updates state when button is clicked."""
    widget = ExampleWidget(event_bus, state_manager)

    assert widget.state.state.click_count == 0
    widget.button.click()
    assert widget.state.state.click_count == 1
    widget.button.click()
    assert widget.state.state.click_count == 2


def test_widget_ui_reflects_state(qapp, event_bus, state_manager):
    """Test that widget UI updates when state changes."""
    widget = ExampleWidget(event_bus, state_manager)

    assert widget.button.text() == "Click me"
    widget.button.click()
    assert widget.button.text() == "Clicked 1 times"
```

### Best Practices

**Fixture Scoping**:
- Use `qapp` for any test that creates Qt widgets
- Use `container` when testing service resolution or auto-wiring
- Use specific fixtures (`event_bus`, `state_manager`, `theme_manager`) when testing single services
- Function scope ensures test isolation for stateful services

**Event Testing**:
- Use frozen dataclasses for event definitions
- Subscribe before publishing
- Use lists to collect events: `events = []; event_bus.subscribe(Event, lambda e: events.append(e))`
- Remember to use `ScopedEventBus` in real widgets for automatic cleanup

**State Testing**:
- Define Pydantic models for state
- Test both read (`.state`) and update (`.update()`)
- Test signal emission: `state.changed.connect(handler)`
- Never mutate Pydantic models directly

**Widget Testing**:
- Always include `qapp` fixture
- Use `.click()` on buttons instead of manual signal emission
- Test both signal emissions and UI updates
- Use pytest-qt's `qtbot` for advanced widget testing (future)

## Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/integration/test_example_widget.py

# Run with verbose output
pytest -v

# Run with coverage
pytest --cov=app tests/

# Run tests matching pattern
pytest -k "test_widget"
```

## Current Status

**Phase 1**: Testing infrastructure complete. Fixtures ready.

**Next Steps** (Phase 2+):
- Add unit tests for existing Phase 1 components (Container, EventBus, StateManager, ThemeManager)
- Add integration tests for UI components as they are built
- Introduce `qtbot` fixture for advanced widget testing (click, keyboard, wait for signals)
- Add coverage targets and CI integration

## References

- **pytest documentation**: https://docs.pytest.org/
- **pytest-qt documentation**: https://pytest-qt.readthedocs.io/
- **PySide6 testing patterns**: See existing test examples in `tests/`
- **Project architecture**: See `docs/architecture.md` for Phase 1 service details
