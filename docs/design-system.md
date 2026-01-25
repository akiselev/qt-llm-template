# Design System & Component Library

**Status Overview**: All 50+ components described in this document are **[PLANNED]** for future phases.

- **Design Tokens** - Phase 1 (partial implementation in `app/theme/base.py`)
- **Base Components** - Phase 2 (Core UI Components)
- **Input Components** - Phase 3 (Input Components)
- **Layout Components** - Phase 2 (Core UI Components)
- **Data Display** - Phase 4 (Data Display)
- **Feedback Components** - Phase 5 (Feedback Components)
- **Form Components** - Phase 3 (Input Components)
- **Utility Components** - Phase 2 (Core UI Components)
- **Composite Components** - Phase 5 (Feedback Components)

This document describes the design system and reusable UI components that should be included in the template.

## Design Tokens **[PARTIALLY IMPLEMENTED]**

**Implementation**: Basic tokens in `app/theme/base.py` (ThemeColors, ThemeFonts, ThemeSpacing)
**Planned**: Extended tokens system in Phase 1

### Colors

```python
# theme/tokens.py
class ColorTokens(BaseModel):
    """Semantic color tokens."""

    # Backgrounds
    bg_base: str           # Main background
    bg_elevated: str       # Elevated surfaces (modals, dropdowns)
    bg_sunken: str         # Sunken areas (inputs, wells)
    bg_hover: str          # Hover state
    bg_active: str         # Active/pressed state
    bg_selected: str       # Selected item

    # Foregrounds
    fg_default: str        # Primary text
    fg_muted: str          # Secondary text
    fg_subtle: str         # Tertiary text (placeholders)
    fg_on_accent: str      # Text on accent backgrounds

    # Borders
    border_default: str    # Standard borders
    border_muted: str      # Subtle borders
    border_strong: str     # Emphasized borders
    border_focus: str      # Focus rings

    # Accents
    accent_default: str    # Primary accent
    accent_hover: str      # Accent hover
    accent_active: str     # Accent active

    # Status
    status_success: str
    status_warning: str
    status_error: str
    status_info: str

    # Syntax (for code/editors)
    syntax_keyword: str
    syntax_string: str
    syntax_number: str
    syntax_comment: str
    syntax_function: str
    syntax_variable: str
    syntax_type: str
```

### Typography

```python
# theme/tokens.py
class TypographyTokens(BaseModel):
    """Typography tokens."""

    # Font families
    font_ui: str = "system-ui, -apple-system, sans-serif"
    font_mono: str = "Consolas, 'Courier New', monospace"

    # Font sizes
    size_xs: int = 11
    size_sm: int = 12
    size_base: int = 13
    size_lg: int = 14
    size_xl: int = 16
    size_2xl: int = 20
    size_3xl: int = 24

    # Font weights
    weight_normal: int = 400
    weight_medium: int = 500
    weight_semibold: int = 600
    weight_bold: int = 700

    # Line heights
    line_height_tight: float = 1.2
    line_height_normal: float = 1.5
    line_height_relaxed: float = 1.75
```

### Spacing

```python
# theme/tokens.py
class SpacingTokens(BaseModel):
    """Spacing tokens (in pixels)."""

    space_0: int = 0
    space_1: int = 2
    space_2: int = 4
    space_3: int = 8
    space_4: int = 12
    space_5: int = 16
    space_6: int = 24
    space_7: int = 32
    space_8: int = 48

    # Semantic spacing
    padding_input: int = 8
    padding_button: int = 12
    padding_panel: int = 16
    gap_small: int = 4
    gap_medium: int = 8
    gap_large: int = 16
```

### Sizing

```python
# theme/tokens.py
class SizingTokens(BaseModel):
    """Size tokens."""

    # Border radius
    radius_none: int = 0
    radius_sm: int = 2
    radius_md: int = 4
    radius_lg: int = 8
    radius_full: int = 9999

    # Icon sizes
    icon_xs: int = 12
    icon_sm: int = 14
    icon_md: int = 16
    icon_lg: int = 20
    icon_xl: int = 24

    # Component heights
    height_input: int = 28
    height_button: int = 28
    height_button_lg: int = 36
    height_tab: int = 35
```

### Shadows

