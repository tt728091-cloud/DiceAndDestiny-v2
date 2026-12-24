extends Node3D
## What a blow leaves on a body - any body on the drawn grid, today's and
## tomorrow's, with nothing made for the single creature. So far: fire.
##
## `strike(actor, from)` sets somebody alight from the side the fire came from.
## The skin chars there and the burning creeps round the body; the cracks glow
## and cool on the fireball's own scale of heat; flames cling to it and move
## with its limbs; smoke and embers come off it and its light falls on the
## stones. After some five seconds it goes out, and only part of the body stays
## marked: one burn on the side it was struck and a few splashes, as much of the
## body as the blow took of its health. Later blows leave theirs elsewhere, so
## that somebody burnt often enough is black from head to toe.
##
## Everything a body needs for that it has already: the points ink_actor.gd
## spreads over it (to tell what a click touches) are where flames cling, and
## every skin asks harm/harm.gdshaderinc what became of its surface. All that
## is shown follows from the burn's clock.

const FIREBALL := preload("res://presentation/battle/ink_grid/ink_fireball.gd")
const CREATURE := preload("res://presentation/battle/ink_grid/kit/creature.gd")
const BOARD := preload("res://presentation/battle/ink_grid/ink_board.gd")
const SKIN := preload("res://presentation/battle/ink_grid/harm/skin.res")
const TONGUES := preload("res://presentation/battle/ink_grid/harm/tongues.res")
const SMOKE := preload("res://presentation/battle/ink_grid/fireball/smoke.res")
const THROUGH := preload("res://presentation/battle/ink_grid/harm/through.gdshader")
const PAINTS := {"glow": preload("res://presentation/battle/ink_grid/harm/glow.gdshader"), "flame": preload("res://presentation/battle/ink_grid/harm/tongue.gdshader"), "smoke": preload("res://presentation/battle/ink_grid/fireball/smoke.gdshader"), "spark": preload("res://presentation/battle/ink_grid/fireball/spark.gdshader")}
## The course of a burn: [second, value], smooth in between. Heats in thousands
## of kelvin (ink_fireball.gd, HEAT).
const COURSE := {
	"spread": [[0.0, 0.0], [0.12, 0.42], [1.2, 0.60], [3.6, 0.70]],
	"skin": [[0.0, 11.0], [0.15, 6.5], [0.6, 4.0], [1.8, 2.9], [3.2, 2.2], [4.4, 1.7], [5.6, 1.2], [7.0, 0.75]],
	"char": [[0.0, 1.0], [3.4, 1.0], [6.8, 0.0]],
	"mark": [[0.0, 0.0], [0.4, 0.0], [1.8, 1.0]],
	"flames": [[0.0, 0.0], [0.10, 1.0], [3.3, 0.95], [4.4, 0.40], [5.4, 0.0]],
	"fire": [[0.0, 4.2], [0.5, 3.4], [3.0, 2.8], [5.4, 1.9]],
	"through": [[0.0, 0.0], [0.25, 0.80], [1.2, 0.80], [2.6, 0.0]],
	"smoke": [[0.0, 0.0], [0.5, 0.4], [2.6, 0.6], [4.6, 1.0], [6.2, 0.5], [8.0, 0.0]],
}
const DONE := 8.0
## How much of a body a blow marks: the least, how much more for all of its
## health, and the most. The main burn takes most of that, the splashes share
## the rest.
const COVERS := [0.07, 0.40, 0.40]
const SPLASHES := 3
const SPLASHED := 0.24
## As many marks as the skin has room for (harm.gdshaderinc).
const MARKS := 12
## Points of a body looked at to measure a mark.
const MEASURED := 360
## A body still in pain reels a second time, this long after it was struck.
const WRITHES := 2.0
## Flames, puffs and embers of one body at the most.
const FLAMES := 26
const PUFFS := 12
const EMBERS := 22
## How many bodies can burn at the same time.
const BODIES := 6

