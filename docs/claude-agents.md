# Claude Subagents and Skills for the Template

This document describes Claude subagents and skills that should be included in the template repository to enhance LLM-assisted development.

## Recommended Subagents

### 1. `qt-widget-builder` Agent

**Purpose**: Generate PySide6 widget code from natural language descriptions.

**Capabilities**:
- Generate widget classes with proper Qt inheritance
- Create layouts (QVBoxLayout, QHBoxLayout, QGridLayout, QFormLayout)
- Add proper signal/slot connections
- Apply theme-aware styling
- Generate corresponding viewmodel if needed

**Example Usage**:
```
User: Create a settings panel with a theme dropdown, font size slider, and save button

Agent generates:
- SettingsPanel widget class
- SettingsPanelViewModel
- Proper bindings between them
- Theme-aware styling
```

**AGENTS.md Entry**:
```markdown
## qt-widget-builder

Generates PySide6 widget code from descriptions. Use when:
- Creating new panels or dialogs
- Building forms or settings screens
- Creating custom composite widgets

Provide:
- Widget description and purpose
- Required inputs/outputs
- Parent widget context (if any)
```

### 2. `mvvm-generator` Agent

**Purpose**: Generate viewmodel classes following the template's MVVM pattern.

**Capabilities**:
- Create viewmodel with observable properties
- Generate computed properties
- Set up event publishing
- Create corresponding test file

**Example Usage**:
```
User: Create a viewmodel for a todo list with items, selected item, and filter

Agent generates:
- TodoViewModel with observable properties
- Filter logic as computed property
- Events for item changes
- Unit tests
```

**AGENTS.md Entry**:
```markdown
## mvvm-generator

Creates MVVM viewmodel classes. Use when:
- Adding new features that need state management
- Creating data-bound UI components
- Separating business logic from widgets

Provide:
- Entity name and properties
- Business logic requirements
- Events to publish
```

### 3. `panel-scaffolder` Agent

**Purpose**: Scaffold complete panel implementations.

**Capabilities**:
- Generate panel class with decorator
- Create associated viewmodel
- Register in panel registry
- Add keyboard shortcut
- Create test files

**Example Usage**:
```
User: Create a "Recent Files" panel showing recently opened documents

Agent generates:
- RecentFilesPanel class
- RecentFilesViewModel
- Panel registration
- Shortcut registration
- Unit and integration tests
```

**AGENTS.md Entry**:
```markdown
## panel-scaffolder

Scaffolds complete panel implementations. Use when:
- Adding new sidebar panels
- Creating feature panels
- Building tool windows

Provide:
- Panel purpose and features
- Icon preference
- Keyboard shortcut
```

### 4. `event-designer` Agent

**Purpose**: Design and implement event-driven communication.

**Capabilities**:
- Define event dataclasses
- Identify publishers and subscribers
- Generate subscription code
- Create event flow documentation

**Example Usage**:
```
User: I need an event for when user preferences change

Agent generates:
- PreferencesUpdated event class
- Publisher code in PreferencesService
- Subscriber examples
- Event flow diagram
```

**AGENTS.md Entry**:
```markdown
## event-designer

Designs event-driven communication patterns. Use when:
- Adding cross-component communication
- Decoupling modules
- Implementing observer patterns

Provide:
- What triggers the event
- Who needs to react
- Data to include in event
```

### 5. `service-generator` Agent

**Purpose**: Generate service layer components.

**Capabilities**:
- Create Protocol interface
- Implement concrete service
- Create mock for testing
- Register in container
- Generate tests

**Example Usage**:
```
User: Create a service for managing user preferences

Agent generates:
- PreferenceService protocol
- LocalPreferenceService implementation
- MockPreferenceService for tests
- Container registration
- Unit tests
```

**AGENTS.md Entry**:
```markdown
## service-generator

Generates service layer components. Use when:
- Adding data access layer
- Creating business logic services
- Implementing external integrations

Provide:
- Service purpose
- Required methods
- Dependencies
```

### 6. `theme-customizer` Agent

**Purpose**: Create and modify themes.

**Capabilities**:
- Generate Theme definitions
- Create color palettes
- Generate QSS from theme
- Preview theme changes

**Example Usage**:
```
User: Create a "Solarized Dark" theme

Agent generates:
- SolarizedDarkTheme with proper colors
- Registers theme in ThemeManager
- Updates theme selection UI
```

**AGENTS.md Entry**:
```markdown
## theme-customizer

Creates and modifies application themes. Use when:
- Adding new color schemes
- Customizing existing themes
- Fixing theme-related styling issues

Provide:
- Theme name
- Color preferences (or "based on X theme")
- Specific components to style differently
```

