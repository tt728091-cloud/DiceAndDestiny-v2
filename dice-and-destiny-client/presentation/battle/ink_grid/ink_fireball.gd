extends Node3D
## One fireball on the drawn grid, from the moment it is called up until the
## last ash has fallen. The room sinks into the dark while something black
## gathers in the caster's hand; it flies dead straight, faster and faster,
## with the only light there is; for a heartbeat everything is drawn into it;
## then it bursts, throws everybody's shadow across the hall and leaves black
## smoke, dying flames and burnt stone.
##
## Everything is worked out from one clock, in seconds from the moment it
## bursts (negative before), so it looks the same at any speed and lands
## exactly when the playback says so. It decides nothing: which squares burn
## and who is hurt comes from the round's record.

## Kept ready with the battlefield: loading them when the spell is called up
## would make the picture stand still for a moment.
const SHEETS := {"smoke": preload("res://presentation/battle/ink_grid/fireball/smoke.res"), "flames": preload("res://presentation/battle/ink_grid/fireball/flames.res"), "ground": preload("res://presentation/battle/ink_grid/fireball/ground.res"), "head": preload("res://presentation/battle/ink_grid/fireball/head.res")}
const PAINTS := {
	"smoke": preload("res://presentation/battle/ink_grid/fireball/smoke.gdshader"), "spark": preload("res://presentation/battle/ink_grid/fireball/spark.gdshader"), "flame": preload("res://presentation/battle/ink_grid/fireball/flame.gdshader"),
	"head": preload("res://presentation/battle/ink_grid/fireball/head.gdshader"), "light": preload("res://presentation/battle/ink_grid/fireball/light.gdshader"), "scorch": preload("res://presentation/battle/ink_grid/fireball/scorch.gdshader"), "burst": preload("res://presentation/battle/ink_grid/fireball/burst.gdshader"),
}
## What colour hot things have: thousands of kelvin -> red, green, blue (linear)
## and how bright it looks without colour. The colours are those of a glowing
## body (Planck's law seen by the eye: 1500 K red-orange, 2200 K yellow-orange,
## 5000 K nearly white, 9000 K blue-white); the last two lean towards the blue of
## gas that burns clean (431 and 474 nm), the hottest part of a real flame. Only
## the brightness is squeezed: in truth 2000 K is a million times brighter
## than 1000 K.
const HEAT := [
	[0.70, 0.0, 0.0, 0.0, 0.0], [0.90, 0.020, 0.0004, 0.0, 0.010], [1.10, 0.105, 0.005, 0.0, 0.050], [1.30, 0.27, 0.024, 0.001, 0.12],
	[1.55, 0.55, 0.085, 0.003, 0.28], [1.85, 0.86, 0.195, 0.012, 0.47], [2.25, 1.0, 0.31, 0.020, 0.64], [2.80, 1.0, 0.46, 0.085, 0.79],
	[3.60, 1.0, 0.66, 0.28, 0.90], [5.00, 1.0, 0.90, 0.76, 0.97], [6.50, 0.97, 0.98, 1.0, 1.0], [8.50, 0.62, 0.78, 1.0, 1.0],
	[11.0, 0.27, 0.50, 1.0, 1.0], [16.0, 0.07, 0.26, 1.0, 0.92],
]
const COOLEST := 0.7
const HOTTEST := 16.0
## How hot its heart gets in the hand and on its way.
const CORE := 13.5
## How long everything holds its breath before it bursts, and when all is gone.
const HOLD := 0.13
const GONE := 6.2
## How dark the room is while the thing gathers, flies, and holds its breath.
const DIM := 0.34
const DARK := 0.20
const BREATH := 0.07
const HIGH := 0.95   # how far above the floor it bursts
const SMOKE := 230
const SPARKS := 260
const FLAMES := 24

var clock := -10.0
var wind := 0.9     # seconds it gathers in the hand
var flight := 0.5
var goal := Vector3.ZERO
var heart := Vector3.ZERO   # where it bursts
var from := Vector3.ZERO    # where it left the hand
## Where the caster's palm is, and whoever may throw a shadow: [Vector4(x, z, half width, height), …].
var palm: Callable
var shades: Callable
## Where those stand that are hit and go on smoking: [Callable -> Vector3].
var smoking: Array = []
var hits: Array = []
var lamp := OmniLight3D.new()
var shake := Vector2.ZERO
## How dark the room is now, and the light in it (for stone that is drawn later).
var room := 1.0
var light := Vector4.ZERO
var reach := 1.6
var _cam: Camera3D
var _flown := false
var _burning: Array[Vector3] = []
var _smoke: MultiMesh
var _sparks: MultiMesh
var _flames: MultiMesh
var _head: MeshInstance3D
var _light: MeshInstance3D
var _scorch: MeshInstance3D
var _burst: MeshInstance3D
var _lamp := Vector4.ZERO   # where the light is and how far it reaches the smoke
var _bright := 0.0
var _mats: Dictionary = {}
var _wisps: Array[PackedFloat32Array] = []
var _trail: Array[PackedFloat32Array] = []
var _boil: Array[PackedFloat32Array] = []
var _roll: Array[PackedFloat32Array] = []
var _tower: Array[PackedFloat32Array] = []
var _reek: Array[PackedFloat32Array] = []
var _splinters: Array[PackedFloat32Array] = []
var _embers: Array[PackedFloat32Array] = []
var _ash: Array[PackedFloat32Array] = []
var _puffs: Array[PackedFloat32Array] = []
var _strokes := PackedFloat32Array()
var _drawn := 0
var _tint := 1.0
static var _heat_of: ImageTexture

