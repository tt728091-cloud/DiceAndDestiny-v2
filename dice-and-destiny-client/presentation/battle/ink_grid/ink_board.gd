extends "res://presentation/battle/ink_grid/kit/board.gd"
## The kit's board, to be seen from every side. The kit was drawn for one
## camera: its rock edge has no back, so the front's drawing is hung there too,
## turned round; and its walls are broken down only where they would hide the
## way through from the front, so they are broken down for the back as well.

const GHOST := preload("res://presentation/battle/ink_grid/ghost.gdshader")
## See-through pillars are drawn after the chalk and the effects, in this place.
const GHOSTS := 10
## Fire and its smoke are drawn over the see-through stones behind them, and under those in front.
const FIRE := 50
const GHOSTS_BEFORE_FIRE := 60
const WALLS := preload("res://presentation/battle/ink_grid/ink_walls.gd")
const RUINS := preload("res://presentation/battle/ink_grid/ink_ruins.gd")

## The walls of the hall round the board, if it has any.
var walls: Node3D
var _edges: Array[Node3D] = []   # the rock under the board, front and back

## Wall square -> [its block, how high it stands seen from the front, and from behind].
var _blocks := {}

## The kit's own heights, for a camera on the other side of the wall.
func _block(c: Vector2i, ring_ := false) -> void:
	super._block(c, ring_)
	if not props.has(c): return
	var block: Node3D = props[c].node
	var behind := block.position.y
	if open_at(c + Vector2i(0, 1)): behind = -0.80
	elif open_at(c + Vector2i(0, 2)): behind = -0.45
	elif open_at(c + Vector2i(0, -1)): behind = 0.0
	elif open_at(c + Vector2i(0, -2)): behind = -0.22
	_blocks[c] = [block, block.position.y, behind]

## `front` points along the floor towards the viewer.
func seen_from(front: Vector3) -> void:
	for block in _blocks.values(): block[0].position.y = lerpf(block[2], block[1], smoothstep(-0.4, 0.4, front.z))

## What every surface is told, those made later too (the see-through ones).
var kept := {}
func keep(key: String, value: Variant) -> void: kept[key] = value; setp(key, value)

## Wall square -> what draws it while it is see-through.
var _ghosts := {}

## `v` is how much is left of a pillar or a wall's block, 1 all of it. `order`
## counts the see-through ones from the farthest to the nearest: each must be
## drawn over those behind it. `before_fire`: it stands nearer than what burns
## there. The kit tears the drawing into strokes instead,
## which crawl over the stone as soon as the camera moves.
func see_through(c: Vector2i, v: float, order := 0, before_fire := false) -> void:
	if not props.has(c): return
	var solid: bool = v >= 0.999
	if solid and not _ghosts.has(c): return
	if not _ghosts.has(c): _ghosts[c] = _ghost(props[c])
	var ghost: Dictionary = _ghosts[c]
	for i in ghost.bodies.size():
		ghost.bodies[i].material_override = ghost.stone if solid else ghost.depth
		ghost.bodies[i].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if solid else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		ghost.shadows[i].visible = not solid
	var turn := GHOSTS_BEFORE_FIRE + 2 * mini(order, 27) if before_fire else GHOSTS + 2 * mini(order, 19)
	ghost.depth.render_priority = turn; ghost.picture.render_priority = turn + 1
	ghost.picture.set_shader_parameter("see", v)

## The see-through drawing of a pillar, and what goes on casting its shadow.
func _ghost(prop: Dictionary) -> Dictionary:
	var stone: ShaderMaterial = prop.mats[0]
	var out := {"stone": stone, "depth": _glass(stone, 0.0), "picture": _glass(stone, 1.0), "bodies": [], "shadows": []}
	out.depth.next_pass = out.picture
	for body: MeshInstance3D in prop.node.find_children("*", "MeshInstance3D", true, false):
		var shadow := MeshInstance3D.new(); shadow.mesh = body.mesh; shadow.material_override = stone
		shadow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; shadow.transform = body.transform
		body.add_sibling(shadow); out.bodies.append(body); out.shadows.append(shadow)
	return out

func _glass(stone: ShaderMaterial, shown: float) -> ShaderMaterial:
	var out := ShaderMaterial.new(); out.shader = GHOST
	for key in ["ink", "tint", "col"]: out.set_shader_parameter(key, stone.get_shader_parameter(key))
	for key in kept: out.set_shader_parameter(key, kept[key])
	out.set_shader_parameter("shown", shown); mats.append(out)
	return out

func _cliff() -> void:
	super._cliff()
	var edge: MeshInstance3D = get_child(-1)
	var drawn := edge.mesh.surface_get_arrays(0)
	var front := int(nx * 2.0) * 6   # the front comes first: two pieces of six points for every square
	var arrays := []; arrays.resize(Mesh.ARRAY_MAX)
	for part in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_TEX_UV2, Mesh.ARRAY_COLOR]: arrays[part] = drawn[part].slice(0, front)
	var mesh := ArrayMesh.new(); mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var back := MeshInstance3D.new(); back.mesh = mesh; back.material_override = edge.material_override
	back.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; back.rotation.y = PI
	add_child(back); _edges = [edge, back]

# --- The hall ---------------------------------------------------------------------------

