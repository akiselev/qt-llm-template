# GUI Configuration Design: Single-File Entrypoint

**Status**: Design document — informed by branch review of all in-flight work.

## Problem

The GUI is assembled **imperatively** across scattered files. To understand "what does this
application look like," you must read `main.py`, `main_window.py`, `config.py`, and every
component constructor. To add a panel, you touch 3+ files. There is no single source of truth.

After reviewing all in-flight branches, the problem gets worse: each branch adds more
imperative wiring in `MainWindow._register_panels()`, `_setup_menu_bar()`,
`_register_default_commands()`, etc. Post-merge, MainWindow will be a 300+ line
orchestration file that mixes layout, registration, and event handling.

## Branch Inventory

These branches exist and must be accounted for in the design:

| Branch | Component | Registration Pattern Used |
|--------|-----------|--------------------------|
| `add-statusbar-container` | StatusBar + StatusBarItem | `status_bar.add_item(StatusBarItem(...))` in MainWindow |
| `complete-command-palette` | CommandPalette + Command | `command_palette.register_command(Command(...))` in MainWindow |
| `integrate-menu-bar` | MenuBar + MenuDef + MenuItemDef | `MenuBar._build_default_menus()` hardcoded inside component |
| `complete-baseviewmodel-mvvm` | BaseViewModel + observable/computed/command | N/A (infrastructure, no registration) |
| `complete-input-components` | RadioGroup, Slider, NumberInput | N/A (leaf components, no registration) |
| `complete-textarea-component` | TextArea | N/A (leaf component, no registration) |
| `complete-tree-component` | Tree + TreeItem | N/A (leaf component, no registration) |

**Key observation**: The four "container" components (ActivityBar, Sidebar, BottomPanel,
StatusBar) plus CommandPalette and MenuBar all use **imperative registration** — each with
its own item dataclass and `add_*`/`register_*` method. The leaf components (Button, Input,
Tree, etc.) don't need registration at all.

## What Needs Declarative Configuration

Only **structural/compositional** concerns belong in the config. Leaf components are
instantiated by panel factories, not configured globally.

| Concern | Current Location | Should Be In Config |
|---------|-----------------|---------------------|
| Sidebar panels | `MainWindow._register_panels()` | Yes |
| Activity bar items | `MainWindow._register_panels()` | Yes (derived from sidebar panels) |
| Bottom panel tabs | `MainWindow._register_panels()` | Yes |
| Status bar items | `MainWindow._register_panels()` (statusbar branch) | Yes |
| Menu structure | `MenuBar._build_default_menus()` (menu branch) | Yes |
| Commands | `MainWindow._register_default_commands()` (palette branch) | Yes |
| Keyboard shortcuts | Scattered across branches | Yes |
| Layout dimensions | `config.py` state models + hardcoded constants | Yes |
| Theme list | `main.py` | Yes |
| App metadata | `main.py` + `config.py` | Yes |
| Window state | `config.py` (WindowState, SidebarState, etc.) | **No** — runtime state, not structure |
| Component internals | Individual component files | **No** — implementation detail |

## Design: `app/gui.py`

A single Python module containing Pydantic models and frozen dataclasses that describe the
entire application shell. The framework reads this at startup; the LLM reads/edits this
for customization.

### Principles

1. **Data over code** — Definitions are frozen dataclasses or Pydantic models, not classes
   with behavior. The only callables are factory functions.
2. **Factories take `Container`** — Panel/tab factories receive the DI container so they can
   resolve any service. This keeps `gui.py` decoupled from service instances.
3. **Lazy creation** — Panels are created when first shown, not at startup.
4. **Flat lists, not nested trees** — Each concern is a flat list. The framework handles
   the wiring (e.g., sidebar panels automatically get activity bar items).
5. **Order via explicit field** — `order: int` on each item, not list position.

### The Configuration