var _cam: Camera3D
var _burns: Dictionary = {}   # actor id -> {actor, clock, from, spots, seed, writhed}
var _marks: Dictionary = {}   # actor id -> [{round, at, reach}], the oldest first
var _aside: Dictionary = {}   # actor id -> its marks of the round that is played again, until it is struck again
var _round := 0   # the round that is played back; marks of later ones are not shown
var _all := true   # nothing is played back: every mark is
var _paints: Dictionary = {}
var _glow: MultiMesh
var _flames: MultiMesh
var _flames_through: MultiMeshInstance3D
var _smoke: MultiMesh
var _embers: MultiMesh

func _init(camera: Camera3D) -> void:
	_cam = camera
	_glow = _many("glow", 1, BODIES); _smoke = _many("smoke", 4, BODIES * PUFFS); _flames = _many("flame", 5, BODIES * FLAMES); _embers = _many("spark", 7, BODIES * EMBERS)
	# The burst's smoke (6) lies over them; what is left of their light shines through it.
	_flames_through = MultiMeshInstance3D.new(); _flames_through.multimesh = _flames; _flames_through.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; _flames_through.custom_aabb = AABB(Vector3.ONE * -60.0, Vector3.ONE * 120.0); add_child(_flames_through)
	_paints.through = _paints.flame.duplicate(); _paints.through.render_priority = BOARD.FIRE + 7; _paints.through.set_shader_parameter("through", 0.30); _flames_through.material_override = _paints.through
	for kind in ["flame", "through", "smoke", "spark"]: _paints[kind].set_shader_parameter("heat_of", FIREBALL.heat_sheet())
	_paints.flame.set_shader_parameter("sheet", TONGUES); _paints.through.set_shader_parameter("sheet", TONGUES); _paints.smoke.set_shader_parameter("sheet", SMOKE)

func _many(kind: String, order: int, most: int) -> MultiMesh:
	var many := MultiMesh.new(); many.transform_format = MultiMesh.TRANSFORM_3D; many.use_colors = true; many.use_custom_data = true; many.mesh = QuadMesh.new(); many.instance_count = most; many.visible_instance_count = 0
	var paint := ShaderMaterial.new(); paint.shader = PAINTS[kind]; paint.render_priority = BOARD.FIRE + order; _paints[kind] = paint
	var node := MultiMeshInstance3D.new(); node.multimesh = many; node.material_override = paint
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; node.custom_aabb = AABB(Vector3.ONE * -60.0, Vector3.ONE * 120.0); add_child(node)
	return many

func colour(tint: float) -> void:
	for kind in _paints: _paints[kind].set_shader_parameter("col", tint)

# --- What happens to whom ---------------------------------------------------------

## Sets somebody alight. `way`: from its chest to where the fire came from.
## `cost`: the share of its health it took.
func strike(actor, way: Vector3, cost: float) -> void:
	var middle: Vector4 = actor.middle(); var side := _side(actor, way); _aside.erase(actor.id)
	var burn := {"actor": actor, "clock": 0.0, "from": side, "seed": _seed(actor), "writhed": false, "low": middle.y - actor.body.body.mesh.get_aabb().size.y * 0.5 if actor.body is CREATURE else 0.0, "high": maxf(0.2, middle.w)}
	burn.spots = _facing(actor, side, burn.seed)
	burn.marks = _leave(actor, burn.spots, cost, burn.seed)
	# Once most of it is out, they hold on where it is burnt deepest.
	var deepest: Vector3 = burn.marks[0].at; var reach: float = burn.marks[0].reach
	burn.last = burn.spots.filter(func(i) -> bool: return (actor.spot(i)[2] as Vector3).distance_to(deepest) < reach)
	_burns[actor.id] = burn; _hang(actor.body)
	actor.body.setp("heat_of", FIREBALL.heat_sheet()); actor.body.setp("harm_sheet", SKIN); actor.body.setp("harm_middle", middle); actor.body.setp("harm_from", side)
	_show(burn)

## Where a blow comes from, as seen from the body at rest; never from right above or below.
static func _side(actor, way: Vector3) -> Vector3:
	var side: Vector3 = actor.at_rest(way); side.y = clampf(side.y, -0.5, 0.35); return side.normalized().snapped(Vector3.ONE * 0.05).normalized()

func _seed(actor) -> int: return absi(hash([actor.id, _round, marks_of(actor.id).size()])) % 1000

