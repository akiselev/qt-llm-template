"""Icon button component."""

from typing import Optional

from PySide6.QtWidgets import QToolButton

from app.components.icon import Icon
from app.theme.manager import ThemeManager


class IconButton(QToolButton):
    """Icon button with size and variant support.

    Usage:
        btn = IconButton("search", size=24, theme_manager=theme_manager)
        btn = IconButton("gear", tooltip="Settings", theme_manager=theme_manager)
    """

    def __init__(
        self,
        icon_name: str,
        size: int = 16,
        variant: str = "secondary",
        tooltip: Optional[str] = None,
        theme_manager: Optional[ThemeManager] = None,
        parent=None,
    ):
        """Initialize icon button.

        Args:
            icon_name: Icon name from Icon.ICON_MAP
            size: Icon size in pixels
            variant: Button variant (primary, secondary, ghost, danger)
            tooltip: Tooltip text
            theme_manager: Theme manager for styling
            parent: Parent widget
        """
        super().__init__(parent)
        self.theme_manager = theme_manager
        self._icon_name = icon_name
        self._icon_size = size
        self._variant = variant

        icon_color = None
        if theme_manager and theme_manager.current:
            icon_color = theme_manager.current.colors.foreground

        self.setIcon(Icon.as_qicon(icon_name, size, icon_color))
        self.setIconSize(Icon(icon_name, size).sizeHint())

        if tooltip:
            self.setToolTip(tooltip)

        button_size = size + 16
        self.setFixedSize(button_size, button_size)

        if theme_manager:
            self._apply_theme()
            theme_manager.theme_changed.connect(self._on_theme_changed)

    def _apply_theme(self) -> None:
        """Apply current theme."""
        if not self.theme_manager or not self.theme_manager.current:
            return

        c = self.theme_manager.current.colors

        self.setIcon(Icon.as_qicon(self._icon_name, self._icon_size, c.foreground))

        if self._variant == "primary":
            bg = c.accent
            bg_hover = c.accent_hover
        elif self._variant == "danger":
            bg = c.error
            bg_hover = c.error
        elif self._variant == "ghost":
            bg = "transparent"
            bg_hover = c.background_tertiary
        else:
            bg = "transparent"
            bg_hover = c.background_tertiary

        self.setStyleSheet(
            f"""
            IconButton {{
                background-color: {bg};
                border: none;
                border-radius: 2px;
            }}
            IconButton:hover {{
                background-color: {bg_hover};
            }}
            """
        )

    def _on_theme_changed(self, theme) -> None:
        """Handle theme change."""
        self._apply_theme()
