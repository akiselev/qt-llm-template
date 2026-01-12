# New Cross-Cutting Concerns to Implement

This document describes cross-cutting concerns that should be added to the template repository but don't exist (or are minimal) in colonial-gui.

## 1. Internationalization (i18n)

### Current State
No i18n support in colonial-gui. All strings are hardcoded in English.

### Why It Matters
- LLM agents need a clear pattern for handling translatable strings
- Prevents hardcoding strings throughout the codebase
- Professional desktop apps need localization support

### Proposed Implementation

```python
# core/i18n.py
from PySide6.QtCore import QCoreApplication, QTranslator, QLocale

class I18n:
    """Internationalization manager."""

    _translator: QTranslator = None
    _locale: str = "en"

    @classmethod
    def setup(cls, app: QCoreApplication, locale: str = None):
        """Initialize i18n with optional locale override."""
        cls._translator = QTranslator()
        cls._locale = locale or QLocale.system().name()

        # Load translation file
        if cls._translator.load(f"translations/{cls._locale}.qm"):
            app.installTranslator(cls._translator)

    @classmethod
    def tr(cls, text: str, context: str = "app") -> str:
        """Translate a string."""
        return QCoreApplication.translate(context, text)

    @classmethod
    def set_locale(cls, locale: str):
        """Change locale at runtime."""
        # Reload translations and emit signal
        pass

# Convenience function
def tr(text: str) -> str:
    return I18n.tr(text)

# Usage in widgets
from app.core.i18n import tr

class MyPanel(QWidget):
    def __init__(self):
        self.button = QPushButton(tr("Save"))
        self.label = QLabel(tr("No items selected"))
```

### Translation Workflow
```bash
# Extract strings
pyside6-lupdate app/ -ts translations/en.ts

# Translate (Qt Linguist or programmatic)
# ... edit translations/es.ts

# Compile
pyside6-lrelease translations/*.ts
```

### Template Files
```
app/
├── core/
│   └── i18n.py
└── translations/
    ├── en.ts
    ├── es.ts
    └── README.md  # How to add new languages
```

---

## 2. Logging & Observability

### Current State
No structured logging. Uses print statements or basic Python logging.

### Why It Matters
- Debugging LLM-generated code is easier with good logs
- MCP testing needs log capture
- Production apps need proper logging

### Proposed Implementation

```python
# core/logging.py
import logging
from typing import Optional
from pydantic import BaseModel

class LogConfig(BaseModel):
    level: str = "INFO"
    format: str = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    file: Optional[str] = None
    console: bool = True

class AppLogger:
    """Centralized logging with structured output."""

    _instance: Optional["AppLogger"] = None

    def __init__(self, config: LogConfig = None):
        self.config = config or LogConfig()
        self._setup_logging()

    def _setup_logging(self):
        root = logging.getLogger()
        root.setLevel(self.config.level)

        formatter = logging.Formatter(self.config.format)

        if self.config.console:
            handler = logging.StreamHandler()
            handler.setFormatter(formatter)
            root.addHandler(handler)

        if self.config.file:
            handler = logging.FileHandler(self.config.file)
            handler.setFormatter(formatter)
            root.addHandler(handler)

    @classmethod
    def get(cls, name: str) -> logging.Logger:
        """Get a logger for a module."""
        return logging.getLogger(name)

# Usage
from app.core.logging import AppLogger

logger = AppLogger.get(__name__)
logger.info("Panel initialized", extra={"panel_id": "files"})
```

### Structured Logging for MCP
```python
# core/logging.py
class MCPLogHandler(logging.Handler):
    """Captures logs for MCP inspection."""

    def __init__(self, max_entries: int = 1000):
        super().__init__()
        self.entries: deque[LogEntry] = deque(maxlen=max_entries)

    def emit(self, record: logging.LogRecord):
        entry = LogEntry(
            timestamp=datetime.now(),
            level=record.levelname,
            logger=record.name,
            message=record.getMessage(),
            extra=getattr(record, "extra", {})
        )
        self.entries.append(entry)

    def get_entries(self, since: datetime = None, level: str = None) -> list[LogEntry]:
        """Query log entries with optional filters."""
        entries = list(self.entries)
        if since:
            entries = [e for e in entries if e.timestamp >= since]
        if level:
            entries = [e for e in entries if e.level == level]
        return entries
```

