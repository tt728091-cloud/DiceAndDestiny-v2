extends Node3D
## The walls of the hall round the drawn grid: hewn stone with a barred gate,
## niches with chains and a crack full of roots, from drawn pieces (walls/).
## They stand a little way off the board, so that nobody on its outermost
## squares reaches into them, and are only for the look: no square, no rule.
## A wall the camera stands behind turns to glass, as smoothly as the camera
## moves; its lowest course stays and shows where it stands.

const SOLID := preload("res://presentation/battle/ink_grid/walls/wall.gdshader")
const GLASS := preload("res://presentation/battle/ink_grid/walls/wall_glass.gdshader")
const SHEET := "res://presentation/battle/ink_grid/walls/walls.res"
const PIECES := "res://presentation/battle/ink_grid/walls/walls.json"
## In squares: from the board to the walls, how thick and how high they are,
## how deep the openings go, and how wide a drawn piece is about.
const GAP := 0.42
const THICK := 0.5
const LEDGE := 0.13   # how high the lowest course stands
const HIGH := 4.125
## How high the highest of them reaches.
var tall := HIGH
const DEEP := 0.34
const PIECE := 3.0
## See-through walls are drawn after everything else, the see-through pillars too.
const LAST := 116
## The part of its way a wall covers in a second between solid and glass.
const PACE := 3.5
## The pieces of each wall, as seen from the hall from left to right; "-" turns
## one round. The far wall, the right one, the near one and the left one.
const ORDER := [["cracked", "gate", "plain", "niche"], ["-plain", "shackles", "roots"], ["hole", "-niche", "-gate", "-cracked"], ["-roots", "hole", "-shackles"]]
## How much light falls on each of them: it comes from the left and the front.
const LIGHT := [1.0, 1.06, 0.80, 0.84]
## A pier from its foot to its top: [height, half its width, how far it stands out, the part of the drawing it shows].
const PIER := [[0.0, .46, .30, .0, 1.0], [.70, .46, .30, .0, 1.0], [.78, .39, .25, .09, .91], [.95, .39, .25, .09, .91], [.96, .33, .20, .165, .84], [1.56, .33, .20, .165, .84], [1.57, .36, .235, .12, .885], [1.68, .36, .235, .12, .885], [1.69, .33, .20, .165, .84], [3.60, .33, .20, .175, .826], [3.76, .42, .30, .08, .90], [4.125, .42, .30, .08, .90]]

## Single courses of the drawn pieces: [the piece, where the course begins and ends on it].
const COURSES := [["plain", .520, .664], ["hole", .538, .658], ["hole", .664, .798], ["plain", .663, .803]]
const CAP := [Vector2(.02, .84), Vector2(.98, .84), Vector2(.98, .99), Vector2(.02, .99)]   # the top of a pier, from the drawing of its foot
const PAVING := [["plain", .131, .221], ["plain", .806, .905], ["hole", .172, .300]]

var half := Vector2.ZERO   # from the hall's middle to its walls
var walls: Array = []      # {"way": along the floor out of the hall, "see": 1 solid … 0 glass, "bodies"}
var corners: Array = []    # {"of": the two walls that meet there, "bodies"}
var mats: Array = []
var _sheet: Texture2D
var _order: Array
var _open: Dictionary
var _cells: Array[Rect2] = []   # where each piece lies on the sheet
var _st: SurfaceTool

func _init(squares: Vector2) -> void:
	name = "Walls"
	half = squares * 0.5 + Vector2.ONE * GAP
	_build(squares)

