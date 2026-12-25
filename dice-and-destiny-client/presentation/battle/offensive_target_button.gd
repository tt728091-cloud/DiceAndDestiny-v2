extends "res://presentation/battle/tooltip_button.gd"
## A local target choice over the enemy artwork: an invisible hit area. The
## aim line and the glowing name show the choice (attack_aim.gd).
func _ready() -> void:
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	for state in ["normal", "hover", "pressed", "focus", "disabled"]: add_theme_stylebox_override(state, StyleBoxEmpty.new())

## Over a drawn 2.5D figure only its body is the target, not the box round it.
func _has_point(point: Vector2) -> bool:
	var figure := get_parent()
	if figure != null and figure.has_method("body_at"): return figure.body_at(get_global_transform_with_canvas() * point)
	return Rect2(Vector2.ZERO, size).has_point(point)
