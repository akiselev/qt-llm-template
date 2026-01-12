# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is **qt-llm-template** - a PySide6 (Qt for Python) application template specifically designed to be LLM-friendly. The goal is to provide a clean, well-architected starting point for building desktop applications with clear patterns that LLMs can understand and extend.

The template implements a VSCode-inspired architecture with modern patterns: dependency injection, event bus, reactive state management, and a theming system.

## Running the Application

```bash
# Install dependencies (first time only)
uv sync
# or: pip install -e .

# Run the application
python app.py
# or: uv run app.py
# or: python -m app.main
```

## Development Commands

```bash
# Run tests
pytest

# Run specific test file
pytest tests/test_specific.py

# Run with coverage
pytest --cov=app tests/

# Format code
black app/ tests/

# Lint code
ruff check app/ tests/

# Type check (when mypy is added)
mypy app/
```

## High-Level Architecture

### Three-Tier Design

The template follows a clear separation of concerns:

1. **Core Infrastructure** (`app/core/`) - Cross-cutting concerns that all features use
2. **Application Layer** (`app/`) - Main window, configuration, and application setup
3. **Components/Panels** (future: `app/components/`, `app/panels/`) - Reusable UI elements

### Dependency Injection (DI) Container

The `Container` class (`app/core/container.py`) is the heart of the architecture. It provides type-safe service resolution and auto-wiring.

**Key concept**: Services are registered once at startup in `create_container()` and then retrieved by type throughout the application. This eliminates global state and makes testing easier.

```python
# Registration (in create_container)
container.register(EventBus, EventBus(), singleton=True)

# Retrieval (anywhere)
event_bus = container.get(EventBus)

# Auto-wiring: If a class constructor has type hints, the container will
# automatically inject registered dependencies
```

The container supports three registration patterns:
- Instance registration: `container.register(EventBus, event_bus_instance)`
- Class registration: `container.register(EventBus, EventBus)` - creates instance on first get
- Factory registration: `container.register(EventBus, lambda: EventBus())`

### Event Bus Pattern

The `EventBus` (`app/core/events.py`) provides type-safe publish/subscribe communication between components without tight coupling.

**Key concept**: Events are immutable dataclasses (frozen). Publishers don't know about subscribers. This makes the system highly decoupled and testable.

```python
# Define event
@dataclass(frozen=True)
class DocumentOpened(Event):
    path: str

# Subscribe
event_bus.subscribe(DocumentOpened, self._handle_document_opened)

# Publish
event_bus.publish(DocumentOpened(path="/some/path"))
```

**Important**: Use `ScopedEventBus` in widgets/QObjects to get automatic cleanup when the widget is destroyed. This prevents memory leaks:

```python
# In a QWidget
scoped = self.event_bus.scoped(self)
scoped.subscribe(DocumentOpened, self._handle_document_opened)
# Automatically unsubscribes when widget is destroyed
```

### State Management

The `StateManager` and `StateSlice` (`app/core/state.py`) provide reactive state backed by Pydantic models.

**Key concept**: State is defined as Pydantic models (type-safe, validated). State slices emit Qt signals when properties change, allowing UI to react automatically.

```python
# Define state model
class WindowState(BaseModel):
    width: int = 1200
    height: int = 800

# Create slice
window_state = state_manager.create_slice("window", WindowState, WindowState())

# Read state
width = window_state.state.width

# Update state (emits changed signal)
window_state.update(width=1400)

# React to changes
window_state.changed.connect(lambda key, val: print(f"{key} changed to {val}"))
```

**Why Pydantic**: Type safety, automatic validation, JSON serialization, and immutability (via `model_copy`). State updates create new instances rather than mutating existing ones.

### Theme System

The `ThemeManager` (`app/theme/manager.py`) provides runtime theme switching with semantic color tokens.

**Key concept**: Themes are Pydantic models defining colors, fonts, and spacing. The manager generates QSS (Qt Style Sheets) from these tokens, enabling consistent styling across the app.

```python
# Themes defined in app/theme/dark.py and app/theme/light.py
theme_manager.register(dark_theme)
theme_manager.set_theme("dark")

# Get QSS to apply
qss = theme_manager.get_qss()
widget.setStyleSheet(qss)

# React to theme changes
theme_manager.theme_changed.connect(self._on_theme_changed)
```

