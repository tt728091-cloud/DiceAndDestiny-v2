extends "res://presentation/battle/ink_grid/ink_walls.gd"
## What is left of the walls round a place under the open sky: drawn ruins with
## a broken outline, so that the dark outside is seen over and through them.
## Each drawing (walls/ruins.res) comes with the shape of its stone
## (walls/ruins.json), which is given a back and a thickness here; grass and
## roots are a flat cut-out before it. For the rest they are walls like the
## others (ink_walls.gd): off the squares, and glass before the camera.

const RUINS := "res://presentation/battle/ink_grid/walls/ruins.res"
const SHAPES := "res://presentation/battle/ink_grid/walls/ruins.json"
const CUT := preload("res://presentation/battle/ink_grid/walls/wall_cut.gdshader")
## How thick a broken pier is.
const PIER_THICK := 0.92

## Each place, wall by wall as seen from inside from left to right (the far one,
## the right one, the near one, the left one): [piece, its middle along the wall,
## how far it has sunk, how large, and how far before the wall's face if not in
## it]; "-" turns a piece round. `corners` stand after each wall. `wet`: how
## damp it is there, 0 to 1. `courses` and `paving` are single courses of the
## drawings for the lowest course and the strip before it.
const PLACES := {
	# The court of a fallen keep: one tall window and a doorway are left of its hall.
	"open_field": {
		"walls": [
			[["fallen", -4.45, 0.0, 1.0], ["door", -1.05, 0.0, 1.0], ["window", 2.0, 0.0, 1.0], ["-low", 4.95, 0.0, 1.0]],
			[["low", -3.45, 0.1, 1.0], ["-step", -0.45, 0.35, 1.0], ["-fallen", 3.0, 0.0, 1.0]],
			[["low", -4.9, 0.3, 1.0], ["-step", -1.9, 0.9, 1.0], ["low", 1.15, 0.7, 1.0], ["-door", 4.6, 0.3, 1.0]],
			[["window", -3.0, 0.35, 1.0], ["low", 0.1, 0.25, 1.0], ["-step", 3.1, 0.0, 1.0]]],
		"corners": [["-stump", 0.0, 0.0, 1.0], ["stump", 0.0, 0.5, 1.0], ["-stump", 0.0, 0.2, 1.0], ["stump", 0.0, 0.0, 1.25]],
		"courses": COURSES_LEFT, "paving": PAVING_LEFT, "wet": 0.15},
	# The swamp has taken a bridge and the walls beside it.
	"swamp_crossing": {
		"walls": [
			[["drowned", -4.85, 0.0, 1.0], ["arch", 0.0, 0.05, 1.0], ["-sunken", 4.9, 0.0, 1.0], ["tree", 5.1, 0.1, 1.0, -0.62]],
			[["sunken", -3.4, 0.0, 1.0], ["drowned", -0.2, 0.15, 1.0], ["-step", 3.4, 0.3, 1.0]],
			[["-step", -4.9, 0.2, 1.0], ["-arch", 0.0, 0.05, 1.0], ["drowned", 4.85, 0.2, 1.0]],
			[["-step", -3.4, 0.0, 1.0], ["-sunken", -0.4, 0.0, 1.0], ["-drowned", 3.2, 0.1, 1.0], ["-tree", -2.2, 0.15, 0.9, -0.62]]],
		"corners": [["stump", 0.0, 0.7, 1.0], ["-stump", 0.0, 0.3, 1.0], ["stump", 0.0, 0.9, 1.0], ["-stump", 0.0, 0.0, 1.1]],
		"courses": COURSES_LEFT, "paving": PAVING_LEFT, "wet": 1.0}}
const COURSES_LEFT := [["low", .43, .775], ["step", .50, .73]]
const PAVING_LEFT := [["step", .635, .82], ["low", .64, .775]]

var _place: Dictionary
var _gaps: Dictionary
var _shapes: Dictionary

## `gaps`: side -> where water runs out under it, from and to, along that side.
func _init(squares: Vector2, place: String, gaps := {}) -> void:
	_place = PLACES[place]; _gaps = gaps
	super(squares)

