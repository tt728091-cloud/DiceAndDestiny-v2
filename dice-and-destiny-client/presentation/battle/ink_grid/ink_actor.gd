extends RefCounted
## One fighter on the drawn grid: its model (or its picture as a stand-in),
## the ring under it and what it is doing. It only follows the places it is
## given: it walks when they change, turns smoothly the way it goes, plays the
## moves it is told to and otherwise stands and looks at somebody. Facing is
## only for the look, never a rule.

const CREATURE := preload("res://presentation/battle/ink_grid/kit/creature.gd")
const STANDEE := preload("res://presentation/battle/ink_grid/kit/standee.gd")
const LIBRARY := "res://content/battle_visuals/library.tres"
## Which model stands for which character. Everyone else is a stand-in.
const MODELS := {
	"starter_movement": "blade-warden", "adventurer_movement": "blade-warden",
	"tactics_brine_mask": "brine-mask", "tactics_bell_diver": "bell-diver", "tactics_ribbon_eel": "ribbon-eel",
	"tactics_drowned_regent": "drowned-oracle",
}
const STANDEE_HEIGHT := 2.1
const STANDEE_DOTS := 1200
## Pen lines finer than a dot of the screen run together to grey. So a figure
## smaller than the first height (in design pixels) is drawn the way one draws
## small: its large shapes darker and lighter against each other, and a little
## more light. One taller than the second is the drawing just as it is, with
## its blacks black. The first number is for tall figures, the second for small.
const SMALL := 170.0
const TALL := 300.0
const BOLDER := {"bold": [0.0, 1.1], "open": [1.0, 0.80], "rim": [0.0, 0.0], "gain": [1.75, 2.3], "wash": [0.03, 0.035], "wide": [3.6, 3.6]}
## A longer way than this in one frame is a new place, not a walk.
const JUMP := 1.2
## The smallest and the largest it can be made, as shares of the game's own size.
const SIZES := Vector2(0.5, 2.0)
## How close (in squares) the pointer must be to a point of the body.
const TOUCH := 0.075

var id := ""
var model := ""
var body: Node3D
var ring: Node3D
var aura: Node3D
var place := Vector3.ZERO
## In squares, from the floor to the top of its head.
var height := 1.9
## Equal creatures share a kind, and with it their size: the model, or the
## character of a stand-in.
var kind := ""
## The size the game gives it (`board.size` in its info.json); the player may
## choose another (resize).
var own := 1.0
var speed := 0.0
## How far the camera has walked round the board (ink_view.gd).
var turn := 0.0
var act: Dictionary = {}
var dead := false
var dead_for := 0.0
var _fresh := true
var _still := 1.0
var _yaw := 0.0
var _want := 0.0
var _samples: Array = []   # [[bone, place in the bone, place at rest, its outward direction, what it is made of], …], or places on the card
var _shape := ""   # its key in _bodies
var _gait := ""
var _bolder := Vector2(-1, -1)
static var _bodies: Dictionary = {}   # model -> its samples, shared by equal creatures
static var _pictures: Dictionary = {}

func _init(actor_id: String, definition: String) -> void:
	id = actor_id
	model = str(MODELS.get(definition, ""))
	if not model.is_empty() and ResourceLoader.exists("%s%s/body.glb" % [CREATURE.DIR, model]):
		body = CREATURE.new(model, "_half")
	else:
		model = ""
		body = STANDEE.new(definition, picture(definition), STANDEE_HEIGHT)
	body.on_board()
	kind = model if not model.is_empty() else definition
	own = float(body.size)
	_take_samples(definition)
	resize(own)
	_stand(0.0)

## Sets how large it stands on the board. It is a real model, so it is as sharp
## at any size; its steps, its reach and its outline grow with it.
func resize(size: float) -> void:
	size = clampf(size, own * SIZES.x, own * SIZES.y)
	body.size = size; body.scale = Vector3.ONE * size
	height = (_bodies[_shape].height + _lifted()) * size

## How far its body stands above (or, like the eel's coils, below) the floor it
## was made on, in the model's own measure.
func _lifted() -> float: return body.pivot.position.y if not model.is_empty() else 0.0

## Its size as a share of the game's own.
func grown() -> float: return body.size / own
## How wide it stands: 1 is about one square.
func breadth() -> float: return body.size

