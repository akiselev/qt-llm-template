"""ActivityBar component for sidebar panel navigation."""

from dataclasses import dataclass
from typing import Dict, Optional

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QVBoxLayout, QToolButton

from app.components.icon import Icon
from app.core.events import EventBus, ActivityBarItemClicked
from app.theme.manager import ThemeManager


@dataclass
class ActivityBarItem:
    """Activity bar item definition.

    Attributes:
        id: Unique identifier for this item
        icon: Icon name from Icon.ICON_MAP
        tooltip: Tooltip text
        badge: Optional badge count
    """

    id: str
    icon: str
    tooltip: str
    badge: Optional[int] = None


class ActivityBar(QWidget):
    """Activity bar for sidebar panel navigation.

    Usage:
        activity_bar = ActivityBar(event_bus, theme_manager)
        activity_bar.add_item(ActivityBarItem("files", "folder", "Explorer"))
        activity_bar.set_selected("files")
        activity_bar.set_badge("files", 5)
    """

    def __init__(
        self, event_bus: EventBus, theme_manager: ThemeManager, parent=None
    ):
        """Initialize activity bar.

        Args:
            event_bus: Event bus for publishing events
            theme_manager: Theme manager for styling
            parent: Parent widget
        """
        super().__init__(parent)
        self.event_bus = event_bus
        self.theme_manager = theme_manager

        self._items: list[ActivityBarItem] = []
        self._selected: Optional[str] = None
        self._buttons: Dict[str, QToolButton] = {}

        self._setup_ui()
        self._apply_theme()

        self.theme_manager.theme_changed.connect(self._on_theme_changed)

    def _setup_ui(self) -> None:
        """Setup UI layout."""
        self.setFixedWidth(48)

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)
        # Bottom stretch aligns items to top (VSCode standard)
        self.layout.addStretch()

    def add_item(self, item: ActivityBarItem) -> None:
        """Add an item to the activity bar.

        Args:
            item: Activity bar item to add
        """
        self._items.append(item)

        button = QToolButton()
        button.setFixedSize(48, 48)
        button.setToolTip(item.tooltip)
        button.setCheckable(True)

        icon_widget = Icon(item.icon, size=24)
        button.setIcon(Icon.as_qicon(item.icon, 24))
        button.setIconSize(icon_widget.sizeHint())

        button.clicked.connect(lambda checked, iid=item.id: self._on_button_clicked(iid))

        self._buttons[item.id] = button
        self.layout.insertWidget(self.layout.count() - 1, button)

        if item.badge is not None:
            self.set_badge(item.id, item.badge)

    def set_selected(self, item_id: str) -> None:
        """Set the selected item.

        Args:
            item_id: ID of item to select
        """
        self._selected = item_id

        for iid, button in self._buttons.items():
            button.setChecked(iid == item_id)

    def set_badge(self, item_id: str, count: int) -> None:
        """Set badge count for an item.

        Args:
            item_id: ID of item
            count: Badge count (0 hides badge)
        """
        if item_id not in self._buttons:
            return

        for item in self._items:
            if item.id == item_id:
                item.badge = count if count > 0 else None
                break

        button = self._buttons[item_id]
        if count > 0:
            button.setText(f"({count})")
        else:
            button.setText("")

    def _on_button_clicked(self, item_id: str) -> None:
        """Handle button click.

        Args:
            item_id: ID of clicked item
        """
        self.set_selected(item_id)
        self.event_bus.publish(ActivityBarItemClicked(item_id=item_id))

    def _apply_theme(self) -> None:
        """Apply current theme."""
        if not self.theme_manager.current:
            return

        c = self.theme_manager.current.colors

        self.setStyleSheet(
            f"""
            ActivityBar {{
                background-color: {c.background_secondary};
                border-right: 1px solid {c.border};
            }}
            QToolButton {{
                background-color: transparent;
                border: none;
                color: {c.foreground_secondary};
            }}
            QToolButton:hover {{
                background-color: {c.background_tertiary};
            }}
            QToolButton:checked {{
                background-color: {c.background};
                color: {c.foreground};
                border-left: 2px solid {c.accent};
            }}
            """
        )

    def _on_theme_changed(self, theme) -> None:
        """Handle theme change.

        Args:
            theme: New theme
        """
        self._apply_theme()
