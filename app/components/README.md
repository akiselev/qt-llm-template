# Component Architecture

## Overview

The component system implements a VSCode-inspired application shell with three primary containers: ActivityBar, Sidebar, and BottomPanel. These components form the foundation of the UI layout, using dependency injection for services and EventBus for decoupled communication. All components support runtime theme switching and state persistence via StateManager.

## Architecture

```
MainWindow (QMainWindow)
  └── Central Widget (QWidget)
       └── Main HSplitter
            ├── ActivityBar (48px fixed)
            ├── Sidebar (resizable, collapsible)
            │    └── QStackedWidget
            │         ├── Panel 1
            │         ├── Panel 2
            │         └── ...
            └── Content VSplitter
                 ├── Editor Area (placeholder)
                 └── BottomPanel (resizable)
                      ├── QTabBar
                      └── QStackedWidget
                           ├── Tab 1
                           ├── Tab 2
                           └── ...
```

**Why This Structure:**
- **ActivityBar separate from Sidebar**: VSCode pattern allows future secondary sidebar on the right edge
- **Sidebar owns panels**: Panels register with Sidebar, not MainWindow, for cleaner separation
- **BottomPanel independent**: Can be shown/hidden without affecting sidebar or editor state
- **State per container**: SidebarState and BottomPanelState enable independent persistence without global configuration conflicts

## Data Flow

Activity bar clicks trigger a multi-hop flow through the EventBus to update sidebar state:

```
User clicks ActivityBar item
    |
    v
ActivityBar.item_clicked signal emits
    |
    v
EventBus.publish(ActivityBarItemClicked(item_id))
    |
    v
Sidebar._on_activity_item_clicked receives
    |
    v
Sidebar.show_panel(item_id) called
    |
    v
SidebarState.update(active_panel=item_id)
    |
    v
StateSlice.changed signal emits
    |
    v
UI updates (QStackedWidget switches)
```

**Why EventBus over direct signals**: Multiple components can react to ActivityBar clicks without the ActivityBar knowing about them. This enables future features like "recently used panels" or analytics without modifying ActivityBar.

## Design Decisions

### Icon System: QFont + Font Awesome Unicode

Icons use QFont rendering with Font Awesome Unicode codepoints rather than SVG or pixmap files.

**Rationale**: Font-based icons require no file I/O, render at any size without quality loss, and integrate with Qt's text rendering pipeline. The cost is limited icon selection (Font Awesome set only), but this is acceptable for an application template.

**Fallback**: Unknown icon names render as "?" to indicate missing icons during development rather than failing silently.

### ActivityBar: Fixed 48px Width

The ActivityBar always uses a fixed 48px width without resize handles.

**Rationale**: VSCode's 48px width is a de facto standard that users expect. Fixed width simplifies layout calculations and avoids the complexity of persisting user-adjusted widths. There is no use case for a wider activity bar.

### State Persistence: Clamping on Restore

Sidebar width and BottomPanel height are clamped to [min, max] ranges on restore.

**Rationale**: Persisted state can become invalid if the user changes monitor resolution or the application updates default constraints. Clamping silently fixes out-of-range values while logging a warning for debugging. This prevents crashes from negative widths or excessive sizes without forcing a state reset.

### Event Subscriptions: ScopedEventBus

All components use `ScopedEventBus` for event subscriptions rather than manual cleanup.

**Rationale**: Manual unsubscribe in destructors is error-prone and easily forgotten. ScopedEventBus automatically cleans up when the owning QObject is destroyed, preventing memory leaks and dangling subscriptions. This pattern is mandatory for all QWidget/QObject event subscribers.

### Badge Display: Parenthetical Text

Badges append count as "(N)" suffix to button/tab text rather than using absolute positioning overlays.

**Rationale**: Text-based badges require no custom painting or overlay widgets, work with any font size, and remain visible when themes change. The limitation is less visual flexibility, but this is acceptable for a template focused on simplicity.

### Tab Management: QTabBar + QStackedWidget

BottomPanel uses QTabBar with QStackedWidget rather than QTabWidget.

