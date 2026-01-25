"""Divider component with optional text."""

from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QHBoxLayout, QFrame, QLabel

from app.theme.manager import ThemeManager


class Divider(QWidget):
    """Divider line with optional text overlay.

    Usage:
        div = Divider(theme_manager=theme_manager)
        div = Divider(orientation="vertical", theme_manager=theme_manager)
        div = Divider(text="OR", theme_manager=theme_manager)
    """

    def __init__(
        self,
        orientation: str = "horizontal",
        text: Optional[str] = None,
        theme_manager: Optional[ThemeManager] = None,
        parent=None,
    ):
        """Initialize divider.

        Args:
            orientation: Divider orientation (horizontal, vertical)
            text: Optional text to display in center
            theme_manager: Theme manager for styling
            parent: Parent widget
        """
        super().__init__(parent)
        self.theme_manager = theme_manager
        self._orientation = orientation
        self._text = text

        if text:
            layout = QHBoxLayout(self)
            layout.setContentsMargins(0, 0, 0, 0)
            layout.setSpacing(8)

            # Left line
            self._left_line = QFrame()
            self._left_line.setFrameShape(QFrame.Shape.HLine)
            layout.addWidget(self._left_line)

            # Text
            self._text_label = QLabel(text)
            layout.addWidget(self._text_label)

            # Right line
            self._right_line = QFrame()
            self._right_line.setFrameShape(QFrame.Shape.HLine)
            layout.addWidget(self._right_line)

        else:
            layout = QHBoxLayout(self)
            layout.setContentsMargins(0, 0, 0, 0)

            self._line = QFrame()
            if orientation == "vertical":
                self._line.setFrameShape(QFrame.Shape.VLine)
                self.setFixedWidth(1)
            else:
                self._line.setFrameShape(QFrame.Shape.HLine)
                self.setFixedHeight(1)

            layout.addWidget(self._line)

        if theme_manager:
            self._apply_theme()
            theme_manager.theme_changed.connect(self._on_theme_changed)

    def _apply_theme(self) -> None:
        """Apply current theme."""
        if not self.theme_manager or not self.theme_manager.current:
            return

        c = self.theme_manager.current.colors

        self.setStyleSheet(
            f"""
            QFrame {{ background-color: {c.border}; }}
            QLabel {{ color: {c.foreground_secondary}; font-size: 12px; }}
            """
        )

    def _on_theme_changed(self, theme) -> None:
        """Handle theme change."""
        self._apply_theme()
