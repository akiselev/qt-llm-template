"""Theme manager for switching and applying themes."""

from typing import Dict, Optional

from PySide6.QtCore import QObject, Signal

from app.theme.base import Theme


def generate_qss(theme: Theme) -> str:
    """Generate Qt stylesheet (QSS) from theme.

    Args:
        theme: Theme to convert to QSS

    Returns:
        QSS stylesheet string
    """
    c = theme.colors
    f = theme.fonts
    s = theme.spacing

    return f"""
    QMainWindow {{
        background-color: {c.background};
        color: {c.foreground};
        font-family: "{f.family}";
        font-size: {f.size}pt;
    }}

    QWidget {{
        background-color: {c.background};
        color: {c.foreground};
        border: none;
    }}

    QLabel {{
        background-color: transparent;
        color: {c.foreground};
    }}

    QPushButton {{
        background-color: {c.background_secondary};
        color: {c.foreground};
        border: 1px solid {c.border};
        padding: {s.sm}px {s.md}px;
        border-radius: 2px;
    }}

    QPushButton:hover {{
        background-color: {c.background_tertiary};
        border-color: {c.border_light};
    }}

    QPushButton:pressed {{
        background-color: {c.accent_pressed};
        border-color: {c.accent};
    }}

    QLineEdit, QTextEdit, QPlainTextEdit {{
        background-color: {c.background_secondary};
        color: {c.foreground};
        border: 1px solid {c.border};
        padding: {s.sm}px;
        selection-background-color: {c.selection};
    }}

    QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {{
        border-color: {c.accent};
    }}

    QMenuBar {{
        background-color: {c.background_secondary};
        color: {c.foreground};
        border-bottom: 1px solid {c.border};
    }}

    QMenuBar::item {{
        background-color: transparent;
        padding: {s.sm}px {s.md}px;
    }}

    QMenuBar::item:selected {{
        background-color: {c.background_tertiary};
    }}

    QMenu {{
        background-color: {c.background_secondary};
        color: {c.foreground};
        border: 1px solid {c.border};
    }}

    QMenu::item {{
        padding: {s.sm}px {s.lg}px;
    }}

    QMenu::item:selected {{
        background-color: {c.accent};
    }}

    QSplitter::handle {{
        background-color: {c.border};
    }}

    QSplitter::handle:horizontal {{
        width: 1px;
    }}

    QSplitter::handle:vertical {{
        height: 1px;
    }}
    """


class ThemeManager(QObject):
    """Manages theme registration and switching.

    Usage:
        theme_manager = ThemeManager()
        theme_manager.register(dark_theme)
        theme_manager.set_theme("dark")
        qss = theme_manager.get_qss()
    """

    theme_changed = Signal(Theme)

    def __init__(self, parent: Optional[QObject] = None):
        super().__init__(parent)
        self._themes: Dict[str, Theme] = {}
        self._current: Optional[Theme] = None

    def register(self, theme: Theme) -> None:
        """Register a theme.

        Args:
            theme: Theme to register
        """
        self._themes[theme.name] = theme

    def set_theme(self, name: str) -> None:
        """Switch to a theme by name.

        Args:
            name: Theme name

        Raises:
            KeyError: If theme not found
        """
        if name not in self._themes:
            available = ", ".join(self._themes.keys())
            raise KeyError(
                f"Theme '{name}' not found. Available themes: {available}"
            )
        self._current = self._themes[name]
        self.theme_changed.emit(self._current)

    @property
    def current(self) -> Optional[Theme]:
        """Get current theme."""
        return self._current

    def get_qss(self) -> str:
        """Generate QSS for current theme.

        Returns:
            QSS stylesheet string or empty if no theme set
        """
        if not self._current:
            return ""
        return generate_qss(self._current)
