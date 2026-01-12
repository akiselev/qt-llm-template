# Existing Cross-Cutting Concerns to Redesign

This document catalogs the cross-cutting concerns from `colonial-gui` that should be redesigned for the template repository.

## 1. Dependency Injection / Service Locator

### Current Implementation
- **Location**: `app/services/locator.py`, `app/container.py`
- **Pattern**: ServiceLocator with Pydantic-based constructor injection
- **Strengths**: Lightweight, supports lazy instantiation, auto-wires Pydantic models
- **Weaknesses**: String-based service names, no type safety at lookup time

### Redesign Recommendations

1. **Add Type-Safe Service Resolution**
```python
# Current (string-based)
event_bus = locator.get("event_bus")  # Returns Any

# Proposed (type-safe)
event_bus = locator.get(EventBus)  # Returns EventBus
```

2. **Declarative Service Registration**
```python
# Current (imperative in container.py)
locator.register_instance("event_bus", EventBus())

# Proposed (declarative with decorators)
@service(singleton=True)
class EventBus:
    pass
```

3. **Scope Management**
- Add request/session scoped services for complex apps
- Clear lifecycle hooks (on_start, on_stop)

### Template API Design
```python
# core/di.py
class Container:
    def register(self, protocol: type[T], impl: type | T, *, singleton: bool = True) -> None
    def get(self, protocol: type[T]) -> T
    def construct(self, cls: type[T], **overrides) -> T

# Usage
container.register(EventBusProtocol, EventBus, singleton=True)
event_bus = container.get(EventBusProtocol)  # Type-safe!
```

---

## 2. State Management & Persistence

### Current Implementation
- **Location**: `app/models.py`, `app/utils/state_manager.py`, `app/services/session.py`
- **Pattern**: Pydantic models + JSON serialization via QSettings wrapper
- **Strengths**: Type-safe state, automatic serialization, clean Pydantic models
- **Weaknesses**: Manual save/restore, no reactive state updates, monolithic SessionState

### Redesign Recommendations

1. **Reactive State with Signals**
```python
# Current
state = state.model_copy(update={"key": value})
session_service.save_session_state(state)

# Proposed (reactive)
state.key = value  # Automatically emits signal and persists
```

2. **Modular State Slices**
```python
# Instead of one giant SessionState, use composable slices
class WindowState(StateSlice):
    geometry: WindowGeometry

class DocumentState(StateSlice):
    open_documents: list[DocumentInfo]

class AppState(CompositeState):
    window: WindowState
    documents: DocumentState
```

3. **Auto-Persistence**
```python
@auto_persist(debounce_ms=500)
class AppState(BaseState):
    # Changes automatically saved after 500ms debounce
    pass
```

### Template API Design
```python
# core/state.py
class StateManager:
    def __init__(self, store: SettingsStore): ...
    def create_slice(self, name: str, model: type[BaseModel]) -> StateSlice
    def save(self) -> None
    def load(self) -> None

class StateSlice(Generic[T]):
    changed = Signal(str, object)  # property_name, new_value
    def update(self, **kwargs) -> None
    def get(self) -> T
```

---

## 3. Event Bus / Pub-Sub

### Current Implementation
- **Location**: `app/utils/event_bus.py`, `app/events.py`
- **Pattern**: Type-safe publish/subscribe with frozen dataclass events
- **Strengths**: Clean, lightweight, instrumentation support
- **Weaknesses**: No async support, no event filtering, manual cleanup

### Redesign Recommendations

1. **Async Event Support**
```python
# Support both sync and async handlers
@bus.subscribe(DocumentOpened)
async def on_document_opened(event: DocumentOpened):
    await process_document(event.path)
```

2. **Automatic Cleanup with Context Managers**
```python
# Current (manual)
unsub = bus.subscribe(Event, handler)
self._unsubscribers.append(unsub)
# ... in closeEvent:
for unsub in self._unsubscribers: unsub()

# Proposed (automatic with context)
with bus.scoped_subscription(Event, handler):
    # Handler active within scope
```

3. **Event Filtering**
```python
# Subscribe with filter
bus.subscribe(TaskEvent, handler, filter=lambda e: e.task_id == "123")
```

