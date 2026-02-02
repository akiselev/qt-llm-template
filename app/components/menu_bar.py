"""Menu bar component for standard desktop application menus."""

from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import QMenuBar, QMenu

from app.core.events import Event, EventBus
from app.theme.manager import ThemeManager


@dataclass(frozen=True)
class MenuActionTriggered(Event):
    """Event emitted when a menu action is triggered.

    Attributes:
        action_id: Unique identifier for the action (e.g., "file.new", "edit.undo")
    """

    action_id: str


@dataclass
class MenuItemDef:
    """Definition for a menu item.

    Attributes:
        id: Unique action identifier (e.g., "file.new")
        label: Display text for the menu item
        shortcut: Optional keyboard shortcut (e.g., "Ctrl+N")
        enabled: Whether the item is enabled
        checkable: Whether the item is checkable
        checked: Initial checked state (only if checkable)
        separator_after: Insert a separator after this item
    """

    id: str
    label: str
    shortcut: Optional[str] = None
    enabled: bool = True
    checkable: bool = False
    checked: bool = False
    separator_after: bool = False


@dataclass
class MenuDef:
    """Definition for a top-level menu.

    Attributes:
        title: Menu title (e.g., "&File")
        items: List of menu item definitions
    """

    title: str
    items: List[MenuItemDef] = field(default_factory=list)


