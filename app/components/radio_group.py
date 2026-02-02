"""RadioGroup component with orientation support."""

from typing import Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QRadioButton,
    QLabel,
    QButtonGroup,
)

from app.theme.manager import ThemeManager


class RadioGroup(QWidget):
    """Radio button group with value binding.

    Usage:
        radio = RadioGroup(
            options=[("opt1", "Option 1"), ("opt2", "Option 2")],
            value="opt1",
            theme_manager=theme_manager,
        )
        radio.value_changed.connect(lambda v: print(f"Selected: {v}"))
    """

    value_changed = Signal(str)

    def __init__(
        self,
        options: list[tuple[str, str]],
        value: Optional[str] = None,
        orientation: str = "vertical",
        label: Optional[str] = None,
        theme_manager: Optional[ThemeManager] = None,
        parent=None,
    ):
        """Initialize radio group.

        Args:
            options: List of (value, label) tuples
            value: Initially selected value
            orientation: Layout orientation ("vertical" or "horizontal")
            label: Optional group label
            theme_manager: Theme manager for styling
            parent: Parent widget
        """
        super().__init__(parent)
        self.theme_manager = theme_manager
        self._options = options
        self._buttons: dict[str, QRadioButton] = {}

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(4)

        # Group label
        self._label = None
        if label:
            self._label = QLabel(label)
            main_layout.addWidget(self._label)

        # Button group
        self._button_group = QButtonGroup(self)
        self._button_group.setExclusive(True)

        if orientation == "horizontal":
            buttons_layout = QHBoxLayout()
        else:
            buttons_layout = QVBoxLayout()
        buttons_layout.setContentsMargins(0, 0, 0, 0)
        buttons_layout.setSpacing(6)

        for i, (opt_value, opt_label) in enumerate(options):
            radio = QRadioButton(opt_label)
            self._button_group.addButton(radio, i)
            self._buttons[opt_value] = radio
            buttons_layout.addWidget(radio)

            if value and opt_value == value:
                radio.setChecked(True)

        buttons_layout.addStretch()
        main_layout.addLayout(buttons_layout)

        self._button_group.idToggled.connect(self._on_button_toggled)

        if theme_manager:
            self._apply_theme()
            theme_manager.theme_changed.connect(self._on_theme_changed)

    @property
    def value(self) -> Optional[str]:
        """Get currently selected value."""
        for opt_value, button in self._buttons.items():
            if button.isChecked():
                return opt_value
        return None

    @value.setter
    def value(self, val: str) -> None:
        """Set selected value.

        Args:
            val: Value to select
        """
        if val in self._buttons:
            self._buttons[val].setChecked(True)

    def _on_button_toggled(self, button_id: int, checked: bool) -> None:
        """Handle button toggle."""
        if checked:
            opt_value = self._options[button_id][0]
            self.value_changed.emit(opt_value)

    def _apply_theme(self) -> None:
        """Apply current theme."""
        if not self.theme_manager or not self.theme_manager.current:
            return

        c = self.theme_manager.current.colors

        if self._label:
            self._label.setStyleSheet(
                f"color: {c.foreground}; font-weight: bold; font-size: 12px;"
            )

        radio_style = f"""
            QRadioButton {{
                color: {c.foreground};
                spacing: 6px;
            }}
            QRadioButton::indicator {{
                width: 16px;
                height: 16px;
                border: 1px solid {c.border};
                border-radius: 9px;
                background-color: {c.background_secondary};
            }}
            QRadioButton::indicator:checked {{
                background-color: {c.accent};
                border-color: {c.accent};
            }}
            QRadioButton::indicator:hover {{
                border-color: {c.accent_hover};
            }}
        """
        for button in self._buttons.values():
            button.setStyleSheet(radio_style)

    def _on_theme_changed(self, theme) -> None:
        """Handle theme change."""
        self._apply_theme()
