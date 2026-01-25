# API Design for LLM Coding Agents

**Status Overview**: This document describes API patterns for both implemented and planned features.

- **[IMPLEMENTED]** Patterns demonstrated in Phase 1: Container, EventBus, StateManager, ThemeManager
- **[PLANNED]** Patterns for future phases: ViewModels, Panels, Services, Components

This document describes how to design APIs and interfaces that are easy for LLM coding agents to understand and use correctly.

## Design Principles

### 1. Explicit is Better Than Implicit

LLMs work best when everything is explicit and well-documented.

```python
# ❌ Bad: Implicit behavior
def create_panel(id):
    # Implicitly registers, implicitly creates viewmodel
    pass

# ✅ Good: Explicit steps
def create_panel(
    panel_id: str,
    *,
    viewmodel: BaseViewModel,
    icon: str,
    tooltip: str
) -> BasePanel:
    """Create a panel.

    Args:
        panel_id: Unique identifier (e.g., "files", "search")
        viewmodel: The viewmodel instance to bind
        icon: Icon name from IconRegistry (e.g., "folder", "search")
        tooltip: Hover text shown in activity bar

    Returns:
        Configured panel widget

    Example:
        >>> vm = FileTreeViewModel(file_service=file_service)
        >>> panel = create_panel("files", viewmodel=vm, icon="folder", tooltip="Files")
    """
    pass
```

### 2. Use Descriptive Type Hints

LLMs use type hints to understand function signatures.

```python
# ❌ Bad: Vague types
def subscribe(event_type, handler):
    pass

# ✅ Good: Precise types
def subscribe(
    event_type: type[E],
    handler: Callable[[E], None]
) -> Callable[[], None]:
    """Subscribe to events of a specific type.

    Returns:
        Unsubscribe function - call to stop receiving events
    """
    pass
```

### 3. Provide Complete Examples

Every public API should have usage examples in docstrings.

```python
class IconButton(QToolButton):
    """Button with a Font Awesome icon.

    Usage:
        # Simple icon button
        close_btn = IconButton("xmark", size=12)
        close_btn.clicked.connect(self.close)

        # Icon button with tooltip
        save_btn = IconButton("floppy-disk", tooltip="Save (Ctrl+S)")

        # Colored icon
        error_btn = IconButton("exclamation", color="#f14c4c")

    Args:
        icon: Icon name from IconRegistry (see docs/icons.md)
        size: Icon size in pixels (default: 16)
        color: Icon color as hex string (default: uses theme foreground)
        tooltip: Hover text (default: none)
    """
    pass
```

### 4. Consistent Naming Conventions

Use predictable patterns that LLMs can learn.

```python
# Naming patterns to follow:

# Events: Past tense or "Requested" for commands
DocumentOpened       # Something happened
DocumentOpenRequested  # Request to do something
TaskStarted
TaskCompleted

# Services: Noun + "Service"
FileService
StorageService
NotificationService

# ViewModels: Entity + "ViewModel"
FileTreeViewModel
DocumentViewModel
SearchViewModel

# Managers: Noun + "Manager"
ThemeManager
ShortcutManager
StateManager

# Factories: Entity + "Factory"
RendererFactory
PanelFactory

# Registries: Entity + "Registry"
IconRegistry
PanelRegistry
CommandRegistry
```

### 5. Builder Pattern for Complex Objects

When objects have many configuration options, use builders.

```python
# ❌ Bad: Too many constructor parameters
panel = Panel(
    id="search",
    icon="search",
    tooltip="Search (Ctrl+Shift+F)",
    shortcut="Ctrl+Shift+F",
    category="navigation",
    order=2,
    persist_state=True,
    ...
)

# ✅ Good: Builder pattern
panel = (
    PanelBuilder("search")
    .icon("search")
    .tooltip("Search (Ctrl+Shift+F)")
    .shortcut("Ctrl+Shift+F")
    .category("navigation")
    .order(2)
    .persist_state()
    .build()
)
```

### 6. Error Messages Should Be Actionable

Tell the LLM (and user) exactly what went wrong and how to fix it.

```python
# ❌ Bad: Vague error
raise ValueError("Invalid service")

# ✅ Good: Actionable error
raise ServiceNotFoundError(
    f"Service '{service_name}' not registered. "
    f"Available services: {list(self._services.keys())}. "
    f"Register with container.register({service_name}, MyImplementation)"
)
```

## API Reference Patterns

### Service Registration **[IMPLEMENTED]**

