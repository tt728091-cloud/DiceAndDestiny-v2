extends "res://presentation/battle/tactics_battlefield.gd"
## The Tactics Sandbox grid in the drawn 2.5D look: the same control as the
## flat grid (same data, signals and inspector ids), with the kit's 3D board,
## creatures and effects in its place. The camera looks down at an angle, so a
## click is cast to the floor to find its square, and labels stand where the
## camera sees their square. A creature is taller than its square: a click on
## its drawn body means the creature, nearest first; a click on the floor
## beside or behind it means that floor. The square a body hides is passed
## along with the click (`clicked_floor`), so that it is never out of reach.

const STAGE := preload("res://presentation/battle/ink_grid/ink_stage.gd")
const VIEW := preload("res://presentation/battle/ink_grid/ink_view.gd")
const SHADE := Color(0.016, 0.016, 0.019, 0.86)

## The screen keeps the 3D view across its rebuilds and hands it over.
var stage: Node
var in_round := false
## The square under the pointer while a square is being chosen.
var pointed := Vector2i(-1, -1)
var _pointer := Vector2.ZERO
var _pointer_on := false
var _eyes := VIEW.new()
var _picture := Rect2()
var _front: Control
var _dots := 1.0

func _ready() -> void:
	super._ready()
	_front = Control.new(); _front.name = "GridFront"; _front.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_front.draw.connect(_draw_front); add_child(_front); _front.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

func take_stage(value: Node) -> void:
	stage = value; stage.grid = self

# --- Geometry -------------------------------------------------------------------------

func cell_size() -> float: return _eyes.scale_at(Vector3.ZERO)
func square_position(square: Vector2) -> Vector2: return square_rect(square).position
func square_center(square: Vector2) -> Vector2: return _eyes.project(_eyes.at(square))
func square_rect(square: Vector2) -> Rect2: return VIEW.bounds(_eyes.corners(square))
func square_at(point: Vector2) -> Vector2i: return _eyes.square_at(point)
func grid_rect() -> Rect2: return _eyes.floor_rect()

## The upright box round a figure on a square: from its head to its feet.
func figure_rect(square: Vector2, tall: float) -> Rect2:
	var foot := _eyes.at(square)
	var wide := _eyes.scale_at(foot) * 0.9
	var top := _eyes.project(foot + Vector3.UP * tall)
	return Rect2(top.x - wide * 0.5, top.y, wide, _eyes.project(foot + Vector3(0, 0, 0.40)).y - top.y)

func creature_rect(id: String) -> Rect2:
	return figure_rect(creatures.get(id, {}).get("square", Vector2.ZERO), stage.actors[id].height if stage != null and stage.actors.has(id) else 1.9)

func ghost_rect(id: String) -> Rect2: return square_rect(ghosts.get(id, Vector2.ZERO))

func _has_point(point: Vector2) -> bool:
	return square_at(point).x >= 0

func layout() -> void:
	var grid := grid_size()
	if grid == Vector2i.ZERO: return
	_eyes.setup(grid, FREE_AREA.get_center() + (view_state.pan if view_state != null else Vector2.ZERO), view_state.zoom if view_state != null else 1.0)
	for key in _square_marks:
		var mark: Control = _square_marks[key]
		var rect := square_rect(Vector2(key)); mark.position = rect.position; mark.size = rect.size
	_frame()
	place_tokens()
	_place_badges()
	queue_redraw()

## The 3D view covers only the part of the screen its scene can reach.
func _frame() -> void:
	if stage == null or not is_inside_tree(): return
	var rect := _eyes.scene_rect().intersection(Rect2(Vector2.ZERO, size))
	if rect.size.x < 1 or rect.size.y < 1: return
	# Whole steps, so that a drag does not make a new picture every frame.
	var from := (rect.position / 64.0).floor() * 64.0
	_picture = Rect2(from, ((rect.end - from) / 64.0).ceil() * 64.0)
	_dots = maxf(0.25, get_screen_transform().get_scale().x)
	stage.frame(_eyes, _picture, _dots)

func zoom_at(point: Vector2, factor: float) -> void:
	var before: float = view_state.zoom
	view_state.zoom = clampf(before * factor, 0.6, 2.4)
	view_state.pan += (point - _eyes.middle) * (1.0 - view_state.zoom / before)
	layout()

