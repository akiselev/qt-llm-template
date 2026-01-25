"""Bottom panel component with tabs."""

from typing import Dict, Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QTabBar,
    QStackedWidget,
)

from app.config import BottomPanelState
from app.core.state import StateManager, clamp_state_value
from app.theme.manager import ThemeManager


class BottomPanel(QWidget):
    """Bottom panel with tabbed interface.

    Usage:
        bottom_panel = BottomPanel(state_manager, theme_manager)
        bottom_panel.add_tab("terminal", "Terminal", terminal_widget, icon="terminal")
        bottom_panel.set_active_tab("terminal")
        bottom_panel.set_badge("problems", 5)
    """

    def __init__(
        self,
        state_manager: StateManager,
        theme_manager: ThemeManager,
        parent=None,
    ):
        """Initialize bottom panel.

        Args:
            state_manager: State manager for persistence
            theme_manager: Theme manager for styling
            parent: Parent widget
        """
        super().__init__(parent)
        self.state_manager = state_manager
        self.theme_manager = theme_manager

        self.bottom_panel_state = self.state_manager.create_slice(
            "bottom_panel", BottomPanelState, BottomPanelState()
        )

        self._tabs: Dict[str, QWidget] = {}
        self._tab_titles: Dict[str, str] = {}
        self._tab_icons: Dict[str, Optional[str]] = {}
        self._tab_indices: Dict[str, int] = {}

        self._setup_ui()
        self._apply_theme()
        self._restore_state()

        self.theme_manager.theme_changed.connect(self._on_theme_changed)

    def _setup_ui(self) -> None:
        """Setup UI layout."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self._tab_bar = QTabBar()
        self._tab_bar.setExpanding(False)
        self._tab_bar.currentChanged.connect(self._on_tab_changed)
        layout.addWidget(self._tab_bar)

        self._stack = QStackedWidget()
        layout.addWidget(self._stack)

    def add_tab(
        self, tab_id: str, title: str, widget: QWidget, icon: Optional[str] = None
    ) -> None:
        """Add a tab to the bottom panel.

        Args:
            tab_id: Unique tab identifier
            title: Tab title
            widget: Tab content widget
            icon: Optional icon name
        """
        self._tabs[tab_id] = widget
        self._tab_titles[tab_id] = title
        self._tab_icons[tab_id] = icon

        index = self._tab_bar.addTab(title)
        self._tab_indices[tab_id] = index
        self._stack.addWidget(widget)

    def set_active_tab(self, tab_id: str) -> None:
        """Set the active tab.

        Args:
            tab_id: Tab ID to activate
        """
        if tab_id not in self._tabs:
            return

        index = self._tab_indices[tab_id]
        self._tab_bar.setCurrentIndex(index)
        self._stack.setCurrentWidget(self._tabs[tab_id])
        self.bottom_panel_state.update(active_tab=tab_id)

    def set_badge(self, tab_id: str, count: int) -> None:
        """Set badge count for a tab.

        Args:
            tab_id: Tab ID
            count: Badge count (0 hides badge)
        """
        if tab_id not in self._tabs:
            return

        index = self._tab_indices[tab_id]
        title = self._tab_titles[tab_id]

        if count > 0:
            self._tab_bar.setTabText(index, f"{title} ({count})")
        else:
            self._tab_bar.setTabText(index, title)

    def remove_tab(self, tab_id: str) -> None:
        """Remove a tab.

        Args:
            tab_id: Tab ID to remove
        """
        if tab_id not in self._tabs:
            return

        index = self._tab_indices[tab_id]
        widget = self._tabs[tab_id]

        self._tab_bar.removeTab(index)
        self._stack.removeWidget(widget)

        del self._tabs[tab_id]
        del self._tab_titles[tab_id]
        del self._tab_icons[tab_id]
        del self._tab_indices[tab_id]

        # Decrement indices above removed tab (tab removal invalidates higher positions)
        for tid, idx in list(self._tab_indices.items()):
            if idx > index:
                self._tab_indices[tid] = idx - 1

    def _on_tab_changed(self, index: int) -> None:
        """Handle tab change.

        Args:
            index: New tab index
        """
        for tab_id, tab_index in self._tab_indices.items():
            if tab_index == index:
                self._stack.setCurrentWidget(self._tabs[tab_id])
                self.bottom_panel_state.update(active_tab=tab_id)
                break

    def _apply_theme(self) -> None:
        """Apply current theme."""
        if not self.theme_manager.current:
            return

        c = self.theme_manager.current.colors
        s = self.theme_manager.current.spacing

        self.setStyleSheet(
            f"""
            BottomPanel {{
                background-color: {c.background};
                border-top: 1px solid {c.border};
            }}
            QTabBar {{
                background-color: {c.background_secondary};
                border-bottom: 1px solid {c.border};
            }}
            QTabBar::tab {{
                background-color: transparent;
                color: {c.foreground_secondary};
                padding: {s.sm}px {s.md}px;
                border: none;
                border-right: 1px solid {c.border};
            }}
            QTabBar::tab:selected {{
                background-color: {c.background};
                color: {c.foreground};
                border-bottom: 2px solid {c.accent};
            }}
            QTabBar::tab:hover {{
                background-color: {c.background_tertiary};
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
        """Restore bottom panel state."""
        state = self.bottom_panel_state.state

        height = clamp_state_value(
            state.height, state.min_height, state.max_height, "BottomPanel", "height"
        )
        if height != state.height:
            self.bottom_panel_state.update(height=height)

        self.setFixedHeight(height)

        if not state.visible:
            self.hide()