---

## 3. Error Handling & Recovery

### Current State
Basic try/except, no standardized error handling patterns.

### Why It Matters
- LLM agents need clear patterns for error handling
- Users need friendly error messages, not stack traces
- Crash recovery improves UX

### Proposed Implementation

```python
# core/errors.py
from dataclasses import dataclass
from typing import Optional, Callable
from enum import Enum

class ErrorSeverity(Enum):
    WARNING = "warning"
    ERROR = "error"
    FATAL = "fatal"

@dataclass
class AppError:
    """Structured application error."""
    code: str
    message: str
    severity: ErrorSeverity = ErrorSeverity.ERROR
    details: Optional[str] = None
    recovery_action: Optional[str] = None

class ErrorHandler:
    """Centralized error handling."""

    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self._recovery_handlers: dict[str, Callable] = {}

    def handle(self, error: AppError):
        """Handle an error with appropriate response."""
        # Log the error
        logger.error(f"[{error.code}] {error.message}", extra={"details": error.details})

        # Notify user via event bus
        self.event_bus.publish(ErrorOccurred(error))

        # Attempt recovery if available
        if error.code in self._recovery_handlers:
            self._recovery_handlers[error.code](error)

    def register_recovery(self, error_code: str, handler: Callable):
        """Register a recovery handler for an error code."""
        self._recovery_handlers[error_code] = handler

# Usage
error_handler.handle(AppError(
    code="FILE_NOT_FOUND",
    message="Could not open document",
    details=f"Path: {path}",
    recovery_action="Check if file exists and try again"
))

# Context manager for operations
@contextmanager
def safe_operation(error_handler: ErrorHandler, context: str):
    """Wrap operations with error handling."""
    try:
        yield
    except FileNotFoundError as e:
        error_handler.handle(AppError(
            code="FILE_NOT_FOUND",
            message=f"File not found during {context}",
            details=str(e)
        ))
    except Exception as e:
        error_handler.handle(AppError(
            code="UNEXPECTED",
            message=f"Unexpected error during {context}",
            severity=ErrorSeverity.FATAL,
            details=str(e)
        ))
```

### Error Dialog Component
```python
# components/error_dialog.py
class ErrorDialog(QDialog):
    """User-friendly error display with recovery options."""

    def __init__(self, error: AppError, parent=None):
        super().__init__(parent)
        self.error = error
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)

        # Icon based on severity
        icon = self._get_severity_icon()

        # Message
        message = QLabel(self.error.message)
        layout.addWidget(message)

        # Details (collapsible)
        if self.error.details:
            details = QTextEdit(self.error.details)
            details.setReadOnly(True)
            layout.addWidget(details)

        # Recovery suggestion
        if self.error.recovery_action:
            recovery = QLabel(f"💡 {self.error.recovery_action}")
            layout.addWidget(recovery)

        # Buttons
        buttons = QDialogButtonBox(QDialogButtonBox.Ok)
        layout.addWidget(buttons)
```

---

## 4. Undo/Redo System

### Current State
No undo/redo support in colonial-gui.

### Why It Matters
- Essential for document editing applications
- Users expect Ctrl+Z/Ctrl+Y to work
- LLM agents need a clear pattern for making changes reversible

### Proposed Implementation