## The spots of a body, those that burn first (and where flames cling) first.
static func _facing(actor, side: Vector3, seed_: int) -> Array:
	var middle: Vector4 = actor.middle(); var heart := Vector3(middle.x, middle.y, middle.z); var spots: Array = []
	for i in actor.spots():
		var spot: Array = actor.spot(i); var r: Vector3 = (spot[2] - heart) / middle.w
		spots.append([r.dot(side) * 0.70 + (spot[3] as Vector3).dot(side) * 0.32 + 0.45 * CREATURE.rnd(i + seed_) + 0.26 * r.y, i])
	spots.sort_custom(func(a, b) -> bool: return a[0] > b[0])
	return spots.map(func(one) -> int: return one[1])

## The marks a blow leaves: a large one on a broad part of the struck side,
## away from older ones, and splashes round it. Each reaches as far as it must
## to cover its share of this body, whatever its shape.
func _leave(actor, facing: Array, cost: float, seed_: int) -> Array:
	var wide: float = actor.middle().w; var share := clampf(COVERS[0] + COVERS[1] * cost, 0.0, COVERS[2])
	var points: Array[Vector3] = []; var step := maxi(1, ceili(float(actor.spots()) / MEASURED))
	for i in range(0, actor.spots(), step): points.append(actor.spot(i)[2])
	var older: Array = marks_of(actor.id); var made: Array = []
	for k in SPLASHES + 1:
		var best := points[0]; var most := -INF
		for tried in 20:
			var luck := CREATURE.rnd(seed_ + k * 37.0 + tried * 3.3); var at: Vector3 = actor.spot(facing[int(luck * (facing.size() - 1) * (0.40 if k == 0 else 0.75))])[2]
			var free := 1.0
			for mark in older + made: free = minf(free, at.distance_to(mark.at) / (mark.reach + wide * 0.35))
			var broad: float = points.reduce(func(sum: float, point: Vector3) -> float: return sum + (1.0 if point.distance_squared_to(at) < wide * wide * 0.09 else 0.0), 0.0) / points.size()
			var worth := free * 1.2 + (minf(broad * 5.0, 1.0) if k == 0 else 0.0) - 0.4 * luck
			if worth > most: most = worth; best = at
		var ways: Array = points.map(func(point: Vector3) -> float: var d := point - best; d.y *= 0.66 if d.y > 0.0 else 1.25; return d.length()); ways.sort()
		var part: float = share * (1.0 - SPLASHED if k == 0 else SPLASHED / SPLASHES)
		made.append({"round": _round, "at": best, "reach": clampf(ways[clampi(int(part * ways.size()), 0, ways.size() - 1)], wide * 0.07, wide * 1.6)})
	if not _marks.has(actor.id): _marks[actor.id] = []
	_marks[actor.id].append_array(made)
	return made

## What is to be seen on somebody now.
func marks_of(id: String) -> Array: return _marks.get(id, []).filter(func(mark) -> bool: return _all or mark.round <= _round)

## Puts somebody's marks on its skin. Those of `fresh` are only `share` there.
func _wear(actor, fresh := [], share := 1.0) -> void:
	var places := PackedVector4Array(); places.resize(MARKS); var there := PackedFloat32Array(); there.resize(MARKS)
	# When there is no room for all, the smallest give way.
	var worn := marks_of(actor.id)
	if worn.size() > MARKS: worn.sort_custom(func(a, b) -> bool: return a.reach > b.reach)
	for i in mini(worn.size(), MARKS): places[i] = Vector4(worn[i].at.x, worn[i].at.y, worn[i].at.z, worn[i].reach); there[i] = share if worn[i] in fresh else 1.0
	actor.body.setp("harm_sheet", SKIN); actor.body.setp("harm_marks", places); actor.body.setp("harm_set", there); actor.body.setp("harm", 0.0 if worn.is_empty() else 1.0)

## A round is played back, for the first time or again: everybody has the marks
## of the rounds before it.
func begin_round(round_: int, actors: Dictionary) -> void:
	_bring_back(); _round = round_; _all = false
	for id in _marks:
		_aside[id] = _marks[id].filter(func(mark) -> bool: return mark.round == round_)
		_marks[id] = _marks[id].filter(func(mark) -> bool: return mark.round != round_)
	_settle(actors)

