extends "res://presentation/battle/tactics_battlefield.gd"
## The Tactics Sandbox grid in the drawn 2.5D look: the same control as the
## flat grid (same data, signals and inspector ids), with the kit's 3D board,
## creatures and effects in its place. The camera looks down at an angle, so a
## click is cast to the floor to find its square, and labels stand where the
## camera sees their square. A creature is taller than its square: a click on
## its drawn body means the creature, nearest first; a click on the floor
## beside or behind it means that floor. The square a body hides is passed
## along with the click (`clicked_floor`), so that it is never out of reach.
##
## Holding the right button and dragging sideways turns the board under the
## camera, all the way round; dragging up and down changes how steeply it is
## seen; the left button moves it and the wheel comes closer. All of it is only
## for the look: squares keep their names and rules. The camera lives in the
## screen's `view_state`, which outlives this control.

## The player set the angle by hand; the screen saves it.
signal camera_set
## The grid is seen differently now (or was laid out anew).
signal camera_moved

const STAGE := preload("res://presentation/battle/ink_grid/ink_stage.gd")
const VIEW := preload("res://presentation/battle/ink_grid/ink_view.gd")
const CAMERA := preload("res://presentation/battle/ink_grid/ink_camera.gd")
const SHADE := Color(0.016, 0.016, 0.019, 0.86)
## Half round for 640 pixels: the near edge about follows the pointer.
const TURN_PER_PIXEL := PI / 640.0
const TILT_PER_PIXEL := 0.15
## The 3D picture grows and shrinks in steps of this many dots.
const STEP := 64.0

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

func cell_size() -> float: return _eyes.scale_at(_eyes.focus)
func square_position(square: Vector2) -> Vector2: return square_rect(square).position
func square_center(square: Vector2) -> Vector2: return _eyes.project(_eyes.at(square))
func square_rect(square: Vector2) -> Rect2: return VIEW.bounds(_eyes.corners(square))
func square_at(point: Vector2) -> Vector2i: return _eyes.square_at(point)
func grid_rect() -> Rect2: return _eyes.floor_rect()

## The upright box round a figure on a square: from its head to its feet, and
## as wide as it stands there (`breadth`).
func figure_rect(square: Vector2, tall: float, breadth := 1.0) -> Rect2:
	var foot := _eyes.at(square)
	var wide := _eyes.scale_at(foot) * 0.9 * breadth
	var top := _eyes.project(foot + Vector3.UP * tall)
	return Rect2(top.x - wide * 0.5, top.y, wide, _eyes.project(foot + _eyes.front * 0.40).y - top.y)

## Where a figure's health and name hang, and how large a square is there.
func label_spot(square: Vector2) -> Vector2: return _eyes.foot(square)
func label_size(square: Vector2) -> float: return _eyes.scale_at(_eyes.at(square) + _eyes.front * 0.5)

func creature_rect(id: String) -> Rect2:
	var square: Vector2 = creatures.get(id, {}).get("square", Vector2.ZERO)
	if stage == null or not stage.actors.has(id): return figure_rect(square, 1.9)
	return figure_rect(square, stage.actors[id].height, stage.actors[id].breadth())

func ghost_rect(id: String) -> Rect2: return square_rect(ghosts.get(id, Vector2.ZERO))

func _has_point(point: Vector2) -> bool:
	return square_at(point).x >= 0

func layout() -> void:
	if grid_size() == Vector2i.ZERO: return
	_aim()
	for key in _square_marks:
		var mark: Control = _square_marks[key]
		var rect := square_rect(Vector2(key)); mark.position = rect.position; mark.size = rect.size
	_frame()
	place_tokens()
	_place_badges()
	queue_redraw()
	camera_moved.emit()

func _aim() -> void:
	_eyes.setup(grid_size(), FREE_AREA, view_state.camera if view_state != null else CAMERA.new())