func _init(camera: Camera3D, seed_: int, burning: Array) -> void:
	_cam = camera
	for square in burning: _burning.append(square)
	_smoke = _many("smoke", 6, SMOKE); _sparks = _many("spark", 7, SPARKS); _flames = _many("flame", 4, FLAMES)
	_head = _one("head", 7, QuadMesh.new()); _light = _one("light", 2, QuadMesh.new()); _scorch = _one("scorch", 3, PlaneMesh.new()); _burst = _one("burst", 5, QuadMesh.new())
	for kind in ["smoke", "spark", "flame", "head", "scorch", "burst"]: _mats[kind].set_shader_parameter("heat_of", heat_sheet())
	_mats.smoke.set_shader_parameter("sheet", SHEETS.smoke)
	_mats.flame.set_shader_parameter("sheet", SHEETS.flames); _mats.head.set_shader_parameter("sheet", SHEETS.head)
	_mats.burst.set_shader_parameter("sheet", SHEETS.smoke)
	_mats.scorch.set_shader_parameter("ground", SHEETS.ground)
	lamp.shadow_enabled = true; lamp.omni_range = 40.0; lamp.omni_attenuation = 0.0; lamp.light_specular = 0.0; lamp.omni_shadow_mode = OmniLight3D.SHADOW_CUBE; lamp.shadow_bias = 0.06; lamp.shadow_blur = 0.6; lamp.visible = false
	add_child(lamp)
	var dice := RandomNumberGenerator.new(); dice.seed = seed_
	_scatter(dice)

func _one(kind: String, order: int, mesh: PrimitiveMesh) -> MeshInstance3D:
	var node := MeshInstance3D.new(); node.mesh = mesh; node.material_override = _paint(kind, order); node.visible = false
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; node.custom_aabb = AABB(Vector3.ONE * -60.0, Vector3.ONE * 120.0); add_child(node)
	return node

func _many(kind: String, order: int, most: int) -> MultiMesh:
	var many := MultiMesh.new(); many.transform_format = MultiMesh.TRANSFORM_3D; many.use_colors = true; many.use_custom_data = true; many.mesh = QuadMesh.new(); many.instance_count = most; many.visible_instance_count = 0
	var node := MultiMeshInstance3D.new(); node.multimesh = many; node.material_override = _paint(kind, order)
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; node.custom_aabb = AABB(Vector3.ONE * -60.0, Vector3.ONE * 120.0); add_child(node)
	return many

func _paint(kind: String, order: int) -> ShaderMaterial:
	var paint := ShaderMaterial.new(); paint.shader = PAINTS[kind]; paint.render_priority = order; _mats[kind] = paint
	return paint

func colour(tint: float) -> void:
	for kind in _mats: _mats[kind].set_shader_parameter("col", tint)
	_tint = tint

# --- Heat --------------------------------------------------------------------------

## The colour of something that hot, alpha: its brightness without colour.
static func glow_of(kilokelvin: float) -> Color:
	for i in range(1, HEAT.size()):
		var a: Array = HEAT[i - 1]; var b: Array = HEAT[i]
		if kilokelvin <= b[0] or i == HEAT.size() - 1:
			return Color(a[1], a[2], a[3], a[4]).lerp(Color(b[1], b[2], b[3], b[4]), clampf(inverse_lerp(log(a[0]), log(b[0]), log(maxf(kilokelvin, COOLEST))), 0.0, 1.0))
	return Color.BLACK

## The same as a strip for the shaders (heat.gdshaderinc), even steps of its logarithm.
static func heat_sheet() -> ImageTexture:
	if _heat_of == null:
		var strip := Image.create(256, 1, false, Image.FORMAT_RGBAF)
		for x in 256: strip.set_pixel(x, 0, glow_of(COOLEST * pow(HOTTEST / COOLEST, (x + 0.5) / 256.0)))
		_heat_of = ImageTexture.create_from_image(strip)
	return _heat_of

