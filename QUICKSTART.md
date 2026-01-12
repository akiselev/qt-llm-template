# Quick Start Guide

## Installation

1. Install dependencies:
```bash
# Using pip
pip install -e .

# Or using uv (recommended)
uv pip install -e .
```

## Running the Application

```bash
# Method 1: Direct Python
python app.py

# Method 2: Using UV
uv run app.py

# Method 3: Using module entry point
python -m app.main
```

## Project Structure

```
qt-llm-template/
├── app/
│   ├── __init__.py          # Package initialization
│   ├── main.py              # Application entry point
│   ├── main_window.py       # Main window class
│   ├── config.py            # Application configuration
│   ├── core/                # Core infrastructure
│   │   ├── container.py     # Dependency injection
│   │   ├── events.py        # Event bus (pub/sub)
│   │   └── state.py         # State management
│   └── theme/               # Theming system
│       ├── base.py          # Theme models
│       ├── manager.py       # Theme manager
│       ├── dark.py          # Dark theme
│       └── light.py         # Light theme
├── app.py                   # UV shebang entry
├── pyproject.toml           # Project configuration
└── README.md                # Documentation
```

## Features Implemented

- ✅ **Dependency Injection**: Type-safe DI container for service management
- ✅ **Event Bus**: Publish/subscribe event system with type safety
- ✅ **State Management**: Observable state slices backed by Pydantic models
- ✅ **Theme System**: VSCode-style dark and light themes
- ✅ **Main Window**: Basic application window with theme support

## Next Steps

1. Add panels (sidebar, activity bar)
2. Add components (command palette, icons, toasts)
3. Add keyboard shortcuts
4. Add more themes
5. Add testing infrastructure
6. Add MCP server for E2E testing

## Development

To run in development mode with auto-reload:
```bash
# Coming soon
python dev.py
```

## Testing

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=app tests/
```
