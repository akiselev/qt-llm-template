# Proposed Template Architecture

**Status Overview**: This document describes both implemented Phase 1 infrastructure and planned future components.

- **[IMPLEMENTED]** Phase 1 core infrastructure: DI Container (`app/core/container.py`), EventBus (`app/core/events.py`), StateManager (`app/core/state.py`), ThemeManager (`app/theme/manager.py`)
- **[PLANNED]** Phases 2-16: UI components, panels, services, and IDE features

This document describes the target architecture for the PySide6 LLM template repository.

## Design Goals

1. **LLM-Friendly**: Clear, explicit APIs that LLMs can understand and use correctly
2. **Minimal Boilerplate**: Convention over configuration where appropriate
3. **Type-Safe**: Full type hints for IDE/LLM autocomplete support
4. **Testable**: Every component can be tested in isolation
5. **Extensible**: Easy to add new panels, themes, and features

## Directory Structure

```
pyside6-llm-template/
├── app/
│   ├── __init__.py               # Package init, version
│   ├── main.py                   # Application entry point
│   ├── main_window.py            # Main window class
│   │
│   ├── config.py                 # App configuration (Pydantic)
│   │   ├── AppConfig             # Static config (from file/env)
│   │   └── AppState              # Runtime state (Pydantic)
│   │
│   ├── core/                     # Core infrastructure
│   │   ├── __init__.py
│   │   ├── container.py          # DI container + service registration
│   │   ├── events.py             # EventBus + event types
│   │   ├── state.py              # StateManager + slices
│   │   ├── shortcuts.py          # ShortcutManager
│   │   ├── commands.py           # Command registry (for palette)
│   │   ├── logging.py            # Structured logging
│   │   ├── errors.py             # Error handling
│   │   ├── tasks.py              # Async task queue
│   │   ├── undo.py               # Undo/redo system
│   │   └── i18n.py               # Internationalization
│   │
│   ├── theme/                    # Theming system
│   │   ├── __init__.py
│   │   ├── manager.py            # ThemeManager
│   │   ├── base.py               # Theme base class
│   │   ├── dark.py               # VSCode Dark theme
│   │   ├── light.py              # VSCode Light theme
│   │   └── generator.py          # QSS generator from theme
│   │
│   ├── components/               # Reusable UI components
│   │   ├── __init__.py
│   │   ├── base.py               # BaseWidget, Bindable mixin
│   │   ├── icons.py              # IconRegistry, Icon, IconButton
│   │   ├── palette.py            # CommandPalette
│   │   ├── toast.py              # ToastNotification
│   │   ├── activity.py           # ActivityIndicator
│   │   ├── dialogs.py            # Common dialogs
│   │   └── forms.py              # Form widgets, validation
│   │
│   ├── panels/                   # Panel system
│   │   ├── __init__.py
│   │   ├── registry.py           # PanelRegistry
│   │   ├── base.py               # BasePanel
│   │   ├── activity_bar.py       # Activity bar widget
│   │   └── sidebar.py            # Sidebar container
│   │
│   ├── viewmodels/               # MVVM view models
│   │   ├── __init__.py
│   │   ├── base.py               # BaseViewModel, observable()
│   │   └── collection.py         # CollectionViewModel
│   │
│   ├── services/                 # Service layer
│   │   ├── __init__.py
│   │   ├── protocols.py          # Service protocols
│   │   └── testing.py            # Mock implementations
│   │
│   └── renderers/                # Content rendering (optional)
│       ├── __init__.py
│       ├── base.py               # ContentRenderer protocol
│       └── factory.py            # RendererFactory
│
├── mcp/                          # MCP server for testing
│   ├── __init__.py
│   ├── server.py                 # MCP server entry
│   ├── context.py                # App context manager
│   └── tools/                    # MCP tools
│       ├── __init__.py
│       ├── app.py                # App control
│       ├── screenshot.py         # Screenshots
│       ├── inspect.py            # Widget inspection
│       └── interact.py           # UI interaction
│
├── tests/
│   ├── conftest.py               # Shared fixtures
│   ├── unit/                     # Unit tests
│   │   ├── test_viewmodels.py
│   │   ├── test_services.py
│   │   └── test_state.py
│   ├── integration/              # Integration tests
│   │   ├── test_panels.py
│   │   └── test_components.py
│   └── e2e/                      # E2E tests
│       ├── test_app.py
│       └── scenarios/            # Test scenarios
│
├── resources/
│   ├── resources.qrc             # Qt resources
│   ├── fonts/
│   │   ├── fa-regular-400.otf    # Font Awesome
│   │   └── icons.yml             # Icon metadata
│   └── translations/
│       ├── en.ts
│       └── README.md
│
├── scripts/
│   ├── claude-setup.sh           # Environment setup
│   ├── gen-resources.py          # Generate resources_rc.py
│   └── dev.py                    # Development launcher
│
├── CLAUDE.md                     # Claude instructions
├── AGENTS.md                     # Architecture docs
├── pyproject.toml                # Project config
├── pytest.ini                    # Test config
├── app.py                        # UV shebang entry
└── dev.py                        # Auto-reload dev entry
```