class MenuBar(QMenuBar):
    """Application menu bar with standard desktop menus.

    Provides File, Edit, View, and Help menus with event bus integration.
    Menu actions publish MenuActionTriggered events rather than using
    direct callbacks, enabling decoupled command handling.

    Usage:
        menu_bar = MenuBar(event_bus, theme_manager)
        window.setMenuBar(menu_bar)

        # Listen for menu actions
        event_bus.subscribe(MenuActionTriggered, handle_menu_action)

        # Dynamically control items
        menu_bar.set_action_enabled("file.save", False)
        menu_bar.set_action_checked("view.sidebar", True)
    """

    def __init__(
        self,
        event_bus: EventBus,
        theme_manager: ThemeManager,
        parent=None,
    ):
        """Initialize menu bar.

        Args:
            event_bus: Event bus for publishing menu action events
            theme_manager: Theme manager for styling
            parent: Parent widget
        """
        super().__init__(parent)
        self.event_bus = event_bus
        self.theme_manager = theme_manager

        self._actions: Dict[str, QAction] = {}
        self._menus: Dict[str, QMenu] = {}

        self._build_default_menus()
        self._apply_theme()

        self.theme_manager.theme_changed.connect(self._on_theme_changed)

    def _build_default_menus(self) -> None:
        """Build the standard application menus."""
        menus = [
            MenuDef(
                title="&File",
                items=[
                    MenuItemDef("file.new", "&New File", "Ctrl+N"),
                    MenuItemDef("file.open", "&Open File...", "Ctrl+O"),
                    MenuItemDef(
                        "file.open_folder",
                        "Open &Folder...",
                        "Ctrl+Shift+O",
                        separator_after=True,
                    ),
                    MenuItemDef("file.save", "&Save", "Ctrl+S"),
                    MenuItemDef(
                        "file.save_as",
                        "Save &As...",
                        "Ctrl+Shift+S",
                        separator_after=True,
                    ),
                    MenuItemDef(
                        "file.preferences",
                        "&Preferences...",
                        "Ctrl+,",
                        separator_after=True,
                    ),
                    MenuItemDef("file.exit", "E&xit", "Alt+F4"),
                ],
            ),
            MenuDef(
                title="&Edit",
                items=[
                    MenuItemDef("edit.undo", "&Undo", "Ctrl+Z"),
                    MenuItemDef(
                        "edit.redo", "&Redo", "Ctrl+Y", separator_after=True
                    ),
                    MenuItemDef("edit.cut", "Cu&t", "Ctrl+X"),
                    MenuItemDef("edit.copy", "&Copy", "Ctrl+C"),
                    MenuItemDef(
                        "edit.paste",
                        "&Paste",
                        "Ctrl+V",
                        separator_after=True,
                    ),
                    MenuItemDef("edit.select_all", "Select &All", "Ctrl+A"),
                    MenuItemDef(
                        "edit.find",
                        "&Find...",
                        "Ctrl+F",
                        separator_after=True,
                    ),
                    MenuItemDef(
                        "edit.find_replace", "Find and &Replace...", "Ctrl+H"
                    ),
                ],
            ),
            MenuDef(
                title="&View",
                items=[
                    MenuItemDef(
                        "view.command_palette",
                        "&Command Palette...",
                        "Ctrl+Shift+P",
                        separator_after=True,
                    ),
                    MenuItemDef(
                        "view.sidebar",
                        "&Sidebar",
                        "Ctrl+B",
                        checkable=True,
                        checked=True,
                    ),
                    MenuItemDef(
                        "view.bottom_panel",
                        "&Panel",
                        "Ctrl+J",
                        checkable=True,
                        checked=True,
                        separator_after=True,
                    ),
                    MenuItemDef("view.zoom_in", "Zoom &In", "Ctrl+="),
                    MenuItemDef("view.zoom_out", "Zoom &Out", "Ctrl+-"),
                    MenuItemDef(
                        "view.zoom_reset",
                        "&Reset Zoom",
                        "Ctrl+0",
                        separator_after=True,
                    ),
                    MenuItemDef(
                        "view.toggle_theme", "Toggle &Theme", "Ctrl+Shift+T"
                    ),
                ],
            ),
            MenuDef(
                title="&Help",
                items=[
                    MenuItemDef("help.documentation", "&Documentation"),
                    MenuItemDef(
                        "help.release_notes",
                        "&Release Notes",
                        separator_after=True,
                    ),
                    MenuItemDef("help.about", "&About"),
                ],
            ),
        ]

        for menu_def in menus:
            self._add_menu(menu_def)

    def _add_menu(self, menu_def: MenuDef) -> None:
        """Add a menu from a definition.

        Args:
            menu_def: Menu definition
        """
        menu = self.addMenu(menu_def.title)
        # Strip & for dict key
        key = menu_def.title.replace("&", "").lower()
        self._menus[key] = menu

        for item_def in menu_def.items:
            self._add_action(menu, item_def)

    def _add_action(self, menu: QMenu, item_def: MenuItemDef) -> None:
        """Add an action to a menu from a definition.

        Args:
            menu: Parent menu
            item_def: Menu item definition
        """
        action = QAction(item_def.label, self)

        if item_def.shortcut:
            action.setShortcut(QKeySequence(item_def.shortcut))

        action.setEnabled(item_def.enabled)

        if item_def.checkable:
            action.setCheckable(True)
            action.setChecked(item_def.checked)

        action.triggered.connect(
            lambda checked, aid=item_def.id: self._on_action_triggered(aid)
        )

        menu.addAction(action)
        self._actions[item_def.id] = action

        if item_def.separator_after:
            menu.addSeparator()

    def _on_action_triggered(self, action_id: str) -> None:
        """Handle menu action trigger.

        Args:
            action_id: ID of the triggered action
        """
        self.event_bus.publish(MenuActionTriggered(action_id=action_id))

    def get_action(self, action_id: str) -> Optional[QAction]:
        """Get a QAction by its ID.

        Args:
            action_id: Action identifier (e.g., "file.new")

        Returns:
            The QAction, or None if not found
        """
        return self._actions.get(action_id)

    def set_action_enabled(self, action_id: str, enabled: bool) -> None:
        """Enable or disable a menu action.

        Args:
            action_id: Action identifier
            enabled: Whether the action should be enabled
        """
        action = self._actions.get(action_id)
        if action:
            action.setEnabled(enabled)

    def set_action_checked(self, action_id: str, checked: bool) -> None:
        """Set the checked state of a checkable action.

        Args:
            action_id: Action identifier
            checked: Whether the action should be checked
        """
        action = self._actions.get(action_id)
        if action and action.isCheckable():
            action.setChecked(checked)

    def add_custom_menu(self, menu_def: MenuDef) -> QMenu:
        """Add a custom menu to the menu bar.

        Args:
            menu_def: Menu definition

        Returns:
            The created QMenu
        """
        self._add_menu(menu_def)
        key = menu_def.title.replace("&", "").lower()
        return self._menus[key]

    def _apply_theme(self) -> None:
        """Apply current theme to menu bar."""
        if not self.theme_manager.current:
            return

        c = self.theme_manager.current.colors
        f = self.theme_manager.current.fonts

        self.setStyleSheet(
            f"""
            QMenuBar {{
                background-color: {c.background_secondary};
                color: {c.foreground};
                border-bottom: 1px solid {c.border};
                font-family: "{f.family}";
                font-size: {f.size}px;
                padding: 0px;
            }}
            QMenuBar::item {{
                background-color: transparent;
                padding: 4px 8px;
            }}
            QMenuBar::item:selected {{
                background-color: {c.selection};
            }}
            QMenuBar::item:pressed {{
                background-color: {c.accent};
                color: white;
            }}
            QMenu {{
                background-color: {c.background_secondary};
                color: {c.foreground};
                border: 1px solid {c.border};
                font-family: "{f.family}";
                font-size: {f.size}px;
                padding: 4px 0px;
            }}
            QMenu::item {{
                padding: 4px 28px 4px 20px;
            }}
            QMenu::item:selected {{
                background-color: {c.selection};
            }}
            QMenu::item:disabled {{
                color: {c.foreground_muted};
            }}
            QMenu::separator {{
                height: 1px;
                background-color: {c.border};
                margin: 4px 8px;
            }}
            QMenu::indicator {{
                width: 14px;
                height: 14px;
                margin-left: 4px;
            }}
            """
        )

    def _on_theme_changed(self, theme) -> None:
        """Handle theme change.

        Args:
            theme: New theme
        """
        self._apply_theme()
