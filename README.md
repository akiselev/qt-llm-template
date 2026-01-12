# qt-llm-template

## PySide6 LLM Template Repository

This directory contains documentation for creating a PySide6 Qt GUI template repository optimized for LLM coding agents (Claude, GPT-4, etc.).

## Goals

1. **Fast Scaffolding**: Enable LLM agents to quickly create new PySide6 desktop apps
2. **Clean Architecture**: Provide well-defined patterns that LLMs can follow consistently
3. **LLM-Friendly APIs**: Design interfaces that are easy for LLMs to understand and use correctly
4. **Testing Support**: Built-in testing infrastructure including MCP-based E2E testing
5. **VSCode-Style UX**: Modern IDE-like interface patterns out of the box

## Documentation Index

| Document | Description |
|----------|-------------|
| [docs/existing-concerns.md](docs/existing-concerns.md) | Cross-cutting concerns from colonial-gui to redesign |
| [docs/new-concerns.md](docs/new-concerns.md) | New cross-cutting concerns to implement |
| [docs/architecture.md](docs/architecture.md) | Proposed template architecture |
| [docs/llm-interface.md](docs/llm-interface.md) | API design for LLM coding agents |
| [docs/claude-agents.md](docs/claude-agents.md) | Claude subagents and skills for the template |
| [docs/questions.md](docs/questions.md) | Clarifying questions (answer inline) |

## Key Principles

### 1. Explicit Over Implicit
LLMs work better with explicit, well-documented patterns than implicit conventions they need to infer.

### 2. Declarative Configuration
Use declarative config (Pydantic models, dataclasses) over imperative setup code.

### 3. Single Source of Truth
One place for each concern - no scattered configuration.

### 4. Progressive Disclosure
Simple things should be simple; complex things should be possible.

### 5. Testability First
Every component should be testable in isolation.

## Template Structure (Proposed)

```
pyside6-llm-template/
├── app/
│   ├── __init__.py
│   ├── main.py                    # Entry point
│   ├── main_window.py             # Main window
│   ├── config.py                  # App configuration (Pydantic)
│   ├── theme.py                   # Theming system
│   ├── core/
│   │   ├── di.py                  # Dependency injection
│   │   ├── events.py              # Event bus + event types
│   │   ├── state.py               # State management
│   │   └── shortcuts.py           # Keyboard shortcuts
│   ├── components/                # Reusable UI components
│   │   ├── base.py               # Base component classes
│   │   ├── icons.py              # Icon system
│   │   ├── palette.py            # Command palette
│   │   └── toast.py              # Notifications
│   ├── panels/                    # Panel system
│   │   ├── registry.py           # Panel registry
│   │   └── base.py               # Base panel
│   ├── services/                  # Service layer
│   │   ├── protocols.py          # Service protocols
│   │   └── testing.py            # Mock services
│   └── viewmodels/               # MVVM viewmodels
│       └── base.py               # Base viewmodel
├── tests/
│   ├── conftest.py               # Shared fixtures
│   ├── unit/                     # Unit tests
│   └── e2e/                      # E2E tests
├── mcp/                          # MCP server for testing
│   ├── server.py
│   └── tools/
├── resources/
│   └── fonts/
├── scripts/
│   └── claude-setup.sh           # Environment setup
├── CLAUDE.md                     # Instructions for Claude
├── AGENTS.md                     # Architecture documentation
├── pyproject.toml
└── app.py                        # UV shebang entry
```