## Core Components

### 1. Dependency Injection Container **[IMPLEMENTED]**

**Implementation**: `app/core/container.py`

```python
# app/core/container.py
from typing import TypeVar, Type, Dict, Callable, Optional
from pydantic import BaseModel

T = TypeVar("T")

class Container:
    """Type-safe dependency injection container."""

    def __init__(self):
        self._instances: Dict[type, object] = {}
        self._factories: Dict[type, Callable] = {}
        self._singletons: set[type] = set()

    def register(
        self,
        protocol: Type[T],
        implementation: Type[T] | T | Callable[[], T],
        *,
        singleton: bool = True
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
            return self._instances[protocol]

        # Create from factory
        if protocol in self._factories:
            instance = self._construct(self._factories[protocol])
            if protocol in self._singletons:
                self._instances[protocol] = instance
            return instance

        raise KeyError(f"Service not registered: {protocol}")

    def _construct(self, cls_or_factory: type | Callable) -> object:
        """Construct with auto-wired dependencies."""
        if not isinstance(cls_or_factory, type):
            return cls_or_factory()

        # Inspect constructor
        hints = get_type_hints(cls_or_factory.__init__)
        kwargs = {}
        for name, hint in hints.items():
            if name == "return":
                continue
            if hint in self._factories or hint in self._instances:
                kwargs[name] = self.get(hint)

        return cls_or_factory(**kwargs)


def create_container() -> Container:
    """Create and configure the application container."""
    container = Container()

    # Core services
    container.register(EventBus, EventBus, singleton=True)
    container.register(StateManager, StateManager, singleton=True)
    container.register(ShortcutManager, ShortcutManager, singleton=True)
    container.register(ThemeManager, ThemeManager, singleton=True)

    # Register more services...

    return container
```

### 2. Event Bus **[IMPLEMENTED]**

**Implementation**: `app/core/events.py`