## The 3D view covers only the part of the screen its scene can reach.
func _frame() -> void:
	if stage == null or not is_inside_tree(): return
	var walls = stage.board.walls if stage.walled() else null
	var scene := _eyes.scene_rect(stage.grown()) if walls == null else _eyes.scene_rect(stage.grown(), walls.GAP + walls.THICK + 0.1, walls.HIGH)
	var rect := scene.intersection(Rect2(Vector2.ZERO, size))
	if rect.size.x < 1 or rect.size.y < 1: return
	# While the camera moves the picture only ever grows, and otherwise it changes in
	# whole steps, so that a drag does not make a new picture every frame.
	if view_state != null and view_state.camera.moving() and _picture.has_area(): rect = rect.merge(_picture)
	# The steps are whole dots of the screen, or every dot of the picture would be shared
	# out between its neighbours.
	_dots = real_dots()
	var step := STEP / _dots
	var from := (rect.position / step + Vector2.ONE * 0.001).floor() * step
	_picture = Rect2(from, ((rect.end - from) / step - Vector2.ONE * 0.001).ceil() * step)
	stage.frame(_eyes, _picture, _dots)
	queue_redraw()

## How many dots of the screen one design pixel has. What counts is how much the
## window enlarges the whole game (1.8 on a window 3456 dots wide, 2 on a 4K
## one); get_screen_transform() leaves that out and always says 1, and the
## picture is then drawn small and blown up.
func real_dots() -> float:
	return maxf(0.25, (get_viewport().get_final_transform() * get_global_transform_with_canvas()).get_scale().x)

func set_arena(value: Dictionary, inspect: Callable) -> void:
	super.set_arena(value, inspect)
	if stage != null: stage.set_terrain(arena.get("terrain", []), str(arena.get("id", "")))

# --- Tokens ---------------------------------------------------------------------------------

func refresh(inspect: Callable) -> void:
	super.refresh(inspect)
	move_child(_front, -1)

func _new_token() -> Token: return InkToken.new()

func place_tokens() -> void:
	super.place_tokens()
	# Whoever stands nearer to the viewer is picked first.
	var order := tokens.keys()
	var near := {}
	for id in order: near[id] = _eyes.nearness(_eyes.at(creatures.get(id, {}).get("square", Vector2.ZERO)))
	order.sort_custom(func(a, b): return near[a] < near[b])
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
	if point.distance_to(rect.get_center()) < rect.size.x * 0.19: return true
	if stage == null or not stage.actors.has(id): return rect.grow_individual(-rect.size.x * 0.2, 0, -rect.size.x * 0.2, 0).has_point(point)
	return stage.actors[id].touches(_eyes, point)

# --- The camera --------------------------------------------------------------------------------------

## Zooms about a point: the floor under it stays under it, while the camera
## comes closer and lower.
func zoom_at(point: Vector2, factor: float) -> void:
	var camera: CAMERA = view_state.camera
	var at := _eyes.floor_at(point)
	if not _on_floor(at): point = _eyes.project(camera.focus); at = camera.focus
	camera.zoom = clampf(camera.zoom * factor, CAMERA.ZOOM_OUT, CAMERA.ZOOM_IN)
	_aim()
	if at != camera.focus: _move_focus(at - _eyes.floor_at(point))
	layout()

## Moves the board: the floor taken hold of stays under the pointer.
func drag_by(relative: Vector2, at: Vector2) -> void:
	_move_focus(_eyes.floor_at(at - relative) - _eyes.floor_at(at))
	layout()

## The camera never leaves the board.
func _move_focus(by: Vector3) -> void:
	if not by.is_finite(): return
	var edge := Vector2(grid_size()) * 0.5
	var to: Vector3 = view_state.camera.focus + by
	view_state.camera.focus = Vector3(clampf(to.x, -edge.x, edge.x), 0, clampf(to.z, -edge.y, edge.y))

