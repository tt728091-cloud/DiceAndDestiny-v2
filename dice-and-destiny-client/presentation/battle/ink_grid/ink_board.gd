extends "res://presentation/battle/ink_grid/kit/board.gd"
## The kit's board, to be seen from every side. The kit was drawn for one
## camera: its rock edge has no back, so the front's drawing is hung there too,
## turned round; and its walls are broken down only where they would hide the
## way through from the front, so they are broken down for the back as well.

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
