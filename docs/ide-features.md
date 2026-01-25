# VSCode-Like IDE Features

**Status Overview**: All IDE features described in this document are **[PLANNED]** for future phases.

- **Core Layout** - Phase 6 (Panel System)
- **Command Palettes** - Phase 7 (Keyboard & Commands)
- **Settings** - Phase 11 (Settings System)
- **Search** - Phase 7 (Keyboard & Commands)
- **Panels** - Phase 6 (Panel System)
- **Notifications** - Phase 5 (Feedback Components)
- **Welcome** - Phase 2 (Core UI Components)

This document describes the out-of-the-box IDE-like features and components that should be included in the template to provide a professional, VSCode-inspired user experience.

## Overview

The template should feel like a modern IDE from the start, with all the UX patterns developers expect. This reduces the amount of UI work needed when building new apps.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│  Menu Bar                                                    [─] [□] [×]   │
├────┬────────────────────────────────────────────────────────────────────────┤
│ A  │  Sidebar                    │  Editor Area                            │
│ c  │  ┌─────────────────────┐   │  ┌─────────────────────────────────────┐ │
│ t  │  │ File Tree / Search  │   │  │ Tab Bar [file.py] [config.json] [+] │ │
│ i  │  │ / Source Control    │   │  ├─────────────────────────────────────┤ │
│ v  │  │ / Extensions        │   │  │ Breadcrumbs: src > utils > file.py  │ │
│ i  │  │                     │   │  ├─────────────────────────────────────┤ │
│ t  │  │                     │   │  │                                     │ │
│ y  │  │                     │   │  │  Editor Content                     │ │
│    │  │                     │   │  │                                     │ │
│ B  │  │                     │   │  │                                     │ │
│ a  │  │                     │   │  │                                     │ │
│ r  │  └─────────────────────┘   │  └─────────────────────────────────────┘ │
│    │                             │                                          │
├────┴─────────────────────────────┴──────────────────────────────────────────┤
│  Bottom Panel  [Terminal] [Output] [Problems] [Debug Console]              │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │ $ npm run build                                                      │  │
│  │ Building...                                                          │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
├─────────────────────────────────────────────────────────────────────────────┤
│  Status Bar  [branch: main] [Ln 42, Col 15] [UTF-8] [Python]   [⟳] [🔔]   │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 1. Core Layout Components **[PLANNED - Phase 6]**

### 1.1 Activity Bar **[PLANNED]**

The leftmost vertical bar with icon buttons for switching views.

```python
# components/activity_bar.py
from dataclasses import dataclass
from typing import Callable, Optional
from PySide6.QtWidgets import QWidget, QVBoxLayout
from PySide6.QtCore import Signal

@dataclass
class ActivityBarItem:
    """Activity bar item definition."""
    id: str
    icon: str              # Icon name
    tooltip: str           # Hover text with shortcut
    badge: Optional[int] = None  # Notification badge count

class ActivityBar(QWidget):
    """VSCode-style activity bar."""

    item_clicked = Signal(str)  # Emits item id
    item_context_menu = Signal(str, QPoint)  # Right-click

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(48)
        self._items: list[ActivityBarItem] = []
        self._selected: Optional[str] = None

    def add_item(self, item: ActivityBarItem) -> None:
        """Add an item to the activity bar."""
        pass

    def remove_item(self, item_id: str) -> None:
        """Remove an item."""
        pass

    def set_selected(self, item_id: str) -> None:
        """Set the selected/active item."""
        pass

    def set_badge(self, item_id: str, count: int) -> None:
        """Set notification badge on item."""
        pass

    def get_items(self) -> list[ActivityBarItem]:
        """Get all items."""
        return self._items
```

**Features**:
- Fixed width (48px like VSCode)
- Icon buttons with tooltips
- Selected/active state highlighting
- Notification badges (e.g., "3 problems")
- Right-click context menu
- Drag-to-reorder items
- Bottom section for settings/account

### 1.2 Sidebar **[PLANNED]**

The panel area next to the activity bar.