```python
# theme/tokens.py
class ShadowTokens(BaseModel):
    """Shadow tokens."""

    shadow_sm: str = "0 1px 2px rgba(0, 0, 0, 0.3)"
    shadow_md: str = "0 4px 8px rgba(0, 0, 0, 0.4)"
    shadow_lg: str = "0 8px 16px rgba(0, 0, 0, 0.5)"
    shadow_focus: str = "0 0 0 2px var(--border-focus)"
```

---

## Base Components **[PLANNED - Phase 2]**

### Button **[PLANNED]**

```python
# components/button.py
class Button(QPushButton):
    """Themed button with variants.

    Variants:
    - primary: Accent background, white text
    - secondary: Transparent background, accent text
    - ghost: Transparent background, subtle text
    - danger: Red accent for destructive actions

    Sizes:
    - sm: Small (24px height)
    - md: Medium (28px height) - default
    - lg: Large (36px height)

    Usage:
        btn = Button("Save", variant="primary", icon="check")
        btn = Button("Delete", variant="danger")
        btn = Button("Cancel", variant="ghost")
    """

    def __init__(
        self,
        text: str = "",
        variant: str = "secondary",
        size: str = "md",
        icon: str = None,
        icon_position: str = "left",
        loading: bool = False,
        parent=None
    ):
        super().__init__(text, parent)

    def set_loading(self, loading: bool) -> None:
        """Show loading spinner."""
        pass

    def set_icon(self, icon: str) -> None:
        """Change icon."""
        pass
```

### IconButton **[PLANNED]**

```python
# components/icon_button.py
class IconButton(QToolButton):
    """Icon-only button.

    Usage:
        close_btn = IconButton("close", tooltip="Close", size="sm")
        settings_btn = IconButton("gear", tooltip="Settings")
    """

    def __init__(
        self,
        icon: str,
        tooltip: str = "",
        size: str = "md",  # "sm", "md", "lg"
        variant: str = "ghost",  # "ghost", "subtle", "solid"
        parent=None
    ):
        super().__init__(parent)
```

### Input **[PLANNED]**

```python
# components/input.py
class Input(QLineEdit):
    """Themed text input.

    Usage:
        input = Input(placeholder="Search...")
        input = Input(placeholder="Password", password=True)
        input = Input(prefix_icon="search")
    """

    def __init__(
        self,
        placeholder: str = "",
        password: bool = False,
        prefix_icon: str = None,
        suffix_icon: str = None,
        clearable: bool = False,
        parent=None
    ):
        super().__init__(parent)

    def set_error(self, error: str = None) -> None:
        """Show error state with message."""
        pass

    def set_loading(self, loading: bool) -> None:
        """Show loading spinner in suffix."""
        pass
```

### TextArea **[PLANNED]**

```python
# components/textarea.py
class TextArea(QPlainTextEdit):
    """Multi-line text input.

    Usage:
        textarea = TextArea(placeholder="Enter description...")
        textarea = TextArea(rows=5, max_rows=10)
    """

    def __init__(
        self,
        placeholder: str = "",
        rows: int = 3,
        max_rows: int = None,
        auto_grow: bool = True,
        parent=None
    ):
        super().__init__(parent)
```

### Select / Dropdown **[PLANNED]**

```python
# components/select.py
@dataclass
class SelectOption:
    """Select option."""
    value: str
    label: str
    icon: str = None
    disabled: bool = False
    group: str = None

class Select(QWidget):
    """Dropdown select.

    Usage:
        select = Select(
            options=[
                SelectOption("dark", "Dark Theme", icon="moon"),
                SelectOption("light", "Light Theme", icon="sun"),
            ],
            placeholder="Select theme..."
        )
    """

    value_changed = Signal(str)

    def __init__(
        self,
        options: list[SelectOption] = None,
        placeholder: str = "Select...",
        searchable: bool = False,
        clearable: bool = False,
        parent=None
    ):
        super().__init__(parent)

    def set_value(self, value: str) -> None:
        """Set selected value."""
        pass

    def get_value(self) -> Optional[str]:
        """Get selected value."""
        pass

    def set_options(self, options: list[SelectOption]) -> None:
        """Update options."""
        pass
```

### Checkbox **[PLANNED]**