func _build(squares: Vector2) -> void:
	_sheet = load(SHEET)
	var pieces: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PIECES))
	_order = pieces.order; _open = pieces.open
	for i in _order.size(): _cells.append(Rect2((i % 4) * 0.25, (i / 4) * 0.5, 0.25, 0.5))
	for i in 4:
		_begin(); _wall(ORDER[i], 2.0 * (half.x if i % 2 == 0 else half.y), LIGHT[i])
		_stand(i, _body())
	_begin(); _ledge(squares * 0.5, COURSES, PAVING)
	_body().material_override.set_shader_parameter("dyed", 0.6)
	for i in 4:
		_begin(); _corner((LIGHT[i] + LIGHT[(i + 1) % 4]) * 0.5)
		_meet(i, _body())

## The wall of side i, built about its own middle, goes to its place.
func _stand(i: int, body: MeshInstance3D) -> void:
	var yaw := -PI * 0.5 * i
	var into := Basis(Vector3.UP, yaw) * Vector3.BACK
	body.rotation.y = yaw; body.position = -into * (half.y if i % 2 == 0 else half.x)
	walls.append({"way": -into, "see": -1.0, "body": body})

## What stands where side i meets the next one.
func _meet(i: int, body: MeshInstance3D) -> void:
	var next := (i + 1) % 4
	var away: Vector3 = walls[i].way + walls[next].way
	body.position = Vector3(away.x * half.x, 0, away.z * half.y)
	corners.append({"of": [i, next], "see": -1.0, "body": body})

# --- Building ---------------------------------------------------------------------

func _begin() -> void: _st = SurfaceTool.new(); _st.begin(Mesh.PRIMITIVE_TRIANGLES)

func _body(solid := SOLID) -> MeshInstance3D:
	var body := MeshInstance3D.new(); body.mesh = _st.commit()
	body.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF   # or the board would lie in the dark
	var stone := _mat(solid); var depth := _mat(GLASS); var picture := _mat(GLASS)
	depth.set_shader_parameter("shown", 0.0); depth.next_pass = picture
	depth.render_priority = LAST; picture.render_priority = LAST + 1
	body.set_meta("stone", stone); body.set_meta("depth", depth); body.set_meta("picture", picture)
	body.material_override = stone; add_child(body)
	return body

func _mat(shader: Shader) -> ShaderMaterial:
	var out := ShaderMaterial.new(); out.shader = shader; out.set_shader_parameter("ink", _sheet); mats.append(out)
	return out

## Four corners, the drawing at each of them (`cell` says which
## piece), and how much light each gets. `cut`: only what the drawing shows is there.
func _quad(p: Array, uv: Array, cell: int, light: Array, cut := 0.0) -> void:
	for i in [0, 1, 2, 0, 2, 3]:
		var u: Vector2 = uv[i].clamp(Vector2.ONE * 0.004, Vector2.ONE * 0.996)
		_st.set_color(Color(light[i] * 0.5, cut, 0)); _st.set_uv(_cells[cell].position + u * _cells[cell].size); _st.add_vertex(p[i])

## One wall about its own middle, the hall in front of it (+z).
func _wall(pieces: Array, length: float, light: float) -> void:
	var count := maxi(1, roundi(length / PIECE))
	var wide := length / count
	for i in count:
		var piece: String = pieces[i % pieces.size()]
		var middle := -length * 0.5 + (i + 0.5) * wide
		_piece(piece.trim_prefix("-"), Transform3D(Basis.IDENTITY, Vector3(middle, 0, 0)), wide, DEEP, piece.begins_with("-"), light)
		# Its outer side: only ever seen as glass. A gate goes right through.
		var outside: String = "gate" if piece.ends_with("gate") else ["plain", "hole"][i % 2]
		_piece(outside, Transform3D(Basis(Vector3.UP, PI), Vector3(middle, 0, -THICK)), wide, THICK - DEEP - 0.02, not piece.begins_with("-"), light)
		if i > 0: _pier(Transform3D(Basis.IDENTITY, Vector3(middle - wide * 0.5, 0, 0)), i % 2 == 0, light)
		# Its top, for a look from high above.
		var course: Array = COURSES[i % COURSES.size()]
		var left := middle - wide * 0.5
		_quad([Vector3(left, HIGH, -THICK), Vector3(left + wide, HIGH, -THICK), Vector3(left + wide, HIGH, 0), Vector3(left, HIGH, 0)],
			[Vector2(0, course[1]), Vector2(1, course[1]), Vector2(1, course[2]), Vector2(0, course[2])], _order.find(course[0]), [light * 1.5, light * 1.5, light * 1.5, light * 1.5])