```python
# components/sidebar.py
class Sidebar(QWidget):
    """VSCode-style sidebar container."""

    visibility_changed = Signal(bool)
    width_changed = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._panels: dict[str, QWidget] = {}
        self._active_panel: Optional[str] = None
        self._default_width = 300
        self._min_width = 170
        self._max_width = 800

    def register_panel(self, panel_id: str, panel: QWidget) -> None:
        """Register a panel."""
        pass

    def show_panel(self, panel_id: str) -> None:
        """Show a specific panel."""
        pass

    def hide(self) -> None:
        """Hide the sidebar."""
        pass

    def toggle(self) -> None:
        """Toggle sidebar visibility."""
        pass

    def set_width(self, width: int) -> None:
        """Set sidebar width."""
        pass
```

**Features**:
- Resizable via drag handle
- Panel switching without recreating widgets
- Remembers width per panel
- Collapse/expand animation
- Secondary sidebar support (right side)

### 1.3 Bottom Panel **[PLANNED]**

Tabbed panel at the bottom for terminal, output, problems, etc.

```python
# components/bottom_panel.py
class BottomPanel(QWidget):
    """VSCode-style bottom panel."""

    visibility_changed = Signal(bool)
    height_changed = Signal(int)
    active_tab_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._tabs: dict[str, BottomPanelTab] = {}
        self._active_tab: Optional[str] = None
        self._default_height = 300
        self._maximized = False

    def add_tab(self, tab_id: str, title: str, widget: QWidget,
                icon: str = None, closable: bool = False) -> None:
        """Add a tab to the bottom panel."""
        pass

    def remove_tab(self, tab_id: str) -> None:
        """Remove a tab."""
        pass

    def show_tab(self, tab_id: str) -> None:
        """Show and activate a tab."""
        pass

    def toggle(self) -> None:
        """Toggle panel visibility."""
        pass

    def maximize(self) -> None:
        """Maximize panel to full editor height."""
        pass

    def restore(self) -> None:
        """Restore from maximized state."""
        pass

    def set_badge(self, tab_id: str, count: int) -> None:
        """Set badge on tab (e.g., problem count)."""
        pass
```

**Features**:
- Tab bar with icons
- Badge counts on tabs
- Maximize/restore buttons
- Resizable via drag handle
- Keyboard navigation between tabs
- Default tabs: Terminal, Output, Problems

### 1.4 Editor Area **[PLANNED]**

Main content area with tabs and split support.

```python
# components/editor_area.py
class EditorArea(QWidget):
    """VSCode-style editor area with tabs and splits."""

    tab_opened = Signal(str)   # tab_id
    tab_closed = Signal(str)
    tab_changed = Signal(str)
    split_changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._groups: list[EditorGroup] = []

    def open_tab(self, tab_id: str, title: str, widget: QWidget,
                 icon: str = None, tooltip: str = None,
                 group: int = 0) -> None:
        """Open a new tab or focus existing."""
        pass

    def close_tab(self, tab_id: str) -> None:
        """Close a tab."""
        pass

    def close_all_tabs(self) -> None:
        """Close all tabs."""
        pass

    def split_horizontal(self) -> int:
        """Split editor horizontally, return new group index."""
        pass

    def split_vertical(self) -> int:
        """Split editor vertically, return new group index."""
        pass

    def close_group(self, group: int) -> None:
        """Close an editor group."""
        pass

    def move_tab_to_group(self, tab_id: str, group: int) -> None:
        """Move tab to another group."""
        pass

    def get_active_tab(self) -> Optional[str]:
        """Get active tab id."""
        pass

    def set_dirty(self, tab_id: str, dirty: bool) -> None:
        """Mark tab as dirty (unsaved)."""
        pass
```

**Features**:
- Tab bar with close buttons
- Dirty indicator (dot on unsaved)
- Tab drag-and-drop reordering
- Split view (horizontal/vertical)
- Tab overflow dropdown
- Preview mode (italic title)
- Pin tabs
- Tab context menu (close others, close to right, etc.)

### 1.5 Status Bar **[PLANNED]**

Bottom bar showing status information.

