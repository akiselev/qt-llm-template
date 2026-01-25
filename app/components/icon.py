"""Icon widget using Font Awesome Unicode codepoints."""

import logging
from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QPixmap, QIcon, QPainter
from PySide6.QtWidgets import QLabel

logger = logging.getLogger(__name__)


ICON_MAP = {
    "folder": "\uf07b",
    "file": "\uf15b",
    "search": "\uf002",
    "gear": "\uf013",
    "settings": "\uf013",
    "terminal": "\uf120",
    "output": "\uf0ce",
    "problems": "\uf071",
    "bug": "\uf188",
    "extensions": "\uf12e",
    "account": "\uf007",
    "home": "\uf015",
    "code": "\uf121",
    "git": "\uf1d3",
    "source-control": "\uf1d3",
    "debug": "\uf188",
    "run": "\uf04b",
    "stop": "\uf04d",
    "refresh": "\uf021",
    "close": "\uf00d",
    "check": "\uf00c",
    "plus": "\uf067",
    "minus": "\uf068",
    "arrow-left": "\uf060",
    "arrow-right": "\uf061",
    "arrow-up": "\uf062",
    "arrow-down": "\uf063",
}


class Icon(QLabel):
    """Icon widget that renders Font Awesome icons.

    Usage:
        # Basic usage
        icon = Icon("folder", size=16)

        # With custom color
        icon = Icon("folder", size=24, color="#ff0000")

        # As QPixmap
        pixmap = Icon.as_pixmap("folder", 16, "#00ff00")

        # As QIcon
        qicon = Icon.as_qicon("folder", 16)
    """

    def __init__(
        self,
        name: str,
        size: int = 16,
        color: Optional[str] = None,
        parent=None,
    ):
        """Initialize icon widget.

        Args:
            name: Icon name from ICON_MAP
            size: Icon size in pixels
            color: Icon color (hex string) or None for default
            parent: Parent widget
        """
        super().__init__(parent)
        self.icon_name = name
        self.icon_size = size
        self.icon_color = color
        self._render()

    def _render(self) -> None:
        """Render the icon using QFont."""
        char = ICON_MAP.get(self.icon_name, "?")

        font = QFont("Font Awesome 6 Free", self.icon_size)
        font.setStyleHint(QFont.StyleHint.SansSerif)
        self.setFont(font)
        self.setText(char)

        if font.family() != "Font Awesome 6 Free":
            logger.warning(
                f"Font Awesome 6 Free not resolved, using fallback font: {font.family()}. "
                f"Icons may render as '?' characters. See app/resources/__init__.py"
            )

        if self.icon_color:
            self.setStyleSheet(f"color: {self.icon_color};")

        self.setAlignment(Qt.AlignmentFlag.AlignCenter)

    @staticmethod
    def as_pixmap(name: str, size: int = 16, color: Optional[str] = None) -> QPixmap:
        """Render icon as QPixmap.

        Args:
            name: Icon name from ICON_MAP
            size: Icon size in pixels
            color: Icon color (hex string) or None for default

        Returns:
            QPixmap with rendered icon
        """
        char = ICON_MAP.get(name, "?")

        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(pixmap)
        font = QFont("Font Awesome 6 Free", size)
        font.setStyleHint(QFont.StyleHint.SansSerif)
        painter.setFont(font)

        if font.family() != "Font Awesome 6 Free":
            logger.warning(
                f"Font Awesome 6 Free not resolved, using fallback font: {font.family()}. "
                f"Icons may render as '?' characters. See app/resources/__init__.py"
            )

        if color:
            from PySide6.QtGui import QColor

            painter.setPen(QColor(color))

        painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, char)
        painter.end()

        return pixmap

    @staticmethod
    def as_qicon(name: str, size: int = 16, color: Optional[str] = None) -> QIcon:
        """Render icon as QIcon.

        Args:
            name: Icon name from ICON_MAP
            size: Icon size in pixels
            color: Icon color (hex string) or None for default

        Returns:
            QIcon with rendered icon
        """
        pixmap = Icon.as_pixmap(name, size, color)
        return QIcon(pixmap)