func set_arena(value: Dictionary, inspect: Callable) -> void:
	super.set_arena(value, inspect)
	if stage != null: stage.set_terrain(arena.get("terrain", []))

# --- Tokens ---------------------------------------------------------------------------------

func refresh(inspect: Callable) -> void:
	super.refresh(inspect)
	move_child(_front, -1)

func _new_token() -> Token: return InkToken.new()

func place_tokens() -> void:
	super.place_tokens()
	# Whoever stands nearer to the viewer is picked first.
	var order := tokens.keys()
	order.sort_custom(func(a, b): return creatures.get(a, {}).get("square", Vector2.ZERO).y < creatures.get(b, {}).get("square", Vector2.ZERO).y)
	var from := _square_marks.size()
	for i in order.size():
		if tokens[order[i]].get_index() != from + i: move_child(tokens[order[i]], from + i)
	if _front != null: _front.queue_redraw()

func _token_pressed(id: String) -> void:
	var token: InkToken = tokens[id]
	if token.dragged: token.dragged = false; return
	clicked_floor = square_at(token.pressed_at)
	super._token_pressed(id)

## Is this place on the grid on a creature's body? The middle of its box
## always is, whatever its pose.
func on_body(id: String, point: Vector2) -> bool:
	var rect := creature_rect(id)
	if point.distance_to(rect.get_center()) < cell_size() * 0.17: return true
	if stage == null or not stage.actors.has(id): return rect.grow_individual(-rect.size.x * 0.2, 0, -rect.size.x * 0.2, 0).has_point(point)
	return stage.actors[id].touches(_eyes, point)

func drag_by(relative: Vector2) -> void:
	view_state.pan += relative
	layout()

func _badge_spot(square: Vector2, target: String, badge: Vector2, below: bool) -> Vector2:
	var middle := square_center(square)
	if below: return Vector2(middle.x - badge.x * 0.5, square_rect(square).end.y + 4)
	return Vector2(middle.x - badge.x * 0.5, (creature_rect(target).position.y if creatures.has(target) else square_rect(square).position.y) - badge.y - 4)

# --- Playback -----------------------------------------------------------------------------------

func begin_round(movement: Dictionary, seconds: float, place: Callable) -> Dictionary:
	in_round = true
	return stage.begin_round(movement, seconds, place) if stage != null else super.begin_round(movement, seconds, place)

func show_round(clock: float) -> void:
	in_round = true
	if stage != null: stage.show_round(clock)

func end_round() -> void:
	in_round = false
	if stage != null: stage.end_round()

# --- Picture -----------------------------------------------------------------------------------------

func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion: _pointer = event.position; _pointer_on = true
	super._gui_input(event)

func _notification(what: int) -> void:
	if what == NOTIFICATION_MOUSE_EXIT_SELF: _pointer_on = false

func _process(_delta: float) -> void:
	var under := square_at(_pointer) if _pointer_on and not _dragging else Vector2i(-1, -1)
	pointed = under if choices.has(under) else Vector2i(-1, -1)
	if stage != null and is_inside_tree() and not is_equal_approx(_dots, maxf(0.25, get_screen_transform().get_scale().x)): _frame()

func _draw() -> void:
	if grid_size() == Vector2i.ZERO: return
	draw_rect(Rect2(Vector2.ZERO, size), SHADE)
	if stage != null and _picture.size.x > 0: draw_texture_rect(stage.picture(), _picture, false)
	if _front != null: _front.queue_redraw()

