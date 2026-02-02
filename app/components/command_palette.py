"""Command Palette for keyboard-driven command execution.

VSCode-style command palette with fuzzy search, category grouping,
keyboard navigation, recently-used tracking, and prefix modes.
"""

from dataclasses import dataclass
from typing import Callable, Dict, List, Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.core.events import Event, EventBus
from app.theme.manager import ThemeManager


@dataclass(frozen=True)
class CommandExecuted(Event):
    """Event emitted when a command is executed via the palette.

    Attributes:
        command_id: The ID of the executed command
    """

    command_id: str


@dataclass
class Command:
    """Command definition for the palette.

    Attributes:
        id: Unique command identifier (e.g. "theme.toggle")
        title: Display title (e.g. "Toggle Theme")
        category: Category for grouping (e.g. "Preferences")
        shortcut: Keyboard shortcut display string (e.g. "Ctrl+K Ctrl+T")
        callback: Function to execute when command is selected
        when: Optional condition; command is visible only when this returns True

    Usage:
        cmd = Command(
            id="theme.toggle",
            title="Toggle Theme",
            category="Preferences",
            shortcut="Ctrl+K Ctrl+T",
            callback=lambda: theme_manager.toggle(),
        )
    """

    id: str
    title: str
    category: str = ""
    shortcut: str = ""
    callback: Optional[Callable] = None
    when: Optional[Callable[[], bool]] = None


# Maximum number of recent commands to track
_MAX_RECENT = 20


class _CommandItemWidget(QWidget):
    """Custom widget for rendering a command in the results list.

    Shows category, title, and shortcut in a single row.
    """

    def __init__(
        self,
        command: Command,
        colors,
        fonts,
        parent=None,
    ):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(6)

        # Category + title label
        if command.category:
            display = f"{command.category}: {command.title}"
        else:
            display = command.title

        title_label = QLabel(display)
        title_label.setStyleSheet(
            f"color: {colors.foreground}; font-size: {fonts.size}px;"
        )
        layout.addWidget(title_label, 1)

        # Shortcut label (right-aligned)
        if command.shortcut:
            shortcut_label = QLabel(command.shortcut)
            shortcut_label.setStyleSheet(
                f"color: {colors.foreground_muted}; font-size: {fonts.size_small}px;"
            )
            shortcut_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            layout.addWidget(shortcut_label)


def _fuzzy_match(query: str, text: str) -> Optional[int]:
    """Perform fuzzy matching of query against text.

    Returns a score (lower is better) or None if no match.
    Scoring: exact substring match scores highest, then
    consecutive character matches, then scattered matches.

    Args:
        query: Search query (lowercase)
        text: Text to match against (will be lowered internally)

    Returns:
        Integer score (lower = better match) or None if no match
    """
    if not query:
        return 0

    text_lower = text.lower()

    # Exact substring match — best score
    idx = text_lower.find(query)
    if idx != -1:
        # Prefer matches at start of words
        return idx

    # Character-by-character fuzzy match
    qi = 0
    score = 0
    last_match = -1
    for ti, ch in enumerate(text_lower):
        if qi < len(query) and ch == query[qi]:
            # Penalize gaps between matched characters
            if last_match >= 0:
                gap = ti - last_match - 1
                score += gap
            qi += 1
            last_match = ti

    if qi == len(query):
        # All characters matched; add base penalty for being fuzzy
        return score + 100
    return None