```python
# app/core/events.py
from dataclasses import dataclass
from typing import TypeVar, Type, Callable, Dict, List
from weakref import WeakSet

E = TypeVar("E")

@dataclass(frozen=True)
class Event:
    """Base class for all events."""
    pass

class EventBus:
    """Type-safe publish/subscribe event bus."""

    def __init__(self):
        self._handlers: Dict[type, List[Callable]] = {}
        self._weak_handlers: Dict[type, WeakSet] = {}

    def subscribe(
        self,
        event_type: Type[E],
        handler: Callable[[E], None],
        *,
        weak: bool = False
    ) -> Callable[[], None]:
        """Subscribe to an event type.

        Args:
            event_type: The event class to subscribe to
            handler: Callback function
            weak: If True, use weak reference (auto-cleanup)

        Returns:
            Unsubscribe function
        """
        if weak:
            if event_type not in self._weak_handlers:
                self._weak_handlers[event_type] = WeakSet()
            self._weak_handlers[event_type].add(handler)
        else:
            if event_type not in self._handlers:
                self._handlers[event_type] = []
            self._handlers[event_type].append(handler)

        def unsubscribe():
            if weak:
                self._weak_handlers[event_type].discard(handler)
            else:
                self._handlers[event_type].remove(handler)

        return unsubscribe

    def publish(self, event: Event) -> None:
        """Publish an event to all subscribers.

        Args:
            event: The event instance to publish
        """
        event_type = type(event)

        # Strong handlers
        for handler in self._handlers.get(event_type, []):
            try:
                handler(event)
            except Exception as e:
                logger.exception(f"Event handler error: {e}")

        # Weak handlers
        for handler in self._weak_handlers.get(event_type, WeakSet()):
            try:
                handler(event)
            except Exception as e:
                logger.exception(f"Event handler error: {e}")

    def scoped(self, owner: QObject) -> "ScopedEventBus":
        """Create a scoped event bus that auto-cleans on owner destruction."""
        return ScopedEventBus(self, owner)


class ScopedEventBus:
    """Event bus scope that auto-unsubscribes when owner is destroyed."""

    def __init__(self, bus: EventBus, owner: QObject):
        self._bus = bus
        self._unsubscribers: List[Callable] = []
        owner.destroyed.connect(self._cleanup)

    def subscribe(self, event_type: Type[E], handler: Callable[[E], None]):
        unsub = self._bus.subscribe(event_type, handler)
        self._unsubscribers.append(unsub)
        return unsub

    def _cleanup(self):
        for unsub in self._unsubscribers:
            unsub()
        self._unsubscribers.clear()
```

### 3. State Management **[IMPLEMENTED]**

**Implementation**: `app/core/state.py`

```python
# app/core/state.py
from pydantic import BaseModel
from typing import TypeVar, Generic, Dict, Any, Optional
from PySide6.QtCore import QObject, Signal

T = TypeVar("T", bound=BaseModel)

class StateSlice(QObject, Generic[T]):
    """Observable state slice backed by Pydantic model."""

    changed = Signal(str, object)  # property_name, new_value
    replaced = Signal(object)      # entire new state

    def __init__(self, initial: T, parent: Optional[QObject] = None):
        super().__init__(parent)
        self._state = initial

    @property
    def state(self) -> T:
        """Get current state (immutable)."""
        return self._state

    def update(self, **changes) -> None:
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
        """Replace entire state."""
        self._state = new_state
        self.replaced.emit(new_state)

    def get(self, key: str, default: Any = None) -> Any:
        """Get a state property."""
        return getattr(self._state, key, default)


class StateManager:
    """Manages application state with persistence."""

    def __init__(self, store: Optional["SettingsStore"] = None):
        self._store = store
        self._slices: Dict[str, StateSlice] = {}

    def create_slice(self, name: str, model: type[T], initial: T = None) -> StateSlice[T]:
        """Create or get a state slice.

        Args:
            name: Unique name for the slice
            model: Pydantic model class
            initial: Initial state (or load from store)

        Returns:
            StateSlice instance
        """
        if name in self._slices:
            return self._slices[name]

        # Try to load from store
        if self._store and initial is None:
            saved = self._store.get(name)
            if saved:
                initial = model.model_validate(saved)

        if initial is None:
            initial = model()

        slice = StateSlice(initial)
        self._slices[name] = slice

        # Auto-persist on change
        if self._store:
            slice.changed.connect(lambda k, v: self._persist(name))
            slice.replaced.connect(lambda s: self._persist(name))

        return slice

    def _persist(self, name: str) -> None:
        """Persist a slice to storage."""
        slice = self._slices[name]
        self._store.set(name, slice.state.model_dump(mode="json"))

    def save_all(self) -> None:
        """Force save all slices."""
        for name in self._slices:
            self._persist(name)

    def load_all(self) -> None:
        """Reload all slices from storage."""
        for name, slice in self._slices.items():
            saved = self._store.get(name)
            if saved:
                slice.replace(slice.state.__class__.model_validate(saved))
```

### 4. MVVM Base Classes **[PLANNED]**

**Target Phase**: Phase 9 (MVVM Architecture)