### 7. `test-generator` Agent

**Purpose**: Generate comprehensive tests.

**Capabilities**:
- Unit tests for viewmodels
- Integration tests for widgets
- E2E test scenarios
- Mock creation

**Example Usage**:
```
User: Generate tests for the FileTreeViewModel

Agent generates:
- Unit tests for all viewmodel methods
- Integration tests with panel
- E2E test for file selection
```

**AGENTS.md Entry**:
```markdown
## test-generator

Generates test suites. Use when:
- Adding tests for new features
- Improving test coverage
- Creating regression tests

Provide:
- Class/module to test
- Specific scenarios to cover
- Edge cases to handle
```

### 8. `mcp-tool-builder` Agent

**Purpose**: Create MCP tools for testing automation.

**Capabilities**:
- Define MCP tool schema
- Implement tool handler
- Create usage documentation
- Add to MCP server

**Example Usage**:
```
User: Create an MCP tool to test drag-and-drop

Agent generates:
- drag_drop MCP tool
- Tool handler implementation
- Usage examples
```

**AGENTS.md Entry**:
```markdown
## mcp-tool-builder

Creates MCP testing tools. Use when:
- Adding E2E test capabilities
- Automating UI interactions
- Extending test framework

Provide:
- Tool purpose
- Required inputs/outputs
- Test scenarios it should support
```

---

## Recommended Skills (Slash Commands)

### 1. `/new-panel` Skill

**Purpose**: Interactively scaffold a new panel.

**Flow**:
1. Ask for panel name and purpose
2. Ask for icon preference
3. Ask for keyboard shortcut
4. Generate all files
5. Update registrations

**Implementation**:
```markdown
# /new-panel Skill

When user runs `/new-panel`:

1. Ask: "What should the panel be called? (e.g., 'Recent Files', 'Git History')"
2. Ask: "What will this panel display/do?"
3. Ask: "Preferred icon? (see docs/icons.md for list, or describe and I'll find one)"
4. Ask: "Keyboard shortcut? (e.g., Ctrl+Shift+R)"

Then generate:
- app/panels/{snake_case_name}_panel.py
- app/viewmodels/{snake_case_name}_viewmodel.py
- tests/unit/test_{snake_case_name}_viewmodel.py
- tests/integration/test_{snake_case_name}_panel.py

Update:
- app/panels/__init__.py (exports)
- app/core/container.py (registration)
```

### 2. `/new-service` Skill

**Purpose**: Scaffold a new service with protocol and implementation.

**Flow**:
1. Ask for service name
2. Ask for required methods
3. Generate protocol, impl, mock, tests

**Implementation**:
```markdown
# /new-service Skill

When user runs `/new-service`:

1. Ask: "What service do you need? (e.g., 'FileWatcher', 'CloudSync')"
2. Ask: "What operations should it support?"
3. Ask: "Any external dependencies? (files, network, etc.)"

Then generate:
- Add protocol to app/services/protocols.py
- Create app/services/{name}_service.py
- Add mock to app/services/testing.py
- Add registration to app/core/container.py
- Create tests/unit/test_{name}_service.py
```

### 3. `/new-event` Skill

**Purpose**: Add a new event type with proper documentation.

**Implementation**:
```markdown
# /new-event Skill

When user runs `/new-event`:

1. Ask: "What event? (e.g., 'DocumentSaved', 'UserLoggedIn')"
2. Ask: "What data should it carry?"
3. Ask: "Who publishes it? Who subscribes?"

Then:
- Add event class to app/core/events.py
- Add publisher code example
- Add subscriber code example
- Update events documentation
```

### 4. `/add-shortcut` Skill

**Purpose**: Add a new keyboard shortcut.

**Implementation**:
```markdown
# /add-shortcut Skill

When user runs `/add-shortcut`:

1. Ask: "What action? (e.g., 'Toggle Dark Mode')"
2. Ask: "What shortcut? (e.g., Ctrl+Shift+D)"
3. Ask: "What should it do?"

Then:
- Add registration to main_window.py _setup_shortcuts()
- Implement callback if needed
- Update shortcuts documentation
```

### 5. `/theme` Skill

**Purpose**: Create or modify themes.

**Implementation**:
```markdown
# /theme Skill

When user runs `/theme`:

1. Ask: "Create new theme or modify existing?"
2. If new: "Theme name? Base it on which theme?"
3. If modify: "Which theme? What changes?"

Then:
- Generate/update theme definition
- Register in ThemeManager
- Show preview (if MCP available)
```