## What stays when the walls turn to glass: their lowest course, standing out
## a little, and a strip of narrow paving between it and the board. `gaps`: side
## -> where both leave room for water, from and to, along that side.
func _ledge(board: Vector2, courses: Array, paving: Array, gaps := {}) -> void:
	var inner := half - Vector2.ONE * 0.05
	var outer := half + Vector2.ONE * (THICK + 0.05)
	for i in 4:
		var along := i % 2 == 0
		var turn := Basis(Vector3.UP, -PI * 0.5 * i)
		# From the middle of the board to this side, and how far the course runs along it: on two sides it takes the corners.
		var near := inner.y if along else inner.x; var far := outer.y if along else outer.x
		var run := outer.x if along else inner.y
		var gap: Vector2 = gaps.get(i, Vector2(INF, INF))
		_courses(turn, run, gap, [Vector2(near, LEDGE), Vector2(far, LEDGE)], courses, 1.75, i)
		_courses(turn, run, gap, [Vector2(near, -0.1), Vector2(near, LEDGE)], courses, 0.8, i)
		_courses(turn, run, gap, [Vector2(far, LEDGE), Vector2(far, -0.42)], courses, 1.35, i + 1)
		_courses(turn, inner.x if along else board.y, gap, [Vector2(board.y if along else board.x, -0.05), Vector2(near, -0.05)], paving, 1.1, i)
		if not gaps.has(i): continue
		for end in [gap.x, gap.y]:   # where the course is cut off for the water
			var at := func(out: float, high: float) -> Vector3: return turn * Vector3(end, high, -out)
			var course: Array = courses[0]
			_quad([at.call(near, LEDGE), at.call(far, LEDGE), at.call(far, -0.2), at.call(near, -0.2)], [Vector2(0, course[1]), Vector2(0.2, course[1]), Vector2(0.2, course[2]), Vector2(0, course[2])], _order.find(course[0]), [0.9, 0.9, 0.4, 0.4])

## Drawn courses end to end along one side of the hall, over the strip between
## two lines ([how far out, how high]), but not over the gap.
func _courses(turn: Basis, run: float, gap: Vector2, lines: Array, from: Array, light: float, first: int) -> void:
	for part in ([[-run, run]] if not gap.is_finite() else [[-run, gap.x], [gap.y, run]]):
		var count := maxi(1, roundi((part[1] - part[0]) / PIECE))
		var long: float = (part[1] - part[0]) / count
		for k in count:
			var course: Array = from[(k + first) % from.size()]
			var mirrored := (k + first) % 3 == 1
			var a: float = part[0] + k * long
			var u := Vector2(1, 0) if mirrored else Vector2(0, 1)
			var at := func(x: float, line: Vector2) -> Vector3: return turn * Vector3(x, line.y, -line.x)
			_quad([at.call(a, lines[1]), at.call(a + long, lines[1]), at.call(a + long, lines[0]), at.call(a, lines[0])],
				[Vector2(u.x, course[1]), Vector2(u.y, course[1]), Vector2(u.y, course[2]), Vector2(u.x, course[2])], _order.find(course[0]), [light, light, light, light])