## How hot something still is after `age` seconds that loses its heat by glowing:
## the hotter, the faster (the fourth power), so blue and white are gone at once
## and the reds last.
static func cooled(hot: float, age: float, slow: float) -> float: return hot / pow(1.0 + maxf(age, 0.0) / slow, 1.0 / 3.0)

# --- What there is, thrown once ---------------------------------------------------

func _scatter(dice: RandomNumberGenerator) -> void:
	# dark wisps drawn into the hand: angle, height, how far off, starts, lasts, picture, turn, size
	for i in 30: _wisps.append(PackedFloat32Array([dice.randf() * TAU, dice.randf_range(-0.9, 0.9), dice.randf_range(0.7, 1.5), dice.randf_range(0.0, 0.62), dice.randf_range(0.30, 0.46), dice.randi_range(2, 4), dice.randf() * TAU, dice.randf_range(0.34, 0.62)]))
	# smoke left behind on the way: how far along, aside, up, lasts, picture, turn, size, drift
	for i in 58: _trail.append(PackedFloat32Array([(i + dice.randf()) / 58.0, dice.randf_range(-0.10, 0.10), dice.randf_range(-0.08, 0.10), dice.randf_range(0.8, 1.7), dice.randi_range(0, 7), dice.randf() * TAU, dice.randf_range(0.42, 0.80), dice.randf_range(0.05, 0.26)]))
	# the burst: direction x y z, how far, cools, lasts, picture, turn, size, starts
	for i in 46:
		var way := Vector3(dice.randfn(), absf(dice.randfn()) * 0.75 - 0.22, dice.randfn()).normalized()
		_boil.append(PackedFloat32Array([way.x, way.y, way.z, dice.randf_range(0.35, 1.28), dice.randf_range(0.13, 0.42), dice.randf_range(1.5, 3.1), dice.randi_range(0, 7), dice.randf() * TAU, dice.randf_range(0.9, 1.55), dice.randf_range(0.0, 0.05)]))
	# its two great clouds with the fire breaking through
	for i in 2: _boil.append(PackedFloat32Array([0.10 - 0.22 * i, 0.30, 0.0, 0.32, 0.46 - 0.10 * i, 1.9 + 0.4 * i, 8 + i, dice.randf() * TAU, 2.5 - 0.35 * i, 0.012 * i]))
	# smoke along the floor, as far as the burnt squares go: angle, cools, lasts, picture, turn, size, how far
	for i in 34: _roll.append(PackedFloat32Array([(i + dice.randf()) / 34.0 * TAU, dice.randf_range(0.10, 0.30), dice.randf_range(0.9, 1.9), dice.randi_range(2, 7), dice.randf_range(-0.5, 0.5), dice.randf_range(0.65, 1.05), dice.randf_range(0.82, 1.0)]))
	# the column that climbs out of it: aside x z, climbs, starts, lasts, picture, turn, size
	for i in 20: _tower.append(PackedFloat32Array([dice.randf_range(-0.55, 0.55), dice.randf_range(-0.55, 0.55), dice.randf_range(0.75, 1.75), dice.randf_range(0.10, 0.9), dice.randf_range(1.7, 2.8), dice.randi_range(0, 7), dice.randf() * TAU, dice.randf_range(0.8, 1.35)]))
	for i in 30: _reek.append(PackedFloat32Array([dice.randf_range(0.5, 3.3), dice.randf_range(1.0, 1.7), dice.randi_range(2, 7), dice.randf() * TAU, dice.randf_range(0.26, 0.46), dice.randf_range(-0.16, 0.16), dice.randf_range(-0.35, 0.45)]))
	# splinters of light: velocity x y z, lasts, thick, starts
	for i in 90:
		var way := Vector3(dice.randfn(), absf(dice.randfn()) * 0.9 + 0.05, dice.randfn()).normalized() * dice.randf_range(3.0, 10.5)
		_splinters.append(PackedFloat32Array([way.x, way.y, way.z, dice.randf_range(0.22, 0.85), dice.randf_range(0.014, 0.034), dice.randf_range(0.0, 0.04)]))
	# embers off the burnt squares: square, x, z, starts, lasts, climbs, sways, size
	for i in 70: _embers.append(PackedFloat32Array([dice.randi_range(0, maxi(0, _burning.size() - 1)), dice.randf_range(-0.5, 0.5), dice.randf_range(-0.5, 0.5), dice.randf_range(0.25, 3.4), dice.randf_range(0.8, 1.9), dice.randf_range(0.35, 1.1), dice.randf() * TAU, dice.randf_range(0.012, 0.026)]))
	# ash: x, z, from how high, starts, falls, sways, size
	for i in 90: _ash.append(PackedFloat32Array([dice.randf_range(-2.3, 2.3), dice.randf_range(-2.3, 2.3), dice.randf_range(1.3, 3.2), dice.randf_range(0.55, 2.4), dice.randf_range(0.45, 0.85), dice.randf() * TAU, dice.randf_range(0.014, 0.034)]))
	for i in FLAMES: _strokes.append_array(PackedFloat32Array([dice.randi_range(0, 2), dice.randf(), dice.randf(), dice.randf_range(-0.42, 0.42), dice.randf_range(-0.42, 0.42), dice.randf_range(0.34, 0.92), dice.randf_range(0.9, 3.0)]))