```python
# app/viewmodels/base.py
from typing import TypeVar, Generic, Callable, Any, Optional
from PySide6.QtCore import QObject, Signal

T = TypeVar("T")

class ObservableProperty(Generic[T]):
    """Descriptor for observable viewmodel properties."""

    def __init__(self, type_: type, default: T = None, name: str = None):
        self.type_ = type_
        self.default = default
        self.name = name

    def __set_name__(self, owner: type, name: str):
        self.name = name
        self.attr_name = f"_prop_{name}"

    def __get__(self, obj: "BaseViewModel", objtype: type = None) -> T:
        if obj is None:
            return self
        return getattr(obj, self.attr_name, self.default)

    def __set__(self, obj: "BaseViewModel", value: T):
        old_value = getattr(obj, self.attr_name, self.default)
        if old_value != value:
            setattr(obj, self.attr_name, value)
            obj.property_changed.emit(self.name, value)


def observable(type_: type, default: T = None) -> ObservableProperty[T]:
    """Create an observable property.

    Usage:
        class MyViewModel(BaseViewModel):
            count = observable(int, default=0)
            name = observable(str, default="")
    """
    return ObservableProperty(type_, default)


class BaseViewModel(QObject):
    """Base class for all view models."""

    property_changed = Signal(str, object)  # property_name, new_value
    error_occurred = Signal(str, str)       # title, message

    def __init__(
        self,
        parent: Optional[QObject] = None,
        event_bus: Optional["EventBus"] = None
    ):
        super().__init__(parent)
        self._event_bus = event_bus

    def publish_event(self, event: "Event") -> None:
        """Publish an event if event bus is available."""
        if self._event_bus:
            self._event_bus.publish(event)

    def bind(self, property_name: str, callback: Callable[[Any], None]):
        """Bind a callback to property changes.

        Args:
            property_name: Name of the property
            callback: Called with new value when property changes
        """
        def handler(name: str, value: Any):
            if name == property_name:
                callback(value)
        self.property_changed.connect(handler)


class CollectionViewModel(BaseViewModel, Generic[T]):
    """View model for collections with change notification."""

    items_changed = Signal(list)  # full list

    items = observable(list, default=[])

    def add(self, item: T) -> None:
        """Add an item to the collection."""
        new_items = list(self.items) + [item]
        self.items = new_items
        self.items_changed.emit(self.items)

    def remove(self, item: T) -> None:
        """Remove an item from the collection."""
        new_items = [i for i in self.items if i != item]
        self.items = new_items
        self.items_changed.emit(self.items)

    def clear(self) -> None:
        """Clear all items."""
        self.items = []
        self.items_changed.emit(self.items)
```

### 5. Theme System **[IMPLEMENTED]**

**Implementation**: `app/theme/manager.py`, `app/theme/base.py`, `app/theme/dark.py`, `app/theme/light.py`

```python
# app/theme/base.py
from pydantic import BaseModel
from typing import Optional

class ThemeColors(BaseModel):
    """Color palette for a theme."""

    # Background colors
    background: str = "#1e1e1e"
    background_secondary: str = "#252526"
    background_tertiary: str = "#2d2d30"

    # Foreground colors
    foreground: str = "#cccccc"
    foreground_secondary: str = "#858585"
    foreground_muted: str = "#6e6e6e"

    # Accent colors
    accent: str = "#007acc"
    accent_hover: str = "#1c97ea"
    accent_pressed: str = "#0062a3"

    # Borders
    border: str = "#3e3e42"
    border_light: str = "#474747"

    # Status colors
    success: str = "#4ec9b0"
    warning: str = "#dcdcaa"
    error: str = "#f14c4c"
    info: str = "#3794ff"

    # Selection
    selection: str = "#094771"
    selection_inactive: str = "#3a3d41"


class ThemeFonts(BaseModel):
    """Font settings for a theme."""

    family: str = "Segoe UI"
    family_mono: str = "Consolas"
    size: int = 13
    size_small: int = 11
    size_large: int = 15


class ThemeSpacing(BaseModel):
    """Spacing settings for a theme."""

    xs: int = 2
    sm: int = 4
    md: int = 8
    lg: int = 16
    xl: int = 24


class Theme(BaseModel):
    """Complete theme definition."""

    name: str
    colors: ThemeColors = ThemeColors()
    fonts: ThemeFonts = ThemeFonts()
    spacing: ThemeSpacing = ThemeSpacing()


# app/theme/manager.py
from PySide6.QtCore import QObject, Signal
from typing import Dict, Optional

class ThemeManager(QObject):
    """Manages theme registration and switching."""

    theme_changed = Signal(Theme)

    def __init__(self, parent: Optional[QObject] = None):
        super().__init__(parent)
        self._themes: Dict[str, Theme] = {}
        self._current: Optional[Theme] = None

    def register(self, theme: Theme) -> None:
        """Register a theme."""
        self._themes[theme.name] = theme

    def set_theme(self, name: str) -> None:
        """Switch to a theme by name."""
        if name not in self._themes:
            raise KeyError(f"Theme not found: {name}")
        self._current = self._themes[name]
        self.theme_changed.emit(self._current)

    @property
    def current(self) -> Optional[Theme]:
        """Get current theme."""
        return self._current

    def get_qss(self) -> str:
        """Generate QSS for current theme."""
        if not self._current:
            return ""
        return generate_qss(self._current)
```