## Chalk labels in front of the board: who a ghost is, the round, and the
## numbers of the blows.
func _draw_front() -> void:
	var font := get_theme_default_font()
	for id in ghosts:
		var unit := _eyes.scale_at(_eyes.at(ghosts[id]))
		var at := square_center(ghosts[id])
		_front.draw_string_outline(font, at + Vector2(-unit * 0.5, unit * 0.08), str(creatures.get(id, {}).get("label", "?")), HORIZONTAL_ALIGNMENT_CENTER, unit, int(unit * 0.22), 5, Color(0, 0, 0, 0.7))
		_front.draw_string(font, at + Vector2(-unit * 0.5, unit * 0.08), str(creatures.get(id, {}).get("label", "?")), HORIZONTAL_ALIGNMENT_CENTER, unit, int(unit * 0.22), Color(0.95, 0.93, 0.86, 0.85))
	if not banner.is_empty():
		var width := font.get_string_size(banner, HORIZONTAL_ALIGNMENT_LEFT, -1, 26).x + 28
		var plate := Rect2(Vector2(FREE_AREA.get_center().x - width * 0.5, FREE_AREA.position.y + 8), Vector2(width, 40))
		_front.draw_rect(plate, Color(0.05, 0.04, 0.03, 0.85))
		_front.draw_rect(plate, Color("a68b51"), false, 2)
		_front.draw_string(font, plate.position + Vector2(14, 29), banner, HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Color("ffe4a1"))
	var now := Time.get_ticks_msec()
	for floater in floaters:
		var age := (now - int(floater.born_ms)) / 1000.0
		if age < 0 or age > 1.6: continue
		var foot := _eyes.at(floater.position)
		var unit := _eyes.scale_at(foot)
		var width := unit * 6.0
		var letters := int(clampf(unit * 0.30, 17, 34))
		var at := _eyes.project(foot + Vector3.UP * 1.7) + Vector2(-width * 0.5, -age * unit * 0.4 - int(floater.get("lift", 0)) * letters * 1.3)
		var color: Color = floater.color; color.a = clampf(1.6 - age, 0, 1)
		_front.draw_string_outline(font, at, str(floater.text), HORIZONTAL_ALIGNMENT_CENTER, width, letters, 7, Color(0, 0, 0, color.a))
		_front.draw_string(font, at, str(floater.text), HORIZONTAL_ALIGNMENT_CENTER, width, letters, color)

## A creature's place on the screen: its body takes the pointer, its health and
## name stand at the front edge of its square. A drag that starts on it moves
## the grid like any other.
class InkToken extends "res://presentation/battle/tactics_battlefield.gd".Token:
	var pressed_at := Vector2.ZERO
	var dragged := false
	var _down := false

	func _has_point(point: Vector2) -> bool: return board.on_body(creature_id, position + point)

	## The same test in the screen's own coordinates, for the attack targets
	## and intents that lie over the creature.
	func body_at(point: Vector2) -> bool: return _has_point(get_global_transform_with_canvas().affine_inverse() * point)

	func _gui_input(event: InputEvent) -> void:
		if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
			_down = event.pressed
			if event.pressed: pressed_at = position + event.position; dragged = false
		elif event is InputEventMouseMotion and _down:
			if (position + event.position).distance_to(pressed_at) > DRAG_THRESHOLD: dragged = true
			if dragged: board.drag_by(event.relative)

	func _draw() -> void:
		if board == null: return
		var data: Dictionary = board.creatures.get(creature_id, {})
		var fade := 1.0 - float(board.falling.get(creature_id, 0.0))
		if data.get("defeated", false) and not board.falling.has(creature_id): fade = 0.0
		if fade <= 0.0: return
		var square: Rect2 = board.square_rect(data.get("square", Vector2.ZERO))
		var wide := clampf(square.size.x * 0.62, 26.0, 90.0)
		var thick := clampf(square.size.x * 0.075, 4.0, 9.0)
		var bar := Rect2(Vector2(square.get_center().x - wide * 0.5, square.end.y - thick * 0.5) - position, Vector2(wide, thick))
		var max_hp := maxi(1, int(data.get("max_hp", 1)))
		var hp := clampi(int(data.get("hp", 0)), 0, max_hp)
		draw_rect(bar.grow(1.5), Color(0.02, 0.02, 0.02, 0.85 * fade))
		draw_rect(Rect2(bar.position, Vector2(bar.size.x * hp / max_hp, bar.size.y)), Color(0.80, 0.26, 0.21, fade))
		var font := get_theme_default_font()
		var letters := int(clampf(square.size.x * 0.19, 11, 22))
		var name := str(data.get("label", "?")) + (" »" if data.get("running", false) else "")
		var at := bar.position + Vector2(-square.size.x, bar.size.y + letters)
		draw_string_outline(font, at, name, HORIZONTAL_ALIGNMENT_CENTER, wide + square.size.x * 2.0, letters, 5, Color(0, 0, 0, 0.85 * fade))
		draw_string(font, at, name, HORIZONTAL_ALIGNMENT_CENTER, wide + square.size.x * 2.0, letters, Color(1, 0.85, 0.3, fade) if data.get("running", false) else Color(0.93, 0.91, 0.84, fade))