# --- Its course ---------------------------------------------------------------------

func over() -> bool: return clock >= GONE

## How black those are who stood in it: burnt to a shape at first, themselves again soon.
func charred() -> float: return 0.0 if clock < 0.0 else 0.88 * (1.0 - _soft(0.35, 1.9, clock))

## Starts it `before` seconds ahead of the moment it bursts.
func begin(at: Vector3, hand: Callable, before: float, flying: float) -> void:
	goal = at; heart = at + Vector3.UP * HIGH; palm = hand; clock = -before; flight = flying; wind = maxf(0.05, before - flying); _flown = false
	var open := PackedFloat32Array(); open.resize(25)
	for square in _burning:
		var step := Vector2i(roundi(square.x - at.x) + 2, roundi(square.z - at.z) + 2)
		if step.x >= 0 and step.y >= 0 and step.x < 5 and step.y < 5: open[step.y * 5 + step.x] = 1.0
	# a little of it reaches over the edges of the area
	for i in 25:
		if open[i] == 0.0 and (i % 5 in [0, 4] or i / 5 in [0, 4]): open[i] = 0.55
	_mats.scorch.set_shader_parameter("squares", open); _mats.smoke.set_shader_parameter("heart", heart)

func tick(dt: float) -> void:
	clock += dt
	if not _flown:
		from = palm.call() if palm.is_valid() else heart
		if clock >= -flight: _flown = true
	_draw()

## Where it is at the moment t of its flight.
func _way(t: float) -> Vector3:
	var u := clampf((t + flight) / maxf(0.01, flight - HOLD), 0.0, 1.0)
	return from.lerp(heart, u * (0.35 + 0.65 * u * u))

## When it passed the share `s` of its way (the other way round, by halving).
func _when(s: float) -> float:
	var a := 0.0; var b := 1.0
	for i in 12:
		var u := (a + b) * 0.5
		if u * (0.35 + 0.65 * u * u) < s: a = u
		else: b = u
	return -flight + a * (flight - HOLD)

static func _soft(a: float, b: float, x: float) -> float:
	var u := clampf((x - a) / (b - a), 0.0, 1.0); return u * u * (3.0 - 2.0 * u)