```python
# components/checkbox.py
class Checkbox(QWidget):
    """Themed checkbox.

    Usage:
        cb = Checkbox("Enable feature", checked=True)
        cb = Checkbox("Remember me", description="Keep me logged in")
    """

    toggled = Signal(bool)

    def __init__(
        self,
        label: str,
        checked: bool = False,
        description: str = None,
        indeterminate: bool = False,
        parent=None
    ):
        super().__init__(parent)

    def is_checked(self) -> bool:
        pass

    def set_checked(self, checked: bool) -> None:
        pass

    def set_indeterminate(self, indeterminate: bool) -> None:
        pass
```

### Radio Group **[PLANNED]**

```python
# components/radio.py
class RadioGroup(QWidget):
    """Radio button group.

    Usage:
        radio = RadioGroup(
            options=[
                ("option1", "Option 1"),
                ("option2", "Option 2"),
            ],
            value="option1"
        )
    """

    value_changed = Signal(str)

    def __init__(
        self,
        options: list[tuple[str, str]],  # (value, label)
        value: str = None,
        orientation: str = "vertical",
        parent=None
    ):
        super().__init__(parent)

    def get_value(self) -> Optional[str]:
        pass

    def set_value(self, value: str) -> None:
        pass
```

### Switch / Toggle **[PLANNED]**

```python
# components/switch.py
class Switch(QWidget):
    """Toggle switch.

    Usage:
        switch = Switch(label="Dark Mode", checked=True)
    """

    toggled = Signal(bool)

    def __init__(
        self,
        label: str = "",
        checked: bool = False,
        label_position: str = "right",
        parent=None
    ):
        super().__init__(parent)

    def is_checked(self) -> bool:
        pass

    def set_checked(self, checked: bool) -> None:
        pass
```

### Slider **[PLANNED]**

```python
# components/slider.py
class Slider(QWidget):
    """Value slider.

    Usage:
        slider = Slider(min=0, max=100, value=50, label="Volume")
        slider = Slider(min=8, max=72, value=14, label="Font Size", show_value=True)
    """

    value_changed = Signal(int)

    def __init__(
        self,
        min: int = 0,
        max: int = 100,
        value: int = 0,
        step: int = 1,
        label: str = None,
        show_value: bool = False,
        parent=None
    ):
        super().__init__(parent)

    def get_value(self) -> int:
        pass

    def set_value(self, value: int) -> None:
        pass
```

### Number Input / Spinbox **[PLANNED]**

```python
# components/number_input.py
class NumberInput(QWidget):
    """Number input with increment/decrement.

    Usage:
        num = NumberInput(min=1, max=100, value=10)
        num = NumberInput(min=0, max=1, step=0.1, decimals=1)
    """

    value_changed = Signal(float)

    def __init__(
        self,
        min: float = 0,
        max: float = 100,
        value: float = 0,
        step: float = 1,
        decimals: int = 0,
        prefix: str = None,
        suffix: str = None,
        parent=None
    ):
        super().__init__(parent)
```

---

## Layout Components **[PLANNED - Phase 2]**

### Card **[PLANNED]**

```python
# components/card.py
class Card(QWidget):
    """Elevated card container.

    Usage:
        card = Card(title="Settings", collapsible=True)
        card.set_content(my_widget)
    """

    def __init__(
        self,
        title: str = None,
        subtitle: str = None,
        icon: str = None,
        collapsible: bool = False,
        collapsed: bool = False,
        parent=None
    ):
        super().__init__(parent)

    def set_content(self, widget: QWidget) -> None:
        pass

    def set_footer(self, widget: QWidget) -> None:
        pass

    def collapse(self) -> None:
        pass

    def expand(self) -> None:
        pass
```

### Collapsible / Accordion

```python
# components/collapsible.py
class Collapsible(QWidget):
    """Collapsible section.

    Usage:
        section = Collapsible("Advanced Options")
        section.set_content(options_widget)
    """

    toggled = Signal(bool)

    def __init__(
        self,
        title: str,
        expanded: bool = False,
        icon: str = None,
        parent=None
    ):
        super().__init__(parent)

    def set_content(self, widget: QWidget) -> None:
        pass

    def set_expanded(self, expanded: bool) -> None:
        pass

    def is_expanded(self) -> bool:
        pass


class Accordion(QWidget):
    """Multiple collapsible sections (optionally exclusive).

    Usage:
        accordion = Accordion(exclusive=True)
        accordion.add_section("Section 1", widget1)
        accordion.add_section("Section 2", widget2)
    """

    def __init__(self, exclusive: bool = False, parent=None):
        super().__init__(parent)

    def add_section(self, title: str, content: QWidget, icon: str = None) -> None:
        pass

    def expand_section(self, index: int) -> None:
        pass

    def collapse_section(self, index: int) -> None:
        pass
```