## Main Window Structure **[IMPLEMENTED]**

**Implementation**: `app/main_window.py`, `app/main.py`

```python
# app/main_window.py
from PySide6.QtWidgets import QMainWindow, QSplitter
from PySide6.QtCore import Qt

class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self, container: Container):
        super().__init__()
        self.container = container

        # Get services
        self.event_bus = container.get(EventBus)
        self.state_manager = container.get(StateManager)
        self.theme_manager = container.get(ThemeManager)
        self.shortcut_manager = container.get(ShortcutManager)

        # Create state slices
        self.window_state = self.state_manager.create_slice(
            "window",
            WindowState,
            WindowState()
        )

        # Setup UI
        self._setup_ui()
        self._setup_shortcuts()
        self._connect_events()

        # Apply theme
        self.setStyleSheet(self.theme_manager.get_qss())
        self.theme_manager.theme_changed.connect(
            lambda t: self.setStyleSheet(self.theme_manager.get_qss())
        )

        # Restore state
        self._restore_state()

    def _setup_ui(self):
        """Setup the main UI layout."""
        # Central splitter
        self.splitter = QSplitter(Qt.Horizontal)
        self.setCentralWidget(self.splitter)

        # Sidebar (activity bar + panel content)
        self.sidebar = Sidebar(self.container)
        self.splitter.addWidget(self.sidebar)

        # Main content area
        self.content = ContentArea(self.container)
        self.splitter.addWidget(self.content)

        # Set proportions
        self.splitter.setSizes([300, 700])

    def _setup_shortcuts(self):
        """Register keyboard shortcuts."""
        sm = self.shortcut_manager

        sm.register("command_palette", "Ctrl+Shift+P", self._show_command_palette)
        sm.register("quick_open", "Ctrl+P", self._show_quick_open)
        sm.register("toggle_sidebar", "Ctrl+B", self._toggle_sidebar)
        sm.register("save", "Ctrl+S", self._save)
        sm.register("quit", "Ctrl+Q", self.close)

    def _connect_events(self):
        """Connect to event bus."""
        bus = self.event_bus.scoped(self)

        bus.subscribe(NotificationRequested, self._show_notification)
        bus.subscribe(ErrorOccurred, self._show_error)

    def closeEvent(self, event):
        """Save state on close."""
        self._save_state()
        super().closeEvent(event)
```

## Service Layer **[PLANNED]**

**Target Phase**: Phase 8 (Service Layer)

```python
# app/services/protocols.py
from typing import Protocol, List, Optional
from pathlib import Path

class FileService(Protocol):
    """File system operations."""

    def read(self, path: Path) -> str: ...
    def write(self, path: Path, content: str) -> None: ...
    def list_directory(self, path: Path) -> List[Path]: ...
    def exists(self, path: Path) -> bool: ...


class StorageService(Protocol):
    """Key-value storage."""

    def get(self, key: str, default: Any = None) -> Any: ...
    def set(self, key: str, value: Any) -> None: ...
    def delete(self, key: str) -> None: ...
    def clear(self) -> None: ...


class NotificationService(Protocol):
    """User notifications."""

    def info(self, title: str, message: str) -> None: ...
    def warning(self, title: str, message: str) -> None: ...
    def error(self, title: str, message: str) -> None: ...
    def success(self, title: str, message: str) -> None: ...
```