## And everything that was left on them, once it is over.
func end_round(actors: Dictionary) -> void:
	if _all: return
	_bring_back(); _all = true
	for id in actors: if not _burns.has(id) or _burns[id].clock >= DONE: _wear(actors[id])

## Whoever was not struck again, because the replay was stopped, has its marks back.
func _bring_back() -> void:
	for id in _aside: _marks[id].append_array(_aside[id])
	_aside.clear()

## The marks of rounds that nobody has seen here, when a battle is opened
## again. `blows`: [{actor, round, way, cost}], the oldest first; `playing`: the
## round about to be played back, 0 for none.
func remember(blows: Array, playing: int, actors: Dictionary) -> void:
	_marks.clear(); _aside.clear(); _all = false
	for blow in blows:
		_round = blow.round; var luck := _seed(blow.actor)
		_leave(blow.actor, _facing(blow.actor, _side(blow.actor, blow.way), luck), blow.cost, luck)
	if playing > 0: begin_round(playing, actors)
	else: end_round(actors)

func _settle(actors: Dictionary) -> void:
	for id in _burns: _quench(_burns[id])
	_burns.clear(); _draw()
	for id in actors: _wear(actors[id])

func _quench(burn: Dictionary) -> void:
	var body = burn.actor.body
	if not is_instance_valid(body): return
	body.setp("harm_spread", 0.0); body.setp("harm_heat", 0.0); body.setp("harm_char", 0.0)
	var skin := _skin(body)
	if skin != null and skin.next_pass != null: body.mats.erase(skin.next_pass); skin.next_pass = null

func forget(id: String) -> void: _burns.erase(id); _marks.erase(id); _aside.erase(id)

## Where somebody burns.
func places() -> Array[Vector3]:
	var out: Array[Vector3] = []
	for burn in _burns.values(): if burn.clock < DONE and is_instance_valid(burn.actor.body): out.append(burn.actor.chest())
	return out

func burning() -> bool: return _burns.values().any(func(burn) -> bool: return burn.clock < DONE)

func tick(dt: float) -> void:
	var busy := false
	for id in _burns:
		var burn: Dictionary = _burns[id]
		if burn.clock >= DONE: continue
		burn.clock += dt; busy = true; _show(burn)
		if burn.clock >= DONE: _quench(burn); _wear(burn.actor)
		if not burn.writhed and burn.clock >= WRITHES:
			burn.writhed = true
			if burn.actor.act.is_empty() and not burn.actor.dead and burn.actor.speed < 0.05: burn.actor.start("hurt", 0.9, {"blend": 0.25})
	if busy or _flames.visible_instance_count > 0 or _smoke.visible_instance_count > 0: _draw()

func _show(burn: Dictionary) -> void:
	var body = burn.actor.body; var t: float = burn.clock
	_wear(burn.actor, burn.marks, CREATURE.at(COURSE.mark, t)); body.setp("harm_spread", CREATURE.at(COURSE.spread, t)); body.setp("harm_heat", CREATURE.at(COURSE.skin, t)); body.setp("harm_char", CREATURE.at(COURSE.char, t)); body.setp("harm_beat", floorf(t * 12.0))
	var skin := _skin(body)
	if skin != null and skin.next_pass != null:
		var through: float = CREATURE.at(COURSE.through, t); skin.next_pass.set_shader_parameter("through", through)
		if through <= 0.0 and t > 1.0: body.mats.erase(skin.next_pass); skin.next_pass = null

static func _skin(body) -> ShaderMaterial: return body.body.get_surface_override_material(0) if body is CREATURE else null

## The burst's smoke lies over whoever it struck: their glow is drawn once more, over it.
static func _hang(body) -> void:
	var skin := _skin(body)
	if skin == null or skin.next_pass != null: return
	var over: ShaderMaterial = skin.duplicate(); over.shader = THROUGH; over.render_priority = BOARD.FIRE + 7; skin.next_pass = over; body.mats.append(over)

# --- What comes off them --------------------------------------------------------------