```python
# components/status_bar.py
@dataclass
class StatusBarItem:
    """Status bar item."""
    id: str
    text: str
    tooltip: str = ""
    icon: str = None
    alignment: str = "left"  # "left" or "right"
    priority: int = 0        # Higher = further from edge
    command: str = None      # Command to run on click
    visible: bool = True

class StatusBar(QWidget):
    """VSCode-style status bar."""

    item_clicked = Signal(str)  # item_id

    def __init__(self, parent=None):
        super().__init__(parent)
        self._items: dict[str, StatusBarItem] = {}

    def add_item(self, item: StatusBarItem) -> None:
        """Add a status bar item."""
        pass

    def update_item(self, item_id: str, **kwargs) -> None:
        """Update item properties."""
        pass

    def remove_item(self, item_id: str) -> None:
        """Remove an item."""
        pass

    def show_message(self, message: str, timeout: int = 5000) -> None:
        """Show temporary message."""
        pass

    def set_background_color(self, color: str) -> None:
        """Set status bar background (e.g., for debug mode)."""
        pass
```

**Features**:
- Left and right sections
- Clickable items
- Temporary messages
- Background color changes (debugging, remote, etc.)
- Default items: Branch, line/column, encoding, language

---

## 2. Command & Navigation Palettes **[PLANNED - Phase 7]**

### 2.1 Command Palette (Ctrl+Shift+P) **[PLANNED]**

Fuzzy-searchable command launcher.

```python
# components/command_palette.py
@dataclass
class Command:
    """Command definition."""
    id: str
    title: str
    category: str = ""
    shortcut: str = ""
    callback: Callable = None
    when: Callable[[], bool] = None  # Condition for visibility

class CommandPalette(QDialog):
    """VSCode-style command palette."""

    command_executed = Signal(str)  # command_id

    def __init__(self, parent=None):
        super().__init__(parent)
        self._commands: list[Command] = []
        self._history: list[str] = []

    def register_command(self, command: Command) -> None:
        """Register a command."""
        pass

    def unregister_command(self, command_id: str) -> None:
        """Unregister a command."""
        pass

    def show(self, prefix: str = ">") -> None:
        """Show palette with optional prefix."""
        # ">" = commands
        # "" = files (quick open)
        # "@" = symbols
        # ":" = go to line
        pass

    def get_recent_commands(self, limit: int = 10) -> list[str]:
        """Get recently used commands."""
        pass
```

**Features**:
- Fuzzy search with highlighting
- Category grouping
- Keyboard shortcuts shown
- Recently used at top
- Prefix-based mode switching:
  - `>` Commands
  - (empty) Quick Open files
  - `@` Go to symbol
  - `#` Go to symbol in workspace
  - `:` Go to line

### 2.2 Quick Open / Go to File (Ctrl+P)

Fast file navigation.

```python
# components/quick_open.py
class QuickOpen(QDialog):
    """VSCode-style quick open file picker."""

    file_selected = Signal(Path)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._workspace_root: Optional[Path] = None
        self._recent_files: list[Path] = []
        self._excluded_patterns: list[str] = []

    def set_workspace(self, path: Path) -> None:
        """Set workspace root for file search."""
        pass

    def set_recent_files(self, files: list[Path]) -> None:
        """Set list of recently opened files."""
        pass

    def set_excluded_patterns(self, patterns: list[str]) -> None:
        """Set glob patterns to exclude."""
        pass

    def show(self) -> None:
        """Show quick open dialog."""
        pass
```

**Features**:
- Fuzzy file name matching
- Recent files at top
- Path shown below filename
- File icons by type
- Keyboard navigation
- Preview on arrow keys (optional)
- Respects .gitignore

### 2.3 Go to Symbol (Ctrl+Shift+O)

Navigate to symbols in current file.

```python
# components/symbol_picker.py
@dataclass
class Symbol:
    """Symbol definition."""
    name: str
    kind: str  # "function", "class", "variable", etc.
    line: int
    container: str = ""  # Parent class/module
    icon: str = ""

class SymbolPicker(QDialog):
    """Go to symbol in current file."""

    symbol_selected = Signal(Symbol)

    def __init__(self, parent=None):
        super().__init__(parent)

    def set_symbols(self, symbols: list[Symbol]) -> None:
        """Set symbols for current file."""
        pass

    def show(self, filter_kind: str = None) -> None:
        """Show picker, optionally filtered by kind."""
        # "@:" filters to show only specified kind
        pass
```