```python
# core/undo.py
from dataclasses import dataclass
from typing import Callable, Any
from collections import deque

@dataclass
class Command:
    """Undoable command."""
    name: str
    execute: Callable[[], None]
    undo: Callable[[], None]

class UndoManager:
    """Manages undo/redo stack."""

    def __init__(self, max_history: int = 100):
        self._undo_stack: deque[Command] = deque(maxlen=max_history)
        self._redo_stack: deque[Command] = deque(maxlen=max_history)
        self.stack_changed = Signal()

    def execute(self, command: Command):
        """Execute a command and add to undo stack."""
        command.execute()
        self._undo_stack.append(command)
        self._redo_stack.clear()
        self.stack_changed.emit()

    def undo(self) -> bool:
        """Undo last command."""
        if not self._undo_stack:
            return False
        command = self._undo_stack.pop()
        command.undo()
        self._redo_stack.append(command)
        self.stack_changed.emit()
        return True

    def redo(self) -> bool:
        """Redo last undone command."""
        if not self._redo_stack:
            return False
        command = self._redo_stack.pop()
        command.execute()
        self._undo_stack.append(command)
        self.stack_changed.emit()
        return True

    @property
    def can_undo(self) -> bool:
        return len(self._undo_stack) > 0

    @property
    def can_redo(self) -> bool:
        return len(self._redo_stack) > 0

# Usage
def rename_file(old_path: Path, new_path: Path):
    undo_manager.execute(Command(
        name=f"Rename {old_path.name}",
        execute=lambda: old_path.rename(new_path),
        undo=lambda: new_path.rename(old_path)
    ))
```

### Undo for State Changes
```python
# core/state.py - Integrated undo
class UndoableState(BaseState):
    """State with automatic undo support."""

    def __init__(self, undo_manager: UndoManager):
        self._undo_manager = undo_manager
        self._current: dict = {}

    def update(self, **changes):
        """Update state with undo support."""
        old_values = {k: self._current.get(k) for k in changes}

        self._undo_manager.execute(Command(
            name=f"Update {', '.join(changes.keys())}",
            execute=lambda: self._apply(changes),
            undo=lambda: self._apply(old_values)
        ))
```

---

## 5. Async Task Queue

### Current State
TaskRunnerService uses QProcess for subprocess execution. No general async task queue.

### Why It Matters
- LLM API calls are async
- File I/O should be non-blocking
- Background operations shouldn't freeze UI

### Proposed Implementation

```python
# core/tasks.py
import asyncio
from PySide6.QtAsyncio import QAsyncioEventLoopPolicy
from dataclasses import dataclass
from typing import Callable, TypeVar, Generic

T = TypeVar("T")

@dataclass
class Task(Generic[T]):
    """Async task with progress and cancellation."""
    id: str
    name: str
    coro: Callable[[], T]
    progress: float = 0.0
    status: str = "pending"
    result: T = None
    error: Exception = None

class TaskQueue:
    """Async task queue integrated with Qt event loop."""

    def __init__(self, max_concurrent: int = 3):
        self.max_concurrent = max_concurrent
        self._tasks: dict[str, Task] = {}
        self._semaphore = asyncio.Semaphore(max_concurrent)

        # Signals
        self.task_started = Signal(str)
        self.task_progress = Signal(str, float)
        self.task_completed = Signal(str, object)
        self.task_failed = Signal(str, Exception)

    async def submit(self, task: Task) -> T:
        """Submit task for execution."""
        self._tasks[task.id] = task

        async with self._semaphore:
            task.status = "running"
            self.task_started.emit(task.id)

            try:
                result = await task.coro()
                task.result = result
                task.status = "completed"
                self.task_completed.emit(task.id, result)
                return result
            except asyncio.CancelledError:
                task.status = "cancelled"
                raise
            except Exception as e:
                task.error = e
                task.status = "failed"
                self.task_failed.emit(task.id, e)
                raise

    def cancel(self, task_id: str):
        """Cancel a running task."""
        if task_id in self._tasks:
            # Implementation depends on asyncio task handle
            pass

# Usage
queue = TaskQueue(max_concurrent=3)

async def fetch_data():
    async with aiohttp.ClientSession() as session:
        return await session.get(url)

task = Task(
    id="fetch_1",
    name="Fetch remote data",
    coro=fetch_data
)
result = await queue.submit(task)
```

