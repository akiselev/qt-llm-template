"""Sidebar component with resizable panels."""

from typing import Dict

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QStackedWidget,
    QLabel,
    QFrame,
)

from app.config import SidebarState
from app.core.events import EventBus, ActivityBarItemClicked
from app.core.state import StateManager, clamp_state_value
from app.theme.manager import ThemeManager


class Sidebar(QWidget):
    """Sidebar with panel management.

    Usage:
        sidebar = Sidebar(event_bus, state_manager, theme_manager)
        sidebar.register_panel("files", explorer_widget, "Explorer")
        sidebar.show_panel("files")
    """

    def __init__(
        self,
        event_bus: EventBus,
        state_manager: StateManager,
        theme_manager: ThemeManager,
        parent=None,
    ):
        """Initialize sidebar.

        Args:
            event_bus: Event bus for subscribing to events
            state_manager: State manager for persistence
            theme_manager: Theme manager for styling
            parent: Parent widget
        """
        super().__init__(parent)
        self.event_bus = event_bus
        self.state_manager = state_manager
        self.theme_manager = theme_manager

        self.sidebar_state = self.state_manager.create_slice(
            "sidebar", SidebarState, SidebarState()
        )

        self._panels: Dict[str, QWidget] = {}
        self._panel_titles: Dict[str, str] = {}

        self._setup_ui()
        self._apply_theme()
        self._restore_state()

        # ScopedEventBus auto-cleans on widget destruction, prevents memory leaks
        scoped = self.event_bus.scoped(self)
        scoped.subscribe(ActivityBarItemClicked, self._on_activity_item_clicked)

        self.theme_manager.theme_changed.connect(self._on_theme_changed)

    def _setup_ui(self) -> None:
        """Setup UI layout."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self._header = QLabel()
        self._header.setFixedHeight(35)
        self._header.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self._header.setContentsMargins(12, 0, 12, 0)
        layout.addWidget(self._header)

        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFixedHeight(1)
        layout.addWidget(separator)

        self._stack = QStackedWidget()
        layout.addWidget(self._stack)

    def register_panel(self, panel_id: str, panel: QWidget, title: str) -> None:
        """Register a panel.

        Args:
            panel_id: Unique panel identifier
            panel: Panel widget
            title: Panel title for header
        """
        self._panels[panel_id] = panel
        self._panel_titles[panel_id] = title
        self._stack.addWidget(panel)

    def show_panel(self, panel_id: str) -> None:
        """Show a panel by ID.

        Args:
            panel_id: Panel ID to show
        """
        if panel_id not in self._panels:
            return

        panel = self._panels[panel_id]
        title = self._panel_titles[panel_id]

        self._stack.setCurrentWidget(panel)
        self._header.setText(title.upper())
        self.sidebar_state.update(active_panel=panel_id)

    def _on_activity_item_clicked(self, event: ActivityBarItemClicked) -> None:
        """Handle activity bar item click.

        Args:
            event: ActivityBarItemClicked event
        """
        self.show_panel(event.item_id)

    def _apply_theme(self) -> None:
        """Apply current theme."""
        if not self.theme_manager.current:
            return

        c = self.theme_manager.current.colors
        f = self.theme_manager.current.fonts

        self.setStyleSheet(
            f"""
            Sidebar {{
                background-color: {c.background};
                border-right: 1px solid {c.border};
            }}
            QLabel {{
                background-color: {c.background};
                color: {c.foreground_secondary};
                font-weight: bold;
                font-size: {f.size_small}pt;
            }}
            QFrame {{
                background-color: {c.border};
            }}
            """
        )

    def _on_theme_changed(self, theme) -> None:
        """Handle theme change.

        Args:
            theme: New theme
        """
        self._apply_theme()

    def _restore_state(self) -> None:
        """Restore sidebar state."""
        state = self.sidebar_state.state

        width = clamp_state_value(
            state.width, state.min_width, state.max_width, "Sidebar", "width"
        )
        if width != state.width:
            self.sidebar_state.update(width=width)

        self.setFixedWidth(width)

        if state.active_panel in self._panels:
            self.show_panel(state.active_panel)