## The battle picture of a fighter without a model, small enough for the board
## and with the smaller copies that keep it from flickering.
static func picture(definition: String) -> Texture2D:
	if _pictures.has(definition): return _pictures[definition]
	var library: BattleVisualLibrary = load(LIBRARY)
	var found: Texture2D = null
	for name in [definition, definition.trim_prefix("tactics_"), "blade_warden"]:
		var profile := library.fighter(str(name))
		if found == null and profile != null: found = profile.texture
	var image: Image = found.get_image() if found != null else null
	if image != null:
		image = image.duplicate()
		if image.is_compressed(): image.decompress()
		if image.get_height() > STANDEE_DOTS: image.resize(roundi(image.get_width() * float(STANDEE_DOTS) / image.get_height()), STANDEE_DOTS, Image.INTERPOLATE_LANCZOS)
		image.generate_mipmaps()
		found = ImageTexture.create_from_image(image)
	_pictures[definition] = found
	return found

static func forget() -> void:
	_bodies.clear(); _pictures.clear()

# --- Its outline ----------------------------------------------------------------

## Points spread evenly over the body, so that a click can be tested against
## what is really drawn, in every pose.
func _take_samples(definition: String) -> void:
	_shape = model if not model.is_empty() else "picture:" + definition
	if not _bodies.has(_shape): _bodies[_shape] = _body_samples() if not model.is_empty() else _card_samples(definition)
	_samples = _bodies[_shape].points
	if _bodies[_shape].has("mesh"): body.body.mesh = _bodies[_shape].mesh

func _body_samples() -> Dictionary:
	var mesh: MeshInstance3D = body.body
	var whole := remembering(mesh.mesh)
	var arrays := mesh.mesh.surface_get_arrays(0)
	var points: Array = []
	var top := 1.0
	if arrays.size() == Mesh.ARRAY_MAX and arrays[Mesh.ARRAY_BONES] != null and mesh.skin != null:
		var places: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var bones: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
		var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
		var each := bones.size() / maxi(1, places.size())
		var stuff := _stuff(); var skin: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
		var taken := {}
		for i in range(0, places.size(), 2):
			var cell := Vector3i((places[i] / 0.09).floor())
			if taken.has(cell): continue
			taken[cell] = true
			var best := 0
			for k in each:
				if weights[i * each + k] > weights[i * each + best]: best = k
			var bind := bones[i * each + best]
			var bone := mesh.skin.get_bind_bone(bind)
			if bone < 0: bone = body.skel.find_bone(mesh.skin.get_bind_name(bind))
			points.append([bone, mesh.skin.get_bind_pose(bind) * places[i], places[i], (arrays[Mesh.ARRAY_NORMAL] as PackedVector3Array)[i], _made(stuff, skin[i])])
			top = maxf(top, places[i].y)
	return {"points": points, "height": top, "mesh": whole}

## What the model is made of, if it brings a map of it (harm/harm.gdshaderinc).
func _stuff() -> Image:
	var path := "%s%s/stuff.res" % [CREATURE.DIR, model]
	var image: Image = (load(path) as Texture2D).get_image() if ResourceLoader.exists(path) else null
	if image == null: return null
	image = image.duplicate()
	if image.is_compressed(): image.decompress()
	image.clear_mipmaps(); return image

## How much of flesh, metal, cloth and bone there is at a point of the skin.
static func _made(stuff: Image, at: Vector2) -> Vector4:
	if stuff == null: return Vector4(1, 0, 0, 0)
	var c := stuff.get_pixel(clampi(int(fposmod(at.x, 1.0) * stuff.get_width()), 0, stuff.get_width() - 1), clampi(int(fposmod(at.y, 1.0) * stuff.get_height()), 0, stuff.get_height() - 1))
	return Vector4(c.r, c.g, c.b, maxf(0.0, 1.0 - c.r - c.g - c.b))

## The same mesh, in which every point also knows where it is at rest and which
## way it looks there, for what is drawn on the skin (harm/harm.gdshaderinc).
static func remembering(mesh: Mesh) -> ArrayMesh:
	var arrays := mesh.surface_get_arrays(0); var format: int = (mesh as ArrayMesh).surface_get_format(0)
	arrays[Mesh.ARRAY_CUSTOM0] = (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array).to_byte_array().to_float32_array()
	arrays[Mesh.ARRAY_CUSTOM1] = (arrays[Mesh.ARRAY_NORMAL] as PackedVector3Array).to_byte_array().to_float32_array()
	var kept := format & (Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS | Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)
	var fresh := ArrayMesh.new(); fresh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, kept | (Mesh.ARRAY_CUSTOM_RGB_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (Mesh.ARRAY_CUSTOM_RGB_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT))
	# The simpler shapes for small figures are the old mesh's own.
	var made: Dictionary = fresh.get("_surfaces")[0]; var old: Dictionary = mesh.get("_surfaces")[0]
	if old.has("lods"): made.lods = old.lods; fresh = ArrayMesh.new(); fresh.set("_surfaces", [made])
	return fresh