**Features**:
- Grouped by symbol kind
- Icons for different kinds
- Fuzzy search
- Kind filter prefix (`:` for outline view)

### 2.4 Go to Line (Ctrl+G)

Jump to specific line.

```python
# components/goto_line.py
class GoToLine(QDialog):
    """Go to line dialog."""

    line_selected = Signal(int, int)  # line, column

    def __init__(self, parent=None):
        super().__init__(parent)

    def show(self, current_line: int = 1, total_lines: int = 1) -> None:
        """Show go to line dialog."""
        pass
```

**Features**:
- Shows current line and total
- Supports line:column format
- Input validation

---

## 3. Settings & Configuration **[PLANNED - Phase 11]**

### 3.1 Settings Editor (Ctrl+,) **[PLANNED]**

GUI for editing settings.

```python
# components/settings_editor.py
class SettingsEditor(QWidget):
    """VSCode-style settings editor."""

    setting_changed = Signal(str, object)  # key, value

    def __init__(self, parent=None):
        super().__init__(parent)
        self._schema: dict = {}
        self._values: dict = {}
        self._modified: set[str] = set()

    def set_schema(self, schema: dict) -> None:
        """Set settings schema (JSON Schema format)."""
        pass

    def set_values(self, values: dict) -> None:
        """Set current setting values."""
        pass

    def get_modified(self) -> dict:
        """Get modified settings."""
        pass

    def search(self, query: str) -> None:
        """Filter settings by search query."""
        pass
```

**Features**:
- Search/filter settings
- Grouped by category
- Setting types: boolean, string, number, enum, array
- Modified indicator
- Reset to default button
- JSON view toggle
- Sync settings indicator
- Setting scope (user vs workspace)

**Settings Schema**:
```python
# Define settings with Pydantic + JSON Schema
class EditorSettings(BaseModel):
    """Editor settings."""

    font_size: int = Field(
        default=14,
        ge=8,
        le=72,
        json_schema_extra={
            "title": "Font Size",
            "description": "Controls the font size in pixels.",
            "category": "Editor",
            "order": 1
        }
    )

    word_wrap: bool = Field(
        default=False,
        json_schema_extra={
            "title": "Word Wrap",
            "description": "Controls how lines should wrap.",
            "category": "Editor",
            "order": 2
        }
    )

    tab_size: int = Field(
        default=4,
        json_schema_extra={
            "title": "Tab Size",
            "description": "The number of spaces a tab is equal to.",
            "category": "Editor",
            "enum": [2, 4, 8]
        }
    )
```

### 3.2 Keyboard Shortcuts Editor (Ctrl+K Ctrl+S)

Customize keyboard shortcuts.

```python
# components/shortcut_editor.py
@dataclass
class ShortcutBinding:
    """Keyboard shortcut binding."""
    command: str
    key: str
    when: str = ""        # Context condition
    source: str = "user"  # "default", "user", "extension"

class ShortcutEditor(QWidget):
    """VSCode-style keyboard shortcuts editor."""

    shortcut_changed = Signal(str, str)  # command, new_key

    def __init__(self, parent=None):
        super().__init__(parent)
        self._bindings: list[ShortcutBinding] = []
        self._conflicts: dict[str, list[str]] = {}

    def set_bindings(self, bindings: list[ShortcutBinding]) -> None:
        """Set all keyboard bindings."""
        pass

    def search(self, query: str) -> None:
        """Search bindings."""
        pass

    def record_shortcut(self, command: str) -> None:
        """Enter recording mode for a command."""
        pass

    def reset_to_default(self, command: str) -> None:
        """Reset command to default shortcut."""
        pass

    def get_conflicts(self) -> dict[str, list[str]]:
        """Get conflicting shortcuts."""
        pass
```

**Features**:
- Search by command or key
- Click to record new shortcut
- Conflict detection and warning
- When clause display
- Source indicator (default/user/extension)
- Reset to default
- JSON keybindings.json view
- Filter: User/Default/Extension

### 3.3 Theme Picker

Visual theme selection.

```python
# components/theme_picker.py
class ThemePicker(QDialog):
    """Theme selection dialog."""

    theme_selected = Signal(str)  # theme_name
    theme_previewed = Signal(str)  # for live preview

    def __init__(self, parent=None):
        super().__init__(parent)

    def show_color_themes(self) -> None:
        """Show color theme picker."""
        pass

    def show_icon_themes(self) -> None:
        """Show file icon theme picker."""
        pass
```