```python
"""app/gui.py — Declarative GUI configuration.

Single source of truth for the application's UI structure. The framework
reads this module at startup and assembles the GUI. An LLM reads and edits
this file to customize the application.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Optional, List
from pydantic import BaseModel

from PySide6.QtWidgets import QWidget


# ---------------------------------------------------------------------------
# Type alias for panel/widget factories
# ---------------------------------------------------------------------------

# A factory that receives the DI Container and returns a QWidget.
# Used for lazy panel creation.
WidgetFactory = Callable[["Container"], QWidget]


# ---------------------------------------------------------------------------
# App identity
# ---------------------------------------------------------------------------

class AppDef(BaseModel):
    name: str = "Qt LLM Template"
    version: str = "0.1.0"
    organization: str = "Qt LLM"
    default_theme: str = "dark"


# ---------------------------------------------------------------------------
# Layout constraints (not runtime state — those stay in config.py)
# ---------------------------------------------------------------------------

class LayoutDef(BaseModel):
    activity_bar_width: int = 48
    sidebar_default_width: int = 300
    sidebar_min_width: int = 170
    sidebar_max_width: int = 800
    sidebar_position: str = "left"          # "left" | "right"
    bottom_panel_default_height: int = 200
    bottom_panel_min_height: int = 100
    bottom_panel_max_height: int = 800
    bottom_panel_visible: bool = True
    status_bar_height: int = 22
    status_bar_visible: bool = True
    menu_bar_visible: bool = True


# ---------------------------------------------------------------------------
# Sidebar panels → also drives ActivityBar items
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class SidebarPanelDef:
    id: str                                 # e.g. "files"
    title: str                              # e.g. "Explorer"
    icon: str                               # Icon name from ICON_MAP
    tooltip: str = ""
    shortcut: str = ""                      # e.g. "Ctrl+Shift+E"
    order: int = 0
    factory: Optional[WidgetFactory] = None # Lazy creation; None = placeholder


# ---------------------------------------------------------------------------
# Bottom panel tabs
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class BottomTabDef:
    id: str
    title: str
    icon: str = ""
    shortcut: str = ""
    order: int = 0
    closable: bool = False
    factory: Optional[WidgetFactory] = None


# ---------------------------------------------------------------------------
# Status bar items
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class StatusBarItemDef:
    id: str
    text: str
    tooltip: str = ""
    icon: str = ""
    alignment: str = "left"                 # "left" | "right"
    priority: int = 0                       # Higher = further from edge
    command: str = ""                       # Command ID on click
    visible: bool = True


# ---------------------------------------------------------------------------
# Menu bar structure
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class MenuItemDef:
    id: str                                 # e.g. "file.new"
    label: str                              # e.g. "&New File"
    shortcut: str = ""
    enabled: bool = True
    checkable: bool = False
    checked: bool = False
    separator_after: bool = False


@dataclass(frozen=True)
class MenuDef:
    title: str                              # e.g. "&File"
    items: tuple[MenuItemDef, ...] = ()     # Tuple for immutability


# ---------------------------------------------------------------------------
# Commands (command palette + keyboard shortcuts)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class CommandDef:
    id: str                                 # e.g. "workbench.action.toggleSidebar"
    title: str                              # e.g. "Toggle Sidebar"
    category: str = ""                      # e.g. "View"
    shortcut: str = ""                      # e.g. "Ctrl+B"
    when: str = ""                          # Context expression (future)


# ---------------------------------------------------------------------------
# Editor types (what opens in the editor area)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class EditorTypeDef:
    id: str                                 # e.g. "text"
    name: str
    file_patterns: tuple[str, ...] = ()     # e.g. ("*.py", "*.txt")
    icon: str = ""
    factory: Optional[WidgetFactory] = None


# ===========================================================================
# APPLICATION CONFIGURATION — edit below to customize
# ===========================================================================

APP = AppDef()
LAYOUT = LayoutDef()


# ---------------------------------------------------------------------------
# Themes — "module.path:attribute" strings (lazy import, like Django middleware)
# ---------------------------------------------------------------------------

THEMES: list[str] = [
    "app.theme.dark:dark_theme",
    "app.theme.light:light_theme",
]


# ---------------------------------------------------------------------------
# Sidebar panels
# ---------------------------------------------------------------------------

SIDEBAR_PANELS: list[SidebarPanelDef] = [
    SidebarPanelDef(
        id="files",
        title="Explorer",
        icon="folder",
        tooltip="Explorer (Ctrl+Shift+E)",
        shortcut="Ctrl+Shift+E",
        order=0,
    ),
    SidebarPanelDef(
        id="search",
        title="Search",
        icon="search",
        tooltip="Search (Ctrl+Shift+F)",
        shortcut="Ctrl+Shift+F",
        order=1,
    ),
]

DEFAULT_SIDEBAR_PANEL: str = "files"


# ---------------------------------------------------------------------------
# Bottom panel tabs
# ---------------------------------------------------------------------------

BOTTOM_TABS: list[BottomTabDef] = [
    BottomTabDef(id="terminal", title="Terminal", icon="terminal", order=0),
    BottomTabDef(id="output", title="Output", icon="output", order=1),
    BottomTabDef(id="problems", title="Problems", icon="problems", order=2),
]

DEFAULT_BOTTOM_TAB: str = "terminal"


# ---------------------------------------------------------------------------
# Status bar items
# ---------------------------------------------------------------------------

STATUS_BAR_ITEMS: list[StatusBarItemDef] = [
    StatusBarItemDef(
        id="branch", text="main", icon="code-branch",
        alignment="left", priority=0,
    ),
    StatusBarItemDef(
        id="errors", text="0 Errors",
        alignment="left", priority=10,
    ),
    StatusBarItemDef(
        id="line_col", text="Ln 1, Col 1",
        alignment="right", priority=0,
    ),
    StatusBarItemDef(
        id="encoding", text="UTF-8",
        alignment="right", priority=10,
    ),
]


# ---------------------------------------------------------------------------
# Menu bar
# ---------------------------------------------------------------------------

MENUS: list[MenuDef] = [
    MenuDef(title="&File", items=(
        MenuItemDef(id="file.new", label="&New File", shortcut="Ctrl+N"),
        MenuItemDef(id="file.open", label="&Open File...", shortcut="Ctrl+O"),
        MenuItemDef(id="file.open_folder", label="Open &Folder...",
                    separator_after=True),
        MenuItemDef(id="file.save", label="&Save", shortcut="Ctrl+S"),
        MenuItemDef(id="file.save_as", label="Save &As...",
                    shortcut="Ctrl+Shift+S", separator_after=True),
        MenuItemDef(id="file.preferences", label="&Preferences",
                    separator_after=True),
        MenuItemDef(id="file.exit", label="E&xit", shortcut="Ctrl+Q"),
    )),
    MenuDef(title="&Edit", items=(
        MenuItemDef(id="edit.undo", label="&Undo", shortcut="Ctrl+Z"),
        MenuItemDef(id="edit.redo", label="&Redo", shortcut="Ctrl+Y",
                    separator_after=True),
        MenuItemDef(id="edit.cut", label="Cu&t", shortcut="Ctrl+X"),
        MenuItemDef(id="edit.copy", label="&Copy", shortcut="Ctrl+C"),
        MenuItemDef(id="edit.paste", label="&Paste", shortcut="Ctrl+V"),
        MenuItemDef(id="edit.select_all", label="Select &All",
                    shortcut="Ctrl+A", separator_after=True),
        MenuItemDef(id="edit.find", label="&Find", shortcut="Ctrl+F"),
        MenuItemDef(id="edit.replace", label="Find and &Replace",
                    shortcut="Ctrl+H"),
    )),
    MenuDef(title="&View", items=(
        MenuItemDef(id="view.command_palette", label="&Command Palette...",
                    shortcut="Ctrl+Shift+P", separator_after=True),
        MenuItemDef(id="view.sidebar", label="&Sidebar",
                    checkable=True, checked=True),
        MenuItemDef(id="view.bottom_panel", label="&Panel",
                    checkable=True, checked=True, separator_after=True),
        MenuItemDef(id="view.zoom_in", label="Zoom &In", shortcut="Ctrl++"),
        MenuItemDef(id="view.zoom_out", label="Zoom &Out", shortcut="Ctrl+-"),
        MenuItemDef(id="view.zoom_reset", label="&Reset Zoom",
                    shortcut="Ctrl+0", separator_after=True),
        MenuItemDef(id="view.toggle_theme", label="Toggle &Theme",
                    shortcut="Ctrl+K Ctrl+T"),
    )),
    MenuDef(title="&Help", items=(
        MenuItemDef(id="help.docs", label="&Documentation",
                    separator_after=True),
        MenuItemDef(id="help.release_notes", label="&Release Notes"),
        MenuItemDef(id="help.about", label="&About"),
    )),
]


# ---------------------------------------------------------------------------
# Commands (command palette entries + keyboard shortcuts registry)
# ---------------------------------------------------------------------------

COMMANDS: list[CommandDef] = [
    # View commands
    CommandDef(id="view.command_palette", title="Command Palette",
              category="View", shortcut="Ctrl+Shift+P"),
    CommandDef(id="view.quick_open", title="Quick Open",
              category="View", shortcut="Ctrl+P"),
    CommandDef(id="view.toggle_sidebar", title="Toggle Sidebar",
              category="View", shortcut="Ctrl+B"),
    CommandDef(id="view.toggle_bottom_panel", title="Toggle Bottom Panel",
              category="View", shortcut="Ctrl+J"),
    # Theme commands
    CommandDef(id="theme.toggle", title="Toggle Dark/Light Theme",
              category="Preferences"),
    CommandDef(id="theme.select", title="Select Theme",
              category="Preferences", shortcut="Ctrl+K Ctrl+T"),
    # App commands
    CommandDef(id="app.quit", title="Quit",
              category="Application", shortcut="Ctrl+Q"),
]


# ---------------------------------------------------------------------------
# Editor types (future — for editor area file associations)
# ---------------------------------------------------------------------------

EDITOR_TYPES: list[EditorTypeDef] = [
    EditorTypeDef(
        id="text",
        name="Text Editor",
        file_patterns=("*.py", "*.txt", "*.md", "*.json", "*.yaml", "*.toml"),
        icon="file-lines",
    ),
]
```

