"""Pytest configuration and fixtures for qt-llm-template tests."""

import pytest
from PySide6.QtWidgets import QApplication

from app.core.container import Container
from app.core.events import EventBus
from app.core.state import StateManager
from app.theme import dark_theme, light_theme
from app.theme.manager import ThemeManager


@pytest.fixture(scope="session")
def qapp(qapp_args):
    """QApplication fixture (session-scoped for performance).

    Uses pytest-qt's qapp_args fixture to pass arguments.
    Session scope prevents repeated QApplication creation overhead.

    Returns:
        QApplication instance
    """
    app = QApplication.instance()
    if app is None:
        app = QApplication(qapp_args)
    return app


@pytest.fixture
def container():
    """Container fixture with Phase 1 services (function-scoped for isolation).

    Creates a fresh Container with all Phase 1 core services registered.
    Function scope ensures test isolation for stateful services.

    Returns:
        Configured Container instance
    """
    cont = Container()

    event_bus = EventBus()
    state_manager = StateManager()
    theme_manager = ThemeManager()
    theme_manager.register(dark_theme)
    theme_manager.register(light_theme)
    theme_manager.set_theme("dark")

    cont.register(EventBus, event_bus, singleton=True)
    cont.register(StateManager, state_manager, singleton=True)
    cont.register(ThemeManager, theme_manager, singleton=True)

    return cont


@pytest.fixture
def event_bus(container):
    """EventBus fixture from container (function-scoped).

    Args:
        container: Container fixture

    Returns:
        EventBus instance
    """
    return container.get(EventBus)


@pytest.fixture
def state_manager(container):
    """StateManager fixture from container (function-scoped).

    Args:
        container: Container fixture

    Returns:
        StateManager instance
    """
    return container.get(StateManager)


@pytest.fixture
def theme_manager(container):
    """ThemeManager fixture from container (function-scoped).

    Args:
        container: Container fixture

    Returns:
        ThemeManager instance
    """
    return container.get(ThemeManager)