## Application Entry Point **[IMPLEMENTED]**

**Implementation**: `app/main.py`, `app.py`

```python
# app/main.py
import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from app.core.container import create_container
from app.core.logging import setup_logging
from app.theme import dark_theme, light_theme
from app.main_window import MainWindow
from app.components.icons import IconRegistry

def main():
    """Application entry point."""
    # Setup logging
    setup_logging()

    # Create Qt application
    app = QApplication(sys.argv)
    app.setApplicationName("MyApp")
    app.setOrganizationName("MyOrg")

    # High DPI support
    app.setAttribute(Qt.AA_EnableHighDpiScaling)

    # Load resources
    IconRegistry.load_font(":/fonts/fa-regular-400.otf")

    # Create DI container
    container = create_container()

    # Register themes
    theme_manager = container.get(ThemeManager)
    theme_manager.register(dark_theme)
    theme_manager.register(light_theme)
    theme_manager.set_theme("dark")

    # Create and show main window
    window = MainWindow(container)
    window.show()

    # Run event loop
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
```

## Layered Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         UI Layer                                 │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐ │
│  │   Panels    │  │ Components  │  │     Main Window         │ │
│  │ (sidebar,   │  │ (palette,   │  │   (layout, menus)       │ │
│  │  activity)  │  │  toast)     │  │                         │ │
│  └──────┬──────┘  └──────┬──────┘  └───────────┬─────────────┘ │
│         │                │                      │               │
│         └────────────────┴──────────────────────┘               │
│                          │                                       │
│                          ▼                                       │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                    ViewModel Layer                          ││
│  │   BaseViewModel, CollectionViewModel, observable()          ││
│  │   Property binding, change notification                     ││
│  └─────────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                       Core Layer                                 │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐  ┌─────────────┐  │
│  │ Container │  │ EventBus  │  │   State   │  │  Shortcuts  │  │
│  │    (DI)   │  │  (pub/sub)│  │ (slices)  │  │  (manager)  │  │
│  └───────────┘  └───────────┘  └───────────┘  └─────────────┘  │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐  ┌─────────────┐  │
│  │  Theme    │  │  Logging  │  │   Errors  │  │    Tasks    │  │
│  │ (manager) │  │(structured)│ │ (handler) │  │   (async)   │  │
│  └───────────┘  └───────────┘  └───────────┘  └─────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                     Service Layer                                │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐  ┌─────────────┐  │
│  │   File    │  │  Storage  │  │Notification│ │   Custom    │  │
│  │  Service  │  │  Service  │  │  Service   │ │  Services   │  │
│  └───────────┘  └───────────┘  └───────────┘  └─────────────┘  │
│                  (Protocol-based, mockable)                     │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Infrastructure                                │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐  ┌─────────────┐  │
│  │    Qt     │  │  Pydantic │  │ File System│ │   Network   │  │
│  │ (PySide6) │  │ (models)  │  │    I/O    │  │   (async)   │  │
│  └───────────┘  └───────────┘  └───────────┘  └─────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow

```
User Action
    │
    ▼
┌──────────────┐
│    Widget    │  (e.g., button click)
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  ViewModel   │  (updates observable properties)
└──────┬───────┘
       │
       ├──────────────────────┐
       │                      │
       ▼                      ▼
┌──────────────┐      ┌──────────────┐
│   Service    │      │  Event Bus   │  (publishes events)
│    Call      │      │   publish()  │
└──────┬───────┘      └──────┬───────┘
       │                      │
       ▼                      ▼
┌──────────────┐      ┌──────────────┐
│    State     │      │  Subscribers │  (other viewmodels, UI)
│   Update     │      │    react     │
└──────┬───────┘      └──────────────┘
       │
       ▼
┌──────────────┐
│  Persistence │  (auto-save to storage)
└──────────────┘
```
