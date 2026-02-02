"""Tree view component with virtual scrolling and expand/collapse."""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from PySide6.QtCore import QPoint, QRect, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QFontMetrics, QKeyEvent, QMouseEvent, QPainter
from PySide6.QtWidgets import QAbstractScrollArea

from app.components.icon import ICON_MAP
from app.theme.manager import ThemeManager


@dataclass
class TreeItem:
    """Data model for a tree node.

    Usage:
        item = TreeItem(
            id="src",
            label="src",
            icon="folder",
            children=[
                TreeItem(id="main.py", label="main.py", icon="file"),
            ],
            expanded=True,
        )

    Args:
        id: Unique identifier for the item
        label: Display text
        icon: Icon name from ICON_MAP (optional)
        children: Child TreeItems (optional)
        data: Arbitrary user data attached to the item
        expanded: Whether children are visible
        selectable: Whether this item can be selected
    """

    id: str
    label: str
    icon: Optional[str] = None
    children: Optional[List["TreeItem"]] = None
    data: Any = None
    expanded: bool = False
    selectable: bool = True


@dataclass
class _FlatRow:
    """Internal flattened representation of a visible tree row."""

    item: TreeItem
    depth: int
    has_children: bool


class Tree(QAbstractScrollArea):
    """Tree view widget with virtual scrolling, expand/collapse, and selection.

    Renders a hierarchical tree of items. Uses custom painting with virtual
    scrolling so only visible rows are drawn, supporting large datasets.

    Usage:
        tree = Tree(theme_manager=theme_manager, show_root=True)
        tree.set_items([
            TreeItem(id="root", label="Root", children=[
                TreeItem(id="child1", label="Child 1"),
                TreeItem(id="child2", label="Child 2"),
            ], expanded=True),
        ])
        tree.item_selected.connect(lambda item_id: print(f"Selected: {item_id}"))
        tree.item_activated.connect(lambda item_id: print(f"Activated: {item_id}"))

    Signals:
        item_selected: Emitted when an item is selected (single click). Payload: item_id.
        item_activated: Emitted on double-click or Enter. Payload: item_id.
        item_expanded: Emitted when a node is expanded. Payload: item_id.
        item_collapsed: Emitted when a node is collapsed. Payload: item_id.
        context_menu_requested: Emitted on right-click. Payload: (item_id, QPoint).
    """

    item_selected = Signal(str)
    item_activated = Signal(str)
    item_expanded = Signal(str)
    item_collapsed = Signal(str)
    context_menu_requested = Signal(str, QPoint)

    # Layout constants
    ROW_HEIGHT = 24
    INDENT_WIDTH = 20
    ICON_SIZE = 14
    ARROW_AREA_WIDTH = 20

    def __init__(
        self,
        show_root: bool = True,
        multi_select: bool = False,
        theme_manager: Optional[ThemeManager] = None,
        parent=None,
    ):
        """Initialize tree view.

        Args:
            show_root: Whether to show root-level items (if False, starts from children)
            multi_select: Enable multi-select with Ctrl/Shift
            theme_manager: Theme manager for styling
            parent: Parent widget
        """
        super().__init__(parent)
        self.theme_manager = theme_manager
        self._show_root = show_root
        self._multi_select = multi_select

        self._items: List[TreeItem] = []
        self._flat_rows: List[_FlatRow] = []
        self._item_map: Dict[str, TreeItem] = {}

        self._selected_ids: List[str] = []
        self._focused_index: int = -1
        self._hover_index: int = -1
        self._last_click_index: int = -1  # For shift-select range

        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMouseTracking(True)
        self.viewport().setMouseTracking(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        self._apply_theme()
        if theme_manager:
            theme_manager.theme_changed.connect(self._on_theme_changed)

    # ── Public API ──────────────────────────────────────────────

    def set_items(self, items: List[TreeItem]) -> None:
        """Set the tree items.

        Replaces all current items and rebuilds the internal model.

        Args:
            items: Root-level tree items
        """
        self._items = items
        self._selected_ids = []
        self._focused_index = -1
        self._hover_index = -1
        self._rebuild()

    def get_selected(self) -> List[str]:
        """Get list of selected item IDs.

        Returns:
            List of selected item ID strings
        """
        return list(self._selected_ids)

    def set_selected(self, item_ids: List[str]) -> None:
        """Set selected items by ID.

        Args:
            item_ids: List of item IDs to select
        """
        self._selected_ids = [
            iid for iid in item_ids if iid in self._item_map
        ]
        if self._selected_ids:
            self._focused_index = self._index_of(self._selected_ids[-1])
        self.viewport().update()

    def expand_item(self, item_id: str) -> None:
        """Expand a tree node.

        Args:
            item_id: ID of the item to expand
        """
        item = self._item_map.get(item_id)
        if item and item.children and not item.expanded:
            item.expanded = True
            self._rebuild()
            self.item_expanded.emit(item_id)

    def collapse_item(self, item_id: str) -> None:
        """Collapse a tree node.

        Args:
            item_id: ID of the item to collapse
        """
        item = self._item_map.get(item_id)
        if item and item.children and item.expanded:
            item.expanded = False
            self._rebuild()
            self.item_collapsed.emit(item_id)

    def expand_all(self) -> None:
        """Expand all tree nodes."""
        self._set_all_expanded(True)
        self._rebuild()

    def collapse_all(self) -> None:
        """Collapse all tree nodes."""
        self._set_all_expanded(False)
        self._rebuild()

    def reveal_item(self, item_id: str) -> None:
        """Expand parents and scroll to make an item visible.

        Args:
            item_id: ID of the item to reveal
        """
        # Walk up the tree expanding ancestors
        parent_chain = self._find_parent_chain(item_id)
        for parent in parent_chain:
            if not parent.expanded:
                parent.expanded = True
        self._rebuild()

        idx = self._index_of(item_id)
        if idx >= 0:
            self._scroll_to_index(idx)
            self.viewport().update()

    # ── Internal model ──────────────────────────────────────────

    def _rebuild(self) -> None:
        """Flatten the tree into visible rows and update scrollbar."""
        self._flat_rows = []
        self._item_map = {}
        start_items = self._items
        start_depth = 0

        if not self._show_root:
            # If show_root is False, show children of top-level items
            for root in self._items:
                self._item_map[root.id] = root
                if root.children:
                    for child in root.children:
                        self._flatten(child, 0)
        else:
            for item in start_items:
                self._flatten(item, start_depth)

        self._update_scrollbar()
        self.viewport().update()

    def _flatten(self, item: TreeItem, depth: int) -> None:
        """Recursively flatten visible items.

        Args:
            item: Current tree item
            depth: Current nesting depth
        """
        self._item_map[item.id] = item
        has_children = bool(item.children)
        self._flat_rows.append(_FlatRow(item=item, depth=depth, has_children=has_children))

        if has_children and item.expanded:
            for child in item.children:
                self._flatten(child, depth + 1)

    def _update_scrollbar(self) -> None:
        """Update vertical scrollbar range based on content."""
        total_height = len(self._flat_rows) * self.ROW_HEIGHT
        visible_height = self.viewport().height()
        self.verticalScrollBar().setRange(0, max(0, total_height - visible_height))
        self.verticalScrollBar().setPageStep(visible_height)
        self.verticalScrollBar().setSingleStep(self.ROW_HEIGHT)

    def _index_of(self, item_id: str) -> int:
        """Get flat row index of an item.

        Args:
            item_id: Item ID to find

        Returns:
            Index in flat rows, or -1 if not visible
        """
        for i, row in enumerate(self._flat_rows):
            if row.item.id == item_id:
                return i
        return -1

    def _scroll_to_index(self, index: int) -> None:
        """Scroll to make an index visible.

        Args:
            index: Row index to scroll to
        """
        if index < 0:
            return
        y = index * self.ROW_HEIGHT
        vp_height = self.viewport().height()
        scroll_y = self.verticalScrollBar().value()

        if y < scroll_y:
            self.verticalScrollBar().setValue(y)
        elif y + self.ROW_HEIGHT > scroll_y + vp_height:
            self.verticalScrollBar().setValue(y + self.ROW_HEIGHT - vp_height)

    def _set_all_expanded(self, expanded: bool) -> None:
        """Recursively set expanded state on all items.

        Args:
            expanded: Whether to expand or collapse
        """
        def _walk(items: List[TreeItem]) -> None:
            for item in items:
                if item.children:
                    item.expanded = expanded
                    _walk(item.children)

        _walk(self._items)

    def _find_parent_chain(self, item_id: str) -> List[TreeItem]:
        """Find all ancestors of an item.

        Args:
            item_id: Target item ID

        Returns:
            List of ancestor TreeItems (root first), excluding the item itself
        """
        chain: List[TreeItem] = []

        def _search(items: List[TreeItem], path: List[TreeItem]) -> bool:
            for item in items:
                if item.id == item_id:
                    chain.extend(path)
                    return True
                if item.children:
                    if _search(item.children, path + [item]):
                        return True
            return False

        _search(self._items, [])
        return chain

    # ── Painting ────────────────────────────────────────────────

    def paintEvent(self, event) -> None:
        """Paint visible tree rows with virtual scrolling."""
        painter = QPainter(self.viewport())
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        vp_rect = self.viewport().rect()
        scroll_y = self.verticalScrollBar().value()

        # Determine visible row range
        first_visible = scroll_y // self.ROW_HEIGHT
        last_visible = (scroll_y + vp_rect.height()) // self.ROW_HEIGHT + 1
        last_visible = min(last_visible, len(self._flat_rows))

        # Resolve theme colors
        c = self._colors()

        font = painter.font()
        font.setPointSize(c["font_size"])
        font.setFamily(c["font_family"])
        painter.setFont(font)

        fm = QFontMetrics(font)

        for i in range(first_visible, last_visible):
            row = self._flat_rows[i]
            y = i * self.ROW_HEIGHT - scroll_y

            row_rect = QRect(0, y, vp_rect.width(), self.ROW_HEIGHT)

            # Background: selection / hover / focus
            is_selected = row.item.id in self._selected_ids
            is_hovered = i == self._hover_index
            is_focused = i == self._focused_index

            if is_selected:
                if self.hasFocus():
                    painter.fillRect(row_rect, QColor(c["selection"]))
                else:
                    painter.fillRect(row_rect, QColor(c["selection_inactive"]))
            elif is_hovered:
                painter.fillRect(row_rect, QColor(c["hover"]))

            # Focus indicator (thin left border)
            if is_focused and self.hasFocus():
                painter.fillRect(
                    QRect(0, y, 2, self.ROW_HEIGHT),
                    QColor(c["accent"]),
                )

            # Horizontal offset based on depth
            x = row.depth * self.INDENT_WIDTH

            # Arrow indicator for expandable items
            if row.has_children:
                arrow_char = (
                    ICON_MAP.get("arrow-down", "\uf063")
                    if row.item.expanded
                    else ICON_MAP.get("arrow-right", "\uf061")
                )
                arrow_font = QFont("Font Awesome 6 Free", 8)
                arrow_font.setStyleHint(QFont.StyleHint.SansSerif)
                painter.save()
                painter.setFont(arrow_font)
                painter.setPen(QColor(c["foreground_secondary"]))
                arrow_rect = QRect(x, y, self.ARROW_AREA_WIDTH, self.ROW_HEIGHT)
                painter.drawText(
                    arrow_rect,
                    Qt.AlignmentFlag.AlignCenter,
                    arrow_char,
                )
                painter.restore()

            x += self.ARROW_AREA_WIDTH

            # Item icon
            if row.item.icon and row.item.icon in ICON_MAP:
                icon_char = ICON_MAP[row.item.icon]
                icon_font = QFont("Font Awesome 6 Free", self.ICON_SIZE - 4)
                icon_font.setStyleHint(QFont.StyleHint.SansSerif)
                painter.save()
                painter.setFont(icon_font)
                painter.setPen(QColor(c["foreground_secondary"]))
                icon_rect = QRect(x, y, self.ICON_SIZE + 4, self.ROW_HEIGHT)
                painter.drawText(
                    icon_rect,
                    Qt.AlignmentFlag.AlignCenter,
                    icon_char,
                )
                painter.restore()
                x += self.ICON_SIZE + 8

            # Label text
            text_color = c["foreground"] if row.item.selectable else c["foreground_muted"]
            painter.setPen(QColor(text_color))
            text_rect = QRect(x, y, vp_rect.width() - x - 4, self.ROW_HEIGHT)
            elided = fm.elidedText(row.item.label, Qt.TextElideMode.ElideRight, text_rect.width())
            painter.drawText(
                text_rect,
                Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                elided,
            )

        painter.end()

    def _colors(self) -> Dict[str, Any]:
        """Get resolved color values from theme or defaults.

        Returns:
            Dict of color/font values for painting
        """
        if self.theme_manager and self.theme_manager.current:
            c = self.theme_manager.current.colors
            f = self.theme_manager.current.fonts
            return {
                "background": c.background,
                "foreground": c.foreground,
                "foreground_secondary": c.foreground_secondary,
                "foreground_muted": c.foreground_muted,
                "selection": c.selection,
                "selection_inactive": c.selection_inactive,
                "hover": c.background_tertiary,
                "accent": c.accent,
                "border": c.border,
                "font_size": f.size,
                "font_family": f.family,
            }
        # Fallback defaults (dark theme)
        return {
            "background": "#1e1e1e",
            "foreground": "#cccccc",
            "foreground_secondary": "#858585",
            "foreground_muted": "#6e6e6e",
            "selection": "#094771",
            "selection_inactive": "#3a3d41",
            "hover": "#2d2d30",
            "accent": "#007acc",
            "border": "#3e3e42",
            "font_size": 13,
            "font_family": "Segoe UI",
        }

    # ── Events ──────────────────────────────────────────────────

    def resizeEvent(self, event) -> None:
        """Update scrollbar on resize."""
        super().resizeEvent(event)
        self._update_scrollbar()

    def mousePressEvent(self, event: QMouseEvent) -> None:
        """Handle mouse press for selection and expand/collapse."""
        if event.button() == Qt.MouseButton.RightButton:
            idx = self._index_at_pos(event.position().toPoint())
            if 0 <= idx < len(self._flat_rows):
                row = self._flat_rows[idx]
                self.context_menu_requested.emit(
                    row.item.id, self.viewport().mapToGlobal(event.position().toPoint())
                )
            return

        if event.button() != Qt.MouseButton.LeftButton:
            return

        idx = self._index_at_pos(event.position().toPoint())
        if idx < 0 or idx >= len(self._flat_rows):
            return

        row = self._flat_rows[idx]

        # Check if click is on the arrow area
        arrow_x_start = row.depth * self.INDENT_WIDTH
        arrow_x_end = arrow_x_start + self.ARROW_AREA_WIDTH
        click_x = event.position().x()

        if row.has_children and arrow_x_start <= click_x <= arrow_x_end:
            self._toggle_expand(idx)
            return

        # Selection
        if not row.item.selectable:
            return

        if self._multi_select and event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            # Toggle selection
            if row.item.id in self._selected_ids:
                self._selected_ids.remove(row.item.id)
            else:
                self._selected_ids.append(row.item.id)
        elif self._multi_select and event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
            # Range select
            anchor = self._last_click_index if self._last_click_index >= 0 else 0
            start, end = min(anchor, idx), max(anchor, idx)
            self._selected_ids = [
                self._flat_rows[i].item.id
                for i in range(start, end + 1)
                if self._flat_rows[i].item.selectable
            ]
        else:
            self._selected_ids = [row.item.id]

        self._focused_index = idx
        self._last_click_index = idx
        self.viewport().update()
        self.item_selected.emit(row.item.id)

    def mouseDoubleClickEvent(self, event: QMouseEvent) -> None:
        """Handle double-click for item activation."""
        if event.button() != Qt.MouseButton.LeftButton:
            return

        idx = self._index_at_pos(event.position().toPoint())
        if 0 <= idx < len(self._flat_rows):
            row = self._flat_rows[idx]
            if row.has_children:
                self._toggle_expand(idx)
            else:
                self.item_activated.emit(row.item.id)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        """Track hover index."""
        idx = self._index_at_pos(event.position().toPoint())
        if idx != self._hover_index:
            self._hover_index = idx
            self.viewport().update()

    def leaveEvent(self, event) -> None:
        """Clear hover on mouse leave."""
        self._hover_index = -1
        self.viewport().update()

    def keyPressEvent(self, event: QKeyEvent) -> None:
        """Handle keyboard navigation."""
        if not self._flat_rows:
            return

        key = event.key()

        if key == Qt.Key.Key_Up:
            self._move_focus(-1)
        elif key == Qt.Key.Key_Down:
            self._move_focus(1)
        elif key == Qt.Key.Key_Right:
            if 0 <= self._focused_index < len(self._flat_rows):
                row = self._flat_rows[self._focused_index]
                if row.has_children and not row.item.expanded:
                    self._toggle_expand(self._focused_index)
                elif row.has_children and row.item.expanded:
                    self._move_focus(1)
        elif key == Qt.Key.Key_Left:
            if 0 <= self._focused_index < len(self._flat_rows):
                row = self._flat_rows[self._focused_index]
                if row.has_children and row.item.expanded:
                    self._toggle_expand(self._focused_index)
                elif row.depth > 0:
                    # Move to parent
                    parent_chain = self._find_parent_chain(row.item.id)
                    if parent_chain:
                        parent_idx = self._index_of(parent_chain[-1].id)
                        if parent_idx >= 0:
                            self._focused_index = parent_idx
                            self._select_focused()
                            self._scroll_to_index(parent_idx)
                            self.viewport().update()
        elif key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if 0 <= self._focused_index < len(self._flat_rows):
                row = self._flat_rows[self._focused_index]
                if row.has_children:
                    self._toggle_expand(self._focused_index)
                else:
                    self.item_activated.emit(row.item.id)
        elif key == Qt.Key.Key_Space:
            if 0 <= self._focused_index < len(self._flat_rows):
                self._select_focused()
        elif key == Qt.Key.Key_Home:
            self._focused_index = 0
            self._select_focused()
            self._scroll_to_index(0)
            self.viewport().update()
        elif key == Qt.Key.Key_End:
            self._focused_index = len(self._flat_rows) - 1
            self._select_focused()
            self._scroll_to_index(self._focused_index)
            self.viewport().update()
        else:
            super().keyPressEvent(event)

    def _move_focus(self, delta: int) -> None:
        """Move focus up or down.

        Args:
            delta: Number of rows to move (+1 down, -1 up)
        """
        new_idx = max(0, min(len(self._flat_rows) - 1, self._focused_index + delta))
        if new_idx != self._focused_index:
            self._focused_index = new_idx
            self._select_focused()
            self._scroll_to_index(new_idx)
            self.viewport().update()

    def _select_focused(self) -> None:
        """Select the currently focused item."""
        if 0 <= self._focused_index < len(self._flat_rows):
            row = self._flat_rows[self._focused_index]
            if row.item.selectable:
                self._selected_ids = [row.item.id]
                self._last_click_index = self._focused_index
                self.item_selected.emit(row.item.id)

    def _toggle_expand(self, index: int) -> None:
        """Toggle expand/collapse for a row.

        Args:
            index: Flat row index
        """
        row = self._flat_rows[index]
        if not row.has_children:
            return

        row.item.expanded = not row.item.expanded
        if row.item.expanded:
            self.item_expanded.emit(row.item.id)
        else:
            self.item_collapsed.emit(row.item.id)
        self._rebuild()

    def _index_at_pos(self, pos: QPoint) -> int:
        """Get the flat row index at a viewport position.

        Args:
            pos: Point in viewport coordinates

        Returns:
            Row index, or -1 if out of range
        """
        scroll_y = self.verticalScrollBar().value()
        idx = (pos.y() + scroll_y) // self.ROW_HEIGHT
        if 0 <= idx < len(self._flat_rows):
            return idx
        return -1

    # ── Theming ─────────────────────────────────────────────────

    def _apply_theme(self) -> None:
        """Apply current theme to the scroll area."""
        c = self._colors()
        self.setStyleSheet(
            f"""
            Tree {{
                background-color: {c['background']};
                border: none;
            }}
            QScrollBar:vertical {{
                background-color: {c['background']};
                width: 10px;
            }}
            QScrollBar::handle:vertical {{
                background-color: {c['foreground_secondary']};
                min-height: 20px;
                border-radius: 5px;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
            """
        )
        self.viewport().update()

    def _on_theme_changed(self, theme) -> None:
        """Handle theme change.

        Args:
            theme: New theme
        """
        self._apply_theme()

    def sizeHint(self) -> QSize:
        """Preferred size hint.

        Returns:
            Default size hint for the tree widget
        """
        return QSize(250, 400)