## Puts walls round the board, with what has fallen from them: those of a hall,
## or what is left of them at `ruin`, a place under the open sky.
func enclose(ruin := "") -> void:
	var gaps := _outlets()
	walls = WALLS.new(Vector2(nx, ny)) if ruin.is_empty() else RUINS.new(Vector2(nx, ny), ruin, gaps)
	add_child(walls); mats.append_array(walls.mats)
	st = SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for side in 4: _rubble(side, gaps.get(side, Vector2.INF))
	_mesh(mat("stone", {"blocks": tex("blocks"), "slabs": tex("slabs"), "stone": tex("stone"), "hatch": tex("hatch")}), false)
	if not ruin.is_empty(): _run_out(gaps); _overgrow()
	# The rock carries the walls too.
	var whole: Vector2 = walls.half + Vector2.ONE * (WALLS.THICK + 0.05)
	for edge in _edges: edge.scale = Vector3(whole.x / (nx * 0.5), 1.0, whole.y / (ny * 0.5))
	(_edges[0] as MeshInstance3D).material_override.set_shader_parameter("power", 0.42)   # and stays darker than what happens above it
	# A wall across the hall runs on into the walls round it.
	for c: Vector2i in props.keys():
		for d: Vector2i in [Vector2i(-1, 0), Vector2i(1, 0), Vector2i(0, -1), Vector2i(0, 1)]:
			if kind(c.x + d.x, c.y + d.y) == "" and kind(c.x - d.x, c.y - d.y) == "wall" and not props.has(c + d): _block(c + d)

## Where a swamp reaches the board's edge: side -> from and to, along it (the
## sides as in ink_walls.gd: far, right, near, left, each from left to right
## when seen from the middle of the board).
func _outlets() -> Dictionary:
	var out := {}
	for side in 4:
		var count: int = nx if side % 2 == 0 else ny
		for i in count:
			var c: Vector2i = [Vector2i(i, 0), Vector2i(nx - 1, i), Vector2i(nx - 1 - i, ny - 1), Vector2i(0, ny - 1 - i)][side]
			if kind(c.x, c.y) != "swamp": continue
			var from := i - count * 0.5
			out[side] = Vector2(minf(out[side].x, from), from + 1.0) if out.has(side) else Vector2(from, from + 1.0)
	return out

## The swamp runs on under the arches, over the edge of the rock.
func _run_out(gaps: Dictionary) -> void:
	if gaps.is_empty(): return
	st = SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var clear := Vector2(0.5, 0.5)   # the middle of a square: no chalk line runs there
	for side in gaps:
		var turn := Basis(Vector3.UP, -PI * 0.5 * side)
		var near: float = (ny if side % 2 == 0 else nx) * 0.5
		var far: float = (walls.half.y if side % 2 == 0 else walls.half.x) + WALLS.THICK + 0.05
		var p := [Vector3(gaps[side].x, -0.025, -far), Vector3(gaps[side].y, -0.025, -far), Vector3(gaps[side].y, -0.10, -near), Vector3(gaps[side].x, -0.10, -near)].map(func(q): return turn * q)
		_quad(p, Vector3.UP, [clear, clear, clear, clear], [clear, clear, clear, clear], [Color.BLACK, Color.BLACK, Color.BLACK, Color.BLACK])
	var bare := Image.create(nx, ny, false, Image.FORMAT_RGBA8)
	_mesh(mat("water", {"swamp": tex("swamp"), "hatch": tex("hatch"), "marks": ImageTexture.create_from_image(bare), "cells": Vector2(nx, ny)}), false)

## Dead grass, or reeds, in the strip before the walls: never before a square's
## middle, and drawn as one piece for each side.
func _overgrow() -> void:
	for side in 4:
		var along: bool = side % 2 == 0; var turn := Basis(Vector3.UP, -PI * 0.5 * side)
		var run: float = (walls.half.x if along else walls.half.y) - 0.5; var off: float = (walls.half.y if along else walls.half.x) - 0.14
		var middle := (nx if along else ny) * 0.5
		st = SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in 9:
			var where := roundf(rng.randf_range(-run, run) + middle) - middle + rng.randf_range(-0.16, 0.16)
			_tuft(turn * Vector3(where, -0.07, -off), rng.randi() % 4, rng.randf_range(0.22, 0.46))
		_mesh(mat("prop", {"ink": tex("reeds"), "sway": 0.035, "power": 1.0}), false)

## One of the four drawn reeds, on two crossed cards.
func _tuft(p: Vector3, k: int, high: float) -> void:
	var u := Vector2((k % 2) * 0.5, (k / 2) * 0.5)
	for a: float in [rng.randf_range(-0.35, 0.35), rng.randf_range(0.9, 1.3)]:
		var d := Vector3(cos(a), 0, sin(a)) * high * 0.5; var up := Vector3.UP * high
		_quad([p - d + up, p + d + up, p + d, p - d], Vector3.BACK, [u, u + Vector2(0.5, 0), u + Vector2(0.5, 0.5), u + Vector2(0, 0.5)], [Vector2(0, 1), Vector2(0, 1), Vector2.ZERO, Vector2.ZERO], [Color.WHITE, Color.WHITE, Color.WHITE, Color.WHITE])

## What has fallen from the wall lies at its foot, off the squares.
func _rubble(side: int, gap := Vector2.INF) -> void:
	var along := side % 2 == 0
	var to: float = (walls.half.x if along else walls.half.y) - 0.3
	var way := -1.0 if side in [0, 3] else 1.0
	for i in 11:
		var size := rng.randf_range(0.06, 0.17) * (1.0 if rng.randf() < 0.8 else 1.5)
		var p := rng.randf_range(-to, to)
		var off: float = way * ((walls.half.y if along else walls.half.x) - size * 0.6 - rng.randf_range(0.03, 0.12))
		var along_it := p if side < 2 else -p
		if along_it > gap.x - 0.1 and along_it < gap.y + 0.1: continue   # it lies under water
		_stone(Vector3(p if along else off, size * 0.62 - 0.04, off if along else p), Vector3(size, size, size * rng.randf_range(0.8, 1.4)), rng.randf() * PI, 0.018, 0.02, rng.randi() % 16, rng.randf())