func _card_samples(definition: String) -> Dictionary:
	var points: Array = []
	var card: Vector2 = (body.card.mesh as QuadMesh).size
	var texture := picture(definition)
	var image: Image = texture.get_image() if texture != null else null
	if image != null:
		image = image.duplicate(); image.clear_mipmaps()
		image.resize(18, 28, Image.INTERPOLATE_BILINEAR)
	for y in 28:
		for x in 18:
			if image != null and image.get_pixel(x, y).a < 0.5: continue
			points.append([-1, Vector3(((x + 0.5) / 18.0 - 0.5) * card.x, (0.5 - (y + 0.5) / 28.0) * card.y, 0)])
	return {"points": points, "height": card.y * 0.86}

## Is this place on the screen on the drawn body?
func touches(view, point: Vector2) -> bool:
	var near: float = TOUCH * maxf(1.0, breadth()) * view.scale_at(place + Vector3.UP * height * 0.5)
	if model.is_empty(): near *= 1.4
	near *= near
	var base: Transform3D = body.skel.global_transform if not model.is_empty() else body.card.global_transform
	if not body.is_inside_tree(): base = Transform3D(Basis(), place)
	var poses := {}
	var flip: float = -1.0 if model.is_empty() and body.flipped else 1.0
	for sample in _samples:
		var at: Vector3 = sample[1]
		if sample[0] >= 0:
			if not poses.has(sample[0]): poses[sample[0]] = base * body.skel.get_bone_global_pose(sample[0])
			at = poses[sample[0]] * at
		else: at = base * Vector3(at.x * flip, at.y, at.z)
		if view.project(at).distance_squared_to(point) <= near: return true
	return false

# --- For what clings to it (ink_harm.gd) -------------------------------------------

func spots() -> int: return _samples.size()

## A spot of the body: [bone, place in the bone, place at rest, outward, what it
## is made of (_made)].
func spot(i: int) -> Array:
	var found: Array = _samples[i]
	return found if found.size() > 2 else [-1, found[1], found[1], Vector3.BACK, Vector4(1, 0, 0, 0)]

## Where a spot is now. `poses` keeps the bones already looked up this frame.
func where(i: int, poses: Dictionary) -> Vector3:
	var found: Array = _samples[i]; var bone: int = found[0]
	if not poses.has(bone): poses[bone] = body.skel.global_transform * body.skel.get_bone_global_pose(bone) if bone >= 0 else body.card.global_transform
	return poses[bone] * found[1]

## The middle of the body at rest and how far it reaches.
func middle() -> Vector4:
	var box: AABB = body.body.mesh.get_aabb() if not model.is_empty() else body.card.mesh.get_aabb()
	var at := box.get_center(); return Vector4(at.x, at.y, at.z, maxf(0.2, box.size.length() * 0.40))

## A direction in the room, as seen from the body at rest.
func at_rest(way: Vector3) -> Vector3:
	return (body.skel if not model.is_empty() else body.card).global_basis.inverse() * way

# --- What it does ----------------------------------------------------------------

func chest() -> Vector3: return place + Vector3.UP * height * (0.5 if not model.is_empty() else 0.45)

## Where a spell leaves: the palm the model names, or its chest.
func hand() -> Vector3:
	var palm = body.info.get("palm") if body.info is Dictionary else null
	if palm is Dictionary and not model.is_empty() and body.is_inside_tree():
		var bone: int = body.skel.find_bone(str(palm.bone))
		if bone >= 0: return body.skel.global_transform * body.spot(bone, Vector3(palm.at[0], palm.at[1], palm.at[2]))
	return place + Vector3.UP * height * 0.62

## 1 for a figure seen small, 0 for one seen tall.
static func smallness(tall: float) -> float: return snappedf(1.0 - smoothstep(SMALL, TALL, tall), 0.02)