## Important Patterns for LLMs

### Service Registration Pattern

When adding new services (data access, business logic, external integrations):

1. Define the service interface/class in appropriate location (`app/services/protocols.py` for protocols)
2. Register it in `create_container()` in `app/core/container.py`
3. Inject it via constructor parameters with type hints
4. The container will automatically wire dependencies

```python
# In create_container()
container.register(FileService, LocalFileService(), singleton=True)

# In consuming class
class MyWidget(QWidget):
    def __init__(self, file_service: FileService):
        self.file_service = file_service
```

### Event-Driven Communication Pattern

When components need to communicate:

1. Define event as frozen dataclass in `app/core/events.py` or relevant module
2. Publisher calls `event_bus.publish(EventName(...))`
3. Subscribers call `event_bus.subscribe(EventName, handler)`
4. Use `scoped()` in QObjects/QWidgets for automatic cleanup

**Do not** pass event_bus through constructor if you just need to publish - get it from container instead.

### State Slice Pattern

When you need persisted or shared state:

1. Define state as Pydantic model in `app/config.py` or relevant module
2. Create slice in `StateManager`: `state_manager.create_slice(name, Model, initial)`
3. Read via `.state` property
4. Update via `.update(**changes)` method
5. Subscribe to changes via `.changed` signal

### MainWindow Integration Pattern

The `MainWindow` (`app/main_window.py`) gets the container injected and retrieves services:

```python
def __init__(self, container: Container):
    self.container = container
    self.event_bus = container.get(EventBus)
    self.state_manager = container.get(StateManager)
    self.theme_manager = container.get(ThemeManager)
```

This is the entry point where major UI components are composed together. When adding panels or major UI sections, they should be instantiated here and integrated into the layout.

## Code Organization Principles

### Where Things Go

- **Core infrastructure** → `app/core/` (event bus, DI, state management, etc.)
- **Services** (future) → `app/services/` (file I/O, storage, notifications, etc.)
- **ViewModels** (future) → `app/viewmodels/` (MVVM pattern, business logic separated from UI)
- **Reusable components** (future) → `app/components/` (buttons, inputs, dialogs, etc.)
- **Panels** (future) → `app/panels/` (sidebar panels, major UI sections)
- **Configuration** → `app/config.py` (Pydantic models for app config and state)
- **Theme definitions** → `app/theme/` (theme models and QSS generation)
- **Tests** → `tests/` (mirror app structure: `tests/core/`, `tests/components/`, etc.)

### Imports and Dependencies

