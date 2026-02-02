"""Integration tests for input components."""

import pytest
from PySide6.QtCore import Qt

from app.components.button import Button
from app.components.icon_button import IconButton
from app.components.input import Input
from app.components.select import Select, SelectOption
from app.components.checkbox import Checkbox
from app.components.switch import Switch
from app.components.textarea import TextArea


class TestButton:
    """Tests for Button component."""

    def test_button_creation(self, qapp, theme_manager):
        """Test button creation with variants."""
        btn = Button("Click", variant="primary", theme_manager=theme_manager)
        assert btn.text() == "Click"
        assert btn._variant == "primary"

    def test_button_variants(self, qapp, theme_manager):
        """Test button variant rendering."""
        variants = ["primary", "secondary", "ghost", "danger"]
        for variant in variants:
            btn = Button("Test", variant=variant, theme_manager=theme_manager)
            assert btn._variant == variant

    def test_button_sizes(self, qapp, theme_manager):
        """Test button size variants."""
        sizes = ["small", "medium", "large"]
        for size in sizes:
            btn = Button("Test", size=size, theme_manager=theme_manager)
            assert btn._size == size

    def test_button_loading(self, qapp, theme_manager):
        """Test button loading state."""
        btn = Button("Submit", theme_manager=theme_manager)
        assert btn.isEnabled()

        btn.set_loading(True)
        assert not btn.isEnabled()
        assert "..." in btn.text()

        btn.set_loading(False)
        assert btn.isEnabled()

    def test_button_disabled(self, qapp, theme_manager):
        """Test button disabled state."""
        btn = Button("Test", disabled=True, theme_manager=theme_manager)
        assert not btn.isEnabled()

    def test_button_theme_switch(self, qapp, theme_manager):
        """Test button theme switching."""
        btn = Button("Test", variant="primary", theme_manager=theme_manager)
        theme_manager.set_theme("dark")
        assert btn.styleSheet() != ""
        theme_manager.set_theme("light")
        assert btn.styleSheet() != ""


class TestIconButton:
    """Tests for IconButton component."""

    def test_icon_button_creation(self, qapp, theme_manager):
        """Test icon button creation."""
        btn = IconButton("search", size=24, theme_manager=theme_manager)
        assert btn._icon_name == "search"
        assert btn._icon_size == 24

    def test_icon_button_tooltip(self, qapp, theme_manager):
        """Test icon button tooltip."""
        btn = IconButton("gear", tooltip="Settings", theme_manager=theme_manager)
        assert btn.toolTip() == "Settings"

    def test_icon_button_variant(self, qapp, theme_manager):
        """Test icon button variants."""
        btn = IconButton("search", variant="primary", theme_manager=theme_manager)
        assert btn._variant == "primary"


class TestInput:
    """Tests for Input component."""

    def test_input_creation(self, qapp, theme_manager):
        """Test input creation."""
        input_widget = Input(placeholder="Enter name", theme_manager=theme_manager)
        assert input_widget._line_edit.placeholderText() == "Enter name"

    def test_input_value(self, qapp, theme_manager):
        """Test input value property."""
        input_widget = Input(theme_manager=theme_manager)
        input_widget.value = "test"
        assert input_widget.value == "test"

    def test_input_error(self, qapp, theme_manager, qtbot):
        """Test input error display."""
        input_widget = Input(theme_manager=theme_manager)
        input_widget.show()
        input_widget.set_error("Required field")
        assert input_widget._error_label.isVisible()
        assert input_widget._error_label.text() == "Required field"

        input_widget.set_error(None)
        assert not input_widget._error_label.isVisible()

    def test_input_prefix_icon(self, qapp, theme_manager):
        """Test input prefix icon."""
        input_widget = Input(prefix_icon="search", theme_manager=theme_manager)
        assert input_widget._prefix_icon_widget is not None

    def test_input_clearable(self, qapp, theme_manager, qtbot):
        """Test input clear button visibility."""
        input_widget = Input(clearable=True, theme_manager=theme_manager)
        input_widget.show()
        assert not input_widget._clear_button.isVisible()

        input_widget.value = "test"
        assert input_widget._clear_button.isVisible()

        input_widget._clear_button.click()
        assert input_widget.value == ""


class TestSelect:
    """Tests for Select component."""

    def test_select_creation(self, qapp, theme_manager):
        """Test select creation."""
        options = [SelectOption("py", "Python"), SelectOption("js", "JavaScript")]
        select = Select(options, theme_manager=theme_manager)
        assert len(select._options) == 2

    def test_select_value_change(self, qapp, theme_manager):
        """Test select value change signal."""
        options = [SelectOption("py", "Python"), SelectOption("js", "JavaScript")]
        select = Select(options, theme_manager=theme_manager)

        received_values = []
        select.value_changed.connect(lambda v: received_values.append(v))

        select._combo.setCurrentIndex(0)
        assert "py" in received_values

    def test_select_searchable(self, qapp, theme_manager):
        """Test select search filter."""
        options = [SelectOption("py", "Python"), SelectOption("js", "JavaScript")]
        select = Select(options, searchable=True, theme_manager=theme_manager)
        assert select._search_field is not None

        select._search_field.setText("Py")
        assert select._combo.count() == 1