func _draw() -> void:
	var t := clock; var beat := floorf(t * 12.0)
	var gathered := clampf((t + flight + wind) / wind, 0.0, 1.0)
	var place := from if t < -flight else _way(t)
	var flicker := 0.86 + 0.14 * sin(beat * 2.3) * sin(beat * 0.71 + 1.0)
	# The light: the room, the lamp, and how hard the shadows are.
	room = 1.0; reach = 1.6; var power := 0.0; var cast := 0.0; var at := place
	if t < -flight:
		room = lerpf(1.0, DIM, _soft(0.0, 0.85, gathered)); power = 1.5 * _soft(0.15, 1.0, gathered) * flicker; cast = _soft(0.3, 0.9, gathered) * 0.7; reach = 1.1
	elif t < -HOLD:
		var u := _soft(-flight, -flight + 0.16, t); room = lerpf(DIM, DARK, u); power = lerpf(1.5, 3.0, u) * flicker; cast = lerpf(0.7, 1.0, u); reach = lerpf(1.1, 1.75, u)
	elif t < 0.0:
		var u := _soft(-HOLD, -0.03, t); room = lerpf(DARK, BREATH, u); power = lerpf(3.0, 0.5, u); cast = 1.0; reach = lerpf(1.75, 0.7, u)
	else:
		room = lerpf(BREATH, DARK, _soft(0.1, 0.5, t)); room = lerpf(room, 1.0, _soft(0.9, 4.6, t))
		power = 34.0 * exp(-t / 0.075) + 5.0 * exp(-t / 0.42) * flicker + 1.5 * exp(-t / 1.7) * flicker
		reach = 3.4 + 1.2 * exp(-t / 0.2); cast = 1.0 - _soft(1.4, 3.2, t); at = heart + Vector3.UP * 0.55
	# Its light has the colour of whatever burns at the moment, half of it swallowed by the grey stone.
	var kelvin := _kindled(gathered) if t < -flight else (CORE if t < 0.0 else cooled(CORE, t, 0.006)); var glow := glow_of(kelvin); var full := maxf(glow.r, maxf(glow.g, glow.b))
	var tone := Vector3(1.0, 0.985, 0.95).lerp(Vector3(glow.r, glow.g, glow.b) / maxf(full, 0.001), 0.58 * _tint); _mats.light.set_shader_parameter("tone", tone)
	_light.visible = t < 5.0; light = Vector4(at.x, at.y, at.z, power)
	_lamp = Vector4(at.x, at.y, at.z, reach); _bright = clampf(power * 0.42, 0.0, 1.9) if t < 0.0 else 1.5 * exp(-t / 0.16) + 0.75 * exp(-t / 0.7) + 0.16 * exp(-t / 2.5)
	_mats.light.set_shader_parameter("room", room); _mats.light.set_shader_parameter("power", power); _mats.light.set_shader_parameter("reach", reach); _mats.light.set_shader_parameter("cast", cast); _mats.light.set_shader_parameter("at", at)
	lamp.visible = cast > 0.02 and _light.visible; lamp.position = at; lamp.light_specular = cast * 0.5
	if lamp.visible and shades.is_valid():
		var things := PackedVector4Array(shades.call(at)); _mats.light.set_shader_parameter("count", mini(24, things.size())); things.resize(24); _mats.light.set_shader_parameter("things", things)
	shake = Vector2.ZERO
	if t >= 0.0 and t < 0.9: var k := 0.075 * exp(-t / 0.17); var s := floorf(t * 40.0); shake = Vector2(sin(s * 12.9) , cos(s * 7.7)) * k
	_burst.visible = t >= 0.0 and t < 0.12
	if _burst.visible:
		var broad := 2.8 + 2.4 * (1.0 - exp(-t / 0.035))
		_burst.transform = Transform3D((_cam.global_basis * Basis(Vector3.BACK, 0.4)).scaled(Vector3.ONE * broad), heart + _cam.global_basis.z * 0.35); _mats.burst.set_shader_parameter("age", t / 0.12); _mats.burst.set_shader_parameter("hot", cooled(15.0, t, 0.012))
	_mats.smoke.set_shader_parameter("spread", 1000.0 if t < 0.0 else 0.55 + 1.35 * (1.0 - exp(-t * 11.0)))
	_mats.smoke.set_shader_parameter("below", 0.0 if t < 0.0 else 0.8 * exp(-t / 1.2) * _soft(0.02, 0.25, t) * flicker)
	_draw_head(t, gathered, place, beat)
	_draw_ground(t)
	_puffs.clear(); _smoke_of(t, gathered, place)
	_give(_smoke, _puffs, true)
	_puffs.clear(); _sparks_of(t, gathered, place)
	_give(_sparks, _puffs, false)

## How hot it is while it gathers: dull red first, blue when it leaves.
static func _kindled(gathered: float) -> float: return 0.95 * pow(CORE / 0.95, _soft(0.05, 0.96, gathered))

func _draw_head(t: float, gathered: float, place: Vector3, beat: float) -> void:
	_head.visible = t < -0.015
	if not _head.visible: return
	var paint: ShaderMaterial = _mats.head
	var flying := _soft(-flight, -flight + 0.12, t)
	var size := lerpf(0.10, 0.80, _soft(0.12, 1.0, gathered)) * lerpf(1.0, 1.15, flying)
	var tail := lerpf(0.10, 1.15, flying); var hot := _kindled(gathered)
	if t > -HOLD: var u := _soft(-HOLD, -0.02, t); size *= 1.0 - 0.72 * u; tail *= 1.0 - u; hot = lerpf(CORE, 20.0, u)
	else: size *= 0.96 + 0.05 * sin(beat * 2.1)
	var way := (heart - from).normalized() if heart.distance_to(from) > 0.01 else Vector3.RIGHT
	var out := (_cam.global_position - place).normalized(); var up := out.cross(way).normalized()
	# The coal is at the front end of the picture; that end is the place.
	var long := size * 3.4   # without the margin before its nose
	if t >= -flight and t <= -HOLD: tail = clampf((place.distance_to(from) + 0.2) / long - 0.2, 0.06, tail)
	long /= 0.9; _head.transform = Transform3D(Basis(way * long, up * long * 0.25, way.cross(up)), place - way * long * 0.3055 + out * 0.12)
	paint.set_shader_parameter("beat", beat); paint.set_shader_parameter("tail", tail); paint.set_shader_parameter("hot", hot); paint.set_shader_parameter("fall", lerpf(34.0, 15.0, flying)); paint.set_shader_parameter("sheath", _soft(0.55, 1.0, gathered) * lerpf(0.45, 1.0, flying)); paint.set_shader_parameter("power", _soft(0.05, 0.3, gathered))

