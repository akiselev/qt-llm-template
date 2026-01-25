"""Input component with error states and icons."""

from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLineEdit, QLabel, QPushButton

from app.components.icon import Icon
from app.theme.manager import ThemeManager


class Input(QWidget):
    """Input field with prefix/suffix icons, error state, and clear button.

    Usage:
        input = Input(placeholder="Enter name", theme_manager=theme_manager)
        input = Input(prefix_icon="search", theme_manager=theme_manager)
        input.set_error("Required field")
    """

    def __init__(
        self,
        placeholder: str = "",
        prefix_icon: Optional[str] = None,
        suffix_icon: Optional[str] = None,
        clearable: bool = False,
        error: Optional[str] = None,
        disabled: bool = False,
        theme_manager: Optional[ThemeManager] = None,
        parent=None,
    ):
        """Initialize input.

        Args:
            placeholder: Placeholder text
            prefix_icon: Icon name to show before input
            suffix_icon: Icon name to show after input
            clearable: Show clear button when text entered
            error: Error message to display
            disabled: Disable input
            theme_manager: Theme manager for styling
            parent: Parent widget
        """
        super().__init__(parent)
        self.theme_manager = theme_manager
        self._error = error
        self._clearable = clearable

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(4)

        input_container = QWidget()
        input_layout = QHBoxLayout(input_container)
        input_layout.setContentsMargins(4, 0, 4, 0)
        input_layout.setSpacing(4)

        self._prefix_icon_widget = None
        if prefix_icon:
            self._prefix_icon_widget = Icon(prefix_icon, size=16)
            input_layout.addWidget(self._prefix_icon_widget)

        self._line_edit = QLineEdit()
        self._line_edit.setPlaceholderText(placeholder)
        if disabled:
            self._line_edit.setEnabled(False)
        input_layout.addWidget(self._line_edit)

        self._clear_button = None
        if clearable:
            self._clear_button = QPushButton()
            self._clear_button.setIcon(Icon.as_qicon("close", 12))
            self._clear_button.setFixedSize(20, 20)
            self._clear_button.setVisible(False)
            self._clear_button.clicked.connect(self._on_clear)
            self._line_edit.textChanged.connect(self._on_text_changed)
            input_layout.addWidget(self._clear_button)

        self._suffix_icon_widget = None
        if suffix_icon:
            self._suffix_icon_widget = Icon(suffix_icon, size=16)
            input_layout.addWidget(self._suffix_icon_widget)

        main_layout.addWidget(input_container)
        self._input_container = input_container

        self._error_label = QLabel()
        self._error_label.setVisible(False)
        main_layout.addWidget(self._error_label)

        if error:
            self.set_error(error)

        if theme_manager:
            self._apply_theme()
            theme_manager.theme_changed.connect(self._on_theme_changed)

    @property
    def value(self) -> str:
        """Get input value."""
        return self._line_edit.text()

    @value.setter
    def value(self, text: str) -> None:
        """Set input value."""
        self._line_edit.setText(text)

    def set_error(self, message: Optional[str]) -> None:
        """Set error state and message.

        Args:
            message: Error message or None to clear
        """
        self._error = message
        if message:
            self._error_label.setText(message)
            self._error_label.setVisible(True)
        else:
            self._error_label.setVisible(False)
        self._apply_theme()

    def _on_clear(self) -> None:
        """Handle clear button click."""
        self._line_edit.clear()

    def _on_text_changed(self, text: str) -> None:
        """Handle text change to show/hide clear button.

        Clear button appears when needed (reduces visual clutter when empty).
        """
        if self._clear_button:
            self._clear_button.setVisible(bool(text))

    def _apply_theme(self) -> None:
        """Apply current theme."""
        if not self.theme_manager or not self.theme_manager.current:
            return

        c = self.theme_manager.current.colors
        s = self.theme_manager.current.spacing

        border_color = c.error if self._error else c.border

        self._input_container.setStyleSheet(
            f"""
            QWidget {{
                background-color: {c.background_secondary};
                border: 1px solid {border_color};
                border-radius: 2px;
            }}
            """
        )

        self._error_label.setStyleSheet(f"color: {c.error}; font-size: 11px;")

    def _on_theme_changed(self, theme) -> None:
        """Handle theme change."""
        self._apply_theme()