**Features**:
- Live preview on hover/arrow keys
- Categorized (dark, light, high contrast)
- Recently used at top
- Install more themes link

---

## 4. Search & Find **[PLANNED - Phase 7]**

### 4.1 Find in File (Ctrl+F) **[PLANNED]**

In-editor find.

```python
# components/find_widget.py
class FindWidget(QWidget):
    """In-editor find widget."""

    find_next = Signal(str, dict)   # query, options
    find_prev = Signal(str, dict)
    replace = Signal(str, str)      # find, replace
    replace_all = Signal(str, str)
    close_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._match_count = 0
        self._current_match = 0

    def show_find(self, selection: str = "") -> None:
        """Show find mode."""
        pass

    def show_replace(self, selection: str = "") -> None:
        """Show find and replace mode."""
        pass

    def set_match_count(self, current: int, total: int) -> None:
        """Update match count display."""
        pass

    def get_options(self) -> dict:
        """Get search options."""
        return {
            "case_sensitive": False,
            "whole_word": False,
            "regex": False,
            "in_selection": False
        }
```

**Features**:
- Find/Replace toggle
- Match count (N of M)
- Case sensitive toggle
- Whole word toggle
- Regex toggle
- Find in selection
- Highlight all matches
- Keyboard navigation (Enter/Shift+Enter)

### 4.2 Search Across Files (Ctrl+Shift+F)

Workspace-wide search.

```python
# panels/search_panel.py
@dataclass
class SearchResult:
    """Search result."""
    file: Path
    line: int
    column: int
    text: str
    match_start: int
    match_end: int

class SearchPanel(QWidget):
    """Workspace search panel."""

    result_clicked = Signal(SearchResult)
    search_started = Signal()
    search_completed = Signal(int)  # result count

    def __init__(self, parent=None):
        super().__init__(parent)

    def search(self, query: str, options: dict = None) -> None:
        """Start search."""
        pass

    def replace_all(self, replacement: str) -> None:
        """Replace all matches."""
        pass

    def set_filters(self, include: str, exclude: str) -> None:
        """Set file filters."""
        pass

    def expand_all(self) -> None:
        """Expand all result groups."""
        pass

    def collapse_all(self) -> None:
        """Collapse all result groups."""
        pass
```

**Features**:
- Grouped by file
- Match highlighting
- Include/exclude file patterns
- Replace in files
- Preserve case option
- Result count per file
- Collapse/expand controls
- Clear results button

---

## 5. Panels & Views **[PLANNED - Phase 6]**

### 5.1 File Explorer Panel **[PLANNED]**

File tree with operations.

```python
# panels/explorer_panel.py
class ExplorerPanel(QWidget):
    """File explorer panel."""

    file_selected = Signal(Path)
    file_opened = Signal(Path)
    context_menu_requested = Signal(Path, QPoint)

    def __init__(self, parent=None):
        super().__init__(parent)

    def set_root(self, path: Path) -> None:
        """Set workspace root."""
        pass

    def refresh(self) -> None:
        """Refresh file tree."""
        pass

    def reveal(self, path: Path) -> None:
        """Reveal and select a file."""
        pass

    def collapse_all(self) -> None:
        """Collapse all folders."""
        pass
```

**Features**:
- File/folder icons by type
- Expand/collapse folders
- Context menu (new file, rename, delete, etc.)
- Drag-and-drop move/copy
- Multi-select
- Filter/search
- Open editors section
- Outline section (symbols in current file)

### 5.2 Source Control Panel

Git operations.

```python
# panels/source_control_panel.py
class SourceControlPanel(QWidget):
    """Git source control panel."""

    file_clicked = Signal(Path)
    stage_requested = Signal(list[Path])
    unstage_requested = Signal(list[Path])
    commit_requested = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)

    def set_status(self, changes: list[GitChange]) -> None:
        """Set current git status."""
        pass

    def set_branch(self, branch: str) -> None:
        """Set current branch name."""
        pass
```