## Is this floor on the board or just beside it, and not out at the horizon?
func _on_floor(at: Vector3) -> bool:
	return at.is_finite() and absf(at.x) < grid_size().x * 0.5 + 2.0 and absf(at.z) < grid_size().y * 0.5 + 2.0

## Turns the board to an angle, about the place the camera looks at.
func turn_to(angle: float) -> void:
	view_state.camera.turn = angle
	layout()

## By key: to the next side (-1 or 1), or back to the front by the shorter way.
func turn_side(step: int) -> void:
	var camera: CAMERA = view_state.camera
	if camera.hand > CAMERA.Hand.PRESSED: return
	camera.goal = (roundi((camera.goal if is_finite(camera.goal) else camera.turn) / (PI * 0.5)) + step) * PI * 0.5

func turn_front() -> void:
	if view_state.camera.hand <= CAMERA.Hand.PRESSED: view_state.camera.goal = roundf(view_state.camera.turn / TAU) * TAU

func _turn_on(delta: float) -> void:
	if view_state == null or not is_finite(view_state.camera.goal): return
	var camera: CAMERA = view_state.camera
	if absf(camera.goal - camera.turn) > 0.004:
		turn_to(lerpf(camera.turn, camera.goal, 1.0 - exp(-9.0 * minf(delta, 0.1))))
		return
	var angle := wrapf(camera.goal, -PI, PI)
	camera.goal = INF
	turn_to(angle)

## The right button is taken before any control sees it, so that a turn can
## start on a creature, its badge or the empty space beside the board, and
## goes on when the screen is rebuilt or the pointer leaves the grid. A drag
## does one thing: the way it starts decides between turning and tilting.
func _input(event: InputEvent) -> void:
	if view_state == null or not event is InputEventMouse or not is_visible_in_tree(): return
	var camera: CAMERA = view_state.camera
	var at: Vector2 = get_global_transform_with_canvas().affine_inverse() * event.position
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_RIGHT:
		if event.pressed:
			if not _is_battlefield(get_viewport().gui_get_hovered_control()): return
			camera.hand = CAMERA.Hand.PRESSED; camera.from = at
		elif camera.hand != CAMERA.Hand.NONE: _let_go()
		else: return
		get_viewport().set_input_as_handled()
	elif event is InputEventMouseMotion and camera.hand != CAMERA.Hand.NONE:
		if not event.button_mask & MOUSE_BUTTON_MASK_RIGHT: _let_go(); return
		var way := at - camera.from
		if camera.hand == CAMERA.Hand.PRESSED and way.length() > DRAG_THRESHOLD:
			camera.hand = CAMERA.Hand.TURNING if absf(way.x) >= absf(way.y) else CAMERA.Hand.TILTING
			camera.goal = INF; camera.from = at
		elif camera.hand == CAMERA.Hand.TURNING:
			camera.from = at; turn_to(wrapf(camera.turn - way.x * TURN_PER_PIXEL, -PI, PI))
		elif camera.hand == CAMERA.Hand.TILTING:
			camera.from = at; camera.set_angle(camera.angle() + way.y * TILT_PER_PIXEL); layout()
		get_viewport().set_input_as_handled()

func _let_go() -> void:
	var tilted: bool = view_state.camera.hand == CAMERA.Hand.TILTING
	view_state.camera.hand = CAMERA.Hand.NONE
	layout()
	if tilted: camera_set.emit()

## The grid, what stands on it, or nothing at all: everything but the hand,
## the panels and the buttons round it.
func _is_battlefield(over: Control) -> bool:
	return over == null or over == self or is_ancestor_of(over) or over.is_ancestor_of(self) or "figure" in over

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

