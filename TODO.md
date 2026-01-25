# TODO List

**Instructions:**
- [ ] = Not started
- [-] = In progress
- [X] = Completed

---

## Phase 1: Core Infrastructure - [COMPLETE]

**Prerequisites:** None (foundation phase)

### Dependency Injection & Services
[X] Implement type-safe DI Container (app/core/container.py)
[X] Create service protocols (app/services/protocols.py)
[X] Add FileService protocol and implementation
[X] Add StorageService protocol and implementation
[X] Add NotificationService protocol and implementation
[X] Create mock services for testing (app/services/testing.py)
[X] Implement service registration system
[X] Add auto-wiring for constructor injection

### Event Bus
[X] Implement EventBus class (app/core/events.py)
[X] Add Event base class with dataclass support
[X] Implement typed subscribe/publish
[X] Add weak reference subscriptions
[X] Implement ScopedEventBus for auto-cleanup
[X] Add async event handler support
[X] Create standard event types (DocumentOpened, TaskCompleted, etc.)
[X] Add event filtering support

### State Management
[X] Implement StateManager (app/core/state.py)
[X] Create StateSlice with Pydantic models
[X] Add reactive state updates with signals
[X] Implement state persistence to storage
[X] Add modular state slices support
[X] Implement auto-persist with debouncing
[X] Create common state models (WindowState, AppState)
[X] Add state observation and binding utilities

### Theme System
[X] Create Theme base models (app/theme/base.py)
[X] Define ThemeColors with semantic tokens
[X] Define ThemeFonts with typography tokens
[X] Define ThemeSpacing tokens
[X] Define SizingTokens (radius, icons, heights)
[X] Define ShadowTokens
[X] Implement ThemeManager (app/theme/manager.py)
[X] Create VSCode Dark theme
[X] Create VSCode Light theme
[X] Implement QSS generator from theme
[X] Add runtime theme switching
[X] Add theme change signals

### MVVM Base Classes
[X] Create BaseViewModel (app/viewmodels/base.py)
[X] Implement observable property decorator
[X] Add computed property support
[X] Implement command pattern with can_execute
[X] Create CollectionViewModel
[X] Add property binding utilities
[X] Implement two-way binding helpers
[X] Add error handling signals

### Logging & Observability
[X] Implement AppLogger (app/core/logging.py)
[X] Create LogConfig with Pydantic
[X] Add structured logging support
[X] Implement MCPLogHandler for test inspection
[X] Add log filtering and querying
[X] Create standard loggers for modules
[X] Add performance logging utilities
[X] Implement log rotation

### Error Handling
[X] Create AppError model (app/core/errors.py)
[X] Implement ErrorHandler with recovery
[X] Add ErrorSeverity enum
[X] Create error context manager
[X] Implement ErrorOccurred event
[X] Add recovery action registration
[X] Create ErrorDialog component
[X] Add error toast notifications

---

## Phase 2: Core UI Components - [PLANNED]

**Prerequisites:** Phase 1 (Core Infrastructure)

### Main Window & Layout
[ ] Implement MainWindow (app/main_window.py)
[ ] Create main layout structure
[ ] Add menu bar
[ ] Integrate ActivityBar
[ ] Integrate Sidebar
[ ] Integrate BottomPanel
[ ] Integrate StatusBar
[ ] Add window state persistence
[ ] Implement keyboard shortcuts
[ ] Add theme application

### Activity Bar
[ ] Create ActivityBar component (app/components/activity_bar.py)
[ ] Implement ActivityBarItem model
[ ] Add icon button rendering
[ ] Add tooltip support
[ ] Implement badge notifications
[ ] Add selection state
[ ] Implement item reordering
[ ] Add context menu support

### Sidebar
[ ] Create Sidebar component (app/components/sidebar.py)
[ ] Implement panel registration
[ ] Add panel switching
[ ] Implement resize handle
[ ] Add width persistence
[ ] Implement collapse/expand animation
[ ] Add secondary sidebar support
[ ] Create BasePanel class