func _draw_ground(t: float) -> void:
	_scorch.visible = t >= 0.0
	if t < 0.0: _flames.visible_instance_count = 0; return
	var wide := 4.4; (_scorch.mesh as PlaneMesh).size = Vector2(wide, wide); _scorch.position = goal + Vector3.UP * 0.021
	var paint: ShaderMaterial = _mats.scorch
	paint.set_shader_parameter("soot", _soft(0.0, 0.10, t) * (1.0 - _soft(4.3, GONE - 0.1, t))); paint.set_shader_parameter("glow", 0.80 + 2.9 * exp(-t / 0.7)); paint.set_shader_parameter("grow", 0.55 + 0.45 * (1.0 - exp(-t * 16.0))); paint.set_shader_parameter("now", t); paint.set_shader_parameter("wide", wide)
	_mats.flame.set_shader_parameter("now", t)
	var data := PackedFloat32Array(); data.resize(FLAMES * 20); var n := 0; var side := _cam.global_basis.x; var up := Vector3.UP; var order: Array = []
	for i in FLAMES:
		if _burning.is_empty(): break
		var k := i * 7; var square := _burning[i % _burning.size()]; var life := _soft(0.05, 0.22, t) * (1.0 - _soft(0.55 * _strokes[k + 6], _strokes[k + 6], t))
		if life < 0.04: continue
		var foot := square + Vector3(_strokes[k + 3], 0.0, _strokes[k + 4]); order.append([foot.dot(_cam.global_basis.z), foot, _strokes[k + 5], life, k])
	order.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	for one: Array in order:
		var foot: Vector3 = one[1]; var high: float = one[2]; var k: int = one[4]; var broad := side * high * 0.92; var tall := up * high; var mid := foot + tall * 0.49; var b := n * 20
		data[b] = broad.x; data[b + 1] = tall.x; data[b + 2] = 0.0; data[b + 3] = mid.x; data[b + 4] = broad.y; data[b + 5] = tall.y; data[b + 6] = 0.0; data[b + 7] = mid.y; data[b + 8] = broad.z; data[b + 9] = tall.z; data[b + 10] = 1.0; data[b + 11] = mid.z
		data[b + 16] = _strokes[k]; data[b + 17] = _strokes[k + 1]; data[b + 18] = one[3]; data[b + 19] = _strokes[k + 2]; n += 1
	_flames.buffer = data; _flames.visible_instance_count = n

# --- Smoke and sparks -------------------------------------------------------------------

## One puff: middle, size, turn, picture, how far eaten, how hot (thousands of kelvin), how dense, how much longer than high.
func _puff(at: Vector3, size: float, roll: float, picture: float, eaten: float, heat: float, dense: float, long := 1.0) -> void:
	if dense > 0.01 and eaten < 0.95 and size > 0.01: _puffs.append(PackedFloat32Array([at.x, at.y, at.z, size, roll, picture, eaten, heat, dense, long]))