### Tabs

```python
# components/tabs.py
class Tabs(QWidget):
    """Tab container.

    Usage:
        tabs = Tabs()
        tabs.add_tab("general", "General", general_widget, icon="gear")
        tabs.add_tab("appearance", "Appearance", appearance_widget, icon="palette")
    """

    tab_changed = Signal(str)

    def __init__(
        self,
        orientation: str = "horizontal",  # "horizontal", "vertical"
        style: str = "default",  # "default", "pills", "underline"
        parent=None
    ):
        super().__init__(parent)

    def add_tab(
        self,
        tab_id: str,
        label: str,
        content: QWidget,
        icon: str = None,
        closable: bool = False
    ) -> None:
        pass

    def remove_tab(self, tab_id: str) -> None:
        pass

    def set_active(self, tab_id: str) -> None:
        pass

    def get_active(self) -> str:
        pass
```

### Splitter

```python
# components/splitter.py
class Splitter(QSplitter):
    """Resizable split container with persistence.

    Usage:
        splitter = Splitter("horizontal", persist_key="main_splitter")
        splitter.addWidget(sidebar)
        splitter.addWidget(content)
        splitter.setSizes([300, 700])
    """

    def __init__(
        self,
        orientation: str = "horizontal",
        persist_key: str = None,
        parent=None
    ):
        super().__init__(parent)

    def save_state(self) -> None:
        """Save sizes to settings."""
        pass

    def restore_state(self) -> None:
        """Restore sizes from settings."""
        pass
```

### ScrollArea

```python
# components/scroll_area.py
class ScrollArea(QScrollArea):
    """Themed scroll area.

    Usage:
        scroll = ScrollArea()
        scroll.setWidget(content)
    """

    def __init__(
        self,
        show_horizontal: bool = False,
        show_vertical: bool = True,
        parent=None
    ):
        super().__init__(parent)
```

---

## Data Display Components **[PLANNED - Phase 4]**

### Tree View **[PLANNED]**

```python
# components/tree.py
@dataclass
class TreeItem:
    """Tree item data."""
    id: str
    label: str
    icon: str = None
    children: list["TreeItem"] = None
    data: Any = None
    expanded: bool = False
    selectable: bool = True

class Tree(QWidget):
    """Tree view with virtual scrolling.

    Usage:
        tree = Tree()
        tree.set_items([
            TreeItem("root", "Root", icon="folder", children=[
                TreeItem("child1", "Child 1", icon="file"),
            ])
        ])
    """

    item_selected = Signal(str)
    item_activated = Signal(str)  # Double-click or Enter
    item_expanded = Signal(str)
    item_collapsed = Signal(str)
    context_menu_requested = Signal(str, QPoint)

    def __init__(
        self,
        show_root: bool = True,
        multi_select: bool = False,
        parent=None
    ):
        super().__init__(parent)

    def set_items(self, items: list[TreeItem]) -> None:
        pass

    def get_selected(self) -> list[str]:
        pass

    def set_selected(self, item_ids: list[str]) -> None:
        pass

    def expand_item(self, item_id: str) -> None:
        pass

    def collapse_item(self, item_id: str) -> None:
        pass

    def expand_all(self) -> None:
        pass

    def collapse_all(self) -> None:
        pass

    def reveal_item(self, item_id: str) -> None:
        """Expand parents and scroll to item."""
        pass
```

### List View