### Bottom Panel
[ ] Create BottomPanel component (app/components/bottom_panel.py)
[ ] Implement tab bar
[ ] Add tab switching
[ ] Implement resize handle
[ ] Add maximize/restore
[ ] Implement badge counts
[ ] Add height persistence
[ ] Create default tabs (Terminal, Output, Problems)

### Status Bar
[ ] Create StatusBar component (app/components/status_bar.py)
[ ] Implement StatusBarItem model
[ ] Add left/right sections
[ ] Implement clickable items
[ ] Add temporary messages
[ ] Add background color changes
[ ] Create default items (branch, line/col, encoding)
[ ] Add priority ordering

### Command Palette
[ ] Create CommandPalette (app/components/command_palette.py)
[ ] Implement Command model
[ ] Add fuzzy search
[ ] Implement category grouping
[ ] Add keyboard navigation
[ ] Implement recently used tracking
[ ] Add command execution
[ ] Support prefix modes (>, @, :, #)

### Icon System
[ ] Create IconRegistry (app/components/icons.py)
[ ] Implement Icon widget
[ ] Add Font Awesome support
[ ] Implement IconButton
[ ] Add icon loading from fonts
[ ] Create icon name aliases
[ ] Add color and size variants
[ ] Generate icons.yml metadata

---

## Phase 3: Input Components - [PLANNED]

**Prerequisites:** Phase 2 (Core UI Components, Icon System)

### Button Components
[ ] Create Button component (app/components/button.py)
[ ] Add variants (primary, secondary, ghost, danger)
[ ] Add sizes (sm, md, lg)
[ ] Implement icon support
[ ] Add loading state
[ ] Implement IconButton separately
[ ] Add keyboard shortcuts display
[ ] Apply theme styling

### Input Components
[ ] Create Input component (app/components/input.py)
[ ] Add placeholder support
[ ] Implement password mode
[ ] Add prefix/suffix icons
[ ] Implement clearable mode
[ ] Add error state
[ ] Add loading state
[ ] Create TextArea component

### Select & Dropdown
[ ] Create Select component (app/components/select.py)
[ ] Implement SelectOption model
[ ] Add icon support
[ ] Implement searchable mode
[ ] Add clearable mode
[ ] Add group support
[ ] Implement value change signals
[ ] Add keyboard navigation

### Checkbox & Radio
[ ] Create Checkbox component (app/components/checkbox.py)
[ ] Add label and description
[ ] Implement indeterminate state
[ ] Create RadioGroup component
[ ] Add orientation support
[ ] Implement value binding
[ ] Apply theme styling

### Switch & Slider
[ ] Create Switch component (app/components/switch.py)
[ ] Add label positioning
[ ] Implement toggled signal
[ ] Create Slider component
[ ] Add value labels
[ ] Implement NumberInput/Spinbox
[ ] Add step and range support
[ ] Add prefix/suffix support

---

## Phase 4: Data Display Components - [PLANNED]

**Prerequisites:** Phase 3 (Input Components)

### Tree View
[ ] Create Tree component (app/components/tree.py)
[ ] Implement TreeItem model
[ ] Add virtual scrolling
[ ] Implement expand/collapse
[ ] Add multi-select support
[ ] Implement context menu
[ ] Add drag-and-drop
[ ] Implement search/filter

### List View
[ ] Create ListView component (app/components/list_view.py)
[ ] Implement ListItem model
[ ] Add virtual scrolling
[ ] Implement selection
[ ] Add context menu
[ ] Add badge support
[ ] Implement filter
[ ] Add keyboard navigation

### Table
[ ] Create Table component (app/components/table.py)
[ ] Implement TableColumn model
[ ] Add sorting support
[ ] Implement virtual scrolling
[ ] Add multi-select
[ ] Implement resizable columns
[ ] Add context menu
[ ] Implement column alignment

### Badge, Tag, Avatar
[ ] Create Badge component
[ ] Implement variants
[ ] Create Tag/Chip component
[ ] Add removable tags
[ ] Create Avatar component
[ ] Add image support
[ ] Add initials fallback
[ ] Apply theme styling

---

## Phase 5: Layout & Feedback Components - [PLANNED]

**Prerequisites:** Phase 3 (Input Components), Phase 4 (Data Display Components)

### Layout Components
[ ] Create Card component (app/components/card.py)
[ ] Add collapsible support
[ ] Create Collapsible/Accordion
[ ] Implement Tabs component
[ ] Add tab styles (default, pills, underline)
[ ] Create Splitter with persistence
[ ] Implement ScrollArea
[ ] Create Divider/Spacer utilities

### Feedback Components
[ ] Create Alert/Banner component
[ ] Implement dismissible alerts
[ ] Create ToastNotification (app/components/toast.py)
[ ] Implement ToastManager
[ ] Add progress toasts
[ ] Create Tooltip helper
[ ] Implement Popover
[ ] Create LoadingOverlay

### Form Components
[ ] Create Form component (app/components/form.py)
[ ] Implement FormField model
[ ] Add validation support
[ ] Implement error display
[ ] Create FieldGroup
[ ] Add form submission
[ ] Implement reset functionality
[ ] Add value serialization

### Dialog System
[ ] Create modal dialog base
[ ] Implement Dialogs helper class
[ ] Add message dialog
[ ] Add confirm dialog
[ ] Add input dialog
[ ] Add select dialog
[ ] Add file open/save dialogs
[ ] Apply theme styling

---

## Phase 6: Navigation & Search - [PLANNED]

**Prerequisites:** Phase 3 (Input Components), Phase 5 (Dialog System)

### Quick Open
[ ] Create QuickOpen dialog (app/components/quick_open.py)
[ ] Implement fuzzy file search
[ ] Add recent files
[ ] Implement path display
[ ] Add file icons
[ ] Add preview support
[ ] Respect .gitignore
[ ] Add keyboard navigation

### Symbol Navigation
[ ] Create SymbolPicker (app/components/symbol_picker.py)
[ ] Implement Symbol model
[ ] Add fuzzy search
[ ] Implement grouping by kind
[ ] Add icons for symbol types
[ ] Create GoToLine dialog
[ ] Add line:column support
[ ] Implement quick navigation

### Find & Search
[ ] Create FindWidget (app/components/find_widget.py)
[ ] Add find/replace mode
[ ] Implement match counter
[ ] Add search options (case, whole word, regex)
[ ] Implement highlight all
[ ] Create SearchInput component
[ ] Add debounce support
[ ] Create FilterBar component

---

## Phase 7: Panels & Views - [PLANNED]

**Prerequisites:** Phase 2 (Sidebar, BottomPanel), Phase 4 (Tree, List), Phase 6 (Search)

### File Explorer Panel
[ ] Create ExplorerPanel (app/panels/explorer_panel.py)
[ ] Implement file tree
[ ] Add file/folder icons
[ ] Implement context menu
[ ] Add drag-and-drop
[ ] Implement multi-select
[ ] Add search/filter
[ ] Create open editors section

### Search Panel
[ ] Create SearchPanel (app/panels/search_panel.py)
[ ] Implement SearchResult model
[ ] Add grouped results by file
[ ] Implement match highlighting
[ ] Add include/exclude filters
[ ] Implement replace in files
[ ] Add collapse/expand controls
[ ] Show result counts

### Problems Panel
[ ] Create ProblemsPanel (app/panels/problems_panel.py)
[ ] Implement Problem/diagnostic model
[ ] Add severity icons
[ ] Implement filter by severity
[ ] Add filter by file
[ ] Show count badges
[ ] Implement click to navigate
[ ] Add clear functionality

### Output Panel
[ ] Create OutputPanel (app/panels/output_panel.py)
[ ] Implement OutputChannel class
[ ] Add multiple channels dropdown
[ ] Implement clear button
[ ] Add lock scroll button
[ ] Add word wrap toggle
[ ] Implement copy all
[ ] Add channel switching

### Terminal Panel
[ ] Create TerminalPanel (app/panels/terminal_panel.py)
[ ] Implement Terminal class
[ ] Add multiple terminals support
[ ] Implement shell selection
[ ] Add working directory support
[ ] Implement copy/paste
[ ] Add clear and kill process
[ ] Implement scroll buffer

### Source Control Panel
[ ] Create SourceControlPanel (app/panels/source_control_panel.py)
[ ] Implement GitChange model
[ ] Add changed files list
[ ] Show staged/unstaged sections
[ ] Implement stage/unstage
[ ] Add commit message input
[ ] Show branch display
[ ] Add sync button

---

## Phase 8: Editor & Advanced UI - [PLANNED]

**Prerequisites:** Phase 2 (MainWindow), Phase 5 (Tabs, Dialogs)

### Editor Area
[ ] Create EditorArea (app/components/editor_area.py)
[ ] Implement EditorGroup
[ ] Add tab bar with close buttons
[ ] Implement dirty indicator
[ ] Add tab drag-and-drop
[ ] Implement split view (horizontal/vertical)
[ ] Add tab overflow dropdown
[ ] Implement preview mode
[ ] Add pin tabs support

### Breadcrumbs
[ ] Create Breadcrumbs component
[ ] Implement BreadcrumbItem model
[ ] Add path segments
[ ] Implement dropdowns
[ ] Add symbol breadcrumb
[ ] Add click navigation
[ ] Apply theme styling

### Settings & Preferences
[ ] Create SettingsEditor (app/components/settings_editor.py)
[ ] Implement settings schema
[ ] Add search/filter
[ ] Implement grouped categories
[ ] Add modified indicator
[ ] Implement reset to default
[ ] Add JSON view toggle
[ ] Create SettingsUIGenerator

### Keyboard Shortcuts
[ ] Create ShortcutEditor (app/components/shortcut_editor.py)
[ ] Implement ShortcutBinding model
[ ] Add search by command/key
[ ] Implement shortcut recording
[ ] Add conflict detection
[ ] Show when clause
[ ] Implement reset to default
[ ] Add JSON keybindings view

### Theme Picker
[ ] Create ThemePicker dialog
[ ] Add theme list
[ ] Implement live preview
[ ] Add category filtering (dark/light)
[ ] Show recently used
[ ] Add install more themes
[ ] Apply theme on selection

---

## Phase 9: New Cross-Cutting Concerns - [PLANNED]

**Prerequisites:** Phase 1 (Core Infrastructure)

### Async Task Queue
[ ] Implement TaskQueue (app/core/tasks.py)
[ ] Create Task model
[ ] Add asyncio integration with Qt
[ ] Implement concurrent execution
[ ] Add progress tracking
[ ] Implement task cancellation
[ ] Add task signals
[ ] Create task status UI

### Internationalization
[ ] Implement I18n class (app/core/i18n.py)
[ ] Add translation loading
[ ] Create tr() helper
[ ] Add locale switching
[ ] Create translation workflow scripts
[ ] Add translation files (en.ts, es.ts)
[ ] Document translation process
[ ] Integrate with UI components

### Undo/Redo System
[ ] Implement UndoManager (app/core/undo.py)
[ ] Create Command model
[ ] Add execute/undo support
[ ] Implement undo/redo stacks
[ ] Add stack changed signals
[ ] Create UndoableState
[ ] Integrate with keyboard shortcuts (Ctrl+Z, Ctrl+Y)
[ ] Add undo history UI

### Performance Monitoring
[ ] Implement PerformanceMonitor (app/core/performance.py)
[ ] Create PerformanceMetric model
[ ] Add measure context manager
[ ] Implement metric recording
[ ] Add slow operation logging
[ ] Create metrics query API
[ ] Add performance dashboard (optional)
[ ] Integrate with MCP for testing

### Plugin System
[ ] Implement PluginManager (app/core/plugins.py)
[ ] Create Plugin protocol
[ ] Define PluginMetadata model
[ ] Add plugin discovery
[ ] Implement activate/deactivate
[ ] Add plugin manifest format
[ ] Create plugin directory structure
[ ] Document plugin development

### Drag and Drop
[ ] Implement DragDropManager (app/core/dnd.py)
[ ] Create DragData model
[ ] Add handler registration
[ ] Implement start_drag
[ ] Create DroppableMixin
[ ] Add tab drag-and-drop
[ ] Implement file drag-and-drop
[ ] Add panel rearrangement

### Accessibility
[ ] Create A11y utilities (app/core/accessibility.py)
[ ] Add accessible name/description helpers
[ ] Implement screen reader announcements
[ ] Create AccessibleWidget base
[ ] Add focus handling
[ ] Implement keyboard navigation
[ ] Test with screen readers
[ ] Document a11y patterns

---

## Phase 10: Composite & Utility Components - [PLANNED]

**Prerequisites:** Phase 3 (Input), Phase 5 (Feedback Components)

### Composite Components
[ ] Create SearchInput with debounce
[ ] Implement ActionBar
[ ] Add action buttons and separators
[ ] Create WelcomePage
[ ] Add recent files/workspaces
[ ] Create Walkthrough component
[ ] Implement interactive tutorials
[ ] Add EmptyState component

### Context Menus
[ ] Create ContextMenuBuilder
[ ] Add item/separator/submenu support
[ ] Create StandardMenus class
[ ] Implement editor context menu
[ ] Create file tree context menu
[ ] Add tab context menu
[ ] Apply theme styling
[ ] Add keyboard shortcuts display

### Utility Helpers
[ ] Create ShortcutLabel component
[ ] Implement progress indicators
[ ] Add animation utilities
[ ] Create responsive layout helpers
[ ] Add focus management utilities
[ ] Implement viewport observers
[ ] Create debounce/throttle utilities
[ ] Add color manipulation helpers

---

## Phase 11: Testing Infrastructure - [PLANNED]

**Prerequisites:** Phase 1 (Core Infrastructure), Phase 2 (Core UI Components)

### Unit Testing
[ ] Set up pytest configuration
[ ] Create conftest.py with fixtures
[ ] Add QApplication fixture
[ ] Create mock services fixtures
[ ] Implement EventBusRecorder
[ ] Add viewmodel test helpers
[ ] Write tests for core infrastructure
[ ] Write tests for components

### Integration Testing
[ ] Set up pytest-qt
[ ] Create component harness
[ ] Add integration test fixtures
[ ] Write panel integration tests
[ ] Test component interactions
[ ] Test state management
[ ] Test event bus communication
[ ] Add screenshot capture

### E2E Testing via MCP
[ ] Create MCP server (mcp/server.py)
[ ] Implement app control tools
[ ] Add screenshot tool
[ ] Implement inspect tool
[ ] Add interact tool
[ ] Create test scenarios
[ ] Add assertion helpers
[ ] Document MCP testing workflow

### Test Helpers
[ ] Create ComponentHarness
[ ] Implement AppHarness
[ ] Add visual regression helpers
[ ] Create test data builders
[ ] Add assertion helpers
[ ] Implement test utilities
[ ] Document testing patterns
[ ] Add CI/CD integration

---

## Phase 12: Documentation & Developer Experience - [PLANNED]

**Prerequisites:** All core phases (1-8)

### Core Documentation
[ ] Create CLAUDE.md with LLM instructions
[ ] Write AGENTS.md for architecture
[ ] Document component usage patterns
[ ] Create API reference docs
[ ] Write migration guide from colonial-gui
[ ] Add troubleshooting guide
[ ] Document theming system
[ ] Create contribution guidelines

### Code Generation & Tooling
[ ] Create panel scaffold generator script
[ ] Add service scaffold generator
[ ] Implement viewmodel generator
[ ] Add test generator script
[ ] Create icon search tool
[ ] Implement theme preview tool
[ ] Add resource compilation script (gen-resources.py)
[ ] Create dev launcher with hot reload

### Skills & Subagents
[ ] Implement /new-panel skill
[ ] Create /new-service skill
[ ] Add /new-event skill
[ ] Implement /add-shortcut skill
[ ] Create /theme skill
[ ] Add /test skill
[ ] Implement /screenshot skill
[ ] Create /inspect skill
[ ] Add /commit skill
[ ] Implement /review-pr skill

### Subagent Development
[ ] Create qt-widget-builder agent
[ ] Implement mvvm-generator agent
[ ] Add panel-scaffolder agent
[ ] Create event-designer agent
[ ] Implement service-generator agent
[ ] Add theme-customizer agent
[ ] Create test-generator agent
[ ] Implement mcp-tool-builder agent

---

## Phase 13: Resources & Assets - [PLANNED]

**Prerequisites:** Phase 2 (Icon System), Phase 9 (Internationalization)

### Font & Icons
[ ] Add Font Awesome fonts to resources/fonts/
[ ] Create icons.yml metadata
[ ] Generate resources.qrc
[ ] Compile resources to resources_rc.py
[ ] Document icon usage
[ ] Add icon search documentation

### Translations
[ ] Create translation template files
[ ] Add English translations (en.ts)
[ ] Add Spanish translations (es.ts)
[ ] Document translation workflow
[ ] Compile translations (.qm files)

### Default Configurations
[ ] Create default settings.json
[ ] Add default keybindings.json
[ ] Create theme definitions
[ ] Add sample plugins
[ ] Document configuration format

---

## Phase 14: Polish & Optimization - [PLANNED]

**Prerequisites:** Phase 1-8 (all core functionality implemented)

### Performance
[ ] Add virtual scrolling to large lists
[ ] Implement lazy loading
[ ] Add debouncing to search
[ ] Optimize theme switching
[ ] Add caching where appropriate
[ ] Profile and optimize hot paths
[ ] Minimize startup time
[ ] Reduce memory footprint

### UX Polish
[ ] Add loading states
[ ] Implement error boundaries
[ ] Add empty states
[ ] Smooth animations
[ ] Hover states
[ ] Focus indicators
[ ] Keyboard shortcuts hints
[ ] Consistent spacing

### Code Quality
[ ] Add type hints everywhere
[ ] Write comprehensive docstrings
[ ] Add usage examples
[ ] Format with black
[ ] Lint with ruff
[ ] Type check with mypy
[ ] Add pre-commit hooks
[ ] Document code patterns

---

## Phase 15: Example Applications - [PLANNED]

**Prerequisites:** Phase 1-8 (core features), Phase 14 (Polish)

### Minimal Example
[ ] Create minimal example app
[ ] Show basic window setup
[ ] Demonstrate theme usage
[ ] Show state management
[ ] Document getting started

### File Viewer Example
[ ] Create file viewer app
[ ] Show file explorer integration
[ ] Demonstrate content rendering
[ ] Add search functionality
[ ] Document patterns used

### IDE-Style Example
[ ] Create full IDE example
[ ] Show all panels
[ ] Demonstrate editor integration
[ ] Add terminal integration
[ ] Show source control
[ ] Document architecture

---

## Phase 16: Deployment & Distribution - [PLANNED]

**Prerequisites:** Phase 12 (Documentation), Phase 15 (Examples)

### Packaging
[ ] Configure pyproject.toml
[ ] Add package metadata
[ ] Create setup scripts
[ ] Add entry points
[ ] Configure dependencies
[ ] Test installation
[ ] Create release workflow

### Documentation Site
[ ] Set up MkDocs or similar
[ ] Create getting started guide
[ ] Add API reference
[ ] Write tutorials
[ ] Add examples gallery
[ ] Create search functionality
[ ] Deploy documentation

### Release Management
[ ] Create versioning strategy
[ ] Set up changelog
[ ] Create release notes template
[ ] Add GitHub releases
[ ] Configure CI/CD
[ ] Add version bumping
[ ] Document release process