- Use absolute imports: `from app.core.events import EventBus`
- Core modules should not import from higher layers (e.g., `core/` shouldn't import from `components/`)
- Keep dependency flow downward: UI → ViewModels → Services → Core
- Avoid circular imports by using protocols/interfaces

### Type Hints

All public APIs must have complete type hints. This helps LLMs understand interfaces and enables static analysis:

```python
def create_slice(
    self, name: str, model: Type[T], initial: Optional[T] = None
) -> StateSlice[T]:
    """Create or get a state slice."""
```

### Docstrings

Use Google-style docstrings with usage examples for public APIs. This is critical for LLM comprehension:

```python
def subscribe(
    self,
    event_type: Type[E],
    handler: Callable[[E], None],
    *,
    weak: bool = False,
) -> Callable[[], None]:
    """Subscribe to an event type.

    Args:
        event_type: The event class to subscribe to
        handler: Callback function
        weak: If True, use weak reference (auto-cleanup)

    Returns:
        Unsubscribe function
    """
```

## Key Files to Understand

When working on this codebase, read these files to understand the architecture:

1. **`app/core/container.py`** - DI system, service registration
2. **`app/core/events.py`** - Event bus, pub/sub pattern
3. **`app/core/state.py`** - State management, reactive slices
4. **`app/theme/manager.py`** - Theme system, QSS generation
5. **`app/main.py`** - Application entry point, service setup
6. **`app/main_window.py`** - Main window, shows integration of all systems
7. **`docs/architecture.md`** - Detailed architecture documentation
8. **`docs/llm-interface.md`** - API design patterns for LLMs

## Design Documentation

This template is extensively documented in the `docs/` directory:

- **`architecture.md`** - Proposed architecture with code examples for all core systems
- **`existing-concerns.md`** - Cross-cutting concerns to redesign (from colonial-gui)
- **`new-concerns.md`** - New cross-cutting concerns to implement (i18n, undo/redo, plugins, etc.)
- **`llm-interface.md`** - API design patterns specifically for LLM agents
- **`design-system.md`** - Complete component library specification (50+ components)
- **`ide-features.md`** - VSCode-like IDE features specification
- **`claude-agents.md`** - Claude subagents and skills to build

**Before implementing new features**, read the relevant docs to understand the intended design patterns.

## Common Tasks

### Adding a New Core Service

1. Read `docs/llm-interface.md` section "Adding a New Service"
2. Define protocol in `app/services/protocols.py`
3. Implement in `app/services/your_service.py`
4. Register in `create_container()` in `app/core/container.py`
5. Create mock in `app/services/testing.py` for unit tests
6. Write tests in `tests/unit/test_your_service.py`

### Adding UI Components

1. Read `docs/design-system.md` for component specifications
2. Create in `app/components/your_component.py`
3. Use theme tokens via `theme_manager.current.colors`, `.fonts`, etc.
4. Follow the component patterns (props via `__init__`, signals for events)
5. Write integration tests in `tests/integration/test_your_component.py`

### Adding a Panel

1. Read `docs/ide-features.md` for panel patterns
2. Create panel class inheriting from `QWidget` (or future `BasePanel`)
3. Create associated ViewModel if needed in `app/viewmodels/`
4. Register in `MainWindow`
5. Add activity bar item if it's a sidebar panel
6. Write tests

### Modifying the Theme System

1. Theme definitions are in `app/theme/dark.py` and `app/theme/light.py`
2. Theme models are in `app/theme/base.py`
3. QSS generation is in `app/theme/manager.py`
4. Use semantic tokens (e.g., `colors.accent`, not hardcoded `#007acc`)
5. Test both dark and light themes

## Testing Philosophy

- **Unit tests**: Test core logic in isolation (services, viewmodels, utilities)
- **Integration tests**: Test UI components with real dependencies (but mock external I/O)
- **E2E tests**: Test full workflows via MCP server (future)

Use pytest fixtures for common setup (QApplication, container, mock services).

## TODO and Roadmap

See `TODO.md` for a comprehensive, prioritized list of ~400 tasks organized into 16 phases. The project is currently in Phase 1 (Core Infrastructure) with EventBus, DI Container, StateManager, and ThemeManager implemented.

Next phases: Core UI components (Phase 2), Input components (Phase 3), Data display (Phase 4).

## Questions and Clarifications

If architectural decisions are unclear, refer to `docs/questions.md` which contains clarifying questions about scope, features, and design choices. Many decisions are documented inline there.

## Working with LLM Agents

This template is designed for LLM-assisted development:

- **Explicit over implicit**: All patterns are explicitly documented
- **Type hints everywhere**: LLMs can infer interfaces from types
- **Examples in docstrings**: Every public API shows usage
- **Consistent naming**: Predictable patterns (e.g., `*Manager`, `*Service`, `*Model`)
- **Declarative over imperative**: Pydantic models, dataclass events, etc.

When proposing changes, follow these established patterns. If you need to deviate, explain why and update this file.

## Git Workflow

Current branch: `master` (main development branch)

When committing:
- Use conventional commit messages: `feat:`, `fix:`, `refactor:`, `test:`, `docs:`, `chore:`
- Include co-author: `Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>`
- Run `black` and `ruff` before committing

## Python and Qt Notes

- **Python version**: 3.11+ required
- **PySide6 (Qt 6)**: Official Python bindings for Qt
- **Pydantic v2**: For data models and validation
- **Signals and Slots**: Qt's event mechanism - signals are emitted, slots are connected
- **QObject lifecycle**: Parent-child relationships for automatic memory management
- **QApplication**: Must exist before creating widgets; only one per process

## Common Pitfalls

1. **Circular imports**: Use protocols/interfaces to break cycles
2. **Memory leaks**: Use weak references or scoped subscriptions in event bus
3. **Qt threading**: UI updates must happen on main thread; use signals for cross-thread communication
4. **State mutations**: Always use `.update()` or `.replace()` on StateSlice, never mutate Pydantic models directly
5. **Service registration order**: Services with dependencies must be registered after their dependencies