**Rationale**: QTabWidget provides limited styling control for badges and theme integration. Separating QTabBar from QStackedWidget allows full control over tab appearance while maintaining Qt's built-in tab switching logic. The cost is ~50 lines of manual wiring, which is acceptable given the increased flexibility.

## Invariants

These rules must hold at all times:

- **ActivityBar width**: Always 48px (never resizable, never variable)
- **Single active panel**: Only one sidebar panel visible at a time (enforced by QStackedWidget)
- **Single active tab**: Only one bottom panel tab active at a time (enforced by QTabBar)
- **ScopedEventBus usage**: All event subscriptions in QWidget/QObject use scoped(), never raw subscribe()
- **Theme propagation**: All components connect to theme_manager.theme_changed and re-apply styles
- **State constraints**: Width/height values always clamped to [min, max] ranges before UI application

## Tradeoffs

| Choice                      | Benefit                                  | Cost                                   |
| --------------------------- | ---------------------------------------- | -------------------------------------- |
| QFont icons over SVG        | No file loading, instant rendering       | Limited to Font Awesome icon set       |
| StateManager for persistence| Automatic save/restore, type-safe        | Slightly more setup code per component |
| EventBus over signals       | Decoupled observers, testable isolation  | Extra event class definitions          |
| QTabBar + QStackedWidget    | Full styling control, badge support      | ~50 lines of manual tab index wiring   |

## Component Types

The component library includes three categories beyond the core shell:

### Input Components

Buttons, form fields, and interactive controls that accept user input.

- **Button** (button.py): Variants (primary, secondary, ghost, danger), sizes (small, medium, large), loading state with "..." suffix
- **IconButton** (icon_button.py): Uses Icon.as_qicon() for rendering, variant support
- **Input** (input.py): QLineEdit wrapper with prefix/suffix icons, error border, optional clear button (visible only when text present)
- **Select** (select.py): Custom dropdown with SelectOption dataclass, case-insensitive search, value_changed signal
- **Checkbox** (checkbox.py): Label-clickable toggle, optional description text, indeterminate state support
- **Switch** (switch.py): Custom-painted toggle (40x20px track, 16x16px knob), label positioning

**Why minimal EventBus**: Simple input components emit Qt signals to parent widgets rather than EventBus events. EventBus is reserved for cross-component communication. This matches Qt patterns and simplifies integration.

### Display Components

Read-only widgets for presenting information and status.

- **Badge** (badge.py): 5 variants mapped to theme colors (default, accent, success, warning, error), 2 sizes (small 16px, default 20px)
- **Tag** (tag.py): Composite widget with Icon + QLabel + optional remove button. Signals are mutually exclusive: `clicked` fires on tag body, `removed` fires only on X button.
- **Tooltip** (tooltip.py): Static helper using `setToolTip()` with optional description (formats as `<b>title</b><br/>description`)

**Why Badge variants use semantic colors**: Badge variants map to theme semantic tokens (success, warning, error) rather than arbitrary colors. This ensures badges automatically reflect theme intent and work across dark/light themes without component-specific color logic.

### Layout Components

Containers and structural elements for organizing content.

- **Card** (card.py): Optional header (title/subtitle/icon), content area, optional footer. Collapsible state toggles content visibility with arrow icon rotation.
- **Divider** (divider.py): QFrame with horizontal (default) or vertical orientation. Text overlay uses line-label-line pattern (left QFrame, QLabel, right QFrame).

**Why Card starts expanded**: Users expect to see content initially when a card renders. Collapse is an opt-in action for managing screen space. Expanded-by-default provides better discoverability without requiring user action.

## Design Decisions

### No Shared Base Component Class

Each component has a different Qt base (QPushButton, QLabel, QWidget, QFrame). Forcing a common base class would require awkward adapter layers.

**Rationale**: Dependency injection provides the same benefits (testability, service access) without inheritance complexity. Components share patterns (constructor DI, `_apply_theme()`, theme_changed signal) but not base classes.

### IconButton Uses Existing Icon Class

IconButton calls `Icon.as_qicon(name, size, color)` for rendering rather than implementing custom icon logic.