func _process(delta: float) -> void:
	_turn_on(delta)
	var under := square_at(_pointer) if _pointer_on and not _dragging and not view_state.camera.moving() else Vector2i(-1, -1)
	pointed = under if choices.has(under) else Vector2i(-1, -1)
	if stage != null and is_inside_tree() and not is_equal_approx(_dots, real_dots()): _frame()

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
		var width := font.get_string_size(banner, HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x + 24
		var plate := Rect2(CORNER.position + Vector2(0, CORNER.size.y + 6), Vector2(width, 32))
		_front.draw_rect(plate, Color(0.05, 0.04, 0.03, 0.85))
		_front.draw_rect(plate, Color("a68b51"), false, 2)
		_front.draw_string(font, plate.position + Vector2(12, 22), banner, HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color("ffe4a1"))
	var now := Time.get_ticks_msec()
	var written: Array[Rect2] = []
	for floater in floaters:
		var age := (now - int(floater.born_ms)) / 1000.0
		if age < 0 or age > 1.6: continue
		var foot := _eyes.at(floater.position)
		var unit := _eyes.scale_at(foot)
		var width := unit * 6.0
		var letters := int(clampf(unit * 0.30, 17, 34))
		var struck: String = str(floater.get("of", ""))
		var over: float = stage.actors[struck].height + 0.15 if stage != null and stage.actors.has(struck) else 2.1
		var at := _eyes.project(foot + Vector3.UP * over) + Vector2(-width * 0.5, -age * unit * 0.4 - int(floater.get("lift", 0)) * letters * 1.3)
		at.y = maxf(at.y, letters * 2.4)   # over the back row there is room for two lines
		var color: Color = floater.color; color.a = clampf(1.6 - age, 0, 1)
		# Fighters in line with the camera: their numbers stand one over another.
		var length := font.get_string_size(str(floater.text), HORIZONTAL_ALIGNMENT_LEFT, -1, letters).x
		var line := Rect2(at.x + (width - length) * 0.5, at.y - letters, length, letters * 1.2)
		for i in written.size():
			if written.any(func(other): return other.intersects(line)): line.position.y -= letters * 1.25
		written.append(line); at.y = line.position.y + letters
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
			if dragged: board.drag_by(event.relative, position + event.position)

	func _draw() -> void:
		if board == null: return
		var data: Dictionary = board.creatures.get(creature_id, {})
		var fade := 1.0 - float(board.falling.get(creature_id, 0.0))
		if data.get("defeated", false) and not board.falling.has(creature_id): fade = 0.0
		if fade <= 0.0: return
		var spot: Vector2 = board.label_spot(data.get("square", Vector2.ZERO))
		var unit: float = board.label_size(data.get("square", Vector2.ZERO))
		var wide := clampf(unit * 0.62, 26.0, 90.0)
		var thick := clampf(unit * 0.075, 4.0, 9.0)
		var bar := Rect2(spot + Vector2(-wide, -thick) * 0.5 - position, Vector2(wide, thick))
		var max_hp := maxi(1, int(data.get("max_hp", 1)))
		var hp := clampi(int(data.get("hp", 0)), 0, max_hp)
		draw_rect(bar.grow(1.5), Color(0.02, 0.02, 0.02, 0.85 * fade))
		draw_rect(Rect2(bar.position, Vector2(bar.size.x * hp / max_hp, bar.size.y)), Color(0.80, 0.26, 0.21, fade))
		var font := get_theme_default_font()
		var letters := int(clampf(unit * 0.19, 11, 22))
		var name := str(data.get("label", "?")) + (" »" if data.get("running", false) else "")
		var at := bar.position + Vector2(-unit, bar.size.y + letters)
		draw_string_outline(font, at, name, HORIZONTAL_ALIGNMENT_CENTER, wide + unit * 2.0, letters, 5, Color(0, 0, 0, 0.85 * fade))
		draw_string(font, at, name, HORIZONTAL_ALIGNMENT_CENTER, wide + unit * 2.0, letters, Color(1, 0.85, 0.3, fade) if data.get("running", false) else Color(0.93, 0.91, 0.84, fade))