func _draw() -> void:
	var tongues: Array = []; var puffs: Array = []; var sparks: Array = []; var lights: Array = []; var near := _cam.global_basis.z
	for id in _burns:
		var burn: Dictionary = _burns[id]
		if burn.clock >= DONE or lights.size() >= BODIES or not burn.actor.body.visible or not burn.actor.body.is_inside_tree(): continue
		var actor = burn.actor; var t: float = burn.clock; var luck_: float = burn.seed; var share: float = CREATURE.at(COURSE.flames, t); var hot: float = CREATURE.at(COURSE.fire, t); var tall: float = actor.height
		var pose: Dictionary = {}; var many: int = burn.spots.size(); if many == 0: continue
		# Flames: each licks up for a moment, goes out and starts again somewhere else.
		for i in FLAMES:
			var one := float(i) + luck_; var lasts := 0.34 + 0.30 * CREATURE.rnd(one * 1.7); var turn := t / lasts + CREATURE.rnd(one * 3.1); var round_ := floorf(turn); var u := turn - round_; var luck := CREATURE.rnd(one * 5.3 + round_ * 11.7)
			if luck > share * 1.05 or t < u * lasts - 0.12: continue
			var pick := pow(CREATURE.rnd(one * 2.3 + round_ * 7.1), 1.4); var late: bool = not burn.last.is_empty() and CREATURE.rnd(one * 1.9 + round_ * 2.3) < smoothstep(1.8, 3.6, t)
			var spot: int = burn.last[int(CREATURE.rnd(one * 2.3 + round_ * 7.1) * (burn.last.size() - 1))] if late else burn.spots[int(pick * many * minf(0.62, 0.25 + 0.30 * t))]
			var at: Vector3 = actor.where(spot, pose); var size := tall * lerpf(0.17, 0.44, pow(CREATURE.rnd(one * 9.1 + round_ * 3.7), 1.8)) * lerpf(0.55, 1.0, share) * lerpf(0.5, 1.0, smoothstep(0.1, 0.6, ((actor.spot(spot)[2] as Vector3).y - burn.low) / burn.high))   # small ones on its feet and loose ends
			at += near * 0.07 + Vector3.UP * size * 0.16 * u
			tongues.append([at.dot(near), at, size, int(CREATURE.rnd(one * 4.9 + round_ * 1.3) * 8.0), u, hot * lerpf(0.78, 1.12, CREATURE.rnd(one * 6.7 + round_)), CREATURE.rnd(one * 8.3 + round_ * 5.9)])
		# Smoke off its upper parts.
		var thick: float = CREATURE.at(COURSE.smoke, t)
		for i in PUFFS:
			var one := float(i) * 1.37 + luck_; var lasts := 1.1 + 0.8 * CREATURE.rnd(one * 1.9); var turn := t / lasts + float(i) / PUFFS; var round_ := floorf(turn); var u := turn - round_
			if t < u * lasts or CREATURE.rnd(one * 2.9 + round_ * 4.7) > thick: continue
			var at: Vector3 = actor.chest() + Vector3((CREATURE.rnd(one * 3.7 + round_) - 0.5) * 0.55, tall * (0.12 + 0.30 * CREATURE.rnd(one * 5.1 + round_)) + u * lasts * 0.62, (CREATURE.rnd(one * 6.1 + round_) - 0.5) * 0.4) + _cam.global_basis.x * 0.18 * u * sin(one * 2.0)
			puffs.append([at.dot(near), at, tall * lerpf(0.16, 0.42, u), one + u * 0.7, 2.0 + floorf(CREATURE.rnd(one * 7.7 + round_) * 6.0), 0.20 + 0.72 * u, lerpf(1.5, 0.0, clampf(u * 4.0, 0.0, 1.0)) * share, 0.9 * minf(1.0, u * 6.0), share])
		# Embers, torn off and carried up.
		for i in EMBERS:
			var one := float(i) * 2.11 + luck_; var lasts := 0.5 + 0.8 * CREATURE.rnd(one * 1.3); var turn := t / lasts + CREATURE.rnd(one * 2.7); var round_ := floorf(turn); var u := turn - round_
			if t < u * lasts or CREATURE.rnd(one * 4.1 + round_ * 3.3) > maxf(share, thick * 0.35): continue
			var spot: int = burn.spots[int(CREATURE.rnd(one * 3.9 + round_ * 2.9) * many * 0.6)]; var way := Vector3(CREATURE.rnd(one + round_) - 0.5, 0.0, CREATURE.rnd(one * 1.1 + round_) - 0.5) * 0.7
			var at: Vector3 = actor.where(spot, pose) + way * u * lasts + Vector3.UP * (0.55 * u + 0.5 * u * u) * lasts + Vector3(sin(u * 9.0 + one), 0, cos(u * 7.0 + one)) * 0.04
			var go := (way + Vector3.UP * (0.55 + u)).normalized() * 0.055; sparks.append([at - go, at + go, 0.013, FIREBALL.cooled(3.2, u * lasts, 0.12), 1.0 - u * u * u])
		var glow := FIREBALL.glow_of(minf(hot, 2.6)); lights.append([actor.chest(), 2.3 * tall, glow, 1.9 * share * (0.86 + 0.14 * sin(floorf(t * 12.0) * 2.3 + burn.seed))])
	for kind in ["flame", "through"]: _paints[kind].set_shader_parameter("beat", floorf(Time.get_ticks_msec() / 83.0) if tongues.is_empty() else floorf(_burns.values()[0].clock * 12.0))
	tongues.sort_custom(_nearer); puffs.sort_custom(_nearer)
	_give(tongues, puffs, sparks, lights)