**Features**:
- Changed files list
- Staged/unstaged sections
- Inline diff preview
- Stage/unstage buttons
- Commit message input
- Branch display
- Sync button (push/pull)

### 5.3 Problems Panel

Errors and warnings.

```python
# panels/problems_panel.py
@dataclass
class Problem:
    """Problem/diagnostic."""
    file: Path
    line: int
    column: int
    message: str
    severity: str  # "error", "warning", "info", "hint"
    source: str    # e.g., "Python", "ESLint"
    code: str = ""

class ProblemsPanel(QWidget):
    """Problems/diagnostics panel."""

    problem_clicked = Signal(Problem)

    def __init__(self, parent=None):
        super().__init__(parent)

    def set_problems(self, problems: list[Problem]) -> None:
        """Set all problems."""
        pass

    def clear(self) -> None:
        """Clear all problems."""
        pass

    def filter_by_severity(self, severity: str) -> None:
        """Filter by severity."""
        pass

    def filter_by_file(self, path: Path) -> None:
        """Filter to current file."""
        pass
```

**Features**:
- Grouped by file
- Severity icons (error, warning, info)
- Filter by severity
- Filter by current file
- Count badges
- Click to navigate

### 5.4 Output Panel

Application output streams.

```python
# panels/output_panel.py
class OutputPanel(QWidget):
    """Output panel with multiple channels."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._channels: dict[str, OutputChannel] = {}

    def create_channel(self, name: str) -> "OutputChannel":
        """Create an output channel."""
        pass

    def show_channel(self, name: str) -> None:
        """Show a specific channel."""
        pass

    def clear_channel(self, name: str) -> None:
        """Clear a channel's output."""
        pass


class OutputChannel:
    """Individual output channel."""

    def append(self, text: str) -> None:
        """Append text to output."""
        pass

    def appendLine(self, text: str) -> None:
        """Append line to output."""
        pass

    def clear(self) -> None:
        """Clear output."""
        pass

    def show(self) -> None:
        """Show this channel."""
        pass
```

**Features**:
- Multiple channels dropdown
- Clear button
- Lock scroll button
- Word wrap toggle
- Copy all button

### 5.5 Terminal Panel

Integrated terminal.

```python
# panels/terminal_panel.py
class TerminalPanel(QWidget):
    """Integrated terminal panel."""

    command_executed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._terminals: list[Terminal] = []

    def create_terminal(self, name: str = None, cwd: Path = None) -> "Terminal":
        """Create a new terminal."""
        pass

    def kill_terminal(self, index: int) -> None:
        """Kill a terminal."""
        pass

    def send_text(self, text: str) -> None:
        """Send text to active terminal."""
        pass
```

**Features**:
- Multiple terminals (tabs or split)
- Shell selection
- Working directory
- Copy/paste
- Clear
- Kill process
- Scroll buffer

---

## 6. Notifications & Feedback **[PLANNED - Phase 5]**

### 6.1 Toast Notifications **[PLANNED]**

Non-blocking notifications.

```python
# components/toast.py
class ToastManager:
    """Manages toast notifications."""

    def show(
        self,
        message: str,
        severity: str = "info",  # "info", "success", "warning", "error"
        duration: int = 5000,
        actions: list[ToastAction] = None
    ) -> str:
        """Show a toast notification, return toast ID."""
        pass

    def show_progress(
        self,
        message: str,
        cancellable: bool = False
    ) -> "ProgressToast":
        """Show progress notification."""
        pass

    def dismiss(self, toast_id: str) -> None:
        """Dismiss a toast."""
        pass

    def dismiss_all(self) -> None:
        """Dismiss all toasts."""
        pass
```

**Features**:
- Stack in bottom-right corner
- Auto-dismiss with progress bar
- Action buttons
- Progress toasts
- Expandable details
- Dismiss button

### 6.2 Modal Dialogs

Confirmation and input dialogs.