### Qt Integration
```python
# main.py
import PySide6.QtAsyncio as QtAsyncio

def main():
    app = QApplication(sys.argv)

    # Set up asyncio with Qt event loop
    QtAsyncio.run(async_main())

async def async_main():
    window = MainWindow()
    window.show()

    # Keep running until window closes
    await window.closed_future()
```

---

## 6. Plugin System

### Current State
Basic panel registry. No external plugin support.

### Why It Matters
- Extensibility without modifying core code
- Community contributions
- LLM agents can generate plugins

### Proposed Implementation

```python
# core/plugins.py
from dataclasses import dataclass
from typing import Protocol, Optional
from pathlib import Path
import importlib.util

@dataclass
class PluginMetadata:
    """Plugin metadata from manifest."""
    id: str
    name: str
    version: str
    author: str
    description: str
    entry_point: str  # module:class
    dependencies: list[str] = None

class Plugin(Protocol):
    """Plugin interface."""

    def activate(self, app: "Application") -> None:
        """Called when plugin is activated."""
        ...

    def deactivate(self) -> None:
        """Called when plugin is deactivated."""
        ...

class PluginManager:
    """Manages plugin lifecycle."""

    def __init__(self, plugin_dirs: list[Path]):
        self.plugin_dirs = plugin_dirs
        self._plugins: dict[str, Plugin] = {}
        self._metadata: dict[str, PluginMetadata] = {}

    def discover(self) -> list[PluginMetadata]:
        """Discover available plugins."""
        plugins = []
        for dir in self.plugin_dirs:
            for manifest in dir.glob("*/plugin.json"):
                metadata = self._load_metadata(manifest)
                plugins.append(metadata)
                self._metadata[metadata.id] = metadata
        return plugins

    def activate(self, plugin_id: str, app: "Application"):
        """Activate a plugin."""
        metadata = self._metadata[plugin_id]
        module_path, class_name = metadata.entry_point.split(":")

        # Dynamic import
        spec = importlib.util.spec_from_file_location(
            module_path,
            self._get_plugin_path(plugin_id) / f"{module_path}.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        plugin_class = getattr(module, class_name)
        plugin = plugin_class()
        plugin.activate(app)

        self._plugins[plugin_id] = plugin

    def deactivate(self, plugin_id: str):
        """Deactivate a plugin."""
        if plugin_id in self._plugins:
            self._plugins[plugin_id].deactivate()
            del self._plugins[plugin_id]
```

### Plugin Structure
```
plugins/
└── my-plugin/
    ├── plugin.json     # Manifest
    ├── main.py         # Entry point
    └── resources/      # Plugin resources
```

### Plugin Manifest
```json
{
  "id": "my-plugin",
  "name": "My Plugin",
  "version": "1.0.0",
  "author": "Developer",
  "description": "A sample plugin",
  "entry_point": "main:MyPlugin",
  "dependencies": ["core>=1.0.0"]
}
```

---

## 7. Settings UI Generator

### Current State
No settings UI. AppSettings exists but no way to edit.

### Why It Matters
- Users need to configure apps
- LLM agents need a pattern for adding settings
- Reduces boilerplate for settings screens

### Proposed Implementation

