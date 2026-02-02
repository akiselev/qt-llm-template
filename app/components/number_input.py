"""NumberInput component with increment/decrement buttons."""

from typing import Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLineEdit,
    QLabel,
    QPushButton,
)
from PySide6.QtGui import QDoubleValidator

from app.theme.manager import ThemeManager


class NumberInput(QWidget):
    """Number input with increment/decrement buttons.

    Usage:
        num = NumberInput(min_val=1, max_val=100, value=10,
                          theme_manager=theme_manager)
        num = NumberInput(min_val=0, max_val=1, step=0.1, decimals=1,
                          theme_manager=theme_manager)
        num.value_changed.connect(lambda v: print(f"Value: {v}"))
    """

    value_changed = Signal(float)

    def __init__(
        self,
        min_val: float = 0,
        max_val: float = 100,
        value: float = 0,
        step: float = 1,
        decimals: int = 0,
        prefix: Optional[str] = None,
        suffix: Optional[str] = None,
        label: Optional[str] = None,
        theme_manager: Optional[ThemeManager] = None,
        parent=None,
    ):
        """Initialize number input.

        Args:
            min_val: Minimum value
            max_val: Maximum value
            value: Initial value
            step: Step increment for buttons
            decimals: Number of decimal places
            prefix: Text prefix (e.g. "$")
            suffix: Text suffix (e.g. "px")
            label: Optional label text
            theme_manager: Theme manager for styling
            parent: Parent widget
        """
        super().__init__(parent)
        self.theme_manager = theme_manager
        self._min_val = min_val
        self._max_val = max_val
        self._step = step
        self._decimals = decimals
        self._value = value

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(4)

        # Label
        self._label = None
        if label:
            self._label = QLabel(label)
            main_layout.addWidget(self._label)

        # Input row
        input_container = QWidget()
        input_layout = QHBoxLayout(input_container)
        input_layout.setContentsMargins(0, 0, 0, 0)
        input_layout.setSpacing(0)

        # Decrement button
        self._dec_button = QPushButton("-")
        self._dec_button.setFixedSize(28, 28)
        self._dec_button.clicked.connect(self._decrement)
        input_layout.addWidget(self._dec_button)

        # Prefix
        self._prefix_label = None
        if prefix:
            self._prefix_label = QLabel(prefix)
            self._prefix_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._prefix_label.setFixedWidth(20)
            input_layout.addWidget(self._prefix_label)

        # Line edit
        self._line_edit = QLineEdit()
        self._line_edit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        validator = QDoubleValidator(min_val, max_val, decimals)
        self._line_edit.setValidator(validator)
        self._line_edit.setText(self._format_value(value))
        self._line_edit.editingFinished.connect(self._on_editing_finished)
        input_layout.addWidget(self._line_edit)

        # Suffix
        self._suffix_label = None
        if suffix:
            self._suffix_label = QLabel(suffix)
            self._suffix_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._suffix_label.setFixedWidth(20)
            input_layout.addWidget(self._suffix_label)

        # Increment button
        self._inc_button = QPushButton("+")
        self._inc_button.setFixedSize(28, 28)
        self._inc_button.clicked.connect(self._increment)
        input_layout.addWidget(self._inc_button)

        self._input_container = input_container
        main_layout.addWidget(input_container)

        if theme_manager:
            self._apply_theme()
            theme_manager.theme_changed.connect(self._on_theme_changed)

    @property
    def value(self) -> float:
        """Get current value."""
        return self._value

    @value.setter
    def value(self, val: float) -> None:
        """Set current value.

        Args:
            val: Value to set (clamped to min/max)
        """
        clamped = max(self._min_val, min(self._max_val, val))
        self._value = clamped
        self._line_edit.setText(self._format_value(clamped))
        self.value_changed.emit(clamped)

    def _format_value(self, val: float) -> str:
        """Format value for display."""
        if self._decimals == 0:
            return str(int(val))
        return f"{val:.{self._decimals}f}"

    def _increment(self) -> None:
        """Increment value by step."""
        self.value = self._value + self._step

    def _decrement(self) -> None:
        """Decrement value by step."""
        self.value = self._value - self._step

    def _on_editing_finished(self) -> None:
        """Handle manual text entry."""
        text = self._line_edit.text()
        try:
            val = float(text)
            self.value = val
        except ValueError:
            self._line_edit.setText(self._format_value(self._value))

    def _apply_theme(self) -> None:
        """Apply current theme."""
        if not self.theme_manager or not self.theme_manager.current:
            return

        c = self.theme_manager.current.colors

        if self._label:
            self._label.setStyleSheet(f"color: {c.foreground};")

        button_style = f"""
            QPushButton {{
                background-color: {c.background_tertiary};
                color: {c.foreground};
                border: 1px solid {c.border};
                font-weight: bold;
                font-size: 14px;
            }}
            QPushButton:hover {{
                background-color: {c.accent};
                color: {c.foreground};
            }}
            QPushButton:pressed {{
                background-color: {c.accent_pressed};
            }}
        """
        self._dec_button.setStyleSheet(
            button_style + "QPushButton { border-radius: 2px 0 0 2px; }"
        )
        self._inc_button.setStyleSheet(
            button_style + "QPushButton { border-radius: 0 2px 2px 0; }"
        )

        self._line_edit.setStyleSheet(
            f"""
            QLineEdit {{
                background-color: {c.background_secondary};
                color: {c.foreground};
                border: 1px solid {c.border};
                border-left: none;
                border-right: none;
                padding: 4px;
            }}
            QLineEdit:focus {{
                border-color: {c.accent};
            }}
            """
        )

        for lbl in (self._prefix_label, self._suffix_label):
            if lbl:
                lbl.setStyleSheet(
                    f"""
                    background-color: {c.background_tertiary};
                    color: {c.foreground_secondary};
                    border: 1px solid {c.border};
                    padding: 0 2px;
                    """
                )

    def _on_theme_changed(self, theme) -> None:
        """Handle theme change."""
        self._apply_theme()
