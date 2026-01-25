"""Card container component."""

from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton

from app.components.icon import Icon
from app.theme.manager import ThemeManager


class Card(QWidget):
    """Card container with header, content, and footer.

    Usage:
        card = Card("Settings", subtitle="App config", icon="gear", theme_manager=theme_manager)
        card.set_content(settings_widget)
        card.set_footer(buttons_widget)
    """

    def __init__(
        self,
        title: Optional[str] = None,
        subtitle: Optional[str] = None,
        icon: Optional[str] = None,
        collapsible: bool = False,
        theme_manager: Optional[ThemeManager] = None,
        parent=None,
    ):
        """Initialize card.

        Args:
            title: Card title
            subtitle: Card subtitle
            icon: Icon name for header
            collapsible: Allow collapse/expand
            theme_manager: Theme manager for styling
            parent: Parent widget
        """
        super().__init__(parent)
        self.theme_manager = theme_manager
        self._collapsible = collapsible
        self._collapsed = False

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Header
        self._header = None
        if title:
            self._header = QWidget()
            header_layout = QHBoxLayout(self._header)
            header_layout.setContentsMargins(12, 8, 12, 8)
            header_layout.setSpacing(8)

            # Icon
            if icon:
                icon_widget = Icon(icon, size=16)
                header_layout.addWidget(icon_widget)

            # Title and subtitle
            title_layout = QVBoxLayout()
            title_layout.setContentsMargins(0, 0, 0, 0)
            title_layout.setSpacing(2)

            self._title_label = QLabel(title)
            title_layout.addWidget(self._title_label)

            if subtitle:
                self._subtitle_label = QLabel(subtitle)
                title_layout.addWidget(self._subtitle_label)

            header_layout.addLayout(title_layout)
            header_layout.addStretch()

            # Collapse button
            if collapsible:
                self._collapse_btn = QPushButton()
                self._collapse_btn.setIcon(Icon.as_qicon("arrow-down", 12))
                self._collapse_btn.setFixedSize(24, 24)
                self._collapse_btn.clicked.connect(self.toggle_collapsed)
                header_layout.addWidget(self._collapse_btn)

            main_layout.addWidget(self._header)

        # Content area
        self._content_widget = QWidget()
        self._content_layout = QVBoxLayout(self._content_widget)
        self._content_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.addWidget(self._content_widget)

        # Footer area
        self._footer_widget = None

        if theme_manager:
            self._apply_theme()
            theme_manager.theme_changed.connect(self._on_theme_changed)

    def set_content(self, widget: QWidget) -> None:
        """Set content widget.

        Args:
            widget: Content widget
        """
        # Clear existing content
        while self._content_layout.count():
            item = self._content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        self._content_layout.addWidget(widget)

    def set_footer(self, widget: QWidget) -> None:
        """Set footer widget.

        Args:
            widget: Footer widget
        """
        if self._footer_widget:
            self._footer_widget.deleteLater()

        self._footer_widget = widget
        self.layout().addWidget(self._footer_widget)

    def toggle_collapsed(self) -> None:
        """Toggle collapsed state.

        Note: No animation applied (simple show/hide for now).
        """
        self._collapsed = not self._collapsed
        self._content_widget.setVisible(not self._collapsed)

        if self._collapsible:
            icon_name = "arrow-right" if self._collapsed else "arrow-down"
            self._collapse_btn.setIcon(Icon.as_qicon(icon_name, 12))

    def _apply_theme(self) -> None:
        """Apply current theme."""
        if not self.theme_manager or not self.theme_manager.current:
            return

        c = self.theme_manager.current.colors

        self.setStyleSheet(
            f"""
            Card {{
                background-color: {c.background_secondary};
                border: 1px solid {c.border};
                border-radius: 4px;
            }}
            """
        )

    def _on_theme_changed(self, theme) -> None:
        """Handle theme change."""
        self._apply_theme()