### Template API Design
```python
# core/events.py
class EventBus:
    def publish(self, event: Event) -> None
    def subscribe(self, event_type: type[E], handler: Handler[E]) -> Unsubscribe
    def subscribe_async(self, event_type: type[E], handler: AsyncHandler[E]) -> Unsubscribe
    def scoped(self, owner: QObject) -> ScopedEventBus  # Auto-cleanup on owner destroyed
```

---

## 4. MVVM Implementation

### Current Implementation
- **Location**: `app/viewmodels/base.py`, `app/widgets/base.py`
- **Pattern**: QObject-based viewmodels with property_changed signal
- **Strengths**: Clean separation, observable properties, collection support
- **Weaknesses**: Verbose property definitions, manual signal connections

### Redesign Recommendations

1. **Declarative Property Binding**
```python
# Current (manual)
vm.property_changed.connect(self._on_property_changed)
def _on_property_changed(self, name, value):
    if name == "items": self._update_items(value)

# Proposed (declarative)
@bind(vm.items)
def _update_items(self, items: list):
    # Called automatically when vm.items changes
```

2. **Property Decorators**
```python
class MyViewModel(BaseViewModel):
    # Current
    def __init__(self):
        self._count = 0
    @property
    def count(self): return self._count
    @count.setter
    def count(self, v): self._update_property("count", v)

    # Proposed
    count = observable(int, default=0)
```

3. **Two-Way Binding**
```python
# Bind widget to viewmodel property
self.line_edit.bind_text(vm, "search_query")  # Two-way sync
```

### Template API Design
```python
# viewmodels/base.py
class BaseViewModel(QObject):
    def observable(type_: type, default=None) -> ObservableProperty
    def computed(deps: list[str]) -> ComputedProperty
    def command(can_execute: Callable = None) -> Command

# Example usage
class SearchViewModel(BaseViewModel):
    query = observable(str, default="")
    results = observable(list, default=[])
    is_searching = computed(["query"], lambda self: len(self.query) > 0)
```

---

## 5. Theming System

### Current Implementation
- **Location**: `app/styles.py`
- **Pattern**: Single monolithic QSS string (563 lines)
- **Strengths**: VSCode Dark theme, comprehensive coverage
- **Weaknesses**: Not customizable, no theme switching, hardcoded colors

### Redesign Recommendations

1. **Theme Variables**
```python
# Define theme as variables
class Theme(BaseModel):
    background: str = "#1e1e1e"
    foreground: str = "#cccccc"
    accent: str = "#007acc"
    border: str = "#2d2d30"
    # ...

# Generate QSS from variables
qss = theme_to_qss(dark_theme)
```

2. **Multiple Themes**
```python
themes = {
    "vscode-dark": VSCodeDarkTheme(),
    "vscode-light": VSCodeLightTheme(),
    "dracula": DraculaTheme(),
}
```

3. **Runtime Theme Switching**
```python
theme_manager.set_theme("vscode-light")  # Applies immediately
```

4. **Component-Level Styling**
```python
# Instead of global QSS, per-component theming
class ThemedButton(QPushButton):
    def apply_theme(self, theme: Theme):
        self.setStyleSheet(f"background: {theme.accent};")
```

### Template API Design
```python
# theme.py
class ThemeManager:
    current_theme: Theme
    theme_changed = Signal(Theme)

    def register_theme(self, name: str, theme: Theme) -> None
    def set_theme(self, name: str) -> None
    def get_qss(self) -> str

class Theme(BaseModel):
    # Color palette
    colors: ThemeColors
    # Typography
    fonts: ThemeFonts
    # Spacing
    spacing: ThemeSpacing
```

---

## 6. Keyboard Shortcuts System

### Current Implementation
- **Location**: `app/utils/shortcuts.py`, `app/widgets/shortcut_editor.py`
- **Pattern**: ShortcutManager + QActions
- **Strengths**: Persistent, editable UI, event-driven updates
- **Weaknesses**: Requires manual QAction creation, verbose registration

### Redesign Recommendations

1. **Declarative Shortcut Definition**
```python
# Current
shortcut_manager.register_action("save", self.save, action)
shortcut_manager.register_action("open", self.open, action2)

# Proposed
@shortcut("Ctrl+S", "Save File")
def save(self): ...

@shortcut("Ctrl+O", "Open File")
def open(self): ...
```