## Draws it for the height it is seen at, in design pixels. Without its colours
## (`tint` 0) the drawing has contrast enough and needs only half of it.
func seen(tall: float, tint: float) -> void:
	if model.is_empty(): return
	var share := smallness(tall)
	if is_equal_approx(share, _bolder.x) and is_equal_approx(tint, _bolder.y): return
	_bolder = Vector2(share, tint)
	# Only its skin: the eye's beam has a setting of the same name (wide).
	var skin: ShaderMaterial = body.body.get_surface_override_material(0)
	skin.set_shader_parameter("far", lerpf(0.5, 1.0, tint) if share > 0.0 else 0.0)
	var paint: Dictionary = body.info.get("paint", {})
	for key in BOLDER: skin.set_shader_parameter(key, lerpf(float(paint.get(key, BOLDER[key][0])), BOLDER[key][1], share))

## Starts a move. `lands` is the second of the move its blow lands on (below
## zero: none), `follow` how long after it the move must still be seen, `stop`
## where a held move ends, `target` whom it is turned to.
func start(move: String, rate := 1.0, options: Dictionary = {}) -> void:
	if dead: return
	act = {"move": move, "rate": rate, "x": 0.0, "lands": -1.0, "follow": 0.0, "stop": body.length(move), "target": null}
	act.merge(options, true)
	_gait = ""
	body.play(move, float(options.get("blend", 0.15)))
	if move == "death": dead = true; dead_for = 0.0

## Still busy with a blow that has not landed or has only just landed.
func busy() -> bool:
	return not act.is_empty() and act.lands >= 0.0 and act.x < act.lands + act.follow

func revive() -> void:
	act = {}; dead = false; dead_for = 0.0; _fresh = true; _gait = ""
	body.setp("fade", 0.0); body.visible = true

func put(at: Vector3) -> void:
	place = at; speed = 0.0; _still = 1.0; _fresh = true

func look(direction: Vector3) -> void:
	if Vector2(direction.x, direction.z).length() < 0.05: return
	if model.is_empty():
		# A picture is turned to the viewer and only knows left and right.
		var seen := direction.rotated(Vector3.UP, -turn)
		if absf(seen.x) > 0.15: body.face_towards(seen)
	else: _want = body.yaw_to(direction)

## One step of `dt` seconds. `to` is where it is now, `towards` what it looks
## at when it stands (or strikes).
func tick(dt: float, to: Vector3, running: bool, towards) -> void:
	var step := to - place
	place = to
	var way := Vector2(step.x, step.z).length()
	if way > JUMP or _fresh: way = 0.0; speed = 0.0; _still = 1.0
	if way > 0.0004 and dt > 0.0:
		speed = way / dt if _still > 0.2 else lerpf(speed, way / dt, 1.0 - exp(-14.0 * dt)); _still = 0.0
	else: _still += dt
	var moving := _still < 0.09 and speed > 0.02
	var rate := 1.0
	if not act.is_empty():
		var over: bool = act.x >= act.stop
		if not dead and (over or (moving and not busy() and act.lands >= 0.0) or (moving and act.move in ["hurt", "guard"] and act.x > 0.35)): act = {}
	if not act.is_empty():
		rate = act.rate; act.x += dt * rate
		if act.target is Callable:
			var at = act.target.call()
			if at is Vector3 and (not moving or act.x < act.lands + 0.15): look(at - place)
			if at is Vector3 and "aim_at" in body: body.aim_at = at
	elif moving:
		var gait := "run" if running and body.has_move("run") else "walk"
		if _gait != gait: _gait = gait; body.play(gait, 0.18)
		rate = body.stride(gait, speed)
	elif _gait != "idle": _stand(0.3)
	if moving and (act.is_empty() or act.x > act.lands + 0.15): look(step)
	elif act.is_empty() and towards is Vector3: look(towards - place)
	_yaw = _want if _fresh else lerp_angle(_yaw, _want, 1.0 - exp(-9.0 * dt))
	_fresh = false
	body.position = place
	body.rotation.y = _yaw if not model.is_empty() else turn
	if dead: dead_for += dt * rate
	body.tick(dt * rate)
	if ring != null: ring.position = place
	if aura != null: aura.position = place + Vector3(0, 0.004, 0)

func _stand(blend: float) -> void:
	_gait = "idle"; body.play("idle", blend)
	# Equal creatures do not breathe in step.
	var offset := float(absi(id.hash()) % 600) / 100.0
	if blend <= 0.0:
		if not model.is_empty(): body.ap.seek(offset, true)
		else: body.t = offset