func _smoke_of(t: float, gathered: float, place: Vector3) -> void:
	if t < -flight + 0.1:
		for w in _wisps:
			var u := (gathered - w[3]) / w[4]
			if u <= 0.0 or u >= 1.0: continue
			var far := w[2] * (1.0 - u * u) * 0.9; var angle := w[0] + u * 2.6
			_puff(place + Vector3(cos(angle) * far, w[1] * (1.0 - u), sin(angle) * far), w[7] * (1.0 - 0.75 * u), w[6] + u * 2.0, w[5], 0.30 + 0.12 * (1.0 - u), 0.0, sin(PI * u) * 0.95, 1.5)
	var way := (heart - from); var side := way.cross(Vector3.UP).normalized(); var along := atan2(way.dot(_cam.global_basis.y), way.dot(_cam.global_basis.x))
	if t > -flight:
		for w in _trail:
			var born := _when(w[0]); var age := t - born
			if age <= 0.0 or age >= w[3]: continue
			var u := age / w[3]; var at := from + way * w[0] + side * (w[1] + 0.35 * w[1] * age * 6.0) + Vector3.UP * (w[2] + w[7] * age)
			if t > 0.0: at += (at - heart).normalized() * 0.55 * (1.0 - exp(-t * 5.0)) * exp(-at.distance_to(heart) * 0.7)   # pushed back by the burst
			_puff(at, w[6] * (0.40 + 0.75 * (1.0 - exp(-age * 3.0))), along + (PI if w[5] > PI else 0.0) + (w[7] - 0.15) * 2.2 + age * (w[7] - 0.15) * 2.0, w[4], 0.24 + 0.72 * pow(u, 0.8), cooled(3.2, age, 0.004), _soft(0.0, 0.04, age), 2.0 - 0.7 * u)
	if t < 0.0: return
	for w in _boil:
		var age := t - w[9]
		if age <= 0.0 or age >= w[5]: continue
		var u := age / w[5]; var big := w[6] >= 8.0; var out := 1.0 - exp(-age * (18.0 if big else 11.0))
		var at := heart + Vector3(w[0], w[1], w[2]) * w[3] * (out * 1.05 + age * 0.10) + Vector3.UP * age * (0.30 + 0.12 * w[1])
		_puff(at, w[8] * (0.24 + 0.76 * out + 0.12 * age), w[7] + (0.10 if big else 0.32) * age * signf(w[0]), w[6], _soft(0.30, 1.0, u) * 0.95, cooled(CORE, age, 0.045 * w[4]) * exp(-age / (1.5 * w[4])), 1.0)
	for w in _roll:
		if t >= w[2]: continue
		var u := t / w[2]; var x := cos(w[0]); var z := sin(w[0]); var edge := minf(1.62 / maxf(maxf(absf(x), absf(z)), 0.01), 1.95) * w[6]; var out := 1.0 - exp(-t * 7.5)
		_puff(goal + Vector3(x * edge * out, 0.20 + 0.10 * out + 0.22 * u, z * edge * out), w[5] * (0.35 + 0.65 * out + 0.25 * u), w[4] + 0.5 * t * signf(w[4]), w[3], 0.04 + 0.9 * _soft(0.22, 1.0, u), cooled(10.0, t, 0.02 * w[1]), 1.0, 1.25)
	for w in _tower:
		var age := t - w[3]
		if age <= 0.0 or age >= w[4]: continue
		var u := age / w[4]; var up := w[2] * (1.0 - exp(-age * 1.1)) * 1.25
		_puff(heart + Vector3(w[0] * (0.6 + 0.8 * u), -0.35 + up, w[1] * (0.6 + 0.8 * u)), w[7] * (0.45 + 0.75 * u), w[6] + age * 0.35 * signf(w[0]), w[5], 0.10 + 0.84 * _soft(0.25, 1.0, u), cooled(CORE, t, 0.0016) * (1.0 - 0.5 * u), _soft(0.0, 0.2, age))
	for i in _reek.size():
		if smoking.is_empty(): break
		var w := _reek[i]; var age := t - w[0]
		if age <= 0.0 or age >= w[1]: continue
		var u := age / w[1]; var chest: Vector3 = smoking[i % smoking.size()].call()
		_puff(chest + Vector3(w[5] + 0.10 * sin(age * 2.0 + w[3]), w[6] + 0.75 * age, 0.0), w[4] * (0.5 + 1.2 * u), w[3] + age * 0.6, w[2], 0.22 + 0.7 * u, 0.0, _soft(0.0, 0.25, u))

## One stroke of light or a flake: both ends, how thick, how hot, how dense, ash.
func _stroke(a: Vector3, b: Vector3, thick: float, heat: float, dense: float, ash: float) -> void:
	if _puffs.size() < SPARKS: _puffs.append(PackedFloat32Array([a.x, a.y, a.z, b.x, b.y, b.z, thick, heat, dense, ash]))