```python
# components/settings_ui.py
from pydantic import BaseModel, Field
from typing import get_type_hints, get_origin, get_args

class SettingsSchema(BaseModel):
    """Settings with UI metadata."""

    class Config:
        # Allow Field() with ui_* kwargs
        pass

class SettingsUIGenerator:
    """Generate settings UI from Pydantic model."""

    def __init__(self, schema: type[BaseModel]):
        self.schema = schema

    def generate(self, parent: QWidget = None) -> QWidget:
        """Generate settings widget."""
        widget = QWidget(parent)
        layout = QFormLayout(widget)

        for name, field in self.schema.model_fields.items():
            label = field.json_schema_extra.get("ui_label", name.replace("_", " ").title())
            editor = self._create_editor(field)
            layout.addRow(label, editor)

        return widget

    def _create_editor(self, field) -> QWidget:
        """Create appropriate editor for field type."""
        annotation = field.annotation

        if annotation == bool:
            return QCheckBox()
        elif annotation == int:
            spin = QSpinBox()
            if field.json_schema_extra:
                spin.setRange(
                    field.json_schema_extra.get("ui_min", 0),
                    field.json_schema_extra.get("ui_max", 100)
                )
            return spin
        elif annotation == str:
            if field.json_schema_extra and "ui_choices" in field.json_schema_extra:
                combo = QComboBox()
                combo.addItems(field.json_schema_extra["ui_choices"])
                return combo
            return QLineEdit()
        # ... more types

        return QLineEdit()

# Usage
class AppSettings(SettingsSchema):
    theme: str = Field(
        default="dark",
        json_schema_extra={
            "ui_label": "Theme",
            "ui_choices": ["dark", "light", "auto"],
            "ui_category": "Appearance"
        }
    )
    font_size: int = Field(
        default=13,
        json_schema_extra={
            "ui_label": "Font Size",
            "ui_min": 8,
            "ui_max": 24,
            "ui_category": "Appearance"
        }
    )
    auto_save: bool = Field(
        default=True,
        json_schema_extra={
            "ui_label": "Auto-save",
            "ui_category": "Editor"
        }
    )

# Generate UI
generator = SettingsUIGenerator(AppSettings)
settings_widget = generator.generate()
```

---

## 8. Accessibility (a11y)

### Current State
No accessibility support in colonial-gui.

### Why It Matters
- Legal requirements in many jurisdictions
- Screen reader compatibility
- Keyboard navigation

### Proposed Implementation

```python
# core/accessibility.py
from PySide6.QtWidgets import QWidget, QAccessible
from PySide6.QtGui import QAccessibleInterface

class A11y:
    """Accessibility utilities."""

    @staticmethod
    def set_name(widget: QWidget, name: str):
        """Set accessible name for screen readers."""
        widget.setAccessibleName(name)

    @staticmethod
    def set_description(widget: QWidget, description: str):
        """Set accessible description."""
        widget.setAccessibleDescription(description)

    @staticmethod
    def set_role(widget: QWidget, role: QAccessible.Role):
        """Set accessible role."""
        # Implementation via custom accessible interface
        pass

    @staticmethod
    def announce(message: str, priority: QAccessible.Event = QAccessible.Announcement):
        """Announce message to screen readers."""
        QAccessible.updateAccessibility(
            QAccessibleEvent(None, priority)
        )

# Base widget with accessibility
class AccessibleWidget(QWidget):
    """Widget with built-in accessibility support."""

    def __init__(self, parent=None, *,
                 a11y_name: str = None,
                 a11y_description: str = None):
        super().__init__(parent)
        if a11y_name:
            self.setAccessibleName(a11y_name)
        if a11y_description:
            self.setAccessibleDescription(a11y_description)

# Usage
button = QPushButton("Save")
A11y.set_name(button, "Save document")
A11y.set_description(button, "Saves the current document to disk")
```

### Keyboard Navigation
```python
# Ensure all interactive elements are keyboard-accessible
class FocusablePanel(QWidget):
    """Panel with proper focus handling."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFocusPolicy(Qt.StrongFocus)

    def keyPressEvent(self, event: QKeyEvent):
        if event.key() == Qt.Key_Tab:
            self.focusNextChild()
        elif event.key() == Qt.Key_Backtab:
            self.focusPreviousChild()
        else:
            super().keyPressEvent(event)
```

---

## 9. Drag and Drop System

### Current State
Minimal drag/drop in file tree.

### Why It Matters
- Modern UX expectation
- File management
- Panel rearrangement

### Proposed Implementation