## A drawn piece with its opening cut out and set back. The sides of the
## opening show the stones beside it, mirrored.
func _piece(piece: String, where: Transform3D, wide: float, deep: float, turned: bool, light: float) -> void:
	var cell := _order.find(piece)
	var put := func(x: float, y: float, z: float) -> Vector3: return where * Vector3(x * wide / PIECE * (-1.0 if turned else 1.0), y, z)
	var drawn := func(x: float, y: float) -> Vector2: return Vector2(x / PIECE + 0.5, 1.0 - y / HIGH)
	var plate := func(l0: float, r0: float, y0: float, l1: float, r1: float, y1: float, z: float, lit: float) -> void:
		_quad([put.call(l0, y0, z), put.call(r0, y0, z), put.call(r1, y1, z), put.call(l1, y1, z)], [drawn.call(l0, y0), drawn.call(r0, y0), drawn.call(r1, y1), drawn.call(l1, y1)], cell, [lit, lit, lit, lit])
	var edge := PIECE * 0.5
	if not _open.has(piece): plate.call(-edge, edge, HIGH, -edge, edge, 0.0, 0.0, light); return
	var rows: Array = _open[piece]   # from the top down: [height, left, right]
	var first: Array = rows[0]; var last: Array = rows[-1]
	for part in [[-edge, first[1]], [first[1], first[2]], [first[2], edge]]: plate.call(part[0], part[1], HIGH, part[0], part[1], first[0], 0.0, light)
	for part in [[-edge, last[1]], [last[1], last[2]], [last[2], edge]]: plate.call(part[0], part[1], last[0], part[0], part[1], 0.0, 0.0, light)
	for i in rows.size() - 1:
		var a: Array = rows[i]; var b: Array = rows[i + 1]
		plate.call(-edge, a[1], a[0], -edge, b[1], b[0], 0.0, light)
		plate.call(a[2], edge, a[0], b[2], edge, b[0], 0.0, light)
		plate.call(a[1], a[2], a[0], b[1], b[2], b[0], -deep, light * 0.9)
		for side in [[1, -1.0], [2, 1.0]]:
			var x0: float = a[side[0]]; var x1: float = b[side[0]]; var out: float = side[1] * deep
			_quad([put.call(x0, a[0], 0.0), put.call(x1, b[0], 0.0), put.call(x1, b[0], -deep), put.call(x0, a[0], -deep)],
				[drawn.call(x0, a[0]), drawn.call(x1, b[0]), drawn.call(x1 + out, b[0]), drawn.call(x0 + out, a[0])], cell, [light * 0.8, light * 0.8, light * 0.30, light * 0.30])
	_quad([put.call(last[1], last[0], 0.0), put.call(last[2], last[0], 0.0), put.call(last[2], last[0], -deep), put.call(last[1], last[0], -deep)],
		[drawn.call(last[1], last[0]), drawn.call(last[2], last[0]), drawn.call(last[2], last[0] - deep), drawn.call(last[1], last[0] - deep)], cell, [light * 1.15, light * 1.15, light * 0.45, light * 0.45])

## A pier before the wall: the drawn one in front, its edges carried on round the sides.
func _pier(where: Transform3D, turned: bool, light: float) -> void:
	var cell := _order.find("pier")
	var side := -1.0 if turned else 1.0
	for i in PIER.size() - 1:
		var a: Array = PIER[i]; var b: Array = PIER[i + 1]
		var va: float = 1.0 - a[0] / HIGH; var vb: float = 1.0 - b[0] / HIGH
		_quad([where * Vector3(-a[1] * side, a[0], a[2]), where * Vector3(a[1] * side, a[0], a[2]), where * Vector3(b[1] * side, b[0], b[2]), where * Vector3(-b[1] * side, b[0], b[2])],
			[Vector2(a[3], va), Vector2(a[4], va), Vector2(b[4], vb), Vector2(b[3], vb)], cell, [light * 1.12, light * 1.12, light * 1.12, light * 1.12])
		for end in [-1.0, 1.0]:
			var ua: float = a[3] if end < 0 else a[4]; var ub: float = b[3] if end < 0 else b[4]
			var na: float = ua - end * a[2] * 0.9; var nb: float = ub - end * b[2] * 0.9
			var lit := light * (0.80 if end * side < 0 else 0.62)
			_quad([where * Vector3(a[1] * end * side, a[0], a[2]), where * Vector3(a[1] * end * side, a[0], 0), where * Vector3(b[1] * end * side, b[0], 0), where * Vector3(b[1] * end * side, b[0], b[2])],
				[Vector2(ua, va), Vector2(na, va), Vector2(nb, vb), Vector2(ub, vb)], cell, [lit, lit * 0.5, lit * 0.5, lit])

	var top: Array = PIER[-1]
	_quad([where * Vector3(-top[1], HIGH, 0), where * Vector3(top[1], HIGH, 0), where * Vector3(top[1], HIGH, top[2]), where * Vector3(-top[1], HIGH, top[2])], CAP, cell, [light * 1.5, light * 1.5, light * 1.5, light * 1.5])