2. **Context-Aware Shortcuts**
```python
# Shortcuts active only in certain contexts
@shortcut("Enter", "Execute", context="editor")
def execute_in_editor(self): ...

@shortcut("Enter", "Open", context="file_tree")
def open_selected_file(self): ...
```

3. **Shortcut Groups**
```python
class FileShortcuts(ShortcutGroup):
    save = Shortcut("Ctrl+S", "Save")
    open = Shortcut("Ctrl+O", "Open")
    close = Shortcut("Ctrl+W", "Close")
```

### Template API Design
```python
# core/shortcuts.py
class ShortcutManager:
    def register(self, action: str, shortcut: str, callback: Callable, *,
                 context: str = "global", category: str = "General") -> None
    def update(self, action: str, shortcut: str) -> None
    def get_all(self) -> list[ShortcutInfo]
    def get_for_context(self, context: str) -> list[ShortcutInfo]
```

---

## 7. Panel / Plugin System

### Current Implementation
- **Location**: `app/core/panels.py`, `app/widgets/static_left_panel.py`
- **Pattern**: BuiltinPanelRegistry with factory functions
- **Strengths**: Decoupled registration, service locator integration
- **Weaknesses**: Manual registration, no dynamic loading, limited metadata

### Redesign Recommendations

1. **Declarative Panel Definition**
```python
# Current (imperative)
builtin_panel_registry.register(BuiltinPanel(
    id="files", icon=0xF07B, tooltip="Files", factory=create_file_tree
))

# Proposed (declarative)
@panel(id="files", icon="folder", tooltip="Files (Ctrl+Shift+E)")
class FileTreePanel(BasePanel):
    pass
```

2. **Plugin Discovery**
```python
# Auto-discover panels in a directory
panel_registry.discover("app/panels/")
```

3. **Panel Lifecycle Hooks**
```python
class BasePanel:
    def on_show(self): ...
    def on_hide(self): ...
    def on_activate(self): ...
    def on_deactivate(self): ...
```

4. **Panel State**
```python
# Automatic state persistence per panel
@panel(id="search", persist_state=True)
class SearchPanel(BasePanel):
    state: SearchPanelState  # Auto-saved/restored
```

### Template API Design
```python
# panels/registry.py
class PanelRegistry:
    def register(self, panel_class: type[BasePanel]) -> None
    def discover(self, path: str) -> None
    def get(self, panel_id: str) -> PanelInfo
    def get_all(self) -> list[PanelInfo]

@dataclass
class PanelInfo:
    id: str
    icon: str | int
    tooltip: str
    factory: Callable
    category: str = "default"
    order: int = 0
```

---

## 8. Icon System

### Current Implementation
- **Location**: `app/widgets/icon.py`, `app/widgets/icon_button.py`
- **Pattern**: FontAwesomeRegistry singleton + FaIcon/FaIconButton widgets
- **Strengths**: Scalable vector icons, consistent styling
- **Weaknesses**: Codepoint-based (0xf00d), requires manual lookup

### Redesign Recommendations

1. **Named Icons**
```python
# Current
icon = FaIcon(codepoint=0xf00d)

# Proposed
icon = Icon("close")  # or Icon.close
```

2. **Icon Registry with Aliases**
```python
# icons.py
icons = IconRegistry()
icons.register("close", 0xf00d, aliases=["x", "xmark"])
icons.register("folder", 0xF07B, aliases=["directory"])
```

3. **Multiple Icon Sources**
```python
# Support multiple icon fonts/sources
icons.add_source("fa", FontAwesomeSource("fonts/fa.otf"))
icons.add_source("material", MaterialIconSource("fonts/material.otf"))

Icon("fa:close")
Icon("material:folder")
```

### Template API Design
```python
# components/icons.py
class IconRegistry:
    def register(self, name: str, codepoint: int, *, source: str = "default") -> None
    def get(self, name: str) -> IconInfo

class Icon(QWidget):
    def __init__(self, name: str, size: int = 16, color: QColor = None): ...

class IconButton(QToolButton):
    def __init__(self, icon: str, *, tooltip: str = "", size: int = 16): ...
```

---

## 9. MCP Server for Testing

### Current Implementation
- **Location**: `app/mcp/`
- **Pattern**: Separate MCP server that launches app as subprocess
- **Strengths**: Full E2E testing, screenshot capture, widget inspection
- **Weaknesses**: Complex setup, subprocess management overhead

