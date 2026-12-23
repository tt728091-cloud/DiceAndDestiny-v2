extends PanelContainer
## Sliders for the drawn grid's camera, to find the angle that suits the
## drawings while playing: how steeply it looks down, how near it stands and
## how deep its lens is. `inspect` registers a control with the inspector.

signal changed    # something moved: show the grid anew
signal settled    # the angles or the lens are to be saved
signal closed

const CAMERA := preload("res://presentation/battle/ink_grid/ink_camera.gd")
const TOOLTIP_BUTTON := preload("res://presentation/battle/tooltip_button.gd")

var camera: CAMERA
var _sliders: Dictionary = {}
var _values: Dictionary = {}
var _both: Label

func setup(value: CAMERA, inspect: Callable) -> void:
	camera = value
	custom_minimum_size.x = 400
	var box := VBoxContainer.new(); box.add_theme_constant_override("separation", 8); add_child(box)
	var heading := HBoxContainer.new(); box.add_child(heading)
	var title := Label.new(); title.text = "Camera"; title.add_theme_font_size_override("font_size", 24); title.size_flags_horizontal = Control.SIZE_EXPAND_FILL; heading.add_child(title)
	_button(heading, "Close", "Close the camera controls. What you set stays.", "battle.tactics.camera.close", inspect, func(): closed.emit())
	_slider(box, "angle", "Angle", CAMERA.ANGLES, 0.5, "How steeply the camera looks down at this zoom: 10 is nearly from the side, 80 nearly from above. On the grid: hold the right mouse button and drag up or down.", inspect)
	_slider(box, "zoom", "Zoom", Vector2(CAMERA.ZOOM_OUT, CAMERA.ZOOM_IN), 0.01, "How near the camera stands. On the grid: the mouse wheel.", inspect)
	_slider(box, "lens", "Depth", CAMERA.LENSES, 0.5, "The camera's lens in degrees. Low is flat like a drawing; high makes near fighters large and far ones small.", inspect)
	_both = Label.new(); _both.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; _both.add_theme_font_size_override("font_size", 16); box.add_child(_both)
	inspect.call(_both, "battle.tactics.camera.numbers", "The camera's numbers")
	_button(box, "Start values", "Back to the game's own angles and depth.", "battle.tactics.camera.reset", inspect, func(): camera.use(CAMERA.START); changed.emit(); settled.emit())
	refresh()

func _button(parent: Container, text: String, tip: String, id: String, inspect: Callable, act: Callable) -> void:
	var button := TOOLTIP_BUTTON.new(); button.text = text; button.tooltip_text = tip; button.focus_mode = Control.FOCUS_NONE
	button.set_meta("battle_utility", true); button.pressed.connect(act); parent.add_child(button); inspect.call(button, id, tip)

func _slider(parent: Container, key: String, text: String, limits: Vector2, step: float, tip: String, inspect: Callable) -> void:
	var row := HBoxContainer.new(); row.add_theme_constant_override("separation", 10); parent.add_child(row)
	var name_label := Label.new(); name_label.text = text; name_label.custom_minimum_size.x = 64; row.add_child(name_label)
	var slider := HSlider.new(); slider.min_value = limits.x; slider.max_value = limits.y; slider.step = step
	slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL; slider.size_flags_vertical = Control.SIZE_SHRINK_CENTER; slider.custom_minimum_size.y = 28
	slider.focus_mode = Control.FOCUS_NONE; slider.tooltip_text = tip; slider.scrollable = false
	slider.value_changed.connect(_moved.bind(key)); slider.drag_ended.connect(func(_any): settled.emit())
	row.add_child(slider); inspect.call(slider, "battle.tactics.camera." + key, tip)
	var number := Label.new(); number.custom_minimum_size.x = 56; number.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; row.add_child(number)
	_sliders[key] = slider; _values[key] = number

func _moved(value: float, key: String) -> void:
	match key:
		"angle": camera.set_angle(value)
		"zoom": camera.zoom = value
		"lens": camera.lens = value
	changed.emit()

## Shows the camera as it is now; it also moves by mouse and wheel.
func refresh() -> void:
	_sliders.angle.set_value_no_signal(camera.angle()); _values.angle.text = "%d°" % roundi(camera.angle())
	_sliders.zoom.set_value_no_signal(camera.zoom); _values.zoom.text = "%.1f×" % camera.zoom
	_sliders.lens.set_value_no_signal(camera.lens); _values.lens.text = "%d°" % roundi(camera.lens)
	_both.text = "Zoomed out %d°, zoomed in %d°, depth %d°. The angle counts for the zoom you set it at; in between it changes by itself. Saved for your next battles." % [roundi(camera.far), roundi(camera.near), roundi(camera.lens)]