func _sparks_of(t: float, gathered: float, place: Vector3) -> void:
	if t < -flight:   # sparks drawn into the hand
		for i in 34:
			var w := _ash[i]; var u := fposmod(gathered * 2.1 + i * 0.137, 1.0); var way := Vector3(w[0], w[2] - 2.2, w[1]).normalized(); var far := 1.25 * (1.0 - u * u); _stroke(place + way * far, place + way * maxf(0.0, far - 0.10 - 0.18 * u), 0.012, 1.15 + 1.9 * u * gathered, _soft(0.0, 0.3, u) * _soft(0.1, 0.4, gathered), 0.0)
	elif t < 0.0 and t > -HOLD:   # and everything into it, just before it bursts
		var v := (t + HOLD) / HOLD
		for i in 80:
			var w := _splinters[i]; var way := Vector3(w[0], w[1] * 0.8 - 1.2, w[2]).normalized(); var u := clampf(v * 1.35 - 0.35 * fposmod(i * 0.377, 1.0), 0.0, 1.0); var far := (1.2 + 1.5 * fposmod(i * 0.618, 1.0)) * (1.0 - u * u); _stroke(heart + way * far, heart + way * maxf(0.0, far - 0.55 * u), 0.016, 1.3 + 4.0 * u * u, _soft(0.0, 0.25, v), 0.0)
	elif t < -HOLD:   # torn off on the way
		for i in 46:
			var w := _splinters[i]; var s := (i + 0.5) / 46.0; var age := t - _when(s)
			if age <= 0.0 or age > 0.34: continue
			var at := from.lerp(heart, s) + Vector3(w[0], w[1] - 1.0, w[2]) * 0.10 * age * 3.0; _stroke(at, at + Vector3(w[0], w[1], w[2]) * 0.014 - (heart - from).normalized() * 0.10, 0.013, cooled(4.5, age, 0.008), 1.0, 0.0)
	if t < 0.0: return
	for w in _splinters:
		var age := t - w[5]
		if age <= 0.0 or age >= w[3]: continue
		var u := age / w[3]; var speed := Vector3(w[0], w[1], w[2]); var slow := (1.0 - exp(-age * 3.2)) / 3.2; var at := heart + speed * slow + Vector3.DOWN * 3.4 * age * age
		if at.y < 0.03: continue
		var now := speed * exp(-age * 3.2) + Vector3.DOWN * 6.8 * age
		_stroke(at - now * 0.045 * (1.0 - 0.4 * u), at, w[4], cooled(7.0, age, 0.006), 1.0 - u * u * u, 0.0)
	for w in _embers:
		var age := t - w[3]
		if age <= 0.0 or age >= w[4] or _burning.is_empty(): continue
		var u := age / w[4]; var at := _burning[int(w[0])] + Vector3(w[1] + 0.12 * sin(age * 3.1 + w[6]), 0.05 + w[5] * age, w[2] + 0.12 * cos(age * 2.3 + w[6])); _stroke(at, at + Vector3(0.03 * cos(age * 3.1 + w[6]), 0.045, 0), w[7], lerpf(1.75, 0.95, u) * (0.92 + 0.08 * sin(floorf(age * 12.0) * 2.7 + w[6])), _soft(0.0, 0.1, u) * _soft(1.0, 0.7, u), 0.0)
	for w in _ash:
		var age := t - w[3]; var y := w[2] - w[4] * age
		if age <= 0.0 or t > GONE - 0.2: continue
		var lies := _soft(0.0, 0.02, y); var sway := Vector3(0.16 * sin(age * 1.9 + w[5]), 0, 0.13 * cos(age * 1.4 + w[5])) * (1.0 if y > 0.0 else 0.0)
		if y <= 0.0: continue
		var at := goal + Vector3(w[0], y, w[1]) + sway; var lean := Vector3(cos(age * 2.6 + w[5]), sin(age * 3.3 + w[5]) * 0.6, 0) * w[6]
		_stroke(at - lean, at + lean, w[6] * 0.9, 0.0, _soft(0.0, 0.3, age) * lies * 0.9, 1.0)

## Hands the frame's puffs (or strokes) to the graphics card, the farthest first.
func _give(many: MultiMesh, all: Array[PackedFloat32Array], round_: bool) -> void:
	var most := many.instance_count; var n := mini(most, all.size()); var data := PackedFloat32Array(); data.resize(most * 20)
	var basis_ := _cam.global_basis; var right := basis_.x; var up := basis_.y; var out := basis_.z; var eye := _cam.global_position
	if round_:
		var order: Array[Vector2] = []; order.resize(all.size())
		for i in all.size(): order[i] = Vector2(all[i][0] * out.x + all[i][1] * out.y + all[i][2] * out.z, i)
		order.sort()
		for i in n:
			var w := all[int(order[i].y)]; var c := cos(w[4]); var s := sin(w[4]); var x := right * c + up * s; var y := up * c - right * s; var b := i * 20
			var to := Vector3(_lamp.x - w[0], _lamp.y - w[1], _lamp.z - w[2]); var far := to.length(); to /= maxf(far, 0.001)
			data[b + 12] = _bright / (1.0 + far * far / (_lamp.w * _lamp.w * 0.7)); data[b + 13] = to.dot(x); data[b + 14] = to.dot(y); data[b + 15] = to.dot(out); var long := sqrt(w[9]); x *= w[3] * long; y *= w[3] / long
			data[b] = x.x; data[b + 1] = y.x; data[b + 2] = out.x; data[b + 3] = w[0]; data[b + 4] = x.y; data[b + 5] = y.y; data[b + 6] = out.y; data[b + 7] = w[1]; data[b + 8] = x.z; data[b + 9] = y.z; data[b + 10] = out.z; data[b + 11] = w[2]
			data[b + 16] = w[5]; data[b + 17] = w[6]; data[b + 18] = w[7]; data[b + 19] = w[8]
	else:
		for i in n:
			var w := all[i]; var a := Vector3(w[0], w[1], w[2]); var e := Vector3(w[3], w[4], w[5]); var x := e - a; var mid := (a + e) * 0.5; var y := (eye - mid).cross(x).normalized() * w[6]; var b := i * 20
			data[b] = x.x; data[b + 1] = y.x; data[b + 2] = out.x; data[b + 3] = mid.x; data[b + 4] = x.y; data[b + 5] = y.y; data[b + 6] = out.y; data[b + 7] = mid.y; data[b + 8] = x.z; data[b + 9] = y.z; data[b + 10] = out.z; data[b + 11] = mid.z
			data[b + 16] = w[7]; data[b + 17] = w[8]; data[b + 18] = w[9]
	many.buffer = data; many.visible_instance_count = n; _drawn = n
