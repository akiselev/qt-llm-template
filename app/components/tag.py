"""Tag component with optional icon and remove button."""

from typing import Optional

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton

from app.components.icon import Icon
from app.theme.manager import ThemeManager


class Tag(QWidget):
    """Tag with icon and removable option.

    Usage:
        tag = Tag("Python", icon="code", theme_manager=theme_manager)
        tag.clicked.connect(lambda: print("Tag clicked"))
        tag.removed.connect(lambda: print("Tag removed"))
    """

    clicked = Signal()
    removed = Signal()

    def __init__(
        self,
        text: str = "",
        icon: Optional[str] = None,
        removable: bool = False,
        theme_manager: Optional[ThemeManager] = None,
        parent=None,
    ):
        """Initialize tag.

        Args:
            text: Tag text
            icon: Optional icon name
            removable: Show remove button
            theme_manager: Theme manager for styling
            parent: Parent widget
        """
        super().__init__(parent)
        self.theme_manager = theme_manager
        self._removable = removable

        layout = QHBoxLayout(self)
        layout.setContentsMargins(4, 2, 4, 2)
        layout.setSpacing(4)

        if icon:
            self._icon = Icon(icon, size=14)
            layout.addWidget(self._icon)

        self._label = QLabel(text)
        layout.addWidget(self._label)

        self._remove_button = None
        if removable:
            self._remove_button = QPushButton()
            self._remove_button.setIcon(Icon.as_qicon("close", 12))
            self._remove_button.setFixedSize(16, 16)
            self._remove_button.clicked.connect(self._on_remove_clicked)
            layout.addWidget(self._remove_button)

        if theme_manager:
            self._apply_theme()
            theme_manager.theme_changed.connect(self._on_theme_changed)

    def mousePressEvent(self, event):
        """Handle click on tag body."""
        self.clicked.emit()

    def _on_remove_clicked(self) -> None:
        """Handle remove button click."""
        self.removed.emit()

    def _apply_theme(self) -> None:
        """Apply current theme."""
        if not self.theme_manager or not self.theme_manager.current:
            return

        c = self.theme_manager.current.colors
        s = self.theme_manager.current.spacing

        self.setStyleSheet(
            f"""
            Tag {{
                background-color: {c.background_secondary};
                border: 1px solid {c.border};
                border-radius: 12px;
            }}
            Tag:hover {{
                background-color: {c.background_tertiary};
            }}
            QLabel {{
                color: {c.foreground};
                font-size: 12px;
            }}
            QPushButton {{
                background-color: transparent;
                border: none;
            }}
            QPushButton:hover {{
                background-color: {c.error};
            }}
            """
        )

    def _on_theme_changed(self, theme) -> None:
        """Handle theme change."""
        self._apply_theme()