**Implementation**: `app/core/container.py` - See `create_container()` function

```python
# app/core/container.py

# Pattern 1: Register instance (singleton)
container.register(EventBus, EventBus(), singleton=True)

# Pattern 2: Register class (factory)
container.register(FileService, LocalFileService)

# Pattern 3: Register with dependencies
container.register(
    DocumentService,
    lambda: DocumentService(
        file_service=container.get(FileService),
        renderer_factory=container.get(RendererFactory)
    )
)

# Pattern 4: Register protocol -> implementation
container.register(StorageProtocol, JsonStorage, singleton=True)
```

### Event Subscription **[IMPLEMENTED]**

**Implementation**: `app/core/events.py` - See `EventBus` and `ScopedEventBus` classes

```python
# app/core/events.py

# Pattern 1: Simple subscription
unsub = event_bus.subscribe(DocumentOpened, self._on_document_opened)

# Pattern 2: Scoped subscription (auto-cleanup)
scoped = event_bus.scoped(self)  # self is a QObject
scoped.subscribe(DocumentOpened, self._on_document_opened)

# Pattern 3: Async handler
event_bus.subscribe_async(TaskCompleted, self._on_task_completed_async)

# Pattern 4: Filtered subscription
event_bus.subscribe(
    TaskEvent,
    self._on_task_event,
    filter=lambda e: e.task_id == self.task_id
)
```

### State Management **[IMPLEMENTED]**

**Implementation**: `app/core/state.py` - See `StateManager` and `StateSlice` classes

```python
# app/core/state.py

# Pattern 1: Create state slice
window_state = state_manager.create_slice(
    "window",
    WindowState,
    WindowState(width=1200, height=800)
)

# Pattern 2: Read state
width = window_state.state.width
# or
width = window_state.get("width")

# Pattern 3: Update state
window_state.update(width=1400, height=900)

# Pattern 4: Subscribe to changes
window_state.changed.connect(lambda key, val: print(f"{key} = {val}"))

# Pattern 5: Replace entire state
window_state.replace(WindowState(width=800, height=600))
```

### ViewModel Properties **[PLANNED]**

**Target Phase**: Phase 9 (MVVM Architecture)

```python
# app/viewmodels/base.py

class MyViewModel(BaseViewModel):
    # Pattern 1: Simple observable property
    count = observable(int, default=0)
    name = observable(str, default="")

    # Pattern 2: Collection property
    items = observable(list, default=[])

    # Pattern 3: Computed property (read-only)
    @computed("count")
    def doubled(self) -> int:
        return self.count * 2

    # Pattern 4: Command with can_execute
    @command(can_execute=lambda self: self.count > 0)
    def decrement(self):
        self.count -= 1


# In widget code:

# Pattern 1: Bind to property changes
vm.bind("count", lambda c: self.label.setText(str(c)))

# Pattern 2: Two-way binding
self.line_edit.bind_text(vm, "name")

# Pattern 3: One-way binding with transform
vm.bind("items", lambda items: self.list_widget.clear() or [
    self.list_widget.addItem(i.name) for i in items
])
```

### Panel Registration **[PLANNED]**

**Target Phase**: Phase 6 (Panel System)

```python
# app/panels/registry.py

# Pattern 1: Decorator-based registration
@panel(
    id="files",
    icon="folder",
    tooltip="Files (Ctrl+Shift+E)",
    category="explorer"
)
class FileTreePanel(BasePanel):
    pass


# Pattern 2: Programmatic registration
panel_registry.register(
    PanelInfo(
        id="search",
        icon="search",
        tooltip="Search (Ctrl+Shift+F)",
        factory=lambda container: SearchPanel(container.get(SearchViewModel))
    )
)


# Pattern 3: Panel with state persistence
@panel(id="history", persist_state=True)
class HistoryPanel(BasePanel):
    # State automatically saved/restored
    state: HistoryPanelState
```

### Shortcut Registration **[PLANNED]**

**Target Phase**: Phase 7 (Keyboard & Commands)

```python
# app/core/shortcuts.py

# Pattern 1: Simple shortcut
shortcuts.register("save", "Ctrl+S", self.save)

# Pattern 2: Shortcut with category
shortcuts.register(
    "toggle_sidebar",
    "Ctrl+B",
    self._toggle_sidebar,
    category="View"
)

# Pattern 3: Context-specific shortcut
shortcuts.register(
    "delete_line",
    "Ctrl+Shift+K",
    self._delete_line,
    context="editor"  # Only active when editor is focused
)

# Pattern 4: Multi-key shortcut
shortcuts.register(
    "keyboard_shortcuts",
    "Ctrl+K Ctrl+S",
    self._show_shortcuts
)
```

