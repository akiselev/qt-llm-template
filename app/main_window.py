"""Main application window."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QMainWindow, QVBoxLayout, QWidget

from app.config import WindowState
from app.core.container import Container
from app.core.events import EventBus
from app.core.state import StateManager
from app.theme.manager import ThemeManager


class MainWindow(QMainWindow):
    """Main application window.

    This is the top-level window that hosts all UI components.
    """

    def __init__(self, container: Container):
        super().__init__()
        self.container = container

        # Get services from DI container
        self.event_bus: EventBus = container.get(EventBus)
        self.state_manager: StateManager = container.get(StateManager)
        self.theme_manager: ThemeManager = container.get(ThemeManager)

        # Create window state slice
        self.window_state = self.state_manager.create_slice(
            "window", WindowState, WindowState()
        )

        # Setup UI
        self._setup_ui()
        self._apply_theme()
        self._restore_state()

        # Connect to theme changes
        self.theme_manager.theme_changed.connect(self._on_theme_changed)

    def _setup_ui(self) -> None:
        """Setup the main UI layout."""
        self.setWindowTitle("Qt LLM Template")

        # Create central widget with a simple layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(20, 20, 20, 20)

        # Add a welcome label
        welcome_label = QLabel(
            "<h1>Qt LLM Template</h1>"
            "<p>PySide6 template optimized for LLM coding agents</p>"
            "<p>Theme system, event bus, and state management are ready!</p>"
        )
        welcome_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(welcome_label)

    def _apply_theme(self) -> None:
        """Apply the current theme."""
        qss = self.theme_manager.get_qss()
        if qss:
            self.setStyleSheet(qss)

    def _on_theme_changed(self, theme) -> None:
        """Handle theme changes."""
        self._apply_theme()

    def _restore_state(self) -> None:
        """Restore window state from saved configuration."""
        state = self.window_state.state

        # Set window geometry
        self.setGeometry(state.x, state.y, state.width, state.height)

        # Restore maximized state
        if state.maximized:
            self.showMaximized()

    def _save_state(self) -> None:
        """Save current window state."""
        # Get current geometry
        geometry = self.geometry()

        # Update state
        self.window_state.update(
            x=geometry.x(),
            y=geometry.y(),
            width=geometry.width(),
            height=geometry.height(),
            maximized=self.isMaximized(),
        )

    def closeEvent(self, event) -> None:
        """Handle window close event.

        Args:
            event: Close event
        """
        self._save_state()
        super().closeEvent(event)
