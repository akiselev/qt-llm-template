"""Badge component with variants."""

from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel

from app.theme.manager import ThemeManager


class Badge(QLabel):
    """Badge with variant colors and sizes.

    Usage:
        badge = Badge("5", variant="error", theme_manager=theme_manager)
        badge = Badge("New", size="small", theme_manager=theme_manager)
    """

    def __init__(
        self,
        text: str = "",
        variant: str = "default",
        size: str = "default",
        theme_manager: Optional[ThemeManager] = None,
        parent=None,
    ):
        """Initialize badge.

        Args:
            text: Badge text
            variant: Badge variant (default, accent, success, warning, error)
            size: Badge size (small, default)
            theme_manager: Theme manager for styling
            parent: Parent widget
        """
        super().__init__(text, parent)
        self.theme_manager = theme_manager
        self._variant = variant
        self._size = size

        self.setAlignment(Qt.AlignmentFlag.AlignCenter)

        if theme_manager:
            self._apply_theme()
            theme_manager.theme_changed.connect(self._on_theme_changed)

    def _apply_theme(self) -> None:
        """Apply current theme."""
        if not self.theme_manager or not self.theme_manager.current:
            return

        c = self.theme_manager.current.colors
        s = self.theme_manager.current.spacing

        if self._variant == "accent":
            bg = c.accent
        elif self._variant == "success":
            bg = c.success
        elif self._variant == "warning":
            bg = c.warning
        elif self._variant == "error":
            bg = c.error
        else:
            bg = c.background_tertiary

        height = 16 if self._size == "small" else 20
        font_size = 10 if self._size == "small" else 12

        self.setStyleSheet(
            f"""
            Badge {{
                background-color: {bg};
                color: {c.foreground};
                border-radius: {height // 2}px;
                padding: 0px {s.sm}px;
                min-height: {height}px;
                font-size: {font_size}px;
            }}
            """
        )

    def _on_theme_changed(self, theme) -> None:
        """Handle theme change."""
        self._apply_theme()
