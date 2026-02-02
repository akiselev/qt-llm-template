"""Integration tests for input components."""

import pytest
from PySide6.QtCore import Qt

from app.components.button import Button
from app.components.icon_button import IconButton
from app.components.input import Input
from app.components.select import Select, SelectOption
from app.components.checkbox import Checkbox
from app.components.switch import Switch
from app.components.radio_group import RadioGroup
from app.components.slider import Slider
from app.components.number_input import NumberInput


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


class TestRadioGroup:
    """Tests for RadioGroup component."""

    def test_radio_group_creation(self, qapp, theme_manager):
        """Test radio group creation with options."""
        options = [("opt1", "Option 1"), ("opt2", "Option 2")]
        radio = RadioGroup(options, theme_manager=theme_manager)
        assert len(radio._buttons) == 2

    def test_radio_group_initial_value(self, qapp, theme_manager):
        """Test radio group initial value selection."""
        options = [("opt1", "Option 1"), ("opt2", "Option 2")]
        radio = RadioGroup(options, value="opt2", theme_manager=theme_manager)
        assert radio.value == "opt2"

    def test_radio_group_value_changed(self, qapp, theme_manager):
        """Test radio group value change signal."""
        options = [("opt1", "Option 1"), ("opt2", "Option 2")]
        radio = RadioGroup(options, value="opt1", theme_manager=theme_manager)

        received_values = []
        radio.value_changed.connect(lambda v: received_values.append(v))

        radio.value = "opt2"
        assert "opt2" in received_values

    def test_radio_group_no_initial_value(self, qapp, theme_manager):
        """Test radio group with no initial selection."""
        options = [("opt1", "Option 1"), ("opt2", "Option 2")]
        radio = RadioGroup(options, theme_manager=theme_manager)
        assert radio.value is None

    def test_radio_group_horizontal(self, qapp, theme_manager):
        """Test radio group horizontal orientation."""
        options = [("a", "A"), ("b", "B")]
        radio = RadioGroup(options, orientation="horizontal", theme_manager=theme_manager)
        assert len(radio._buttons) == 2

    def test_radio_group_label(self, qapp, theme_manager):
        """Test radio group with label."""
        options = [("a", "A"), ("b", "B")]
        radio = RadioGroup(options, label="Pick one", theme_manager=theme_manager)
        assert radio._label is not None
        assert radio._label.text() == "Pick one"

    def test_radio_group_theme_switch(self, qapp, theme_manager):
        """Test radio group theme switching."""
        options = [("a", "A"), ("b", "B")]
        radio = RadioGroup(options, theme_manager=theme_manager)
        theme_manager.set_theme("dark")
        theme_manager.set_theme("light")
        # Should not raise


class TestSlider:
    """Tests for Slider component."""

    def test_slider_creation(self, qapp, theme_manager):
        """Test slider creation with defaults."""
        slider = Slider(theme_manager=theme_manager)
        assert slider.value == 0

    def test_slider_initial_value(self, qapp, theme_manager):
        """Test slider with initial value."""
        slider = Slider(min_val=0, max_val=100, value=50, theme_manager=theme_manager)
        assert slider.value == 50

    def test_slider_value_changed(self, qapp, theme_manager):
        """Test slider value change signal."""
        slider = Slider(min_val=0, max_val=100, theme_manager=theme_manager)

        received_values = []
        slider.value_changed.connect(lambda v: received_values.append(v))

        slider.value = 75
        assert 75 in received_values

    def test_slider_label(self, qapp, theme_manager):
        """Test slider with label."""
        slider = Slider(label="Volume", theme_manager=theme_manager)
        assert slider._label is not None
        assert slider._label.text() == "Volume"

    def test_slider_show_value(self, qapp, theme_manager):
        """Test slider value display."""
        slider = Slider(value=42, show_value=True, theme_manager=theme_manager)
        assert slider._value_label is not None
        assert slider._value_label.text() == "42"

    def test_slider_value_label_updates(self, qapp, theme_manager):
        """Test slider value label updates on change."""
        slider = Slider(show_value=True, theme_manager=theme_manager)
        slider.value = 60
        assert slider._value_label.text() == "60"

    def test_slider_theme_switch(self, qapp, theme_manager):
        """Test slider theme switching."""
        slider = Slider(label="Test", show_value=True, theme_manager=theme_manager)
        theme_manager.set_theme("dark")
        theme_manager.set_theme("light")


class TestNumberInput:
    """Tests for NumberInput component."""

    def test_number_input_creation(self, qapp, theme_manager):
        """Test number input creation."""
        num = NumberInput(theme_manager=theme_manager)
        assert num.value == 0

    def test_number_input_initial_value(self, qapp, theme_manager):
        """Test number input with initial value."""
        num = NumberInput(value=42, theme_manager=theme_manager)
        assert num.value == 42

    def test_number_input_increment(self, qapp, theme_manager):
        """Test number input increment."""
        num = NumberInput(value=10, step=5, theme_manager=theme_manager)
        num._inc_button.click()
        assert num.value == 15

    def test_number_input_decrement(self, qapp, theme_manager):
        """Test number input decrement."""
        num = NumberInput(value=10, step=5, theme_manager=theme_manager)
        num._dec_button.click()
        assert num.value == 5

    def test_number_input_clamp_max(self, qapp, theme_manager):
        """Test number input clamping to max."""
        num = NumberInput(value=99, max_val=100, step=5, theme_manager=theme_manager)
        num._inc_button.click()
        assert num.value == 100

    def test_number_input_clamp_min(self, qapp, theme_manager):
        """Test number input clamping to min."""
        num = NumberInput(value=2, min_val=0, step=5, theme_manager=theme_manager)
        num._dec_button.click()
        assert num.value == 0

    def test_number_input_decimals(self, qapp, theme_manager):
        """Test number input with decimals."""
        num = NumberInput(value=0.5, step=0.1, decimals=1, theme_manager=theme_manager)
        assert num._line_edit.text() == "0.5"
        num._inc_button.click()
        assert num._line_edit.text() == "0.6"

    def test_number_input_value_changed(self, qapp, theme_manager):
        """Test number input value change signal."""
        num = NumberInput(value=10, theme_manager=theme_manager)

        received_values = []
        num.value_changed.connect(lambda v: received_values.append(v))

        num.value = 20
        assert 20.0 in received_values

    def test_number_input_prefix_suffix(self, qapp, theme_manager):
        """Test number input with prefix and suffix."""
        num = NumberInput(prefix="$", suffix="px", theme_manager=theme_manager)
        assert num._prefix_label is not None
        assert num._prefix_label.text() == "$"
        assert num._suffix_label is not None
        assert num._suffix_label.text() == "px"

    def test_number_input_label(self, qapp, theme_manager):
        """Test number input with label."""
        num = NumberInput(label="Font Size", theme_manager=theme_manager)
        assert num._label is not None
        assert num._label.text() == "Font Size"

    def test_number_input_theme_switch(self, qapp, theme_manager):
        """Test number input theme switching."""
        num = NumberInput(label="Test", prefix="$", theme_manager=theme_manager)
        theme_manager.set_theme("dark")
        theme_manager.set_theme("light")