```python
# components/dialogs.py
class Dialogs:
    """Standard dialog helpers."""

    @staticmethod
    def message(
        title: str,
        message: str,
        detail: str = None,
        buttons: list[str] = ["OK"]
    ) -> str:
        """Show message dialog, return clicked button."""
        pass

    @staticmethod
    def confirm(
        title: str,
        message: str,
        ok_text: str = "OK",
        cancel_text: str = "Cancel"
    ) -> bool:
        """Show confirmation dialog."""
        pass

    @staticmethod
    def input(
        title: str,
        prompt: str,
        default: str = "",
        placeholder: str = ""
    ) -> Optional[str]:
        """Show input dialog."""
        pass

    @staticmethod
    def select(
        title: str,
        items: list[str],
        placeholder: str = "Select..."
    ) -> Optional[str]:
        """Show selection dialog."""
        pass

    @staticmethod
    def open_file(
        title: str = "Open File",
        filters: str = "All Files (*)",
        directory: Path = None
    ) -> Optional[Path]:
        """Show file open dialog."""
        pass

    @staticmethod
    def save_file(
        title: str = "Save File",
        filters: str = "All Files (*)",
        directory: Path = None,
        default_name: str = ""
    ) -> Optional[Path]:
        """Show file save dialog."""
        pass
```

### 6.3 Progress Indicators

Loading states.

```python
# components/progress.py
class ProgressIndicator(QWidget):
    """Indeterminate progress spinner."""

    def start(self) -> None:
        """Start animation."""
        pass

    def stop(self) -> None:
        """Stop animation."""
        pass


class ProgressBar(QWidget):
    """Determinate progress bar."""

    def set_progress(self, value: float) -> None:
        """Set progress (0.0 to 1.0)."""
        pass

    def set_indeterminate(self, indeterminate: bool) -> None:
        """Set indeterminate mode."""
        pass
```

---

## 7. Welcome & Onboarding **[PLANNED - Phase 2]**

### 7.1 Welcome Page **[PLANNED]**

Start page shown on launch.

```python
# components/welcome_page.py
class WelcomePage(QWidget):
    """Welcome/start page."""

    action_clicked = Signal(str)  # action_id

    def __init__(self, parent=None):
        super().__init__(parent)

    def set_recent_files(self, files: list[Path]) -> None:
        """Set recent files list."""
        pass

    def set_recent_workspaces(self, workspaces: list[Path]) -> None:
        """Set recent workspaces list."""
        pass

    def add_quick_action(self, action_id: str, title: str, icon: str) -> None:
        """Add a quick action button."""
        pass
```

**Sections**:
- Logo and app name
- Quick actions (New File, Open Folder, Clone Repository)
- Recent files
- Recent workspaces
- Help links
- What's new / Tips

### 7.2 Walkthrough / Getting Started

Interactive tutorials.

```python
# components/walkthrough.py
@dataclass
class WalkthroughStep:
    """Walkthrough step."""
    id: str
    title: str
    description: str
    media: str = None  # Image or video path
    command: str = None  # Command to run on click
    completed: bool = False

class Walkthrough(QWidget):
    """Interactive walkthrough/tutorial."""

    step_completed = Signal(str)  # step_id

    def __init__(self, parent=None):
        super().__init__(parent)

    def add_step(self, step: WalkthroughStep) -> None:
        """Add a walkthrough step."""
        pass

    def mark_completed(self, step_id: str) -> None:
        """Mark step as completed."""
        pass

    def reset(self) -> None:
        """Reset all steps to incomplete."""
        pass
```

---

## 8. Context Menus **[PLANNED - Phase 2]**

### 8.1 Context Menu Builder **[PLANNED]**

```python
# components/context_menu.py
class ContextMenuBuilder:
    """Builder for context menus."""

    def __init__(self):
        self._items: list = []

    def add_item(
        self,
        label: str,
        callback: Callable,
        icon: str = None,
        shortcut: str = None,
        enabled: bool = True
    ) -> "ContextMenuBuilder":
        """Add menu item."""
        return self

    def add_separator(self) -> "ContextMenuBuilder":
        """Add separator."""
        return self

    def add_submenu(self, label: str, builder: "ContextMenuBuilder") -> "ContextMenuBuilder":
        """Add submenu."""
        return self

    def build(self) -> QMenu:
        """Build the menu."""
        pass

    def show(self, pos: QPoint) -> None:
        """Show at position."""
        pass
```

### 8.2 Standard Context Menus

Pre-built context menus for common scenarios.