### Redesign Recommendations

1. **Simplified Tool Interface**
```python
# Current (separate server)
# Start: colonial-mcp

# Proposed (integrated)
# MCP tools available when app starts with --mcp flag
./app.py --mcp
```

2. **Declarative Test Scenarios**
```yaml
# e2e/scenarios/open_file.yml
name: Open File
steps:
  - action: launch_app
  - action: wait_for
    element: "[test-id=file-tree]"
  - action: click
    element: "[test-id=open-button]"
  - action: screenshot
    name: after_open
  - assert: element_visible
    element: "[test-id=document-viewer]"
```

3. **Built-in Test Assertions**
```python
# MCP tool with assertion support
mcp.assert_element_visible("[test-id=save-button]")
mcp.assert_element_text("[test-id=title]", "Untitled")
```

### Template API Design
```python
# mcp/tools.py - Simplified tool registration
@mcp_tool("app_control")
async def app_control(operation: str, **kwargs):
    """Control app lifecycle: launch, shutdown, reset"""
    ...

@mcp_tool("screenshot")
async def screenshot(format: str = "png") -> bytes:
    """Capture current app state"""
    ...

@mcp_tool("interact")
async def interact(selector: str, action: str, **kwargs):
    """Interact with UI element"""
    ...
```

---

## 10. Document/Content Rendering

### Current Implementation
- **Location**: `app/renderers/`
- **Pattern**: ContentRenderer protocol + RendererFactory
- **Strengths**: Pluggable renderers, caching support, type detection
- **Weaknesses**: Synchronous rendering, no streaming for large files

### Redesign Recommendations

1. **Async Rendering**
```python
# Current (sync)
result = renderer.render_page(path, page, zoom)

# Proposed (async)
result = await renderer.render_page_async(path, page, zoom)
```

2. **Streaming for Large Files**
```python
async for chunk in renderer.render_stream(path):
    yield chunk
```

3. **Render Cancellation**
```python
task = renderer.render_async(path, page, zoom)
task.cancel()  # Cancel if user navigates away
```

### Template API Design
```python
# renderers/base.py
class ContentRenderer(Protocol):
    async def render_page(self, path: Path, page: int, zoom: float) -> RenderResult
    def total_pages(self, path: Path) -> int
    def supports(self, path: Path) -> bool
    def clear_cache(self, path: Path = None) -> None
```

---

## 11. Testing Infrastructure

### Current Implementation
- **Location**: `tests/`, `conftest.py`
- **Pattern**: pytest + pytest-qt + mock services
- **Strengths**: Good fixture design, offscreen Qt support
- **Weaknesses**: E2E requires separate MCP server

### Redesign Recommendations

1. **Unified Test Runner**
```bash
# Single command for all test types
uv run test          # All tests
uv run test:unit     # Unit only
uv run test:e2e      # E2E only (auto-starts MCP)
```

2. **Component Test Helpers**
```python
# Easy component testing
def test_button_click(component_harness):
    button = component_harness.mount(MyButton, props={"label": "Click"})
    button.click()
    assert button.clicked_count == 1
```

3. **Visual Regression Testing**
```python
@visual_test
def test_theme_appearance(app):
    screenshot = app.screenshot()
    assert screenshot.matches_baseline("theme_dark.png")
```

### Template API Design
```python
# tests/conftest.py
@pytest.fixture
def app_harness(qapp):
    """Full app test harness with MCP tools built-in"""
    return AppHarness(qapp)

@pytest.fixture
def component_harness(qapp):
    """Isolated component testing"""
    return ComponentHarness(qapp)
```

---

## Summary: Priority Order for Redesign

| Priority | Concern | Effort | Impact |
|----------|---------|--------|--------|
| 1 | Theming System | Medium | High |
| 2 | Dependency Injection | Low | High |
| 3 | State Management | Medium | High |
| 4 | MVVM Bindings | Medium | High |
| 5 | Icon System | Low | Medium |
| 6 | Keyboard Shortcuts | Low | Medium |
| 7 | Panel System | Medium | Medium |
| 8 | Event Bus | Low | Medium |
| 9 | MCP Testing | High | High |
| 10 | Document Rendering | Medium | Low |
| 11 | Test Infrastructure | Medium | Medium |
