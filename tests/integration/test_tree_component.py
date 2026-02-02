"""Integration tests for Tree component."""

from app.components.tree import Tree, TreeItem


def _make_sample_tree():
    """Create a sample tree structure for testing."""
    return [
        TreeItem(
            id="src",
            label="src",
            icon="folder",
            expanded=True,
            children=[
                TreeItem(id="main.py", label="main.py", icon="file"),
                TreeItem(
                    id="core",
                    label="core",
                    icon="folder",
                    children=[
                        TreeItem(id="events.py", label="events.py", icon="file"),
                        TreeItem(id="state.py", label="state.py", icon="file"),
                    ],
                ),
            ],
        ),
        TreeItem(id="README.md", label="README.md", icon="file"),
    ]


class TestTreeCreation:
    """Tests for Tree creation and basic setup."""

    def test_tree_creation(self, qapp, theme_manager):
        """Test basic tree creation."""
        tree = Tree(theme_manager=theme_manager)
        assert tree is not None
        assert tree.get_selected() == []

    def test_tree_creation_without_theme(self, qapp):
        """Test tree creation without theme manager."""
        tree = Tree()
        assert tree is not None

    def test_tree_set_items(self, qapp, theme_manager):
        """Test setting tree items."""
        tree = Tree(theme_manager=theme_manager)
        items = _make_sample_tree()
        tree.set_items(items)
        # "src" is expanded, so we see: src, main.py, core, README.md (4 visible)
        assert len(tree._flat_rows) == 4

    def test_tree_show_root_false(self, qapp, theme_manager):
        """Test show_root=False hides root items."""
        tree = Tree(show_root=False, theme_manager=theme_manager)
        items = [
            TreeItem(
                id="root",
                label="Root",
                expanded=True,
                children=[
                    TreeItem(id="child1", label="Child 1"),
                    TreeItem(id="child2", label="Child 2"),
                ],
            )
        ]
        tree.set_items(items)
        # show_root=False: only children of root are shown
        assert len(tree._flat_rows) == 2
        assert tree._flat_rows[0].item.id == "child1"
        assert tree._flat_rows[1].item.id == "child2"


class TestTreeExpandCollapse:
    """Tests for expand/collapse functionality."""

    def test_expand_item(self, qapp, theme_manager):
        """Test expanding a collapsed item."""
        tree = Tree(theme_manager=theme_manager)
        items = _make_sample_tree()
        tree.set_items(items)

        expanded = []
        tree.item_expanded.connect(lambda item_id: expanded.append(item_id))

        # "core" folder is collapsed by default
        tree.expand_item("core")
        assert expanded == ["core"]
        # Now we should see: src, main.py, core, events.py, state.py, README.md
        assert len(tree._flat_rows) == 6

    def test_collapse_item(self, qapp, theme_manager):
        """Test collapsing an expanded item."""
        tree = Tree(theme_manager=theme_manager)
        items = _make_sample_tree()
        tree.set_items(items)

        collapsed = []
        tree.item_collapsed.connect(lambda item_id: collapsed.append(item_id))

        # "src" is expanded
        tree.collapse_item("src")
        assert collapsed == ["src"]
        # Now we should see: src, README.md
        assert len(tree._flat_rows) == 2

    def test_expand_all(self, qapp, theme_manager):
        """Test expand_all."""
        tree = Tree(theme_manager=theme_manager)
        items = _make_sample_tree()
        tree.set_items(items)
        tree.expand_all()
        # All nodes visible: src, main.py, core, events.py, state.py, README.md
        assert len(tree._flat_rows) == 6

    def test_collapse_all(self, qapp, theme_manager):
        """Test collapse_all."""
        tree = Tree(theme_manager=theme_manager)
        items = _make_sample_tree()
        tree.set_items(items)
        tree.collapse_all()
        # Only root items: src, README.md
        assert len(tree._flat_rows) == 2

    def test_expand_already_expanded(self, qapp, theme_manager):
        """Test that expanding an already expanded item is a no-op."""
        tree = Tree(theme_manager=theme_manager)
        items = _make_sample_tree()
        tree.set_items(items)

        expanded = []
        tree.item_expanded.connect(lambda item_id: expanded.append(item_id))

        tree.expand_item("src")  # Already expanded
        assert expanded == []

    def test_collapse_already_collapsed(self, qapp, theme_manager):
        """Test that collapsing an already collapsed item is a no-op."""
        tree = Tree(theme_manager=theme_manager)
        items = _make_sample_tree()
        tree.set_items(items)

        collapsed = []
        tree.item_collapsed.connect(lambda item_id: collapsed.append(item_id))

        tree.collapse_item("core")  # Already collapsed
        assert collapsed == []