static func _nearer(a: Array, b: Array) -> bool: return a[0] < b[0]

func _give(tongues: Array, puffs: Array, sparks: Array, lights: Array) -> void:
	var right := _cam.global_basis.x; var up := _cam.global_basis.y; var out := _cam.global_basis.z; var eye := _cam.global_position
	var data := PackedFloat32Array(); data.resize(_flames.instance_count * 20); var high := (Vector3.UP + up * 0.35).normalized()
	for i in tongues.size():
		var w: Array = tongues[i]; var size: float = w[2]; _place(data, i, right * size * 0.62, high * size, out, w[1] + high * size * 0.40); _more(data, i, Vector4.ZERO, Vector4(w[3], w[4], w[5], w[6]))
	_flames.buffer = data; _flames.visible_instance_count = tongues.size()
	data = PackedFloat32Array(); data.resize(_smoke.instance_count * 20)
	for i in puffs.size():
		var w: Array = puffs[i]; var c := cos(w[3]); var s := sin(w[3]); var x := right * c + up * s; var y := up * c - right * s; _place(data, i, x * w[2], y * w[2], out, w[1])
		var below := Vector3.DOWN; _more(data, i, Vector4(0.12 + 0.5 * w[8], below.dot(x), below.dot(y), 0.25), Vector4(w[4], w[5], w[6], w[7]))
	_smoke.buffer = data; _smoke.visible_instance_count = puffs.size()
	data = PackedFloat32Array(); data.resize(_embers.instance_count * 20)
	for i in sparks.size():
		var w: Array = sparks[i]; var a: Vector3 = w[0]; var e: Vector3 = w[1]; var mid := (a + e) * 0.5; _place(data, i, e - a, (eye - mid).cross(e - a).normalized() * w[2], out, mid); _more(data, i, Vector4.ZERO, Vector4(w[3], w[4], 0.0, 0.0))
	_embers.buffer = data; _embers.visible_instance_count = sparks.size()
	data = PackedFloat32Array(); data.resize(_glow.instance_count * 20)
	for i in lights.size():
		var w: Array = lights[i]; var tone: Color = w[2]; _place(data, i, right * w[1], up * w[1], out, w[0]); _more(data, i, Vector4.ZERO, Vector4(tone.r, tone.g, tone.b, w[3]))
	_glow.buffer = data; _glow.visible_instance_count = lights.size()

static func _place(data: PackedFloat32Array, i: int, x: Vector3, y: Vector3, z: Vector3, at: Vector3) -> void:
	var b := i * 20
	data[b] = x.x; data[b + 1] = y.x; data[b + 2] = z.x; data[b + 3] = at.x; data[b + 4] = x.y; data[b + 5] = y.y; data[b + 6] = z.y; data[b + 7] = at.y; data[b + 8] = x.z; data[b + 9] = y.z; data[b + 10] = z.z; data[b + 11] = at.z

static func _more(data: PackedFloat32Array, i: int, tone: Vector4, how: Vector4) -> void:
	var b := i * 20 + 12
	for k in 4: data[b + k] = tone[k]; data[b + 4 + k] = how[k]
