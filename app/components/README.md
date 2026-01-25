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

## Adding New Components

Follow this pattern when creating new UI components:

1. **Constructor receives services**: Inject EventBus, StateManager, ThemeManager via constructor with type hints (DI container wires automatically)
2. **Use theme tokens**: Never hardcode colors; use `theme_manager.current.colors.*` and `theme_manager.current.fonts.*`
3. **Emit events, not signals**: For cross-component communication, define frozen dataclass events and publish via EventBus
4. **State slice pattern**: Create Pydantic state model and StateSlice for any persistent configuration (width, position, visibility, etc.)
5. **ScopedEventBus**: Always use `scoped()` for subscriptions in QObject subclasses
6. **QSS from theme**: Apply QSS in `_apply_theme()` method, connect to `theme_manager.theme_changed`