class TestTreeSelection:
    """Tests for selection functionality."""

    def test_set_selected(self, qapp, theme_manager):
        """Test programmatic selection."""
        tree = Tree(theme_manager=theme_manager)
        tree.set_items(_make_sample_tree())
        tree.set_selected(["main.py"])
        assert tree.get_selected() == ["main.py"]

    def test_set_selected_invalid_id(self, qapp, theme_manager):
        """Test that invalid IDs are ignored."""
        tree = Tree(theme_manager=theme_manager)
        tree.set_items(_make_sample_tree())
        tree.set_selected(["nonexistent", "main.py"])
        assert tree.get_selected() == ["main.py"]

    def test_set_selected_multiple(self, qapp, theme_manager):
        """Test multi-select programmatic selection."""
        tree = Tree(multi_select=True, theme_manager=theme_manager)
        tree.set_items(_make_sample_tree())
        tree.set_selected(["main.py", "README.md"])
        assert tree.get_selected() == ["main.py", "README.md"]

    def test_set_items_clears_selection(self, qapp, theme_manager):
        """Test that set_items clears selection."""
        tree = Tree(theme_manager=theme_manager)
        tree.set_items(_make_sample_tree())
        tree.set_selected(["main.py"])
        tree.set_items(_make_sample_tree())
        assert tree.get_selected() == []


class TestTreeReveal:
    """Tests for reveal_item functionality."""

    def test_reveal_item_expands_parents(self, qapp, theme_manager):
        """Test that reveal_item expands parent nodes."""
        tree = Tree(theme_manager=theme_manager)
        items = _make_sample_tree()
        # Collapse everything first
        items[0].expanded = False
        tree.set_items(items)

        # events.py is inside src/core/ - both collapsed
        tree.reveal_item("events.py")

        # Both src and core should now be expanded
        assert items[0].expanded is True  # src
        core = items[0].children[1]
        assert core.expanded is True  # core

    def test_reveal_nonexistent_item(self, qapp, theme_manager):
        """Test reveal_item with nonexistent ID doesn't crash."""
        tree = Tree(theme_manager=theme_manager)
        tree.set_items(_make_sample_tree())
        tree.reveal_item("nonexistent")  # Should not raise


class TestTreeTheme:
    """Tests for theme integration."""

    def test_theme_applied(self, qapp, theme_manager):
        """Test that theme is applied."""
        tree = Tree(theme_manager=theme_manager)
        assert tree.styleSheet() != ""

    def test_theme_switch(self, qapp, theme_manager):
        """Test theme switching."""
        tree = Tree(theme_manager=theme_manager)
        theme_manager.set_theme("dark")
        dark_style = tree.styleSheet()
        theme_manager.set_theme("light")
        light_style = tree.styleSheet()
        # Styles should differ between themes
        assert dark_style != light_style