### Theme Customization **[IMPLEMENTED]**

**Implementation**: `app/theme/manager.py`, `app/theme/base.py`

```python
# app/theme/manager.py

# Pattern 1: Create theme from base
my_theme = Theme(
    name="my-dark",
    colors=ThemeColors(
        background="#0d1117",
        accent="#58a6ff"
    )
)
theme_manager.register(my_theme)

# Pattern 2: Extend existing theme
base = theme_manager.get("dark")
custom = base.model_copy(
    update={"colors": base.colors.model_copy(update={"accent": "#ff0000"})}
)
theme_manager.register(custom)

# Pattern 3: Dynamic theme switching
theme_manager.set_theme("my-dark")

# Pattern 4: React to theme changes
theme_manager.theme_changed.connect(lambda t: self._apply_theme(t))
```

### Icon Usage **[PLANNED]**

**Target Phase**: Phase 2 (Core UI Components)

```python
# app/components/icons.py

# Pattern 1: Simple icon widget
icon = Icon("folder")

# Pattern 2: Sized and colored icon
icon = Icon("warning", size=24, color="#f0ad4e")

# Pattern 3: Icon button
btn = IconButton("close", tooltip="Close", size=12)
btn.clicked.connect(self.close)

# Pattern 4: Icon in other widgets
action = QAction()
action.setIcon(Icon.as_qicon("save"))

# Pattern 5: Find icon by name (for LLM reference)
# See resources/fonts/icons.yml for full list
# Common icons: folder, file, search, close, save, settings, play, stop
```

### Notification/Toast **[PLANNED]**

**Target Phase**: Phase 5 (Feedback Components)

```python
# app/components/toast.py

# Pattern 1: Via event bus
event_bus.publish(NotificationRequested(
    title="File Saved",
    message="document.txt saved successfully",
    level="success",
    duration=3000
))

# Pattern 2: Via notification service
notification_service.success("File Saved", "document.txt saved")
notification_service.error("Error", "Could not save file", duration=5000)
notification_service.info("Info", "Auto-saving enabled")
notification_service.warning("Warning", "Unsaved changes")
```

### Async Operations **[PLANNED]**

**Target Phase**: Phase 13 (Async Task Queue)

```python
# app/core/tasks.py

# Pattern 1: Submit async task
result = await task_queue.submit(Task(
    id="fetch_data",
    name="Fetching data...",
    coro=lambda: fetch_remote_data(url)
))

# Pattern 2: Track progress
task_queue.task_progress.connect(lambda id, pct: print(f"{id}: {pct}%"))

# Pattern 3: Cancel task
task_queue.cancel("fetch_data")

# Pattern 4: Run with timeout
try:
    result = await asyncio.wait_for(
        task_queue.submit(task),
        timeout=30.0
    )
except asyncio.TimeoutError:
    notification_service.error("Timeout", "Operation timed out")
```

## Common Patterns for LLM Agents **[PLANNED]**

These patterns will be available starting in Phase 6+.

### Adding a New Panel **[PLANNED - Phase 6]**

```python
# 1. Create viewmodel (app/viewmodels/my_panel.py)
class MyPanelViewModel(BaseViewModel):
    items = observable(list, default=[])
    selected = observable(str, default="")

    def __init__(self, my_service: MyService, event_bus: EventBus):
        super().__init__(event_bus=event_bus)
        self.my_service = my_service

    def load_items(self):
        self.items = self.my_service.get_items()

    def select(self, item_id: str):
        self.selected = item_id
        self.publish_event(ItemSelected(item_id))


# 2. Create panel widget (app/panels/my_panel.py)
@panel(id="my_panel", icon="list", tooltip="My Panel (Ctrl+Shift+M)")
class MyPanel(BasePanel):
    def __init__(self, viewmodel: MyPanelViewModel):
        super().__init__()
        self.viewmodel = viewmodel
        self._setup_ui()
        self._bind_viewmodel()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        self.list_widget = QListWidget()
        layout.addWidget(self.list_widget)

    def _bind_viewmodel(self):
        self.viewmodel.bind("items", self._update_list)
        self.list_widget.currentTextChanged.connect(self.viewmodel.select)

    def _update_list(self, items):
        self.list_widget.clear()
        for item in items:
            self.list_widget.addItem(item.name)


# 3. Register in container (app/core/container.py)
container.register(MyService, MyServiceImpl)
container.register(
    MyPanelViewModel,
    lambda: MyPanelViewModel(
        my_service=container.get(MyService),
        event_bus=container.get(EventBus)
    )
)
```

