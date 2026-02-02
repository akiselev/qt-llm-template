"""StatusBar component with left/right sections and clickable items."""

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QLabel,
)

from app.config import StatusBarState
from app.core.events import EventBus, StatusBarItemClicked
from app.core.state import StateManager
from app.theme.manager import ThemeManager


@dataclass
class StatusBarItem:
    """Status bar item definition.

    Attributes:
        id: Unique identifier for this item
        text: Display text
        tooltip: Tooltip text
        icon: Optional icon name
        alignment: "left" or "right"
        priority: Higher values are further from the edge
        command: Optional command identifier to run on click
        visible: Whether the item is visible

    Usage:
        item = StatusBarItem(
            id="branch",
            text="main",
            tooltip="Current branch",
            icon="code-branch",
            alignment="left",
            priority=0,
        )
    """

    id: str
    text: str
    tooltip: str = ""
    icon: str = ""
    alignment: str = "left"
    priority: int = 0
    command: str = ""
    visible: bool = True


class StatusBar(QWidget):
    """Status bar with left/right sections and clickable items.

    Provides a VSCode-style status bar at the bottom of the window with
    left-aligned and right-aligned items, temporary messages, background
    color changes, and priority-based ordering.

    Usage:
        status_bar = StatusBar(event_bus, state_manager, theme_manager)
        status_bar.add_item(StatusBarItem("branch", "main", alignment="left"))
        status_bar.add_item(StatusBarItem("encoding", "UTF-8", alignment="right"))
        status_bar.update_item("branch", text="develop")
        status_bar.show_message("File saved", timeout=3000)
        status_bar.set_background_color("#007acc")
    """

    # Fixed height matching VSCode status bar
    HEIGHT = 22

    def __init__(
        self,
        event_bus: EventBus,
        state_manager: StateManager,
        theme_manager: ThemeManager,
        parent=None,
    ):
        """Initialize status bar.

        Args:
            event_bus: Event bus for publishing item click events
            state_manager: State manager for persistence
            theme_manager: Theme manager for styling
            parent: Parent widget
        """
        super().__init__(parent)
        self.event_bus = event_bus
        self.state_manager = state_manager
        self.theme_manager = theme_manager

        self.status_bar_state = self.state_manager.create_slice(
            "status_bar", StatusBarState, StatusBarState()
        )

        self._items: Dict[str, StatusBarItem] = {}
        self._labels: Dict[str, QLabel] = {}
        self._background_color: str = ""
        self._message_timer: Optional[QTimer] = None

        self._setup_ui()
        self._apply_theme()
        self._restore_state()

        self.theme_manager.theme_changed.connect(self._on_theme_changed)

    def _setup_ui(self) -> None:
        """Setup UI layout with left and right sections."""
        self.setFixedHeight(self.HEIGHT)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 0, 8, 0)
        layout.setSpacing(0)

        self._left_section = QWidget()
        self._left_layout = QHBoxLayout(self._left_section)
        self._left_layout.setContentsMargins(0, 0, 0, 0)
        self._left_layout.setSpacing(12)
        layout.addWidget(self._left_section)

        layout.addStretch(1)

        self._message_label = QLabel()
        self._message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._message_label.hide()
        layout.addWidget(self._message_label)

        layout.addStretch(1)

        self._right_section = QWidget()
        self._right_layout = QHBoxLayout(self._right_section)
        self._right_layout.setContentsMargins(0, 0, 0, 0)
        self._right_layout.setSpacing(12)
        layout.addWidget(self._right_section)

    def add_item(self, item: StatusBarItem) -> None:
        """Add an item to the status bar.

        Items are inserted in priority order within their alignment section.
        Higher priority values are placed further from the edge.

        Args:
            item: Status bar item to add
        """
        self._items[item.id] = item

        label = QLabel(item.text)
        label.setToolTip(item.tooltip)
        label.setCursor(Qt.CursorShape.PointingHandCursor)
        label.mousePressEvent = lambda e, iid=item.id: self._on_item_clicked(iid)
        self._labels[item.id] = label

        if not item.visible:
            label.hide()

        self._insert_item_sorted(item, label)

    def update_item(self, item_id: str, **kwargs) -> None:
        """Update properties of an existing item.

        Args:
            item_id: ID of the item to update
            **kwargs: Properties to update (text, tooltip, visible, icon, priority)

        Usage:
            status_bar.update_item("branch", text="develop")
            status_bar.update_item("encoding", visible=False)
        """
        if item_id not in self._items:
            return

        item = self._items[item_id]
        label = self._labels[item_id]

        needs_reorder = "priority" in kwargs or "alignment" in kwargs
        old_alignment = item.alignment

        for key, value in kwargs.items():
            if hasattr(item, key):
                object.__setattr__(item, key, value)

        if "text" in kwargs:
            label.setText(item.text)
        if "tooltip" in kwargs:
            label.setToolTip(item.tooltip)
        if "visible" in kwargs:
            label.setVisible(item.visible)

        if needs_reorder:
            self._remove_label_from_layout(label, old_alignment)
            self._insert_item_sorted(item, label)

    def remove_item(self, item_id: str) -> None:
        """Remove an item from the status bar.

        Args:
            item_id: ID of the item to remove
        """
        if item_id not in self._items:
            return

        item = self._items[item_id]
        label = self._labels[item_id]

        self._remove_label_from_layout(label, item.alignment)
        label.deleteLater()

        del self._items[item_id]
        del self._labels[item_id]

    def show_message(self, message: str, timeout: int = 5000) -> None:
        """Show a temporary message in the center of the status bar.

        The message disappears after the specified timeout.

        Args:
            message: Message text to display
            timeout: Duration in milliseconds (0 for permanent until cleared)
        """
        self._message_label.setText(message)
        self._message_label.show()

        if self._message_timer is not None:
            self._message_timer.stop()
            self._message_timer.deleteLater()
            self._message_timer = None

        if timeout > 0:
            self._message_timer = QTimer(self)
            self._message_timer.setSingleShot(True)
            self._message_timer.timeout.connect(self.clear_message)
            self._message_timer.start(timeout)

    def clear_message(self) -> None:
        """Clear the temporary message."""
        self._message_label.hide()
        self._message_label.setText("")

        if self._message_timer is not None:
            self._message_timer.stop()
            self._message_timer.deleteLater()
            self._message_timer = None

    def set_background_color(self, color: str) -> None:
        """Set the status bar background color.

        Useful for indicating modes (e.g., blue for remote, orange for debug).
        Pass an empty string to reset to the theme default.

        Args:
            color: CSS color string, or empty string to reset
        """
        self._background_color = color
        self.status_bar_state.update(background_color=color)
        self._apply_theme()

    def _insert_item_sorted(self, item: StatusBarItem, label: QLabel) -> None:
        """Insert a label into the correct layout position based on priority.

        Lower priority values are closer to the edge. For left alignment,
        lower priority items come first. For right alignment, lower priority
        items come last (closer to the right edge).

        Args:
            item: The status bar item
            label: The QLabel widget to insert
        """
        layout = (
            self._left_layout if item.alignment == "left" else self._right_layout
        )

        # Collect items for this alignment, sorted by priority
        aligned_items = sorted(
            [i for i in self._items.values() if i.alignment == item.alignment],
            key=lambda i: i.priority,
        )

        # Find position of this item in the sorted list
        position = next(
            idx for idx, i in enumerate(aligned_items) if i.id == item.id
        )

        if item.alignment == "right":
            # Right section: lower priority = closer to right edge = later in layout
            position = len(aligned_items) - 1 - position

        layout.insertWidget(position, label)

    def _remove_label_from_layout(self, label: QLabel, alignment: str) -> None:
        """Remove a label from its current layout.

        Args:
            label: The QLabel to remove
            alignment: The alignment section to remove from
        """
        layout = (
            self._left_layout if alignment == "left" else self._right_layout
        )
        layout.removeWidget(label)

    def _on_item_clicked(self, item_id: str) -> None:
        """Handle item click.

        Args:
            item_id: ID of clicked item
        """
        self.event_bus.publish(StatusBarItemClicked(item_id=item_id))

    def _apply_theme(self) -> None:
        """Apply current theme styling."""
        if not self.theme_manager.current:
            return

        c = self.theme_manager.current.colors
        f = self.theme_manager.current.fonts

        bg = self._background_color if self._background_color else c.accent
        # Use white foreground on accent-colored backgrounds for contrast
        fg = "#ffffff" if not self._background_color else "#ffffff"
        fg_secondary = "rgba(255, 255, 255, 0.7)"

        self.setStyleSheet(
            f"""
            StatusBar {{
                background-color: {bg};
                border-top: 1px solid {c.border};
            }}
            StatusBar QLabel {{
                color: {fg};
                font-family: "{f.family}";
                font-size: {f.size_small}px;
                padding: 0px 4px;
                background: transparent;
            }}
            StatusBar QLabel:hover {{
                background-color: rgba(255, 255, 255, 0.12);
            }}
            """
        )

    def _on_theme_changed(self, theme) -> None:
        """Handle theme change.

        Args:
            theme: New theme
        """
        self._apply_theme()

    def _restore_state(self) -> None:
        """Restore status bar state."""
        state = self.status_bar_state.state

        if state.background_color:
            self._background_color = state.background_color

        if not state.visible:
            self.hide()