```python
# components/list_view.py
@dataclass
class ListItem:
    """List item data."""
    id: str
    label: str
    description: str = None
    icon: str = None
    badge: str = None
    data: Any = None

class ListView(QWidget):
    """Virtual scrolling list.

    Usage:
        list_view = ListView()
        list_view.set_items([
            ListItem("1", "Item 1", description="Description"),
        ])
    """

    item_selected = Signal(str)
    item_activated = Signal(str)
    context_menu_requested = Signal(str, QPoint)

    def __init__(
        self,
        multi_select: bool = False,
        parent=None
    ):
        super().__init__(parent)

    def set_items(self, items: list[ListItem]) -> None:
        pass

    def get_selected(self) -> list[str]:
        pass

    def set_selected(self, item_ids: list[str]) -> None:
        pass

    def filter(self, query: str) -> None:
        """Filter items by query."""
        pass
```

### Table

```python
# components/table.py
@dataclass
class TableColumn:
    """Table column definition."""
    key: str
    header: str
    width: int = None
    min_width: int = 50
    sortable: bool = True
    resizable: bool = True
    alignment: str = "left"  # "left", "center", "right"

class Table(QWidget):
    """Data table with sorting and virtual scrolling.

    Usage:
        table = Table(columns=[
            TableColumn("name", "Name", width=200),
            TableColumn("size", "Size", width=100, alignment="right"),
        ])
        table.set_data([
            {"name": "file.txt", "size": "1.2 KB"},
        ])
    """

    row_selected = Signal(int)
    row_activated = Signal(int)
    sort_changed = Signal(str, str)  # column_key, direction
    context_menu_requested = Signal(int, QPoint)

    def __init__(
        self,
        columns: list[TableColumn],
        multi_select: bool = False,
        parent=None
    ):
        super().__init__(parent)

    def set_data(self, data: list[dict]) -> None:
        pass

    def get_selected_rows(self) -> list[int]:
        pass

    def sort_by(self, column_key: str, direction: str = "asc") -> None:
        pass
```

### Badge

```python
# components/badge.py
class Badge(QWidget):
    """Small badge/tag.

    Usage:
        badge = Badge("3", variant="error")
        badge = Badge("New", variant="accent")
    """

    def __init__(
        self,
        text: str,
        variant: str = "default",  # "default", "accent", "success", "warning", "error"
        size: str = "md",  # "sm", "md"
        parent=None
    ):
        super().__init__(parent)

    def set_text(self, text: str) -> None:
        pass
```

### Tag / Chip

```python
# components/tag.py
class Tag(QWidget):
    """Removable tag/chip.

    Usage:
        tag = Tag("Python", removable=True)
        tag.removed.connect(lambda: print("Tag removed"))
    """

    removed = Signal()
    clicked = Signal()

    def __init__(
        self,
        text: str,
        icon: str = None,
        removable: bool = False,
        variant: str = "default",
        parent=None
    ):
        super().__init__(parent)
```

### Avatar

```python
# components/avatar.py
class Avatar(QWidget):
    """User avatar with fallback.

    Usage:
        avatar = Avatar(image_path="/path/to/image.png")
        avatar = Avatar(initials="JD", color="#007acc")
    """

    def __init__(
        self,
        image_path: str = None,
        initials: str = None,
        color: str = None,
        size: int = 32,
        parent=None
    ):
        super().__init__(parent)

    def set_image(self, path: str) -> None:
        pass

    def set_initials(self, initials: str) -> None:
        pass
```

---

## Feedback Components **[PLANNED - Phase 5]**

### Alert / Banner **[PLANNED]**

```python
# components/alert.py
class Alert(QWidget):
    """Alert banner.

    Usage:
        alert = Alert("File saved successfully", variant="success")
        alert = Alert("Error occurred", variant="error", dismissible=True)
    """

    dismissed = Signal()

    def __init__(
        self,
        message: str,
        variant: str = "info",  # "info", "success", "warning", "error"
        title: str = None,
        icon: str = None,
        dismissible: bool = False,
        actions: list[tuple[str, Callable]] = None,
        parent=None
    ):
        super().__init__(parent)

    def dismiss(self) -> None:
        pass
```

### Tooltip

```python
# components/tooltip.py
class Tooltip:
    """Rich tooltip helper.

    Usage:
        Tooltip.install(widget, "This is a tooltip")
        Tooltip.install(widget, "Title", "Description with more detail")
    """

    @staticmethod
    def install(
        widget: QWidget,
        title: str,
        description: str = None,
        shortcut: str = None,
        delay: int = 500
    ) -> None:
        pass

    @staticmethod
    def remove(widget: QWidget) -> None:
        pass
```

