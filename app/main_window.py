"""Main application window."""

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QLabel,
    QMainWindow,
    QVBoxLayout,
    QHBoxLayout,
    QWidget,
    QSplitter,
)

from app.components import ActivityBar, ActivityBarItem, Sidebar, BottomPanel
from app.components.command_palette import Command, CommandPalette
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

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        content_layout = QHBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        self.activity_bar = ActivityBar(self.event_bus, self.theme_manager)
        content_layout.addWidget(self.activity_bar)

        self.sidebar = Sidebar(
            self.event_bus, self.state_manager, self.theme_manager
        )
        content_layout.addWidget(self.sidebar)

        content_splitter = QSplitter(Qt.Orientation.Vertical)
        # Minimal visual separator (VSCode aesthetic)
        content_splitter.setHandleWidth(1)

        editor_area = self._create_placeholder("Editor Area")
        content_splitter.addWidget(editor_area)

        self.bottom_panel = BottomPanel(self.state_manager, self.theme_manager)
        content_splitter.addWidget(self.bottom_panel)

        content_layout.addWidget(content_splitter, 1)

        main_layout.addLayout(content_layout)

        self._register_panels()

        # Command Palette
        self.command_palette = CommandPalette(
            self.event_bus, self.theme_manager, parent=self
        )
        self._register_default_commands()

        # Keyboard shortcuts
        shortcut = QShortcut(QKeySequence("Ctrl+Shift+P"), self)
        shortcut.activated.connect(lambda: self.command_palette.open(">"))

    def _create_placeholder(self, text: str) -> QLabel:
        """Create a themed placeholder label.

        Args:
            text: Text to display

        Returns:
            QLabel with themed styling
        """
        label = QLabel(text)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if self.theme_manager.current:
            c = self.theme_manager.current.colors
            label.setStyleSheet(
                f"background-color: {c.background}; color: {c.foreground_secondary};"
            )
        return label

    def _register_panels(self) -> None:
        """Register placeholder panels and tabs."""
        explorer_panel = self._create_placeholder("Explorer Panel")
        self.sidebar.register_panel("files", explorer_panel, "Explorer")

        search_panel = self._create_placeholder("Search Panel")
        self.sidebar.register_panel("search", search_panel, "Search")

        terminal_tab = self._create_placeholder("Terminal")
        self.bottom_panel.add_tab("terminal", "Terminal", terminal_tab, icon="terminal")

        output_tab = self._create_placeholder("Output")
        self.bottom_panel.add_tab("output", "Output", output_tab, icon="output")

        problems_tab = self._create_placeholder("Problems")
        self.bottom_panel.add_tab("problems", "Problems", problems_tab, icon="problems")

        self.activity_bar.add_item(ActivityBarItem("files", "folder", "Explorer"))
        self.activity_bar.add_item(ActivityBarItem("search", "search", "Search"))

        self.activity_bar.set_selected("files")
        self.sidebar.show_panel("files")

    def _register_default_commands(self) -> None:
        """Register built-in commands in the command palette."""
        self.command_palette.register_command(
            Command(
                id="workbench.action.toggleTheme",
                title="Toggle Dark/Light Theme",
                category="Preferences",
                callback=self._toggle_theme,
            )
        )
        self.command_palette.register_command(
            Command(
                id="workbench.action.toggleSidebar",
                title="Toggle Sidebar Visibility",
                category="View",
                callback=lambda: self.sidebar.setVisible(not self.sidebar.isVisible()),
            )
        )
        self.command_palette.register_command(
            Command(
                id="workbench.action.toggleBottomPanel",
                title="Toggle Bottom Panel",
                category="View",
                callback=lambda: self.bottom_panel.setVisible(
                    not self.bottom_panel.isVisible()
                ),
            )
        )
        self.command_palette.register_command(
            Command(
                id="workbench.action.showCommands",
                title="Show All Commands",
                category="View",
                shortcut="Ctrl+Shift+P",
                callback=lambda: self.command_palette.open(">"),
            )
        )

    def _toggle_theme(self) -> None:
        """Toggle between dark and light themes."""
        current = self.theme_manager.current
        if current and current.name == "dark":
            self.theme_manager.set_theme("light")
        else:
            self.theme_manager.set_theme("dark")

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