### Adding a New Event **[IMPLEMENTED]**

**Implementation**: See `app/core/events.py` for examples

```python
# 1. Define event (app/core/events.py)
@dataclass(frozen=True)
class ItemSelected(Event):
    """Fired when user selects an item."""
    item_id: str
    source: str = "unknown"  # Where selection originated


# 2. Publish event (in viewmodel)
self.publish_event(ItemSelected(item_id="123", source="my_panel"))


# 3. Subscribe to event (in main window or other viewmodel)
event_bus.subscribe(ItemSelected, self._on_item_selected)

def _on_item_selected(self, event: ItemSelected):
    logger.info(f"Item {event.item_id} selected from {event.source}")
    # React to selection
```

### Adding a New Service **[PLANNED - Phase 8]**

```python
# 1. Define protocol (app/services/protocols.py)
class MyService(Protocol):
    """Service for doing something."""

    def get_items(self) -> list[Item]:
        """Get all items."""
        ...

    def save_item(self, item: Item) -> None:
        """Save an item."""
        ...


# 2. Implement service (app/services/my_service.py)
class MyServiceImpl(MyService):
    def __init__(self, storage: StorageService):
        self.storage = storage

    def get_items(self) -> list[Item]:
        return self.storage.get("items", [])

    def save_item(self, item: Item) -> None:
        items = self.get_items()
        items.append(item)
        self.storage.set("items", items)


# 3. Create mock for testing (app/services/testing.py)
class MockMyService(MyService):
    def __init__(self):
        self.items: list[Item] = []
        self.saved_items: list[Item] = []

    def get_items(self) -> list[Item]:
        return self.items

    def save_item(self, item: Item) -> None:
        self.saved_items.append(item)


# 4. Register in container (app/core/container.py)
container.register(MyService, MyServiceImpl, singleton=True)
```

### Adding a Keyboard Shortcut **[PLANNED - Phase 7]**

```python
# 1. Register shortcut (in main_window.py _setup_shortcuts)
self.shortcut_manager.register(
    action="show_my_panel",
    shortcut="Ctrl+Shift+M",
    callback=self._show_my_panel,
    category="View"
)

# 2. Implement callback
def _show_my_panel(self):
    self.sidebar.activate_panel("my_panel")
```

### Adding a Command to Palette **[PLANNED - Phase 7]**

```python
# 1. Register command (app/core/commands.py)
command_registry.register(
    Command(
        id="my_panel.refresh",
        title="My Panel: Refresh Items",
        callback=lambda: container.get(MyPanelViewModel).load_items(),
        category="My Panel"
    )
)

# Commands are automatically available in command palette (Ctrl+Shift+P)
```

## Testing Patterns

### Unit Testing ViewModels

```python
def test_my_viewmodel_select():
    # Arrange
    mock_service = MockMyService()
    mock_service.items = [Item(id="1", name="Test")]
    event_bus = EventBus()
    recorder = EventBusRecorder(event_bus)

    vm = MyPanelViewModel(my_service=mock_service, event_bus=event_bus)

    # Act
    vm.load_items()
    vm.select("1")

    # Assert
    assert vm.selected == "1"
    assert len(recorder.events_of_type(ItemSelected)) == 1
```

### Integration Testing Panels

```python
def test_my_panel_shows_items(qapp):
    # Arrange
    mock_service = MockMyService()
    mock_service.items = [Item(id="1", name="Test Item")]
    vm = MyPanelViewModel(my_service=mock_service, event_bus=EventBus())

    # Act
    panel = MyPanel(viewmodel=vm)
    vm.load_items()
    qapp.processEvents()

    # Assert
    assert panel.list_widget.count() == 1
    assert panel.list_widget.item(0).text() == "Test Item"
```

### E2E Testing with MCP

```python
async def test_panel_interaction():
    # Launch app
    await mcp.app_control("launch")

    # Navigate to panel
    await mcp.interact("[test-id=activity-bar-my_panel]", "click")

    # Wait for panel content
    await mcp.wait_for("[test-id=my-panel-list]", timeout=5000)

    # Take screenshot
    screenshot = await mcp.screenshot()

    # Verify content
    tree = await mcp.inspect("[test-id=my-panel-list]")
    assert len(tree["children"]) > 0
```