```python
# components/standard_menus.py
class StandardMenus:
    """Standard context menus."""

    @staticmethod
    def editor_context_menu(
        on_cut: Callable,
        on_copy: Callable,
        on_paste: Callable,
        # ... more callbacks
    ) -> QMenu:
        """Standard editor context menu."""
        pass

    @staticmethod
    def file_tree_context_menu(
        path: Path,
        on_new_file: Callable,
        on_new_folder: Callable,
        on_rename: Callable,
        on_delete: Callable,
        # ... more callbacks
    ) -> QMenu:
        """File tree context menu."""
        pass

    @staticmethod
    def tab_context_menu(
        on_close: Callable,
        on_close_others: Callable,
        on_close_all: Callable,
        on_close_saved: Callable,
        # ... more callbacks
    ) -> QMenu:
        """Tab context menu."""
        pass
```

---

## 9. Drag and Drop **[PLANNED - Phase 6]**

### 9.1 Tab Drag and Drop **[PLANNED]**

```python
# components/tab_drag.py
class DraggableTabBar(QTabBar):
    """Tab bar with drag-and-drop support."""

    tab_moved = Signal(int, int)  # from_index, to_index
    tab_detached = Signal(int, QPoint)  # index, position

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMovable(True)
```

### 9.2 File Drag and Drop

```python
# components/file_drop.py
class FileDropMixin:
    """Mixin for file drop support."""

    def accept_file_drop(self, extensions: list[str] = None) -> None:
        """Enable file drop with optional extension filter."""
        pass

    def on_files_dropped(self, paths: list[Path]) -> None:
        """Override to handle dropped files."""
        pass
```

---

## 10. Breadcrumbs **[PLANNED - Phase 6]**

Navigation breadcrumbs above editor.

```python
# components/breadcrumbs.py
@dataclass
class BreadcrumbItem:
    """Breadcrumb item."""
    label: str
    icon: str = None
    path: str = None  # For navigation
    children: list["BreadcrumbItem"] = None  # Dropdown items

class Breadcrumbs(QWidget):
    """Breadcrumb navigation bar."""

    item_clicked = Signal(str)  # path
    dropdown_item_clicked = Signal(str, str)  # parent_path, child_path

    def __init__(self, parent=None):
        super().__init__(parent)

    def set_items(self, items: list[BreadcrumbItem]) -> None:
        """Set breadcrumb items."""
        pass

    def update_item(self, index: int, item: BreadcrumbItem) -> None:
        """Update a specific item."""
        pass
```

**Features**:
- Path segments
- Dropdown for each segment (siblings)
- Symbol breadcrumb (current function/class)
- Click to navigate

---

## Summary: Core IDE Feature Checklist

| Category | Component | Priority | Status |
|----------|-----------|----------|--------|
| **Layout** | Activity Bar | P0 | ✅ In colonial |
| | Sidebar | P0 | ✅ In colonial |
| | Bottom Panel | P0 | ✅ In colonial |
| | Editor Area (tabs) | P0 | ✅ In colonial |
| | Status Bar | P1 | Partial |
| | Split Editors | P1 | Not yet |
| **Palettes** | Command Palette | P0 | ✅ In colonial |
| | Quick Open | P0 | ✅ In colonial |
| | Go to Symbol | P1 | ✅ In colonial |
| | Go to Line | P2 | Not yet |
| **Settings** | Settings Editor | P1 | Not yet |
| | Keyboard Shortcuts Editor | P0 | ✅ In colonial |
| | Theme Picker | P1 | Not yet |
| **Search** | Find in File | P1 | Not yet |
| | Search Across Files | P0 | ✅ In colonial |
| **Panels** | File Explorer | P0 | ✅ In colonial |
| | Problems Panel | P1 | Not yet |
| | Output Panel | P1 | Not yet |
| | Terminal Panel | P2 | Not yet |
| **Notifications** | Toast Notifications | P0 | ✅ In colonial |
| | Progress Indicators | P1 | ✅ In colonial |
| **Welcome** | Welcome Page | P1 | ✅ In colonial |
| | Walkthrough | P2 | Not yet |
| **Other** | Breadcrumbs | P2 | Not yet |
| | Context Menus | P1 | Partial |
| | Drag and Drop | P1 | Partial |
