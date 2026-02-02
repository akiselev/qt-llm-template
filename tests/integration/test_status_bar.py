"""Integration tests for StatusBar component."""

import pytest
from PySide6.QtCore import QTimer

from app.components.status_bar import StatusBar, StatusBarItem
from app.core.events import StatusBarItemClicked


class TestStatusBar:
    """Tests for StatusBar component."""

    def test_creation(self, qapp, event_bus, state_manager, theme_manager):
        """Test basic status bar creation."""
        bar = StatusBar(event_bus, state_manager, theme_manager)
        assert bar.HEIGHT == 22
        assert bar._items == {}
        assert bar._labels == {}

    def test_add_item_left(self, qapp, event_bus, state_manager, theme_manager):
        """Test adding a left-aligned item."""
        bar = StatusBar(event_bus, state_manager, theme_manager)
        item = StatusBarItem("branch", "main", alignment="left")
        bar.add_item(item)

        assert "branch" in bar._items
        assert "branch" in bar._labels
        assert bar._labels["branch"].text() == "main"

    def test_add_item_right(self, qapp, event_bus, state_manager, theme_manager):
        """Test adding a right-aligned item."""
        bar = StatusBar(event_bus, state_manager, theme_manager)
        item = StatusBarItem("encoding", "UTF-8", alignment="right")
        bar.add_item(item)

        assert "encoding" in bar._items
        assert bar._labels["encoding"].text() == "UTF-8"

    def test_update_item_text(self, qapp, event_bus, state_manager, theme_manager):
        """Test updating item text."""
        bar = StatusBar(event_bus, state_manager, theme_manager)
        bar.add_item(StatusBarItem("branch", "main"))
        bar.update_item("branch", text="develop")

        assert bar._items["branch"].text == "develop"
        assert bar._labels["branch"].text() == "develop"

    def test_update_item_tooltip(self, qapp, event_bus, state_manager, theme_manager):
        """Test updating item tooltip."""
        bar = StatusBar(event_bus, state_manager, theme_manager)
        bar.add_item(StatusBarItem("branch", "main", tooltip="old"))
        bar.update_item("branch", tooltip="new tooltip")

        assert bar._labels["branch"].toolTip() == "new tooltip"

    def test_update_item_visibility(self, qapp, event_bus, state_manager, theme_manager):
        """Test updating item visibility."""
        bar = StatusBar(event_bus, state_manager, theme_manager)
        bar.add_item(StatusBarItem("branch", "main"))
        bar.update_item("branch", visible=False)

        assert not bar._labels["branch"].isVisible()

    def test_update_nonexistent_item(self, qapp, event_bus, state_manager, theme_manager):
        """Test updating a nonexistent item does nothing."""
        bar = StatusBar(event_bus, state_manager, theme_manager)
        bar.update_item("nonexistent", text="test")  # Should not raise

    def test_remove_item(self, qapp, event_bus, state_manager, theme_manager):
        """Test removing an item."""
        bar = StatusBar(event_bus, state_manager, theme_manager)
        bar.add_item(StatusBarItem("branch", "main"))
        bar.remove_item("branch")

        assert "branch" not in bar._items
        assert "branch" not in bar._labels

    def test_remove_nonexistent_item(self, qapp, event_bus, state_manager, theme_manager):
        """Test removing a nonexistent item does nothing."""
        bar = StatusBar(event_bus, state_manager, theme_manager)
        bar.remove_item("nonexistent")  # Should not raise

    def test_item_click_publishes_event(self, qapp, event_bus, state_manager, theme_manager):
        """Test that clicking an item publishes StatusBarItemClicked."""
        bar = StatusBar(event_bus, state_manager, theme_manager)
        bar.add_item(StatusBarItem("branch", "main"))

        clicked_ids = []
        event_bus.subscribe(StatusBarItemClicked, lambda e: clicked_ids.append(e.item_id))

        bar._on_item_clicked("branch")

        assert clicked_ids == ["branch"]

    def test_show_message(self, qapp, event_bus, state_manager, theme_manager):
        """Test showing a temporary message."""
        bar = StatusBar(event_bus, state_manager, theme_manager)
        bar.show()
        bar.show_message("File saved", timeout=0)

        assert bar._message_label.isVisible()
        assert bar._message_label.text() == "File saved"

    def test_clear_message(self, qapp, event_bus, state_manager, theme_manager):
        """Test clearing a message."""
        bar = StatusBar(event_bus, state_manager, theme_manager)
        bar.show()
        bar.show_message("File saved", timeout=0)
        bar.clear_message()

        assert not bar._message_label.isVisible()
        assert bar._message_label.text() == ""

    def test_show_message_with_timeout(self, qapp, event_bus, state_manager, theme_manager):
        """Test that message with timeout creates a timer."""
        bar = StatusBar(event_bus, state_manager, theme_manager)
        bar.show_message("Saved", timeout=5000)

        assert bar._message_timer is not None
        assert bar._message_timer.isActive()

        bar.clear_message()
        assert bar._message_timer is None

    def test_set_background_color(self, qapp, event_bus, state_manager, theme_manager):
        """Test setting background color."""
        bar = StatusBar(event_bus, state_manager, theme_manager)
        bar.set_background_color("#ff6600")

        assert bar._background_color == "#ff6600"
        state = bar.status_bar_state.state
        assert state.background_color == "#ff6600"

    def test_reset_background_color(self, qapp, event_bus, state_manager, theme_manager):
        """Test resetting background color."""
        bar = StatusBar(event_bus, state_manager, theme_manager)
        bar.set_background_color("#ff6600")
        bar.set_background_color("")

        assert bar._background_color == ""

    def test_hidden_item(self, qapp, event_bus, state_manager, theme_manager):
        """Test adding an initially hidden item."""
        bar = StatusBar(event_bus, state_manager, theme_manager)
        bar.add_item(StatusBarItem("debug", "Debug", visible=False))

        assert not bar._labels["debug"].isVisible()

    def test_priority_ordering_left(self, qapp, event_bus, state_manager, theme_manager):
        """Test that left items are ordered by priority (low first)."""
        bar = StatusBar(event_bus, state_manager, theme_manager)
        bar.add_item(StatusBarItem("high", "High", alignment="left", priority=10))
        bar.add_item(StatusBarItem("low", "Low", alignment="left", priority=0))

        # Low priority should be at index 0 (closer to left edge)
        low_idx = bar._left_layout.indexOf(bar._labels["low"])
        high_idx = bar._left_layout.indexOf(bar._labels["high"])
        assert low_idx < high_idx

    def test_priority_ordering_right(self, qapp, event_bus, state_manager, theme_manager):
        """Test that right items are ordered by priority (low closer to right edge)."""
        bar = StatusBar(event_bus, state_manager, theme_manager)
        bar.add_item(StatusBarItem("high", "High", alignment="right", priority=10))
        bar.add_item(StatusBarItem("low", "Low", alignment="right", priority=0))

        # Low priority should be at higher index (closer to right edge)
        low_idx = bar._right_layout.indexOf(bar._labels["low"])
        high_idx = bar._right_layout.indexOf(bar._labels["high"])
        assert low_idx > high_idx

    def test_multiple_items_both_sides(self, qapp, event_bus, state_manager, theme_manager):
        """Test adding items to both left and right sections."""
        bar = StatusBar(event_bus, state_manager, theme_manager)
        bar.add_item(StatusBarItem("branch", "main", alignment="left"))
        bar.add_item(StatusBarItem("errors", "0", alignment="left"))
        bar.add_item(StatusBarItem("encoding", "UTF-8", alignment="right"))
        bar.add_item(StatusBarItem("line", "Ln 1", alignment="right"))

        assert bar._left_layout.count() == 2
        assert bar._right_layout.count() == 2

    def test_theme_change(self, qapp, event_bus, state_manager, theme_manager):
        """Test that theme changes are applied."""
        bar = StatusBar(event_bus, state_manager, theme_manager)
        # Should not raise
        theme_manager.set_theme("light")
        theme_manager.set_theme("dark")
