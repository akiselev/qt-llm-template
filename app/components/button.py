"""Button component with variants and loading states."""

from typing import Optional

from PySide6.QtWidgets import QPushButton

from app.theme.manager import ThemeManager


class Button(QPushButton):
    """Button component with variants, sizes, and loading state.

    Usage:
        button = Button("Click me", variant="primary", theme_manager=theme_manager)
        button = Button("Delete", variant="danger", size="small", theme_manager=theme_manager)
        button.set_loading(True)  # Show loading state
    """

    def __init__(
        self,
        text: str = "",
        variant: str = "secondary",
        size: str = "medium",
        loading: bool = False,
        disabled: bool = False,
        theme_manager: Optional[ThemeManager] = None,
        parent=None,
    ):
        """Initialize button.

        Args:
            text: Button text
            variant: Button variant (primary, secondary, ghost, danger)
            size: Button size (small, medium, large)
            loading: Show loading state
            disabled: Disable button
            theme_manager: Theme manager for styling
            parent: Parent widget
        """
        super().__init__(text, parent)
        self.theme_manager = theme_manager
        self._variant = variant
        self._size = size
        self._loading = loading

        if disabled:
            self.setEnabled(False)

        if loading:
            self.setEnabled(False)

        if theme_manager:
            self._apply_theme()
            theme_manager.theme_changed.connect(self._on_theme_changed)

    def set_loading(self, loading: bool) -> None:
        """Set loading state.

        Args:
            loading: Whether to show loading state
        """
        self._loading = loading
        self.setEnabled(not loading)
        if loading:
            if not hasattr(self, '_original_text'):
                self._original_text = self.text()
            self.setText(self._original_text + " ...")
        else:
            if hasattr(self, '_original_text'):
                self.setText(self._original_text)

    def _apply_theme(self) -> None:
        """Apply current theme."""
        if not self.theme_manager or not self.theme_manager.current:
            return

        c = self.theme_manager.current.colors
        s = self.theme_manager.current.spacing

        size_map = {
            "small": (24, s.sm, s.md),
            "medium": (32, s.md, s.lg),
            "large": (40, s.md, s.xl),
        }
        height, pad_v, pad_h = size_map.get(self._size, size_map["medium"])

        if self._variant == "primary":
            bg = c.accent
            bg_hover = c.accent_hover
            bg_pressed = c.accent_pressed
            fg = c.foreground
        elif self._variant == "danger":
            bg = c.error
            bg_hover = c.error
            bg_pressed = c.error
            fg = c.foreground
        elif self._variant == "ghost":
            bg = "transparent"
            bg_hover = c.background_tertiary
            bg_pressed = c.background_secondary
            fg = c.foreground
        else:
            bg = c.background_secondary
            bg_hover = c.background_tertiary
            bg_pressed = c.accent_pressed
            fg = c.foreground

        self.setStyleSheet(
            f"""
            Button {{
                background-color: {bg};
                color: {fg};
                border: 1px solid {c.border};
                padding: {pad_v}px {pad_h}px;
                min-height: {height}px;
                border-radius: 2px;
            }}
            Button:hover {{
                background-color: {bg_hover};
                border-color: {c.border_light};
            }}
            Button:pressed {{
                background-color: {bg_pressed};
            }}
            Button:disabled {{
                opacity: 0.5;
            }}
            """
        )

    def _on_theme_changed(self, theme) -> None:
        """Handle theme change."""
        self._apply_theme()
