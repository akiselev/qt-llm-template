"""Slider component with value labels."""

from typing import Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QSlider, QLabel

from app.theme.manager import ThemeManager


class Slider(QWidget):
    """Value slider with optional label and value display.

    Usage:
        slider = Slider(min_val=0, max_val=100, value=50, label="Volume",
                        theme_manager=theme_manager)
        slider = Slider(min_val=8, max_val=72, value=14, label="Font Size",
                        show_value=True, theme_manager=theme_manager)
        slider.value_changed.connect(lambda v: print(f"Value: {v}"))
    """

    value_changed = Signal(int)

    def __init__(
        self,
        min_val: int = 0,
        max_val: int = 100,
        value: int = 0,
        step: int = 1,
        label: Optional[str] = None,
        show_value: bool = False,
        theme_manager: Optional[ThemeManager] = None,
        parent=None,
    ):
        """Initialize slider.

        Args:
            min_val: Minimum value
            max_val: Maximum value
            value: Initial value
            step: Step increment
            label: Optional label text
            show_value: Show current value next to slider
            theme_manager: Theme manager for styling
            parent: Parent widget
        """
        super().__init__(parent)
        self.theme_manager = theme_manager
        self._show_value = show_value

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(4)

        # Label row
        self._label = None
        self._value_label = None
        if label or show_value:
            label_row = QHBoxLayout()
            label_row.setContentsMargins(0, 0, 0, 0)

            if label:
                self._label = QLabel(label)
                label_row.addWidget(self._label)

            label_row.addStretch()

            if show_value:
                self._value_label = QLabel(str(value))
                label_row.addWidget(self._value_label)

            main_layout.addLayout(label_row)

        # Slider
        self._slider = QSlider(Qt.Orientation.Horizontal)
        self._slider.setMinimum(min_val)
        self._slider.setMaximum(max_val)
        self._slider.setValue(value)
        self._slider.setSingleStep(step)
        self._slider.setPageStep(step * 10)
        self._slider.valueChanged.connect(self._on_value_changed)
        main_layout.addWidget(self._slider)

        if theme_manager:
            self._apply_theme()
            theme_manager.theme_changed.connect(self._on_theme_changed)

    @property
    def value(self) -> int:
        """Get current value."""
        return self._slider.value()

    @value.setter
    def value(self, val: int) -> None:
        """Set current value.

        Args:
            val: Value to set
        """
        self._slider.setValue(val)

    def _on_value_changed(self, val: int) -> None:
        """Handle slider value change."""
        if self._value_label:
            self._value_label.setText(str(val))
        self.value_changed.emit(val)

    def _apply_theme(self) -> None:
        """Apply current theme."""
        if not self.theme_manager or not self.theme_manager.current:
            return

        c = self.theme_manager.current.colors

        if self._label:
            self._label.setStyleSheet(f"color: {c.foreground};")

        if self._value_label:
            self._value_label.setStyleSheet(
                f"color: {c.foreground_secondary}; font-size: 12px;"
            )

        self._slider.setStyleSheet(
            f"""
            QSlider::groove:horizontal {{
                height: 4px;
                background: {c.background_tertiary};
                border-radius: 2px;
            }}
            QSlider::handle:horizontal {{
                background: {c.accent};
                width: 14px;
                height: 14px;
                margin: -5px 0;
                border-radius: 7px;
            }}
            QSlider::handle:horizontal:hover {{
                background: {c.accent_hover};
            }}
            QSlider::sub-page:horizontal {{
                background: {c.accent};
                border-radius: 2px;
            }}
            """
        )

    def _on_theme_changed(self, theme) -> None:
        """Handle theme change."""
        self._apply_theme()