func _build(squares: Vector2) -> void:
	_sheet = load(RUINS); _shapes = JSON.parse_string(FileAccess.get_file_as_string(SHAPES))
	_order = _shapes.keys()
	for piece in _order: var at: Array = _shapes[piece].at; _cells.append(Rect2(at[0], at[1], at[2], at[3]))
	tall = 0.0
	for i in 4: _stand(i, _ruin(_place.walls[i], LIGHT[i]))
	_begin(); _ledge(squares * 0.5, _place.courses, _place.paving, _gaps)
	_body().material_override.set_shader_parameter("dyed", 0.6)
	for i in 4: _meet(i, _ruin([_place.corners[i]], (LIGHT[i] + LIGHT[(i + 1) % 4]) * 0.5, PIER_THICK, PIER_THICK * 0.5))
	for paint in mats: paint.set_shader_parameter("sky", 1.0); paint.set_shader_parameter("wet", float(_place.wet))

## Some pieces side by side as one body, with their cut-outs hanging on it.
func _ruin(pieces: Array, light: float, thick := THICK, out := 0.0) -> MeshInstance3D:
	_begin()
	for piece in pieces:
		_solid(piece, light, thick, out)
		tall = maxf(tall, float(_shapes[str(piece[0]).trim_prefix("-")].size[1]) * float(piece[3]) - float(piece[2]))
	var body := _body()
	_begin()
	for piece in pieces: _flat(piece, light, out + 0.012)
	var fringe := _body(CUT)
	remove_child(fringe); body.add_child(fringe)
	return body

## Where a piece's point lies: its middle along the wall, sunk and sized.
func _put(piece: Array, x: float, y: float, z: float) -> Vector3:
	var size: float = piece[3]
	return Vector3(float(piece[1]) + x * size * (-1.0 if str(piece[0]).begins_with("-") else 1.0), y * size - float(piece[2]), z + (float(piece[4]) if piece.size() > 4 else 0.0))

func _solid(piece: Array, light: float, thick: float, out: float) -> void:
	var shape: Dictionary = _shapes[str(piece[0]).trim_prefix("-")]
	if not shape.has("faces"): return
	var cell := _order.find(str(piece[0]).trim_prefix("-")); var wide: float = shape.size[0]; var high: float = shape.size[1]
	var points: Array = shape.points
	var drawn := func(p: Vector2) -> Vector2: return Vector2(p.x / wide + 0.5, 1.0 - p.y / high)
	var dot := func(p: Vector2, z: float, uv: Vector2, lit: float) -> void:
		_st.set_color(Color(lit * 0.5, 0, 0)); _st.set_uv(_cells[cell].position + uv.clamp(Vector2.ONE * 0.002, Vector2.ONE * 0.998) * _cells[cell].size); _st.add_vertex(_put(piece, p.x, p.y, z))
	for i in shape.faces:
		var p := Vector2(points[i * 2], points[i * 2 + 1]); dot.call(p, out, drawn.call(p), light)
	for i in shape.faces:
		var p := Vector2(points[i * 2], points[i * 2 + 1]); dot.call(p, out - thick, drawn.call(p), light * 0.8)
	# Its broken edge shows the stones beside it, mirrored; the light falls on what looks up.
	for i in range(0, shape.rim.size(), 2):
		var a := Vector2(points[shape.rim[i] * 2], points[shape.rim[i] * 2 + 1]); var b := Vector2(points[shape.rim[i + 1] * 2], points[shape.rim[i + 1] * 2 + 1])
		var away := (b - a).orthogonal().normalized()   # out of the stone
		var lit := light * (lerpf(0.75, 1.55, away.y) if away.y > 0.0 else lerpf(0.75, 0.25, -away.y))
		var into: Vector2 = -away * thick / float(piece[3])
		for corner in [[a, 0], [b, 0], [b, 1], [a, 0], [b, 1], [a, 1]]:
			dot.call(corner[0], out - thick * corner[1], drawn.call(corner[0] + into * corner[1] * 0.6), lit * (1.0 if corner[1] == 0 else 0.7))

func _flat(piece: Array, light: float, out: float) -> void:
	var name := str(piece[0]).trim_prefix("-"); var shape: Dictionary = _shapes[name]
	var wide: float = shape.size[0] * 0.5; var high: float = shape.size[1]
	_quad([_put(piece, -wide, high, out), _put(piece, wide, high, out), _put(piece, wide, 0, out), _put(piece, -wide, 0, out)], [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)], _order.find(name), [light, light, light, light], 1.0)