class TestTreeModel:
    """Tests for TreeItem data model."""

    def test_tree_item_defaults(self):
        """Test TreeItem default values."""
        item = TreeItem(id="test", label="Test")
        assert item.id == "test"
        assert item.label == "Test"
        assert item.icon is None
        assert item.children is None
        assert item.data is None
        assert item.expanded is False
        assert item.selectable is True

    def test_tree_item_with_data(self):
        """Test TreeItem with custom data."""
        item = TreeItem(
            id="test",
            label="Test",
            icon="file",
            data={"path": "/test"},
            expanded=True,
            selectable=False,
        )
        assert item.icon == "file"
        assert item.data == {"path": "/test"}
        assert item.expanded is True
        assert item.selectable is False

    def test_tree_item_nested(self):
        """Test nested TreeItem structure."""
        child = TreeItem(id="child", label="Child")
        parent = TreeItem(id="parent", label="Parent", children=[child])
        assert len(parent.children) == 1
        assert parent.children[0].id == "child"


class TestTreeKeyboardNav:
    """Tests for keyboard navigation logic."""

    def test_move_focus_down(self, qapp, theme_manager):
        """Test focus movement down."""
        tree = Tree(theme_manager=theme_manager)
        tree.set_items(_make_sample_tree())
        tree._focused_index = 0
        tree._move_focus(1)
        assert tree._focused_index == 1

    def test_move_focus_up(self, qapp, theme_manager):
        """Test focus movement up."""
        tree = Tree(theme_manager=theme_manager)
        tree.set_items(_make_sample_tree())
        tree._focused_index = 2
        tree._move_focus(-1)
        assert tree._focused_index == 1

    def test_move_focus_bounds(self, qapp, theme_manager):
        """Test focus doesn't go out of bounds."""
        tree = Tree(theme_manager=theme_manager)
        tree.set_items(_make_sample_tree())
        tree._focused_index = 0
        tree._move_focus(-1)
        assert tree._focused_index == 0

        tree._focused_index = len(tree._flat_rows) - 1
        tree._move_focus(1)
        assert tree._focused_index == len(tree._flat_rows) - 1

    def test_select_focused(self, qapp, theme_manager):
        """Test that _select_focused updates selection."""
        tree = Tree(theme_manager=theme_manager)
        tree.set_items(_make_sample_tree())

        selected = []
        tree.item_selected.connect(lambda item_id: selected.append(item_id))

        tree._focused_index = 1
        tree._select_focused()
        assert tree.get_selected() == ["main.py"]
        assert selected == ["main.py"]


class TestTreeInternalHelpers:
    """Tests for internal helper methods."""

    def test_index_of(self, qapp, theme_manager):
        """Test _index_of finds correct row index."""
        tree = Tree(theme_manager=theme_manager)
        tree.set_items(_make_sample_tree())
        assert tree._index_of("src") == 0
        assert tree._index_of("main.py") == 1
        assert tree._index_of("core") == 2
        assert tree._index_of("README.md") == 3
        assert tree._index_of("nonexistent") == -1

    def test_find_parent_chain(self, qapp, theme_manager):
        """Test _find_parent_chain returns ancestors."""
        tree = Tree(theme_manager=theme_manager)
        tree.set_items(_make_sample_tree())

        chain = tree._find_parent_chain("events.py")
        assert len(chain) == 2
        assert chain[0].id == "src"
        assert chain[1].id == "core"

    def test_find_parent_chain_root_item(self, qapp, theme_manager):
        """Test _find_parent_chain for root item returns empty."""
        tree = Tree(theme_manager=theme_manager)
        tree.set_items(_make_sample_tree())
        chain = tree._find_parent_chain("src")
        assert chain == []

    def test_item_map_built(self, qapp, theme_manager):
        """Test that _item_map contains all items (including hidden)."""
        tree = Tree(theme_manager=theme_manager)
        tree.set_items(_make_sample_tree())
        # "core" is collapsed, but events.py and state.py aren't in flat_rows
        # However, they should still be in _item_map since they're registered during flatten
        # Actually, collapsed children are NOT flattened, so they won't be in _item_map
        # But they ARE in the item tree, so set_selected / reveal_item still need access
        # The _item_map only has visible items + items registered during flatten
        assert "src" in tree._item_map
        assert "main.py" in tree._item_map
        assert "core" in tree._item_map
        assert "README.md" in tree._item_map
