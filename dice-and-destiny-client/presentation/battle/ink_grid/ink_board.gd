extends "res://presentation/battle/ink_grid/kit/board.gd"
## The kit's board, to be seen from every side. The kit was drawn for one
## camera: its rock edge has no back, so the front's drawing is hung there too,
## turned round; and its walls are broken down only where they would hide the
## way through from the front, so they are broken down for the back as well.

const GHOST := preload("res://presentation/battle/ink_grid/ghost.gdshader")
## See-through pillars are drawn after the chalk and the effects, in this place.
const GHOSTS := 10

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

## Wall square -> what draws it while it is see-through.
var _ghosts := {}

## `v` is how much is left of a pillar or a wall's block, 1 all of it. `order`
## counts the see-through ones from the farthest to the nearest: each must be
## drawn over those behind it. The kit tears the drawing into strokes instead,
## which crawl over the stone as soon as the camera moves.
func see_through(c: Vector2i, v: float, order := 0) -> void:
	if not props.has(c): return
	var solid: bool = v >= 0.999
	if solid and not _ghosts.has(c): return
	if not _ghosts.has(c): _ghosts[c] = _ghost(props[c])
	var ghost: Dictionary = _ghosts[c]
	for i in ghost.bodies.size():
		ghost.bodies[i].material_override = ghost.stone if solid else ghost.depth
		ghost.bodies[i].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if solid else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		ghost.shadows[i].visible = not solid
	ghost.depth.render_priority = GHOSTS + 2 * order; ghost.picture.render_priority = GHOSTS + 2 * order + 1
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
	add_child(back)
