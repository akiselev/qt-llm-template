"""Integration tests for display components."""

import pytest
from PySide6.QtWidgets import QPushButton

from app.components.badge import Badge
from app.components.tag import Tag
from app.components.tooltip import Tooltip


class TestBadge:
    """Tests for Badge component."""

    def test_badge_creation(self, qapp, theme_manager):
        """Test badge creation."""
        badge = Badge("5", theme_manager=theme_manager)
        assert badge.text() == "5"

    def test_badge_variants(self, qapp, theme_manager):
        """Test badge variants."""
        variants = ["default", "accent", "success", "warning", "error"]
        for variant in variants:
            badge = Badge("Test", variant=variant, theme_manager=theme_manager)
            assert badge._variant == variant

    def test_badge_sizes(self, qapp, theme_manager):
        """Test badge sizes."""
        small = Badge("1", size="small", theme_manager=theme_manager)
        default = Badge("2", theme_manager=theme_manager)
        assert small._size == "small"
        assert default._size == "default"

    def test_badge_theme_switch(self, qapp, theme_manager):
        """Test badge theme switching."""
        badge = Badge("5", variant="error", theme_manager=theme_manager)
        theme_manager.set_theme("dark")
        assert badge.styleSheet() != ""
        theme_manager.set_theme("light")
        assert badge.styleSheet() != ""


class TestTag:
    """Tests for Tag component."""

    def test_tag_creation(self, qapp, theme_manager):
        """Test tag creation."""
        tag = Tag("Python", theme_manager=theme_manager)
        assert tag._label.text() == "Python"

    def test_tag_with_icon(self, qapp, theme_manager):
        """Test tag with icon."""
        tag = Tag("Code", icon="code", theme_manager=theme_manager)
        assert tag._icon is not None

    def test_tag_removable(self, qapp, theme_manager):
        """Test tag removable option."""
        tag = Tag("Filter", removable=True, theme_manager=theme_manager)
        assert tag._remove_button is not None

    def test_tag_clicked_signal(self, qapp, theme_manager):
        """Test tag clicked signal."""
        tag = Tag("Test", theme_manager=theme_manager)

        clicked = []
        tag.clicked.connect(lambda: clicked.append(True))

        tag.mousePressEvent(None)
        assert len(clicked) == 1

    def test_tag_removed_signal(self, qapp, theme_manager):
        """Test tag removed signal."""
        tag = Tag("Test", removable=True, theme_manager=theme_manager)

        removed = []
        tag.removed.connect(lambda: removed.append(True))

        tag._remove_button.click()
        assert len(removed) == 1


class TestTooltip:
    """Tests for Tooltip helper."""

    def test_tooltip_install(self, qapp, theme_manager):
        """Test tooltip installation."""
        btn = QPushButton("Test")
        Tooltip.install(btn, "Click me")
        assert btn.toolTip() != ""

    def test_tooltip_with_description(self, qapp, theme_manager):
        """Test tooltip with description."""
        btn = QPushButton("Test")
        Tooltip.install(btn, "Title", "Description")
        assert "Title" in btn.toolTip()
        assert "Description" in btn.toolTip()