**Rationale**: Icon class is implemented in Phase 2 foundation (app/components/icon.py). Reusing Icon ensures consistent Font Awesome rendering and theme-aware color updates without duplicating icon mapping logic. This is an invariant: IconButton MUST NOT implement separate icon rendering.

### Input Clear Button Visibility

Input clear button (X) is hidden when the field is empty and appears only when text is present.

**Rationale**: Reduces visual clutter in empty fields. Clear button appears when needed (matching VSCode/Chrome patterns). This provides affordance without permanent UI noise.

### Select Search: Case-Insensitive Substring

Select search filtering uses `text.lower() in opt.label.lower()` rather than fuzzy matching or prefix-only.

**Rationale**: Substring matching is predictable and simple to implement. Case-insensitive prevents user frustration with capitalization mismatches. Fuzzy matching would add complexity without significant UX benefit for a component template.

### Tag Signals: Mutually Exclusive

Tag `clicked` signal fires on tag body click. Tag `removed` signal fires only on remove button click. These never both fire for a single interaction.

**Rationale**: Prevents parent widgets from handling both events for one user action. Clear interaction contract: clicking the tag body is different from clicking the remove button. Parent code can distinguish selection from deletion without additional state tracking.

### Button Loading State: Disable + Text Suffix

Button loading state appends " ..." to button text and disables the button rather than showing a spinner icon.

**Rationale**: Text-based loading indicator matches VSCode button pattern and requires no custom painting or animation. Disabling prevents double-clicks during async operations. The limitation is less visual sophistication, but this is acceptable for a template focused on simplicity.

### Switch Custom Painting

Switch uses custom QPainter rendering (40x20px track, 16x16px knob, ellipse drawing) rather than styled Qt widgets.

**Rationale**: QCheckBox styled as a switch has severe QSS limitations in Qt. Custom painting provides full control over colors, sizing, and theme integration. The cost is ~30 lines of paintEvent code, which is acceptable given the visual consistency achieved.

### Card Collapse: No Animation

Card `toggle_collapsed()` immediately shows/hides content without animation.

**Rationale**: Qt animations require QPropertyAnimation setup and timing coordination. Immediate visibility toggle provides functional collapse/expand without animation complexity. Future enhancement could add animation via QPropertyAnimation on content widget height.

### Divider Text Overlay: Line-Label-Line

Divider with text uses HBoxLayout with (QFrame, QLabel, QFrame) rather than absolute positioning.

**Rationale**: Layout-based positioning automatically centers the label and stretches lines to fill available space. Absolute positioning would require manual geometry calculations on resize. This pattern is simpler and works with any parent layout.

## Invariants

Component-specific rules that must hold:

- **IconButton icon rendering**: MUST use `Icon.as_qicon()`, never implement separate icon logic
- **Input clear button**: Visible only when text is non-empty (controlled by textChanged signal)
- **Tag signals**: `clicked` and `removed` are mutually exclusive per interaction
- **Badge variants**: MUST map to theme semantic colors (never hardcoded colors)
- **Switch dimensions**: 40x20px track, 16x16px knob, knob positions at x=2 (off) or x=22 (on)
- **Card expanded default**: Collapsible cards start with content visible (expanded=True)
- **Theme propagation**: All components connect to `theme_manager.theme_changed` and call `_apply_theme()`

## Adding New Components

Follow this pattern when creating new UI components:

1. **Constructor receives services**: Inject EventBus, StateManager, ThemeManager via constructor with type hints (DI container wires automatically)
2. **Use theme tokens**: Never hardcode colors; use `theme_manager.current.colors.*` and `theme_manager.current.fonts.*`
3. **Emit events, not signals**: For cross-component communication, define frozen dataclass events and publish via EventBus. For parent-child communication, Qt signals are sufficient.
4. **State slice pattern**: Create Pydantic state model and StateSlice for any persistent configuration (width, position, visibility, etc.). Simple components (Button, Badge) do not need StateManager.
5. **ScopedEventBus**: Always use `scoped()` for subscriptions in QObject subclasses
6. **QSS from theme**: Apply QSS in `_apply_theme()` method, connect to `theme_manager.theme_changed`