## A square pier where two walls meet: four of the drawn one, back to back.
func _corner(light: float) -> void:
	var cell := _order.find("pier")
	for face in 4:
		var turn := Basis(Vector3.UP, PI * 0.5 * face)
		var lit: float = light * [0.95, 0.85, 1.0, 1.05][face]
		for i in PIER.size() - 1:
			var a: Array = PIER[i]; var b: Array = PIER[i + 1]
			var wa: float = a[2] + 0.12; var wb: float = b[2] + 0.12
			_quad([turn * Vector3(-wa, a[0], wa), turn * Vector3(wa, a[0], wa), turn * Vector3(wb, b[0], wb), turn * Vector3(-wb, b[0], wb)],
				[Vector2(a[3], 1.0 - a[0] / HIGH), Vector2(a[4], 1.0 - a[0] / HIGH), Vector2(b[4], 1.0 - b[0] / HIGH), Vector2(b[3], 1.0 - b[0] / HIGH)], cell, [lit, lit, lit, lit])

	var out: float = PIER[-1][2] + 0.12
	_quad([Vector3(-out, HIGH, -out), Vector3(out, HIGH, -out), Vector3(out, HIGH, out), Vector3(-out, HIGH, out)], CAP, cell, [light * 1.5, light * 1.5, light * 1.5, light * 1.5])

# --- Every frame ------------------------------------------------------------------

## How much is to be left of a wall that leads out of the hall along `way`:
## all of it from inside, nothing much before it hides a square. A wall
## straight before the camera is gone sooner than one beside it. Close up a
## step of the camera is a smaller one, so the way it fades over shrinks too.
func left_of(way: Vector3, eyes) -> float:
	var out: float = eyes.eye.dot(way) - (half.x if absf(way.x) > 0.5 else half.y)
	return 1.0 - smoothstep(-1.0, 0.6, out * eyes.DISTANCE / eyes.away + maxf(0.0, eyes.front.dot(way)))

func seen_from(eyes, delta: float) -> void:
	for wall in walls:
		var goal := left_of(wall.way, eyes)
		_show(wall, goal if wall.see < 0.0 else move_toward(wall.see, goal, delta * PACE), eyes.front)
	for corner in corners: _show(corner, maxf(walls[corner.of[0]].see, walls[corner.of[1]].see), eyes.front)

func _show(part: Dictionary, see: float, front: Vector3) -> void:
	var body: MeshInstance3D = part.body
	var glass := see < 0.999
	part.see = see
	for one in [body] + body.get_children():
		one.material_override = one.get_meta("depth") if glass else one.get_meta("stone")
		if glass: (one.get_meta("picture") as ShaderMaterial).set_shader_parameter("see", see)
	if not glass: return
	# The nearest is drawn last.
	var near := 0
	for other in walls + corners:
		if other != part and other.body.position.dot(front) < body.position.dot(front): near += 1
	for one in [body] + body.get_children():
		for key in ["depth", "picture"]: (one.get_meta(key) as ShaderMaterial).render_priority = LAST + near