```python
# core/dnd.py
from dataclasses import dataclass
from typing import Any, Callable
from PySide6.QtCore import Qt, QMimeData
from PySide6.QtGui import QDrag

@dataclass
class DragData:
    """Typed drag data."""
    type: str  # MIME type
    data: Any
    source: QWidget

class DragDropManager:
    """Centralized drag-drop handling."""

    def __init__(self):
        self._drop_handlers: dict[str, list[Callable]] = {}

    def register_drop_handler(self, mime_type: str, handler: Callable[[DragData], bool]):
        """Register a handler for a MIME type."""
        if mime_type not in self._drop_handlers:
            self._drop_handlers[mime_type] = []
        self._drop_handlers[mime_type].append(handler)

    def start_drag(self, widget: QWidget, data: DragData) -> QDrag:
        """Start a drag operation."""
        drag = QDrag(widget)
        mime = QMimeData()
        mime.setData(data.type, self._serialize(data.data))
        drag.setMimeData(mime)
        return drag

    def handle_drop(self, mime_data: QMimeData) -> bool:
        """Handle a drop event."""
        for mime_type in mime_data.formats():
            if mime_type in self._drop_handlers:
                data = self._deserialize(mime_data.data(mime_type))
                for handler in self._drop_handlers[mime_type]:
                    if handler(DragData(mime_type, data, None)):
                        return True
        return False

# Mixin for droppable widgets
class DroppableMixin:
    """Mixin for widgets that accept drops."""

    def __init__(self):
        self.setAcceptDrops(True)

    def dragEnterEvent(self, event):
        if self._can_accept_drop(event.mimeData()):
            event.acceptProposedAction()

    def dropEvent(self, event):
        self._handle_drop(event.mimeData())
        event.acceptProposedAction()

    def _can_accept_drop(self, mime: QMimeData) -> bool:
        """Override to specify accepted types."""
        return False

    def _handle_drop(self, mime: QMimeData):
        """Override to handle drop."""
        pass
```

---

## 10. Performance Monitoring

### Current State
No performance monitoring.

### Why It Matters
- Identify slow operations
- Optimize user experience
- Debug performance issues

### Proposed Implementation

```python
# core/performance.py
import time
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Optional

@dataclass
class PerformanceMetric:
    name: str
    duration_ms: float
    timestamp: float
    metadata: dict = None

class PerformanceMonitor:
    """Performance monitoring and profiling."""

    def __init__(self, enabled: bool = False):
        self.enabled = enabled
        self._metrics: list[PerformanceMetric] = []
        self.metric_recorded = Signal(PerformanceMetric)

    @contextmanager
    def measure(self, name: str, **metadata):
        """Measure execution time of a block."""
        if not self.enabled:
            yield
            return

        start = time.perf_counter()
        try:
            yield
        finally:
            duration = (time.perf_counter() - start) * 1000
            metric = PerformanceMetric(
                name=name,
                duration_ms=duration,
                timestamp=time.time(),
                metadata=metadata
            )
            self._metrics.append(metric)
            self.metric_recorded.emit(metric)

            # Log slow operations
            if duration > 100:  # 100ms threshold
                logger.warning(f"Slow operation: {name} took {duration:.2f}ms")

    def get_metrics(self, name: str = None) -> list[PerformanceMetric]:
        """Get recorded metrics, optionally filtered by name."""
        if name:
            return [m for m in self._metrics if m.name == name]
        return self._metrics

    def clear(self):
        """Clear recorded metrics."""
        self._metrics.clear()

# Usage
with perf_monitor.measure("render_page", page=5):
    renderer.render_page(path, page=5)
```

---

## Summary: Priority Order for New Concerns

| Priority | Concern | Effort | Impact |
|----------|---------|--------|--------|
| 1 | Logging & Observability | Low | High |
| 2 | Error Handling | Low | High |
| 3 | Async Task Queue | Medium | High |
| 4 | Settings UI Generator | Medium | High |
| 5 | Undo/Redo System | Medium | Medium |
| 6 | Internationalization | Medium | Medium |
| 7 | Plugin System | High | Medium |
| 8 | Accessibility | Medium | Medium |
| 9 | Drag and Drop | Low | Low |
| 10 | Performance Monitoring | Low | Low |
