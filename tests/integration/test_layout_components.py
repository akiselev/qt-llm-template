"""Integration tests for layout components."""

import pytest
from PySide6.QtWidgets import QLabel

from app.components.card import Card
from app.components.divider import Divider


class TestCard:
    """Tests for Card component."""

    def test_card_creation(self, qapp, theme_manager):
        """Test card creation."""
        card = Card(title="Settings", theme_manager=theme_manager)
        assert card._header is not None
        assert card._title_label.text() == "Settings"

    def test_card_with_subtitle(self, qapp, theme_manager):
        """Test card with subtitle."""
        card = Card(
            title="Settings",
            subtitle="App config",
            theme_manager=theme_manager,
        )
        assert card._subtitle_label.text() == "App config"

    def test_card_with_icon(self, qapp, theme_manager):
        """Test card with icon."""
        card = Card(title="Settings", icon="gear", theme_manager=theme_manager)
        assert card._header is not None

    def test_card_set_content(self, qapp, theme_manager):
        """Test card content setting."""
        card = Card(title="Test", theme_manager=theme_manager)
        content = QLabel("Content")
        card.set_content(content)
        assert card._content_layout.count() == 1

    def test_card_set_footer(self, qapp, theme_manager):
        """Test card footer setting."""
        card = Card(title="Test", theme_manager=theme_manager)
        footer = QLabel("Footer")
        card.set_footer(footer)
        assert card._footer_widget is not None

    def test_card_collapsible(self, qapp, theme_manager, qtbot):
        """Test card collapse/expand."""
        card = Card(title="Test", collapsible=True, theme_manager=theme_manager)
        card.show()
        assert card._content_widget.isVisible()

        card.toggle_collapsed()
        assert not card._content_widget.isVisible()

        card.toggle_collapsed()
        assert card._content_widget.isVisible()


class TestDivider:
    """Tests for Divider component."""

    def test_divider_horizontal(self, qapp, theme_manager):
        """Test horizontal divider."""
        div = Divider(theme_manager=theme_manager)
        assert div._orientation == "horizontal"

    def test_divider_with_text(self, qapp, theme_manager):
        """Test divider with text overlay."""
        div = Divider(text="OR", theme_manager=theme_manager)
        assert div._text == "OR"
        assert div._text_label.text() == "OR"