class CommandPalette(QDialog):
    """VSCode-style command palette with fuzzy search.

    Supports prefix-based modes:
        ">" = commands (default)
        ""  = files / quick open (placeholder, emits prefix_changed)
        "@" = symbols (placeholder)
        "#" = workspace symbols (placeholder)
        ":" = go to line (placeholder)

    Usage:
        palette = CommandPalette(event_bus, theme_manager, parent=main_window)

        palette.register_command(Command(
            id="theme.toggle",
            title="Toggle Theme",
            category="Preferences",
            callback=toggle_theme,
        ))

        # Show with Ctrl+Shift+P
        palette.open()
    """

    command_executed = Signal(str)  # command_id
    prefix_changed = Signal(str)  # new prefix mode character

    def __init__(
        self,
        event_bus: EventBus,
        theme_manager: ThemeManager,
        parent=None,
    ):
        """Initialize the command palette.

        Args:
            event_bus: Event bus for publishing command execution events
            theme_manager: Theme manager for styling
            parent: Parent widget (typically MainWindow)
        """
        super().__init__(parent)
        self.event_bus = event_bus
        self.theme_manager = theme_manager

        self._commands: Dict[str, Command] = {}
        self._history: List[str] = []
        self._filtered: List[Command] = []
        self._prefix: str = ">"

        self._setup_ui()
        self._apply_theme()

        self.theme_manager.theme_changed.connect(self._on_theme_changed)

    def _setup_ui(self) -> None:
        """Build the palette UI: search input + results list."""
        self.setWindowFlags(
            Qt.WindowType.Popup | Qt.WindowType.FramelessWindowHint
        )
        self.setMinimumWidth(500)
        self.setMaximumHeight(400)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Search input
        self._input = QLineEdit()
        self._input.setPlaceholderText("Type a command...")
        self._input.textChanged.connect(self._on_text_changed)
        self._input.installEventFilter(self)
        layout.addWidget(self._input)

        # Results list
        self._list = QListWidget()
        self._list.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self._list.itemActivated.connect(self._on_item_activated)
        self._list.setMouseTracking(True)
        self._list.itemEntered.connect(self._on_item_entered)
        layout.addWidget(self._list)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def register_command(self, command: Command) -> None:
        """Register a command in the palette.

        Args:
            command: Command to register

        Usage:
            palette.register_command(Command(
                id="editor.format",
                title="Format Document",
                category="Editor",
                shortcut="Shift+Alt+F",
                callback=format_document,
            ))
        """
        self._commands[command.id] = command

    def unregister_command(self, command_id: str) -> None:
        """Remove a command from the palette.

        Args:
            command_id: ID of the command to remove
        """
        self._commands.pop(command_id, None)

    def get_recent_commands(self, limit: int = 10) -> List[str]:
        """Get recently executed command IDs.

        Args:
            limit: Maximum number to return

        Returns:
            List of command IDs, most recent first
        """
        return self._history[:limit]

    def open(self, prefix: str = ">") -> None:
        """Show the palette with the given prefix mode.

        Args:
            prefix: Mode prefix (">" for commands, "" for quick open, etc.)
        """
        self._prefix = prefix
        if prefix == ">":
            self._input.setPlaceholderText("Type a command...")
            self._input.setText("> ")
        elif prefix == ":":
            self._input.setPlaceholderText("Go to line...")
            self._input.setText(": ")
        elif prefix == "@":
            self._input.setPlaceholderText("Go to symbol...")
            self._input.setText("@ ")
        elif prefix == "#":
            self._input.setPlaceholderText("Search symbols...")
            self._input.setText("# ")
        else:
            self._input.setPlaceholderText("Search files...")
            self._input.setText("")

        self._update_results()
        self._position_palette()
        self.show()
        self._input.setFocus()
        # Place cursor at end so user types after prefix
        self._input.setCursorPosition(len(self._input.text()))

    def _position_palette(self) -> None:
        """Position the palette centered near the top of the parent window."""
        parent = self.parentWidget()
        if parent:
            pw = parent.width()
            px = parent.mapToGlobal(parent.rect().topLeft()).x()
            py = parent.mapToGlobal(parent.rect().topLeft()).y()

            width = min(600, int(pw * 0.6))
            self.setFixedWidth(width)
            x = px + (pw - width) // 2
            y = py + 40  # slight offset from top
            self.move(x, y)

    # ------------------------------------------------------------------
    # Filtering
    # ------------------------------------------------------------------

    def _visible_commands(self) -> List[Command]:
        """Get commands that pass their `when` condition."""
        result = []
        for cmd in self._commands.values():
            if cmd.when is None or cmd.when():
                result.append(cmd)
        return result

    def _on_text_changed(self, text: str) -> None:
        """Handle input text changes — filter and update results."""
        # Detect prefix mode changes
        stripped = text.strip()
        if stripped and stripped[0] in (">", "@", "#", ":"):
            new_prefix = stripped[0]
            if new_prefix != self._prefix:
                self._prefix = new_prefix
                self.prefix_changed.emit(new_prefix)
        elif not stripped and self._prefix != "":
            self._prefix = ""
            self.prefix_changed.emit("")

        self._update_results()

    def _get_query(self) -> str:
        """Extract the search query from the input, stripping the prefix."""
        text = self._input.text()
        if text and text[0] in (">", "@", "#", ":"):
            return text[1:].strip().lower()
        return text.strip().lower()

    def _update_results(self) -> None:
        """Recalculate and display filtered results."""
        self._list.clear()
        self._filtered.clear()

        if self._prefix != ">":
            # Non-command modes are placeholders — show hint
            item = QListWidgetItem()
            item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsSelectable)
            label = QLabel(f"Mode '{self._prefix}' not yet implemented")
            if self.theme_manager.current:
                c = self.theme_manager.current.colors
                label.setStyleSheet(
                    f"color: {c.foreground_muted}; padding: 8px;"
                )
            self._list.addItem(item)
            self._list.setItemWidget(item, label)
            item.setSizeHint(label.sizeHint())
            return

        query = self._get_query()
        commands = self._visible_commands()

        # Score and sort
        scored: List[tuple] = []
        for cmd in commands:
            match_text = f"{cmd.category}: {cmd.title}" if cmd.category else cmd.title
            score = _fuzzy_match(query, match_text)
            if score is not None:
                scored.append((score, cmd))

        scored.sort(key=lambda t: t[0])

        # Boost recently used commands to the top when query is empty
        if not query and self._history:
            recent_set = set(self._history)
            recent = [(s, c) for s, c in scored if c.id in recent_set]
            rest = [(s, c) for s, c in scored if c.id not in recent_set]
            # Sort recent by history order
            recent.sort(key=lambda t: self._history.index(t[1].id))
            scored = recent + rest

        theme = self.theme_manager.current
        colors = theme.colors if theme else None
        fonts = theme.fonts if theme else None

        # Group by category
        last_category = None
        for _score, cmd in scored:
            # Category header
            if cmd.category and cmd.category != last_category:
                last_category = cmd.category
                header_item = QListWidgetItem()
                header_item.setFlags(
                    header_item.flags() & ~Qt.ItemFlag.ItemIsSelectable
                )
                header_label = QLabel(cmd.category)
                if colors and fonts:
                    header_label.setStyleSheet(
                        f"color: {colors.foreground_muted}; "
                        f"font-size: {fonts.size_small}px; "
                        f"padding: 6px 8px 2px 8px; "
                        f"font-weight: bold;"
                    )
                self._list.addItem(header_item)
                self._list.setItemWidget(header_item, header_label)
                header_item.setSizeHint(header_label.sizeHint())

            # Command item
            item = QListWidgetItem()
            item.setData(Qt.ItemDataRole.UserRole, cmd.id)
            if colors and fonts:
                widget = _CommandItemWidget(cmd, colors, fonts)
                self._list.addItem(item)
                self._list.setItemWidget(item, widget)
                item.setSizeHint(widget.sizeHint())
            else:
                display = f"{cmd.category}: {cmd.title}" if cmd.category else cmd.title
                item.setText(display)
                self._list.addItem(item)

            self._filtered.append(cmd)

        # Auto-select first selectable item
        for i in range(self._list.count()):
            row_item = self._list.item(i)
            if row_item.flags() & Qt.ItemFlag.ItemIsSelectable:
                self._list.setCurrentItem(row_item)
                break

    # ------------------------------------------------------------------
    # Execution
    # ------------------------------------------------------------------

    def _execute_command(self, command_id: str) -> None:
        """Execute a command by ID.

        Args:
            command_id: The ID of the command to execute
        """
        cmd = self._commands.get(command_id)
        if not cmd:
            return

        # Track in history
        if command_id in self._history:
            self._history.remove(command_id)
        self._history.insert(0, command_id)
        if len(self._history) > _MAX_RECENT:
            self._history = self._history[:_MAX_RECENT]

        self.hide()

        # Execute callback
        if cmd.callback:
            cmd.callback()

        # Emit signals / events
        self.command_executed.emit(command_id)
        self.event_bus.publish(CommandExecuted(command_id=command_id))

    def _on_item_activated(self, item: QListWidgetItem) -> None:
        """Handle item double-click or Enter."""
        command_id = item.data(Qt.ItemDataRole.UserRole)
        if command_id:
            self._execute_command(command_id)

    def _on_item_entered(self, item: QListWidgetItem) -> None:
        """Highlight item on mouse hover."""
        if item.flags() & Qt.ItemFlag.ItemIsSelectable:
            self._list.setCurrentItem(item)

    # ------------------------------------------------------------------
    # Keyboard navigation
    # ------------------------------------------------------------------

    def eventFilter(self, obj, event) -> bool:
        """Handle keyboard navigation in the input field.

        Up/Down arrows navigate the list. Enter executes.
        Escape closes the palette.
        """
        from PySide6.QtCore import QEvent

        if obj is self._input and event.type() == QEvent.Type.KeyPress:
            key = event.key()

            if key == Qt.Key.Key_Escape:
                self.hide()
                return True

            if key in (Qt.Key.Key_Down, Qt.Key.Key_Up):
                direction = 1 if key == Qt.Key.Key_Down else -1
                self._navigate(direction)
                return True

            if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                current = self._list.currentItem()
                if current:
                    command_id = current.data(Qt.ItemDataRole.UserRole)
                    if command_id:
                        self._execute_command(command_id)
                return True

        return super().eventFilter(obj, event)

    def _navigate(self, direction: int) -> None:
        """Move selection up or down, skipping non-selectable headers.

        Args:
            direction: +1 for down, -1 for up
        """
        count = self._list.count()
        if count == 0:
            return

        current_row = self._list.currentRow()
        row = current_row + direction

        while 0 <= row < count:
            item = self._list.item(row)
            if item.flags() & Qt.ItemFlag.ItemIsSelectable:
                self._list.setCurrentRow(row)
                return
            row += direction

    # ------------------------------------------------------------------
    # Theming
    # ------------------------------------------------------------------

    def _apply_theme(self) -> None:
        """Apply the current theme to all palette elements."""
        if not self.theme_manager.current:
            return

        c = self.theme_manager.current.colors
        f = self.theme_manager.current.fonts
        s = self.theme_manager.current.spacing

        self.setStyleSheet(
            f"""
            CommandPalette {{
                background-color: {c.background_secondary};
                border: 1px solid {c.border};
                border-radius: 4px;
            }}
            QLineEdit {{
                background-color: {c.background_secondary};
                color: {c.foreground};
                border: none;
                border-bottom: 1px solid {c.border};
                padding: {s.md}px;
                font-size: {f.size}px;
                font-family: "{f.family}";
            }}
            QListWidget {{
                background-color: {c.background_secondary};
                border: none;
                outline: none;
            }}
            QListWidget::item {{
                padding: 2px 0px;
                border: none;
            }}
            QListWidget::item:selected {{
                background-color: {c.selection};
            }}
            QListWidget::item:hover {{
                background-color: {c.selection_inactive};
            }}
            """
        )

    def _on_theme_changed(self, theme) -> None:
        """Handle runtime theme switch."""
        self._apply_theme()
        # Re-render items with new colors
        if self.isVisible():
            self._update_results()