### 6. `/test` Skill

**Purpose**: Generate tests for a specific component.

**Implementation**:
```markdown
# /test Skill

When user runs `/test [target]`:

1. Identify target (viewmodel, panel, service)
2. Analyze existing code
3. Generate appropriate tests:
   - Unit tests for logic
   - Integration tests for UI
   - E2E tests for workflows

Example: `/test FileTreeViewModel` generates comprehensive test suite
```

### 7. `/screenshot` Skill

**Purpose**: Take and analyze app screenshots via MCP.

**Implementation**:
```markdown
# /screenshot Skill

When user runs `/screenshot`:

1. Ensure MCP server is running
2. Launch app if not running
3. Take screenshot
4. Display and analyze

Options:
- `/screenshot full` - Full window
- `/screenshot panel files` - Specific panel
- `/screenshot compare baseline.png` - Visual diff
```

### 8. `/inspect` Skill

**Purpose**: Inspect widget tree and state via MCP.

**Implementation**:
```markdown
# /inspect Skill

When user runs `/inspect [selector]`:

1. Ensure MCP server is running
2. Query widget tree
3. Display hierarchy and properties

Examples:
- `/inspect` - Full tree
- `/inspect [test-id=file-tree]` - Specific widget
- `/inspect .QPushButton` - All buttons
```

### 9. `/commit` Skill

**Purpose**: Smart commits with conventional commit messages.

**Implementation**:
```markdown
# /commit Skill

When user runs `/commit`:

1. Run `git status` and `git diff`
2. Analyze changes
3. Generate conventional commit message
4. Ask for confirmation
5. Commit (and optionally push)

Commit types:
- feat: New feature
- fix: Bug fix
- refactor: Code restructuring
- test: Adding tests
- docs: Documentation
- style: Formatting
- chore: Maintenance
```

### 10. `/review-pr` Skill

**Purpose**: Review pull request changes.

**Implementation**:
```markdown
# /review-pr Skill

When user runs `/review-pr [number]`:

1. Fetch PR details from GitHub
2. Analyze changed files
3. Check for:
   - Code style consistency
   - Missing tests
   - Potential bugs
   - Architecture concerns
4. Generate review comments
```

---

## CLAUDE.md Template Section

Add this to the template's CLAUDE.md:

```markdown
# Claude Code Instructions

## Available Skills (Slash Commands)

| Command | Description |
|---------|-------------|
| `/new-panel` | Scaffold a new sidebar panel |
| `/new-service` | Create a service with protocol and tests |
| `/new-event` | Add a new event type |
| `/add-shortcut` | Register a keyboard shortcut |
| `/theme` | Create or modify themes |
| `/test` | Generate tests for a component |
| `/screenshot` | Take app screenshot via MCP |
| `/inspect` | Inspect widget tree via MCP |
| `/commit` | Create conventional commit |
| `/review-pr` | Review pull request |

## Available Subagents

Use the Task tool with these agent types:

- `qt-widget-builder`: Generate widget code from descriptions
- `mvvm-generator`: Create viewmodels with observable properties
- `panel-scaffolder`: Scaffold complete panel implementations
- `event-designer`: Design event-driven patterns
- `service-generator`: Generate service layer components
- `theme-customizer`: Create and modify themes
- `test-generator`: Generate comprehensive tests
- `mcp-tool-builder`: Create MCP testing tools

## Quick Reference

### Adding a New Feature

1. Use `/new-panel` or `/new-service` to scaffold
2. Implement business logic in viewmodel
3. Use `/test` to generate tests
4. Use `/commit` to commit changes

### Debugging UI Issues

1. Use `/screenshot` to see current state
2. Use `/inspect` to examine widget tree
3. Check event flow with event-designer agent

### Common Patterns

See `docs/template/llm-interface.md` for:
- Adding panels
- Creating services
- Event subscription
- State management
- Theme customization
```

---

## Implementation Priority

| Priority | Agent/Skill | Effort | Impact |
|----------|-------------|--------|--------|
| 1 | `/new-panel` | Medium | High |
| 2 | `/test` | Medium | High |
| 3 | `mvvm-generator` | Medium | High |
| 4 | `/commit` | Low | Medium |
| 5 | `/screenshot` | Low | Medium |
| 6 | `qt-widget-builder` | High | High |
| 7 | `/new-service` | Low | Medium |
| 8 | `service-generator` | Medium | Medium |
| 9 | `/inspect` | Low | Medium |
| 10 | `theme-customizer` | Medium | Low |