### How the Framework Consumes This

#### `main.py` — reads APP, THEMES

```python
from app.gui import APP, THEMES

def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP.name)
    app.setOrganizationName(APP.organization)

    container = create_container()

    # Lazy theme import from dotted-path strings
    theme_manager = ThemeManager()
    for theme_path in THEMES:
        module_path, attr = theme_path.split(":")
        mod = importlib.import_module(module_path)
        theme_manager.register(getattr(mod, attr))
    theme_manager.set_theme(APP.default_theme)
    container.register(ThemeManager, theme_manager)

    window = MainWindow(container)
    window.show()
    return app.exec()
```

#### `main_window.py` — reads everything else

```python
from app.gui import (
    SIDEBAR_PANELS, BOTTOM_TABS, STATUS_BAR_ITEMS, MENUS, COMMANDS,
    DEFAULT_SIDEBAR_PANEL, DEFAULT_BOTTOM_TAB, LAYOUT,
)

class MainWindow(QMainWindow):
    def _register_panels(self):
        # Sidebar panels → also creates activity bar items
        for panel in sorted(SIDEBAR_PANELS, key=lambda p: p.order):
            widget = (panel.factory(self.container)
                      if panel.factory
                      else self._create_placeholder(panel.title))
            self.sidebar.register_panel(panel.id, widget, panel.title)
            self.activity_bar.add_item(
                ActivityBarItem(panel.id, panel.icon, panel.tooltip or panel.title)
            )

        self.activity_bar.set_selected(DEFAULT_SIDEBAR_PANEL)
        self.sidebar.show_panel(DEFAULT_SIDEBAR_PANEL)

        # Bottom tabs
        for tab in sorted(BOTTOM_TABS, key=lambda t: t.order):
            widget = (tab.factory(self.container)
                      if tab.factory
                      else self._create_placeholder(tab.title))
            self.bottom_panel.add_tab(tab.id, tab.title, widget, icon=tab.icon)

        # Status bar items
        for item_def in STATUS_BAR_ITEMS:
            self.status_bar.add_item(StatusBarItem(
                id=item_def.id, text=item_def.text,
                tooltip=item_def.tooltip, icon=item_def.icon,
                alignment=item_def.alignment, priority=item_def.priority,
                command=item_def.command, visible=item_def.visible,
            ))

    def _setup_menu_bar(self):
        # MenuBar reads MENUS list and builds Qt menus from definitions
        self.menu_bar = MenuBar.from_config(
            MENUS, self.event_bus, self.theme_manager, self
        )
        self.setMenuBar(self.menu_bar)

    def _register_commands(self):
        # CommandPalette reads COMMANDS list
        for cmd_def in COMMANDS:
            handler = self._command_handlers.get(cmd_def.id)
            self.command_palette.register_command(Command(
                id=cmd_def.id, title=cmd_def.title,
                category=cmd_def.category, shortcut=cmd_def.shortcut,
                callback=handler,
            ))
```

