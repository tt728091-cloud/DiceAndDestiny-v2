extends PanelContainer
## What the drawn grid's panels share. They stand beside the board, before the
## enemy stats, and change how it looks while the battle runs (ink_camera_panel.gd,
## ink_size_panel.gd). `inspect` registers a control with the inspector.

signal changed    # something moved: show the grid anew
signal settled    # what is set now is to be saved
signal closed

const TOOLTIP_BUTTON := preload("res://presentation/battle/tooltip_button.gd")

var inspect: Callable
## What the inspector's ids begin with.
var prefix := ""
var box: VBoxContainer

func begin(title: String, id: String, inspector: Callable, close_tip: String) -> void:
	inspect = inspector; prefix = id
	box = VBoxContainer.new(); box.add_theme_constant_override("separation", 8); add_child(box)
	var heading := HBoxContainer.new(); box.add_child(heading)
	var name_label := label(heading, title, 24); name_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	button(heading, "Close", close_tip, "close", func(): closed.emit())

## Shows what is set now; it may also have been changed from elsewhere.
func refresh() -> void: pass

func label(parent: Container, text := "", font_size := 0) -> Label:
	var made := Label.new(); made.text = text
	if font_size > 0: made.add_theme_font_size_override("font_size", font_size)
	parent.add_child(made)
	return made

func note(tip: String) -> Label:
	var made := label(box, "", 16); made.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	inspect.call(made, prefix + ".numbers", tip)
	return made

func button(parent: Container, text: String, tip: String, key: String, act: Callable) -> Button:
	var made := TOOLTIP_BUTTON.new(); made.text = text; made.tooltip_text = tip; made.focus_mode = Control.FOCUS_NONE
	made.set_meta("battle_utility", true); made.pressed.connect(act); parent.add_child(made); inspect.call(made, prefix + "." + key, tip)
	return made

## `moved` is called with every new value while the knob is dragged.
func slider(parent: Container, key: String, limits: Vector2, step: float, tip: String, moved: Callable) -> HSlider:
	var made := HSlider.new(); made.min_value = limits.x; made.max_value = limits.y; made.step = step
	made.size_flags_horizontal = Control.SIZE_EXPAND_FILL; made.size_flags_vertical = Control.SIZE_SHRINK_CENTER; made.custom_minimum_size.y = 28
	made.focus_mode = Control.FOCUS_NONE; made.tooltip_text = tip; made.scrollable = false
	made.value_changed.connect(moved); made.drag_ended.connect(func(_any): settled.emit())
	parent.add_child(made); inspect.call(made, prefix + "." + key, tip)
	return made
