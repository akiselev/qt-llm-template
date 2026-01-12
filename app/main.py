"""Application entry point."""

import sys
import logging

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from app.core.container import create_container
from app.main_window import MainWindow
from app.theme import dark_theme, light_theme
from app.theme.manager import ThemeManager

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


def main() -> int:
    """Application entry point.

    Returns:
        Exit code
    """
    logger.info("Starting Qt LLM Template application")

    # Create Qt application
    app = QApplication(sys.argv)
    app.setApplicationName("Qt LLM Template")
    app.setOrganizationName("Qt LLM")

    # Enable high DPI support
    app.setAttribute(Qt.ApplicationAttribute.AA_EnableHighDpiScaling, True)
    app.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)

    # Create DI container
    logger.info("Creating dependency injection container")
    container = create_container()

    # Register theme manager and themes
    theme_manager = ThemeManager()
    theme_manager.register(dark_theme)
    theme_manager.register(light_theme)
    theme_manager.set_theme("dark")
    container.register(ThemeManager, theme_manager)

    # Create and show main window
    logger.info("Creating main window")
    window = MainWindow(container)
    window.show()

    logger.info("Entering event loop")
    # Run event loop
    exit_code = app.exec()

    logger.info(f"Application exiting with code {exit_code}")
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