### What Each Audience Gets

**LLM agent** — Reads one file (`gui.py`) to understand the full application surface:
- What panels exist → `SIDEBAR_PANELS`
- What tabs exist → `BOTTOM_TABS`
- What the menu structure is → `MENUS`
- What commands are available → `COMMANDS`
- What the status bar shows → `STATUS_BAR_ITEMS`
- Layout constraints → `LAYOUT`

**Human developer** — Edits flat lists to add/remove/reorder UI elements. No need to
understand the framework's wiring code.

**Framework (MainWindow)** — Iterates config lists and calls existing component APIs.
No new component APIs needed — `register_panel()`, `add_tab()`, `add_item()`, and
`register_command()` already exist.

### What Goes Where

| File | Purpose | Mutability |
|------|---------|------------|
| `app/gui.py` | **Structure** — what the UI looks like | Edited at dev time |
| `app/config.py` | **Runtime state** — window position, sidebar width, active panel | Mutated at runtime, persisted |
| `app/main.py` | **Bootstrap** — creates QApp, container, themes | Rarely edited |
| `app/main_window.py` | **Orchestration** — reads gui.py, wires components | Rarely edited after config-driven |

### Relationship to Existing Branch Work

Each branch's registration pattern maps cleanly to a config list:

| Branch Pattern | Config Equivalent |
|---------------|-------------------|
| `activity_bar.add_item(ActivityBarItem(...))` | Derived from `SIDEBAR_PANELS` (icon, tooltip) |
| `sidebar.register_panel(id, widget, title)` | `SIDEBAR_PANELS` with `factory` |
| `bottom_panel.add_tab(id, title, widget)` | `BOTTOM_TABS` with `factory` |
| `status_bar.add_item(StatusBarItem(...))` | `STATUS_BAR_ITEMS` |
| `command_palette.register_command(Command(...))` | `COMMANDS` |
| `MenuBar._build_default_menus()` | `MENUS` (moved from component to config) |

The component APIs (`add_item`, `register_panel`, etc.) remain unchanged. Only the
**call site** moves from hardcoded MainWindow methods to config-driven loops.

### Migration Path

1. Merge all branches to master
2. Create `app/gui.py` with the definition types and flat lists
3. Refactor `MainWindow._register_panels()` to iterate config lists
4. Move `MenuBar._build_default_menus()` to read from `MENUS` config
5. Move `MainWindow._register_default_commands()` to read from `COMMANDS` config
6. Delete the hardcoded registration code from MainWindow

Each step is independently testable. No component internals change.

### Future: Runtime Registration

Some panels/commands will be registered at runtime (e.g., by plugins). The config provides
the **default** set. Components retain their imperative APIs for runtime additions:

```python
# Plugin adds a custom sidebar panel at runtime
sidebar.register_panel("git", git_panel, "Source Control")
activity_bar.add_item(ActivityBarItem("git", "code-branch", "Source Control"))
```

The config is the **default**, not the only way to register things.

### Future: Serialization

Because definitions are Pydantic models and frozen dataclasses, the entire config can be
serialized to JSON/YAML for external editing or sharing. This is not needed now but the
data-over-code design makes it possible later.
