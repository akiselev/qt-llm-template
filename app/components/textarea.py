"""TextArea component for multi-line text input."""

from typing import Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QWidget, QVBoxLayout, QPlainTextEdit, QLabel

from app.theme.manager import ThemeManager


class TextArea(QWidget):
    """Multi-line text input with auto-grow, error state, and theme support.

    Wraps QPlainTextEdit with consistent styling matching the Input component.
    Supports automatic height adjustment based on content.

    Usage:
        textarea = TextArea(placeholder="Enter description...", theme_manager=tm)
        textarea = TextArea(rows=5, max_rows=10, theme_manager=tm)
        textarea.set_error("Field is required")

    Args:
        placeholder: Placeholder text shown when empty
        rows: Initial visible rows (default 3)
        max_rows: Maximum rows before scrolling (None for unlimited growth)
        auto_grow: Automatically expand height as content grows
        read_only: Make the text area read-only
        disabled: Disable the text area
        error: Initial error message to display
        theme_manager: Theme manager for styling
        parent: Parent widget
    """

    text_changed = Signal(str)
    """Emitted when text content changes."""

    def __init__(
        self,
        placeholder: str = "",
        rows: int = 3,
        max_rows: Optional[int] = None,
        auto_grow: bool = True,
        read_only: bool = False,
        disabled: bool = False,
        error: Optional[str] = None,
        theme_manager: Optional[ThemeManager] = None,
        parent=None,
    ):
        super().__init__(parent)
        self.theme_manager = theme_manager
        self._error = error
        self._rows = rows
        self._max_rows = max_rows
        self._auto_grow = auto_grow

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(4)

        self._text_edit = QPlainTextEdit()
        self._text_edit.setPlaceholderText(placeholder)
        self._text_edit.setTabChangesFocus(True)

        if read_only:
            self._text_edit.setReadOnly(True)
        if disabled:
            self._text_edit.setEnabled(False)

        self._text_edit.textChanged.connect(self._on_text_changed)

        main_layout.addWidget(self._text_edit)

        self._error_label = QLabel()
        self._error_label.setVisible(False)
        main_layout.addWidget(self._error_label)

        if error:
            self.set_error(error)

        self._update_height()

        if theme_manager:
            self._apply_theme()
            theme_manager.theme_changed.connect(self._on_theme_changed)

    @property
    def value(self) -> str:
        """Get text content."""
        return self._text_edit.toPlainText()

    @value.setter
    def value(self, text: str) -> None:
        """Set text content."""
        self._text_edit.setPlainText(text)

    @property
    def read_only(self) -> bool:
        """Get read-only state."""
        return self._text_edit.isReadOnly()

    @read_only.setter
    def read_only(self, value: bool) -> None:
        """Set read-only state."""
        self._text_edit.setReadOnly(value)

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

    def _line_height(self) -> int:
        """Calculate single line height from font metrics."""
        fm = self._text_edit.fontMetrics()
        return fm.lineSpacing()

    def _update_height(self) -> None:
        """Update text edit height based on content and row settings."""
        line_h = self._line_height()
        # Account for document margin and widget frame
        doc_margin = int(self._text_edit.document().documentMargin())
        frame = self._text_edit.frameWidth() * 2

        if self._auto_grow:
            doc = self._text_edit.document()
            line_count = max(doc.blockCount(), self._rows)
            if self._max_rows is not None:
                line_count = min(line_count, self._max_rows)
        else:
            line_count = self._rows

        height = line_h * line_count + doc_margin * 2 + frame
        self._text_edit.setFixedHeight(height)

    def _on_text_changed(self) -> None:
        """Handle text content change."""
        if self._auto_grow:
            self._update_height()
        self.text_changed.emit(self._text_edit.toPlainText())

    def _apply_theme(self) -> None:
        """Apply current theme."""
        if not self.theme_manager or not self.theme_manager.current:
            return

        c = self.theme_manager.current.colors
        f = self.theme_manager.current.fonts

        border_color = c.error if self._error else c.border

        self._text_edit.setStyleSheet(
            f"""
            QPlainTextEdit {{
                background-color: {c.background_secondary};
                color: {c.foreground};
                border: 1px solid {border_color};
                border-radius: 2px;
                padding: 4px;
                font-family: {f.family};
                font-size: {f.size}px;
                selection-background-color: {c.selection};
            }}
            QPlainTextEdit:focus {{
                border-color: {c.accent};
            }}
            QPlainTextEdit:disabled {{
                color: {c.foreground_muted};
                background-color: {c.background_tertiary};
            }}
            """
        )

        self._error_label.setStyleSheet(f"color: {c.error}; font-size: 11px;")

    def _on_theme_changed(self, theme) -> None:
        """Handle theme change."""
        self._apply_theme()
