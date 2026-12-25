extends "res://presentation/battle/ink_grid/ink_panel.gd"
## Sliders for the drawn grid's camera, to find the angle that suits the
## drawings while playing: how steeply it looks down, how near it stands and
## how deep its lens is.

const CAMERA := preload("res://presentation/battle/ink_grid/ink_camera.gd")

var camera: CAMERA
var _sliders: Dictionary = {}
var _values: Dictionary = {}
var _both: Label

func setup(value: CAMERA, inspector: Callable) -> void:
	camera = value
	custom_minimum_size.x = 400
	begin("Camera", "battle.tactics.camera", inspector, "Close the camera controls. What you set stays.")
	_row("angle", "Angle", CAMERA.ANGLES, 0.5, "How steeply the camera looks down at this zoom: 10 is nearly from the side, 80 nearly from above. On the grid: hold the right mouse button and drag up or down.")
	_row("zoom", "Zoom", Vector2(CAMERA.ZOOM_OUT, CAMERA.ZOOM_IN), 0.01, "How near the camera stands. On the grid: the mouse wheel.")
	_row("lens", "Depth", CAMERA.LENSES, 0.5, "The camera's lens in degrees. Low is flat like a drawing; high makes near fighters large and far ones small.")
	_both = note("The camera's numbers")
	button(box, "Start values", "Back to the game's own angles and depth.", "reset", func(): camera.use(CAMERA.START); changed.emit(); settled.emit())
	refresh()

func _row(key: String, text: String, limits: Vector2, step: float, tip: String) -> void:
	var row := HBoxContainer.new(); row.add_theme_constant_override("separation", 10); box.add_child(row)
	label(row, text).custom_minimum_size.x = 64
	_sliders[key] = slider(row, key, limits, step, tip, _moved.bind(key))
	var number := label(row); number.custom_minimum_size.x = 56; number.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_values[key] = number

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