class TestCheckbox:
    """Tests for Checkbox component."""

    def test_checkbox_creation(self, qapp, theme_manager):
        """Test checkbox creation."""
        cb = Checkbox("Accept terms", theme_manager=theme_manager)
        assert cb._label.text() == "Accept terms"

    def test_checkbox_toggle(self, qapp, theme_manager):
        """Test checkbox toggle signal."""
        cb = Checkbox("Test", theme_manager=theme_manager)

        received_states = []
        cb.toggled.connect(lambda s: received_states.append(s))

        cb._checkbox.setChecked(True)
        assert True in received_states

    def test_checkbox_indeterminate(self, qapp, theme_manager):
        """Test checkbox indeterminate state."""
        cb = Checkbox("Test", indeterminate=True, theme_manager=theme_manager)
        assert cb._checkbox.checkState() == Qt.CheckState.PartiallyChecked

    def test_checkbox_description(self, qapp, theme_manager):
        """Test checkbox description text."""
        cb = Checkbox("Test", description="Info", theme_manager=theme_manager)
        assert cb._description is not None
        assert cb._description.text() == "Info"


class TestSwitch:
    """Tests for Switch component."""

    def test_switch_creation(self, qapp, theme_manager):
        """Test switch creation."""
        switch = Switch("Dark mode", theme_manager=theme_manager)
        assert switch._label.text() == "Dark mode"

    def test_switch_toggle(self, qapp, theme_manager):
        """Test switch toggle signal."""
        switch = Switch("Test", theme_manager=theme_manager)

        received_states = []
        switch.toggled.connect(lambda s: received_states.append(s))

        switch._toggle.mousePressEvent(None)
        assert True in received_states

    def test_switch_label_position(self, qapp, theme_manager):
        """Test switch label positioning."""
        switch_left = Switch("Test", label_position="left", theme_manager=theme_manager)
        switch_right = Switch("Test", label_position="right", theme_manager=theme_manager)
        assert switch_left._label.text() == "Test"
        assert switch_right._label.text() == "Test"


class TestTextArea:
    """Tests for TextArea component."""

    def test_textarea_creation(self, qapp, theme_manager):
        """Test textarea creation with placeholder."""
        textarea = TextArea(placeholder="Enter text", theme_manager=theme_manager)
        assert textarea._text_edit.placeholderText() == "Enter text"

    def test_textarea_value(self, qapp, theme_manager):
        """Test textarea value property."""
        textarea = TextArea(theme_manager=theme_manager)
        textarea.value = "Hello\nWorld"
        assert textarea.value == "Hello\nWorld"

    def test_textarea_error(self, qapp, theme_manager):
        """Test textarea error display."""
        textarea = TextArea(theme_manager=theme_manager)
        textarea.show()
        textarea.set_error("Required field")
        assert textarea._error_label.isVisible()
        assert textarea._error_label.text() == "Required field"

        textarea.set_error(None)
        assert not textarea._error_label.isVisible()

    def test_textarea_initial_error(self, qapp, theme_manager):
        """Test textarea with initial error."""
        textarea = TextArea(error="Cannot be empty", theme_manager=theme_manager)
        textarea.show()
        assert textarea._error_label.isVisible()
        assert textarea._error_label.text() == "Cannot be empty"

    def test_textarea_rows(self, qapp, theme_manager):
        """Test textarea respects initial row count."""
        small = TextArea(rows=2, theme_manager=theme_manager)
        large = TextArea(rows=10, theme_manager=theme_manager)
        assert small._text_edit.maximumHeight() < large._text_edit.maximumHeight()

    def test_textarea_auto_grow(self, qapp, theme_manager):
        """Test textarea auto-grows with content."""
        textarea = TextArea(rows=2, auto_grow=True, theme_manager=theme_manager)
        initial_height = textarea._text_edit.maximumHeight()

        textarea.value = "\n".join(["line"] * 10)
        grown_height = textarea._text_edit.maximumHeight()
        assert grown_height > initial_height

    def test_textarea_max_rows(self, qapp, theme_manager):
        """Test textarea respects max_rows limit."""
        textarea = TextArea(rows=2, max_rows=5, auto_grow=True, theme_manager=theme_manager)
        textarea.value = "\n".join(["line"] * 20)
        capped_height = textarea._text_edit.maximumHeight()

        unlimited = TextArea(rows=2, auto_grow=True, theme_manager=theme_manager)
        unlimited.value = "\n".join(["line"] * 20)
        unlimited_height = unlimited._text_edit.maximumHeight()

        assert capped_height < unlimited_height

    def test_textarea_no_auto_grow(self, qapp, theme_manager):
        """Test textarea with auto_grow disabled stays fixed."""
        textarea = TextArea(rows=3, auto_grow=False, theme_manager=theme_manager)
        initial_height = textarea._text_edit.maximumHeight()

        textarea.value = "\n".join(["line"] * 20)
        assert textarea._text_edit.maximumHeight() == initial_height

    def test_textarea_read_only(self, qapp, theme_manager):
        """Test textarea read-only mode."""
        textarea = TextArea(read_only=True, theme_manager=theme_manager)
        assert textarea.read_only is True

        textarea.read_only = False
        assert textarea.read_only is False

    def test_textarea_disabled(self, qapp, theme_manager):
        """Test textarea disabled state."""
        textarea = TextArea(disabled=True, theme_manager=theme_manager)
        assert not textarea._text_edit.isEnabled()

    def test_textarea_text_changed_signal(self, qapp, theme_manager):
        """Test textarea emits text_changed signal."""
        textarea = TextArea(theme_manager=theme_manager)
        received = []
        textarea.text_changed.connect(lambda t: received.append(t))

        textarea.value = "hello"
        assert "hello" in received

    def test_textarea_theme_switch(self, qapp, theme_manager):
        """Test textarea theme switching."""
        textarea = TextArea(theme_manager=theme_manager)
        theme_manager.set_theme("dark")
        assert textarea._text_edit.styleSheet() != ""
        theme_manager.set_theme("light")
        assert textarea._text_edit.styleSheet() != ""