### Popover

```python
# components/popover.py
class Popover(QWidget):
    """Popover container.

    Usage:
        popover = Popover(anchor=button)
        popover.set_content(content_widget)
        popover.show()
    """

    closed = Signal()

    def __init__(
        self,
        anchor: QWidget,
        position: str = "bottom",  # "top", "bottom", "left", "right"
        parent=None
    ):
        super().__init__(parent)

    def set_content(self, widget: QWidget) -> None:
        pass

    def show(self) -> None:
        pass

    def hide(self) -> None:
        pass
```

### Loading Overlay

```python
# components/loading.py
class LoadingOverlay(QWidget):
    """Full-area loading overlay.

    Usage:
        overlay = LoadingOverlay(parent=panel)
        overlay.show("Loading data...")
        # ... async operation ...
        overlay.hide()
    """

    def __init__(self, parent=None):
        super().__init__(parent)

    def show(self, message: str = "Loading...") -> None:
        pass

    def hide(self) -> None:
        pass

    def set_progress(self, value: float) -> None:
        """Set determinate progress (0.0 to 1.0)."""
        pass
```

### Empty State

```python
# components/empty_state.py
class EmptyState(QWidget):
    """Empty state placeholder.

    Usage:
        empty = EmptyState(
            icon="inbox",
            title="No items",
            description="Create your first item to get started",
            action_text="Create Item",
            action_callback=create_item
        )
    """

    def __init__(
        self,
        icon: str = None,
        title: str = "No items",
        description: str = None,
        action_text: str = None,
        action_callback: Callable = None,
        parent=None
    ):
        super().__init__(parent)
```

---

## Form Components **[PLANNED - Phase 3]**

### Form Layout **[PLANNED]**

```python
# components/form.py
class Form(QWidget):
    """Form container with validation.

    Usage:
        form = Form()
        form.add_field("name", Input(placeholder="Name"), label="Name", required=True)
        form.add_field("email", Input(placeholder="Email"), label="Email", validator=email_validator)

        if form.validate():
            data = form.get_values()
    """

    submitted = Signal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._fields: dict[str, FormField] = {}

    def add_field(
        self,
        name: str,
        widget: QWidget,
        label: str = None,
        description: str = None,
        required: bool = False,
        validator: Callable[[Any], Optional[str]] = None
    ) -> None:
        pass

    def get_values(self) -> dict:
        """Get all field values."""
        pass

    def set_values(self, values: dict) -> None:
        """Set field values."""
        pass

    def validate(self) -> bool:
        """Validate all fields, show errors."""
        pass

    def reset(self) -> None:
        """Reset all fields."""
        pass

    def set_error(self, field_name: str, error: str) -> None:
        """Set error on specific field."""
        pass

    def clear_errors(self) -> None:
        """Clear all errors."""
        pass
```

### Field Group

```python
# components/field_group.py
class FieldGroup(QWidget):
    """Grouped form fields.

    Usage:
        group = FieldGroup("Account Settings")
        group.add_row("Username", username_input)
        group.add_row("Password", password_input)
    """

    def __init__(self, title: str = None, description: str = None, parent=None):
        super().__init__(parent)

    def add_row(
        self,
        label: str,
        widget: QWidget,
        description: str = None
    ) -> None:
        pass
```

---

## Utility Components **[PLANNED - Phase 2]**

### Keyboard Shortcut Display **[PLANNED]**

```python
# components/shortcut_label.py
class ShortcutLabel(QWidget):
    """Display keyboard shortcut.

    Usage:
        label = ShortcutLabel("Ctrl+Shift+P")
    """

    def __init__(self, shortcut: str, parent=None):
        super().__init__(parent)

    def set_shortcut(self, shortcut: str) -> None:
        pass
```

### Divider / Separator

```python
# components/divider.py
class Divider(QWidget):
    """Visual separator.

    Usage:
        divider = Divider()  # Horizontal line
        divider = Divider(orientation="vertical")
        divider = Divider(text="OR")  # With text
    """

    def __init__(
        self,
        orientation: str = "horizontal",
        text: str = None,
        parent=None
    ):
        super().__init__(parent)
```

### Spacer

