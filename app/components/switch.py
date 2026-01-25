"""Switch toggle component."""

from typing import Optional

from PySide6.QtCore import Qt, Signal, QRect
from PySide6.QtGui import QPainter, QColor
from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel

from app.theme.manager import ThemeManager


class Switch(QWidget):
    """Toggle switch with label.

    Usage:
        switch = Switch("Dark mode", theme_manager=theme_manager)
        switch.toggled.connect(lambda checked: print(f"On: {checked}"))
    """

    toggled = Signal(bool)

    def __init__(
        self,
        label: str = "",
        label_position: str = "left",
        checked: bool = False,
        theme_manager: Optional[ThemeManager] = None,
        parent=None,
    ):
        """Initialize switch.

        Args:
            label: Label text
            label_position: Label position (left, right)
            checked: Initial checked state
            theme_manager: Theme manager for styling
            parent: Parent widget
        """
        super().__init__(parent)
        self.theme_manager = theme_manager
        self._checked = checked

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # Label
        self._label = QLabel(label)

        # Toggle widget
        self._toggle = _ToggleWidget(checked, theme_manager)
        self._toggle.toggled.connect(self._on_toggled)

        if label_position == "left":
            layout.addWidget(self._label)
            layout.addWidget(self._toggle)
        else:
            layout.addWidget(self._toggle)
            layout.addWidget(self._label)

        layout.addStretch()

        if theme_manager:
            self._apply_theme()
            theme_manager.theme_changed.connect(self._on_theme_changed)

    def _on_toggled(self, checked: bool) -> None:
        """Handle toggle."""
        self._checked = checked
        self.toggled.emit(checked)

    def _apply_theme(self) -> None:
        """Apply current theme."""
        if not self.theme_manager or not self.theme_manager.current:
            return

        c = self.theme_manager.current.colors
        self._label.setStyleSheet(f"color: {c.foreground};")

    def _on_theme_changed(self, theme) -> None:
        """Handle theme change."""
        self._apply_theme()


class _ToggleWidget(QWidget):
    """Internal toggle widget with custom painting."""

    toggled = Signal(bool)

    def __init__(self, checked: bool, theme_manager: Optional[ThemeManager]):
        super().__init__()
        self._checked = checked
        self.theme_manager = theme_manager
        self.setFixedSize(40, 20)

    def mousePressEvent(self, event):
        """Handle click to toggle."""
        self._checked = not self._checked
        self.toggled.emit(self._checked)
        self.update()

    def paintEvent(self, event):
        """Paint the toggle switch.

        Layout: 40x20px track, 16x16px knob
        Positions: knob at x=2 (off) or x=22 (on)
        Colors: accent when checked, tertiary background when unchecked
        """
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        c = self.theme_manager.current.colors if self.theme_manager else None

        bg_color = QColor(c.accent if c else "#007acc") if self._checked else QColor(c.background_tertiary if c else "#2d2d30")
        painter.setBrush(bg_color)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(0, 0, 40, 20, 10, 10)

        knob_x = 22 if self._checked else 2
        knob_color = QColor(c.foreground if c else "#cccccc")
        painter.setBrush(knob_color)
        painter.drawEllipse(knob_x, 2, 16, 16)
