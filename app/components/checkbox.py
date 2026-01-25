"""Checkbox component with label and description."""

from typing import Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QCheckBox, QLabel

from app.theme.manager import ThemeManager


class Checkbox(QWidget):
    """Checkbox with label and description.

    Usage:
        cb = Checkbox("Accept terms", description="Read policy", theme_manager=theme_manager)
        cb.toggled.connect(lambda checked: print(f"Checked: {checked}"))
    """

    toggled = Signal(bool)

    def __init__(
        self,
        label: str = "",
        description: Optional[str] = None,
        checked: bool = False,
        indeterminate: bool = False,
        theme_manager: Optional[ThemeManager] = None,
        parent=None,
    ):
        """Initialize checkbox.

        Args:
            label: Label text
            description: Optional description text below label
            checked: Initial checked state
            indeterminate: Show indeterminate state
            theme_manager: Theme manager for styling
            parent: Parent widget
        """
        super().__init__(parent)
        self.theme_manager = theme_manager

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(8)

        # Checkbox
        self._checkbox = QCheckBox()
        self._checkbox.setChecked(checked)
        if indeterminate:
            self._checkbox.setCheckState(Qt.CheckState.PartiallyChecked)
        self._checkbox.stateChanged.connect(self._on_state_changed)
        main_layout.addWidget(self._checkbox)

        # Label and description
        label_layout = QVBoxLayout()
        label_layout.setContentsMargins(0, 0, 0, 0)
        label_layout.setSpacing(2)

        self._label = QLabel(label)
        self._label.mousePressEvent = lambda e: self._checkbox.toggle()
        label_layout.addWidget(self._label)

        if description:
            self._description = QLabel(description)
            label_layout.addWidget(self._description)
        else:
            self._description = None

        main_layout.addLayout(label_layout)
        main_layout.addStretch()

        if theme_manager:
            self._apply_theme()
            theme_manager.theme_changed.connect(self._on_theme_changed)

    def set_indeterminate(self, indeterminate: bool) -> None:
        """Set indeterminate state.

        Args:
            indeterminate: Whether to show indeterminate state
        """
        if indeterminate:
            self._checkbox.setCheckState(Qt.CheckState.PartiallyChecked)
        else:
            self._checkbox.setCheckState(
                Qt.CheckState.Checked
                if self._checkbox.isChecked()
                else Qt.CheckState.Unchecked
            )

    def _on_state_changed(self, state: int) -> None:
        """Handle state change."""
        checked = state == Qt.CheckState.Checked.value
        self.toggled.emit(checked)

    def _apply_theme(self) -> None:
        """Apply current theme."""
        if not self.theme_manager or not self.theme_manager.current:
            return

        c = self.theme_manager.current.colors

        self._label.setStyleSheet(f"color: {c.foreground};")

        if self._description:
            self._description.setStyleSheet(
                f"color: {c.foreground_secondary}; font-size: 11px;"
            )

        self._checkbox.setStyleSheet(
            f"""
            QCheckBox::indicator {{
                width: 16px;
                height: 16px;
                border: 1px solid {c.border};
                border-radius: 2px;
                background-color: {c.background_secondary};
            }}
            QCheckBox::indicator:checked {{
                background-color: {c.accent};
                border-color: {c.accent};
            }}
            QCheckBox::indicator:indeterminate {{
                background-color: {c.accent};
                border-color: {c.accent};
            }}
            """
        )

    def _on_theme_changed(self, theme) -> None:
        """Handle theme change."""
        self._apply_theme()