```python
# components/spacer.py
class Spacer(QWidget):
    """Flexible spacer.

    Usage:
        layout.addWidget(Spacer())  # Expands to fill space
        layout.addWidget(Spacer(size=16))  # Fixed size
    """

    def __init__(self, size: int = None, parent=None):
        super().__init__(parent)
```

### Icon

```python
# components/icon.py
class Icon(QWidget):
    """Icon display.

    Usage:
        icon = Icon("folder")
        icon = Icon("warning", color="#f0ad4e", size=24)
    """

    def __init__(
        self,
        name: str,
        size: int = 16,
        color: str = None,
        parent=None
    ):
        super().__init__(parent)

    @staticmethod
    def as_pixmap(name: str, size: int = 16, color: str = None) -> QPixmap:
        """Get icon as QPixmap."""
        pass

    @staticmethod
    def as_qicon(name: str, size: int = 16, color: str = None) -> QIcon:
        """Get icon as QIcon."""
        pass
```

---

## Composite Components **[PLANNED - Phase 5]**

### Search Input **[PLANNED]**

```python
# components/search_input.py
class SearchInput(QWidget):
    """Search input with clear button and debounce.

    Usage:
        search = SearchInput(placeholder="Search files...", debounce=300)
        search.search_changed.connect(on_search)
    """

    search_changed = Signal(str)
    search_submitted = Signal(str)

    def __init__(
        self,
        placeholder: str = "Search...",
        debounce: int = 300,
        show_icon: bool = True,
        parent=None
    ):
        super().__init__(parent)

    def get_value(self) -> str:
        pass

    def set_value(self, value: str) -> None:
        pass

    def clear(self) -> None:
        pass

    def focus(self) -> None:
        pass
```

### Filter Bar

```python
# components/filter_bar.py
class FilterBar(QWidget):
    """Filter/sort bar.

    Usage:
        filter_bar = FilterBar()
        filter_bar.add_filter("type", "Type", ["All", "Files", "Folders"])
        filter_bar.add_filter("sort", "Sort", ["Name", "Date", "Size"])
    """

    filter_changed = Signal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)

    def add_filter(
        self,
        key: str,
        label: str,
        options: list[str],
        default: str = None
    ) -> None:
        pass

    def get_filters(self) -> dict:
        pass

    def set_filters(self, filters: dict) -> None:
        pass

    def reset(self) -> None:
        pass
```

### Action Bar

```python
# components/action_bar.py
class ActionBar(QWidget):
    """Horizontal bar with action buttons.

    Usage:
        bar = ActionBar()
        bar.add_action("new", "New", icon="plus")
        bar.add_action("delete", "Delete", icon="trash", variant="danger")
        bar.add_separator()
        bar.add_action("refresh", icon="refresh", tooltip="Refresh")
    """

    action_clicked = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)

    def add_action(
        self,
        action_id: str,
        label: str = None,
        icon: str = None,
        tooltip: str = None,
        variant: str = "ghost",
        enabled: bool = True
    ) -> None:
        pass

    def add_separator(self) -> None:
        pass

    def set_enabled(self, action_id: str, enabled: bool) -> None:
        pass

    def set_visible(self, action_id: str, visible: bool) -> None:
        pass
```

---

## Component Usage Guidelines

### Importing Components

```python
# Recommended: Import from components package
from app.components import Button, Input, Select, Tree, ListView

# Also available: Direct imports
from app.components.button import Button
from app.components.input import Input
```

### Composition Pattern

```python
# Build complex UIs by composing simple components
class SettingsPage(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)

        # Use Card for sections
        appearance = Card(title="Appearance", icon="palette")
        appearance_form = Form()
        appearance_form.add_field(
            "theme",
            Select(options=[
                SelectOption("dark", "Dark"),
                SelectOption("light", "Light"),
            ]),
            label="Theme"
        )
        appearance_form.add_field(
            "font_size",
            Slider(min=10, max=24, value=14),
            label="Font Size"
        )
        appearance.set_content(appearance_form)
        layout.addWidget(appearance)

        # Add more sections...
```

### Styling Components

```python
# Components automatically use theme tokens
# Override with explicit props when needed
btn = Button("Delete", variant="danger")

# Or use object names for custom QSS
btn.setObjectName("custom-button")
```
