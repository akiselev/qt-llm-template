"""Select dropdown component with search and clear."""

from dataclasses import dataclass
from typing import Optional, List

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QWidget, QVBoxLayout, QComboBox, QLineEdit

from app.theme.manager import ThemeManager


@dataclass(frozen=True)
class SelectOption:
    """Select option data.

    Attributes:
        value: Option value
        label: Display label
        icon: Optional icon name
    """

    value: str
    label: str
    icon: Optional[str] = None


class Select(QWidget):
    """Select dropdown with search and clear.

    Usage:
        options = [SelectOption("py", "Python"), SelectOption("js", "JavaScript")]
        select = Select(options, searchable=True, theme_manager=theme_manager)
        select.value_changed.connect(lambda val: print(f"Selected: {val}"))
    """

    value_changed = Signal(str)

    def __init__(
        self,
        options: List[SelectOption],
        value: Optional[str] = None,
        searchable: bool = False,
        clearable: bool = False,
        placeholder: str = "Select...",
        theme_manager: Optional[ThemeManager] = None,
        parent=None,
    ):
        """Initialize select.

        Args:
            options: List of SelectOption items
            value: Initial selected value
            searchable: Enable search/filter
            clearable: Show clear button
            placeholder: Placeholder text
            theme_manager: Theme manager for styling
            parent: Parent widget
        """
        super().__init__(parent)
        self.theme_manager = theme_manager
        self._options = options
        self._searchable = searchable
        self._clearable = clearable
        self._current_value = value

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Search field (if searchable)
        self._search_field = None
        if searchable:
            self._search_field = QLineEdit()
            self._search_field.setPlaceholderText("Search...")
            self._search_field.textChanged.connect(self._on_search)
            layout.addWidget(self._search_field)

        # Combo box
        self._combo = QComboBox()
        self._combo.setPlaceholderText(placeholder)
        self._populate_options(options)
        self._combo.currentIndexChanged.connect(self._on_index_changed)
        layout.addWidget(self._combo)

        if value:
            self._set_value(value)

        if theme_manager:
            self._apply_theme()
            theme_manager.theme_changed.connect(self._on_theme_changed)

    def _populate_options(self, options: List[SelectOption]) -> None:
        """Populate combo box with options."""
        self._combo.clear()
        for opt in options:
            self._combo.addItem(opt.label, opt.value)

    def _set_value(self, value: str) -> None:
        """Set selected value."""
        for i in range(self._combo.count()):
            if self._combo.itemData(i) == value:
                self._combo.setCurrentIndex(i)
                break

    @property
    def value(self) -> Optional[str]:
        """Get selected value."""
        return self._combo.currentData()

    def _on_index_changed(self, index: int) -> None:
        """Handle selection change."""
        value = self._combo.itemData(index)
        if value != self._current_value:
            self._current_value = value
            self.value_changed.emit(value)

    def _on_search(self, text: str) -> None:
        """Handle search filter.

        Case-insensitive substring match (simple and predictable UX).
        """
        if not text:
            self._populate_options(self._options)
        else:
            filtered = [
                opt
                for opt in self._options
                if text.lower() in opt.label.lower()
            ]
            self._populate_options(filtered)

    def _apply_theme(self) -> None:
        """Apply current theme."""
        if not self.theme_manager or not self.theme_manager.current:
            return

        c = self.theme_manager.current.colors
        s = self.theme_manager.current.spacing

        self.setStyleSheet(
            f"""
            QComboBox {{
                background-color: {c.background_secondary};
                color: {c.foreground};
                border: 1px solid {c.border};
                padding: {s.sm}px {s.md}px;
                min-height: 28px;
                border-radius: 2px;
            }}
            QComboBox:hover {{
                border-color: {c.border_light};
            }}
            QComboBox:focus {{
                border-color: {c.accent};
            }}
            QComboBox::drop-down {{
                border: none;
                width: 20px;
            }}
            QComboBox::down-arrow {{
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 6px solid {c.foreground};
                margin-right: 8px;
            }}
            QLineEdit {{
                background-color: {c.background_secondary};
                color: {c.foreground};
                border: 1px solid {c.border};
                padding: {s.sm}px;
                border-radius: 2px;
            }}
            QLineEdit:focus {{
                border-color: {c.accent};
            }}
            """
        )

    def _on_theme_changed(self, theme) -> None:
        """Handle theme change."""
        self._apply_theme()
