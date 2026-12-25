extends Node3D
## What a blow leaves on a body - any body on the drawn grid, today's and
## tomorrow's, with nothing made for the single creature: fire, blades and what
## the creatures of the sea do (ink_round.gd, LEAVES). Which blows a round has is told when it begins, and with that
## where each will leave its marks; `land` shows them once it strikes.
##
## A blade leaves a gash where the plane of its swing meets the body, from the
## upper side of the arm that led it down to the other. It opens along the
## blade's way, drops fly off it, it runs down and dries, and it stays.
##
## Fire sets somebody alight from the side it came from.
## The skin chars there and the burning creeps round the body; the cracks glow
## and cool on the fireball's own scale of heat; flames cling to it and move
## with its limbs; smoke and embers come off it and its light falls on the
## stones. After some five seconds it goes out, and only part of the body stays
## marked: one burn on the side it was struck and a few splashes, as much of the
## body as the blow took of its health. Later blows leave theirs elsewhere, so
## that somebody burnt often enough is black from head to toe.
##
## The brine eye's light burns a groove (sear) that glows and goes out, a bell or
## a crown bursts the skin where it lands (crush), an eel leaves the welts of its
## coils (coil), a wave the line up to which it stood (tide). They are wet at
## first; salt grows on them as they dry and stays.
##
## Every mark belongs to the wound the blow made (the authority's ledger, by the
## hit's own ID). As cards come back out of that wound its marks close, and when
## it is healed in full they are gone; those of other wounds stay as they are.
##
## Everything a body needs for that it has already: the points ink_actor.gd
## spreads over it (to tell what a click touches) are where flames cling, and
## every skin asks harm/harm.gdshaderinc what became of its surface. All that
## is shown follows from the burn's clock.

const FIREBALL := preload("res://presentation/battle/ink_grid/ink_fireball.gd")
const CREATURE := preload("res://presentation/battle/ink_grid/kit/creature.gd")
const BOARD := preload("res://presentation/battle/ink_grid/ink_board.gd")
const SKIN := preload("res://presentation/battle/ink_grid/harm/skin.res")
const SALT := preload("res://presentation/battle/ink_grid/harm/salt.res")
const TONGUES := preload("res://presentation/battle/ink_grid/harm/tongues.res")
const SMOKE := preload("res://presentation/battle/ink_grid/fireball/smoke.res")
const THROUGH := preload("res://presentation/battle/ink_grid/harm/through.gdshader")
const PAINTS := {"glow": preload("res://presentation/battle/ink_grid/harm/glow.gdshader"), "flame": preload("res://presentation/battle/ink_grid/harm/tongue.gdshader"), "smoke": preload("res://presentation/battle/ink_grid/fireball/smoke.gdshader"), "spark": preload("res://presentation/battle/ink_grid/fireball/spark.gdshader"), "drop": preload("res://presentation/battle/ink_grid/harm/drop.gdshader")}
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
## The course of a cut: how far it is open, how wet, how far it has run down.
const GASH := {
	"open": [[0.0, 0.0], [0.09, 1.0]],
	"wet": [[0.0, 1.0], [3.5, 0.9], [9.0, 0.0]],
	"run": [[0.0, 0.0], [0.15, 0.0], [1.2, 0.45], [5.0, 1.0]],
}
## And of what the sea does: how far it is there, how wet, how far the salt has
## grown, how hot the light's groove still is.
const BRINE := {
	"there": [[0.0, 0.30], [0.12, 0.75], [0.7, 1.0]],
	"wet": [[0.0, 1.0], [4.0, 0.85], [11.0, 0.12]],
	"salt": [[0.0, 0.0], [1.2, 0.10], [4.5, 0.62], [11.0, 1.0]],
	"hot": [[0.0, 1.0], [0.6, 0.95], [1.6, 0.45], [3.6, 0.10], [5.0, 0.0]],
}
const DRY := {"blade": 9.0, "sear": 11.0, "crush": 11.0, "coil": 11.0, "tide": 11.0}
## Half the length and half the width of a cut, as shares of how far the body
## reaches: of a scratch, and of a blow that took LETHAL of its health.
const LONG := [0.30, 0.66]
const WIDE := [0.011, 0.025]
const LETHAL := 0.6
## The same for the marks of the sea: half their length (a tide's and a coil's:
## half their height) and half their width.
const SEA := {"sear": [[0.17, 0.40], [0.024, 0.042]], "crush": [[0.12, 0.27], [0.0, 0.0]], "coil": [[0.13, 0.31], [0.028, 0.044]], "tide": [[0.11, 0.25], [0.0, 0.0]]}
const KINDS := {"sear": 0.0, "crush": 1.0, "coil": 2.0, "tide": 3.0}
## A blow that took this much leaves a second, shallow cut beside the first.
const GRAZES := 0.22
## How long a mark takes to close when all of its wound heals at once.
const HEALS := 2.6
## How deep a blade goes in, so that it cuts through folds and loose limbs.
const DEEP := 0.30
## How far round a blade's side of a body differs from blow to blow, in radians.
const SWINGS := 0.35
## How much of a body a blow marks: the least, how much more for all of its
## health, and the most. The main burn takes most of that, the splashes share
## the rest.
const COVERS := [0.07, 0.40, 0.40]
const SPLASHES := 3
const SPLASHED := 0.24
## As many marks as the skin has room for (harm.gdshaderinc).
const MARKS := 12
const GASHES := 10
const BRINES := 8
## Points of a body looked at to measure a mark.
const MEASURED := 360
## A body still in pain reels a second time, this long after it was struck.
const WRITHES := 2.0
## Flames, puffs and embers of one body at the most.
const FLAMES := 26
const PUFFS := 12
const EMBERS := 22
const DROPS := 16
## How many bodies can burn at the same time.
const BODIES := 6

var _cam: Camera3D
var _burns: Dictionary = {}   # actor id -> {actor, clock, from, spots, seed, writhed}
var _marks: Dictionary = {}   # actor id -> [{kind, round, by, wounds, left, at, reach, …}], in the order they were made
var _ledger = null   # the wounds open now: hit's ID -> cards lost to it; null: not known
var _open = null   # those of the moment that is shown: the played round's, or else the ledger
var _closing: Array = []   # [{actor, mark, to}]
var _landed: Dictionary = {}   # the blows of the round that is played back which have struck by now
var _cuts: Array = []   # those of blades and of the sea that are still wet: [{actor, mark, clock}]
var _round := 0   # the round that is played back; marks of later ones are not shown
var _all := true   # nothing is played back: every mark is
var _paints: Dictionary = {}
var _glow: MultiMesh
var _flames: MultiMesh
var _flames_through: MultiMeshInstance3D
var _smoke: MultiMesh
var _embers: MultiMesh
var _drops: MultiMesh

func _init(camera: Camera3D) -> void:
	_cam = camera
	_glow = _many("glow", 1, BODIES); _smoke = _many("smoke", 4, BODIES * PUFFS); _flames = _many("flame", 5, BODIES * FLAMES); _embers = _many("spark", 7, BODIES * EMBERS); _drops = _many("drop", 8, BODIES * DROPS)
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

## A blow: {kind, by, ability, actor, round, way, cost, wounds, open}. `way`: from the
## chest of whom it strikes to where it came from. `cost`: the share of its health it
## took. `wounds`: what it made, hit's ID -> cards lost. `open`: the wounds still open
## when its round was over, null when that was not recorded.
static func key(blow: Dictionary) -> String: return "%s:%s:%s" % [blow.by, blow.ability, blow.actor.id]

## The blow strikes now: what it leaves is to be seen from here on.
func land(blow: Dictionary) -> void:
	var made: Array = _marks.get(blow.actor.id, []).filter(func(mark) -> bool: return mark.round == blow.round and mark.by == key(blow))
	if made.is_empty(): return
	_landed[key(blow)] = true
	if blow.kind == "fire": _kindle(blow, made)
	else:
		for mark in made: _cuts.append({"actor": blow.actor, "mark": mark, "clock": 0.0})
		_wear(blow.actor)

func _kindle(blow: Dictionary, marks: Array) -> void:
	var actor = blow.actor; var middle: Vector4 = actor.middle(); var side := _side(actor, blow.way)
	var burn := {"actor": actor, "clock": 0.0, "from": side, "seed": marks[0].seed, "marks": marks, "writhed": false, "low": middle.y - actor.body.body.mesh.get_aabb().size.y * 0.5 if actor.body is CREATURE else 0.0, "high": maxf(0.2, middle.w)}
	burn.spots = _facing(actor, side, burn.seed)
	# Once most of it is out, they hold on where it is burnt deepest.
	var deepest: Vector3 = burn.marks[0].at; var reach: float = burn.marks[0].reach
	burn.last = burn.spots.filter(func(i) -> bool: return (actor.spot(i)[2] as Vector3).distance_to(deepest) < reach)
	_burns[actor.id] = burn; _hang(actor.body)
	actor.body.setp("heat_of", FIREBALL.heat_sheet()); actor.body.setp("harm_sheet", SKIN); actor.body.setp("harm_middle", middle); actor.body.setp("harm_from", side)
	_show(burn)

## Where a blow comes from, as seen from the body at rest; never from right above or below.
static func _side(actor, way: Vector3) -> Vector3:
	var side: Vector3 = actor.at_rest(way); side.y = clampf(side.y, -0.5, 0.35); return side.normalized().snapped(Vector3.ONE * 0.05).normalized()

## Works out what a blow leaves, from the blow and the older marks alone.
func _leave(blow: Dictionary) -> void:
	var actor = blow.actor; var id: String = actor.id
	if not _marks.has(id): _marks[id] = []
	var older: Array = _marks[id].filter(func(mark) -> bool: return mark.round <= blow.round)
	var luck := absi(hash([id, int(blow.round), older.size()])) % 1000
	# What had healed by then leaves room for new marks.
	older = older.filter(func(mark) -> bool: return left_of(mark, blow.open) > 0.0); var facing := _facing(actor, _side(actor, blow.way), luck)
	if facing.is_empty(): return
	var made: Array = []
	match blow.kind:
		"fire": made = _burnt(actor, facing, blow.cost, luck, older)
		"blade": made = _slashed(actor, _side(actor, blow.way), blow.cost, luck, older)
		_: made = _briny(actor, blow.kind, _side(actor, blow.way), blow.cost, luck, older)
	for mark in made: mark.merge({"kind": blow.kind, "round": int(blow.round), "by": key(blow), "seed": luck, "wounds": blow.wounds, "left": 1.0})
	_marks[id].append_array(made)

## Points spread over a body, to measure on it.
static func _points(actor) -> Array[Vector3]:
	var points: Array[Vector3] = []; var step := maxi(1, ceili(float(actor.spots()) / MEASURED))
	for i in range(0, actor.spots(), step): points.append(actor.spot(i)[2])
	return points

## How free a place is of marks, from 0 to 1.
static func _free(at: Vector3, marks: Array, room: float) -> float:
	return marks.reduce(func(free: float, mark) -> float: return minf(free, at.distance_to(mark.at) / (mark.reach + room)), 1.0)

## The spots of a body, those that burn first (and where flames cling) first.
static func _facing(actor, side: Vector3, seed_: int) -> Array:
	var middle: Vector4 = actor.middle(); var heart := Vector3(middle.x, middle.y, middle.z); var spots: Array = []
	for i in actor.spots():
		var spot: Array = actor.spot(i); var r: Vector3 = (spot[2] - heart) / middle.w
		spots.append([r.dot(side) * 0.70 + (spot[3] as Vector3).dot(side) * 0.32 + 0.45 * CREATURE.rnd(i + seed_) + 0.26 * r.y, i])
	spots.sort_custom(func(a, b) -> bool: return a[0] > b[0])
	return spots.map(func(one) -> int: return one[1])

## The marks of a fire: a large one on a broad part of the struck side, away
## from older ones, and splashes round it. Each reaches as far as it must to
## cover its share of this body, whatever its shape.
static func _burnt(actor, facing: Array, cost: float, seed_: int, older: Array) -> Array:
	var wide: float = actor.middle().w; var share := clampf(COVERS[0] + COVERS[1] * cost, 0.0, COVERS[2]); var points := _points(actor); var made: Array = []
	for k in SPLASHES + 1:
		var best := points[0]; var most := -INF
		for tried in 20:
			var luck := CREATURE.rnd(seed_ + k * 37.0 + tried * 3.3); var at: Vector3 = actor.spot(facing[int(luck * (facing.size() - 1) * (0.40 if k == 0 else 0.75))])[2]
			var broad: float = points.reduce(func(sum: float, point: Vector3) -> float: return sum + (1.0 if point.distance_squared_to(at) < wide * wide * 0.09 else 0.0), 0.0) / points.size()
			var worth := _free(at, older + made, wide * 0.35) * 1.2 + (minf(broad * 5.0, 1.0) if k == 0 else 0.0) - 0.4 * luck
			if worth > most: most = worth; best = at
		var ways: Array = points.map(func(point: Vector3) -> float: var d := point - best; d.y *= 0.66 if d.y > 0.0 else 1.25; return d.length()); ways.sort()
		var part: float = share * (1.0 - SPLASHED if k == 0 else SPLASHED / SPLASHES)
		made.append({"at": best, "reach": clampf(ways[clampi(int(part * ways.size()), 0, ways.size() - 1)], wide * 0.07, wide * 1.6)})
	return made

## The marks of a blade: a gash where it runs over as much of the body as it
## can, never under a fold where nobody would see it, and for a heavy blow a
## shallow one beside it.
static func _slashed(actor, side: Vector3, cost: float, seed_: int, older: Array) -> Array:
	var wide: float = actor.middle().w; var heavy := sqrt(clampf(cost / LETHAL, 0.0, 1.0)); var made: Array = []
	# It swings round a little to one side or the other of where the blow came from.
	var out := Vector3.BACK if actor.model.is_empty() else Vector3(side.x, 0.0, side.z).normalized().rotated(Vector3.UP, lerpf(-SWINGS, SWINGS, CREATURE.rnd(seed_ * 1.7)))
	# As whoever strikes sees it: from the upper right down to the left, now and then the other way.
	var right := (-out).cross(Vector3.UP).normalized(); var hand := -1.0 if CREATURE.rnd(seed_ * 1.3 + 5.0) > 0.70 else 1.0
	var bare := _outermost(actor, out); var front := _front(bare, out)
	for k in 2 if cost >= GRAZES else 1:
		var long: float = wide * lerpf(LONG[0], LONG[1], heavy) * (1.0 if k == 0 else 0.55); var broad: float = wide * lerpf(WIDE[0], WIDE[1], heavy) * (1.0 if k == 0 else 0.45)
		var best := {}; var most := -INF
		for tried in 30:
			var luck := CREATURE.rnd(seed_ + k * 53.0 + tried * 7.1); var at: Vector3 = bare[int(luck * (bare.size() - 1))]; var angle := lerpf(0.30, 0.95, CREATURE.rnd(seed_ + tried * 11.3))
			var way := (-right * hand * cos(angle) + Vector3.DOWN * sin(angle)).normalized()
			if k == 1: way = made[0].way
			var over := out.cross(way); var runs := {}
			for point in bare:
				var d := point - at; var along := d.dot(way) / long
				if absf(d.dot(over)) < wide * 0.05 and absf(along) < 1.0 and d.dot(out) > -wide * DEEP: runs[int((along + 1.0) * 8.0)] = true
			var worth := runs.size() / 16.0 * 1.6 + 0.5 * clampf(1.0 - (front - at.dot(out)) / wide, 0.0, 1.0)
			if k == 0: worth += _free(at, older, wide * 0.20) * 1.0
			else: var off := absf((at - made[0].at).dot(over)) / wide; worth += 1.0 if off > 0.10 and off < 0.24 and absf((at - made[0].at).dot(way)) < long else 0.0
			if worth > most: most = worth; best = {"at": at, "reach": long * 0.6, "way": way, "out": out, "long": long, "broad": broad}
		best.made = _made_of(actor, best); made.append(best)
	return made

## What a blade went through there: how much flesh, metal, cloth and bone.
static func _made_of(actor, cut: Dictionary) -> Vector4:
	var over: Vector3 = cut.out.cross(cut.way); var wide: float = actor.middle().w; var sum := Vector4.ZERO
	for i in actor.spots():
		var spot: Array = actor.spot(i); var d: Vector3 = spot[2] - cut.at
		if absf(d.dot(over)) < wide * 0.05 and absf(d.dot(cut.way)) < cut.long and d.dot(cut.out) > -wide * DEEP: sum += spot[4]
	return sum / maxf(0.001, sum.x + sum.y + sum.z + sum.w) if sum != Vector4.ZERO else Vector4(1, 0, 0, 0)

## What lies outermost on a body, seen from `out`: in every small cell of that
## view the points nearest to whoever looks.
static func _outermost(actor, out: Vector3) -> Array[Vector3]:
	var wide: float = actor.middle().w; var cell := wide * 0.09; var right := (-out).cross(Vector3.UP).normalized(); var nearest := {}; var bare: Array[Vector3] = []
	var place := func(at: Vector3) -> Vector2i: return Vector2i((Vector2(at.dot(right), at.y) / cell).floor())
	for i in actor.spots(): var at: Vector3 = actor.spot(i)[2]; nearest[place.call(at)] = maxf(nearest.get(place.call(at), -INF), at.dot(out))
	for i in actor.spots(): var at: Vector3 = actor.spot(i)[2]; if at.dot(out) > nearest[place.call(at)] - wide * 0.10: bare.append(at)
	return bare

static func _front(points: Array[Vector3], out: Vector3) -> float: return points.reduce(func(most: float, at: Vector3) -> float: return maxf(most, at.dot(out)), -INF)

## The mark of a blow out of the sea. A groove and a burst lie on the outermost
## of the struck side, where the body is broad; coils go round it, a tide stands
## up to a line, both only over a part of its height.
static func _briny(actor, kind: String, side: Vector3, cost: float, seed_: int, older: Array) -> Array:
	var middle: Vector4 = actor.middle(); var wide := middle.w; var heavy := sqrt(clampf(cost / LETHAL, 0.0, 1.0)); var size: Array = SEA[kind]
	var long := wide * lerpf(size[0][0], size[0][1], heavy); var broad := wide * lerpf(size[1][0], size[1][1], heavy); var card: bool = actor.model.is_empty()
	var out := Vector3.BACK if card else Vector3(side.x, 0.0, side.z).normalized().rotated(Vector3.UP, lerpf(-SWINGS, SWINGS, CREATURE.rnd(seed_ * 1.7)))
	var right := (-out).cross(Vector3.UP).normalized(); var bare := _outermost(actor, out); var front := _front(bare, out); var low := INF; var high := -INF
	for i in actor.spots(): var y: float = (actor.spot(i)[2] as Vector3).y; low = minf(low, y); high = maxf(high, y)
	if kind in ["coil", "tide"]:
		var best := {}; var most := -INF
		for tried in 12:
			# The middle of what the body has at that height, so that it runs round all of it.
			var luck := CREATURE.rnd(seed_ + tried * 5.9); var share := lerpf(0.34, 0.66, luck) if kind == "coil" else lerpf(0.10, 0.34, luck) + 0.22 * heavy; var y := lerpf(low, high, share); var sum := Vector3.ZERO; var count := 0; var far := 0.0
			for i in actor.spots():
				var at: Vector3 = actor.spot(i)[2]
				if absf(at.y - y) < long * 0.6: sum += at; count += 1
			if count < 4: continue
			var heart := sum / count; heart.y = y
			for i in actor.spots(): var at: Vector3 = actor.spot(i)[2]; if absf(at.y - y) < long * 1.2: far = maxf(far, Vector2(at.x - heart.x, at.z - heart.z).length())
			var tilt := lerpf(-0.42, 0.42, CREATURE.rnd(seed_ * 2.3 + 1.0)) if kind == "coil" else 0.0; var way := Vector3.UP.rotated(out, tilt)
			var worth := _free(heart, older, wide * 0.25) + minf(1.0, count / 40.0) * 0.4 - 0.2 * luck
			if worth > most: most = worth; best = {"at": heart, "reach": long, "way": way, "out": out, "long": long, "broad": broad, "deep": wide * 4.0, "far": Vector2(far, long * 2.6).length()}
		return [] if best.is_empty() else [best]
	var best := {}; var most := -INF; var chest := Vector3(middle.x, lerpf(low, high, 0.58), middle.z); var tries: Array = []; var broadest := 1.0
	for tried in 40:
		var luck := CREATURE.rnd(seed_ + tried * 7.1); var at: Vector3 = bare[int(luck * (bare.size() - 1))]; var near := 0.0; var count := 0.0
		for point in bare:
			var off := Vector2((point - at).dot(right), point.y - at.y).length()
			if off < long * 0.9 and absf((point - at).dot(out)) < wide * DEEP: near += 1.0
			if off < long * 0.9: count += 1.0
		tries.append([at, near, count, luck]); broadest = maxf(broadest, near)
	for one in tries:
		var at: Vector3 = one[0]; var near: float = one[1] / broadest
		# Broad, not at the edge of what is seen, and for the light close to where it was aimed.
		var worth: float = near * 1.5 + 0.4 * one[1] / maxf(1.0, one[2]) + _free(at, older, wide * 0.25) + 0.2 * one[3] + 0.5 * clampf(1.0 - (front - at.dot(out)) / wide, 0.0, 1.0) - (0.9 if kind == "sear" else 0.4) * Vector2((at - chest).dot(right), at.y - chest.y).length() / wide
		if worth > most: most = worth; best = {"at": at}
	var angle := lerpf(0.35, 1.25, CREATURE.rnd(seed_ * 3.1)) * (1.0 if CREATURE.rnd(seed_ * 1.3 + 5.0) > 0.5 else -1.0)
	best.merge({"reach": long * (0.6 if kind == "sear" else 1.0), "way": (right * sin(angle) + Vector3.DOWN * cos(angle)).normalized() if kind == "sear" else Vector3.UP.rotated(out, angle), "out": out, "long": long, "broad": broad, "deep": wide * DEEP, "far": long * 1.15 + broad * 5.0 if kind == "sear" else long * 2.1})
	return [best]

## What is to be seen on somebody now.
func marks_of(id: String, kind := "") -> Array:
	return _marks.get(id, []).filter(func(mark) -> bool: return (kind.is_empty() or mark.kind == kind) and mark.left > 0.0 and _struck(mark))

func _struck(mark: Dictionary) -> bool: return _all or mark.round < _round or mark.round == _round and _landed.has(mark.by)

# --- Healing --------------------------------------------------------------------------

## How much of a mark's wound is still open, from 0 to 1.
static func left_of(mark: Dictionary, open) -> float:
	if not open is Dictionary or mark.wounds.is_empty(): return 1.0
	var lost := 0.0; var still := 0.0
	for id in mark.wounds: lost += mark.wounds[id]; still += minf(float(open.get(id, 0)), mark.wounds[id])
	return still / lost

## The wounds that are open now (hit's ID -> cards lost to it). While a round is
## played back its own record counts instead.
func heal(open, actors: Dictionary) -> void:
	_ledger = open
	if _all: _open = open; _weigh(actors)

## Has every mark follow its wound. One that is seen closes before one's eyes,
## unless `at_once`.
func _weigh(actors: Dictionary, at_once := false) -> void:
	_closing.clear()
	for id in _marks:
		var changed := false
		for mark in _marks[id]:
			var to := left_of(mark, _open)
			if not at_once and mark.left > to and actors.has(id) and _struck(mark): _closing.append({"actor": actors[id], "mark": mark, "to": to})
			elif mark.left != to: mark.left = to; changed = true
		if changed and actors.has(id): _wear(actors[id])

## Puts somebody's marks on its skin, as far as they are there by now.
func _wear(actor) -> void:
	var places := PackedVector4Array(); places.resize(MARKS); var there := PackedFloat32Array(); there.resize(MARKS)
	var burn: Dictionary = _burns.get(actor.id, {}); var set_: float = CREATURE.at(COURSE.mark, burn.clock) if not burn.is_empty() else 1.0
	var worn := _room(marks_of(actor.id, "fire"), MARKS)
	for i in worn.size(): places[i] = Vector4(worn[i].at.x, worn[i].at.y, worn[i].at.z, worn[i].reach * sqrt(worn[i].left)); there[i] = set_ if not burn.is_empty() and worn[i] in burn.marks else 1.0
	actor.body.setp("harm_sheet", SKIN); actor.body.setp("harm_marks", places); actor.body.setp("harm_set", there); actor.body.setp("harm", 0.0 if worn.is_empty() else 1.0)
	var cut := {"at": PackedVector4Array(), "way": PackedVector4Array(), "out": PackedVector4Array(), "is": PackedVector4Array()}
	for one in cut: cut[one].resize(GASHES)
	var left := PackedFloat32Array(); left.resize(GASHES)
	worn = _room(marks_of(actor.id, "blade"), GASHES)
	for i in worn.size():
		var mark: Dictionary = worn[i]; var age := _age(mark); left[i] = mark.left
		cut.at[i] = Vector4(mark.at.x, mark.at.y, mark.at.z, mark.long); cut.way[i] = Vector4(mark.way.x, mark.way.y, mark.way.z, mark.broad); cut.out[i] = Vector4(mark.out.x, mark.out.y, mark.out.z, actor.middle().w * DEEP)
		cut.is[i] = Vector4(CREATURE.at(GASH.open, age), CREATURE.at(GASH.wet, age), CREATURE.at(GASH.run, age), CREATURE.rnd(mark.at.x * 7.0 + mark.at.y * 3.0 + mark.seed))
	for one in cut: actor.body.setp("gash_" + one, cut[one])
	actor.body.setp("gash_left", left); actor.body.setp("gashes", worn.size())
	var sea := {"at": PackedVector4Array(), "way": PackedVector4Array(), "out": PackedVector4Array(), "is": PackedVector4Array(), "more": PackedVector4Array()}
	for one in sea: sea[one].resize(BRINES)
	worn = _room(marks_of(actor.id).filter(func(mark) -> bool: return KINDS.has(mark.kind)), BRINES)
	for i in worn.size():
		var mark: Dictionary = worn[i]; var age := _age(mark); var hot: float = CREATURE.at(BRINE.hot, age) if mark.kind == "sear" else 0.0
		sea.at[i] = Vector4(mark.at.x, mark.at.y, mark.at.z, mark.long); sea.way[i] = Vector4(mark.way.x, mark.way.y, mark.way.z, mark.broad); sea.out[i] = Vector4(mark.out.x, mark.out.y, mark.out.z, KINDS[mark.kind])
		sea.is[i] = Vector4(CREATURE.at(BRINE.there, age), CREATURE.at(BRINE.wet, age), CREATURE.at(BRINE.salt, age), CREATURE.rnd(mark.at.x * 7.0 + mark.at.y * 3.0 + mark.seed)); sea.more[i] = Vector4(hot, mark.left, mark.far, mark.deep)
	for one in sea: actor.body.setp("brine_" + one, sea[one])
	actor.body.setp("salt_sheet", SALT); actor.body.setp("brines", worn.size())

## Seconds since the blow that left a mark, as long as it still changes.
func _age(mark: Dictionary) -> float:
	for wet in _cuts: if is_same(wet.mark, mark): return wet.clock
	return DRY.get(mark.kind, 0.0)

## When there is no room for all, the smallest give way.
static func _room(marks: Array, most: int) -> Array:
	if marks.size() > most: marks.sort_custom(func(a, b) -> bool: return a.reach > b.reach)
	return marks.slice(0, most)

## A round is played back, for the first time or again: everybody has the marks
## of the rounds before it, and its own `blows` are still to land. `open`: the
## wounds open when it was over, null when that was not recorded.
func begin_round(round_: int, blows: Array, actors: Dictionary, open = null) -> void:
	for id in _marks: _marks[id] = _marks[id].filter(func(mark) -> bool: return mark.round != round_)
	for blow in blows: _leave(blow)
	_cuts = _cuts.filter(func(cut) -> bool: return cut.mark.round < round_)   # those go on drying
	_wait(round_); _open = open; _settle(actors); _weigh(actors)

func _wait(round_: int) -> void: _round = round_; _all = false; _landed.clear()

## And everything that was left on them, once it is over.
func end_round(actors: Dictionary) -> void:
	if _all: return
	_all = true; _open = _ledger
	for id in actors: _wear(actors[id])
	_weigh(actors)

## The marks of rounds that nobody has seen here, when a battle is opened
## again. `blows`: the oldest first; `playing`: the round about to be played
## back, 0 for none; `open`: the wounds open when that one was over.
func remember(blows: Array, playing: int, actors: Dictionary, open = null) -> void:
	_marks.clear(); _landed.clear(); _cuts.clear(); _all = true; _open = _ledger
	for blow in blows: _leave(blow)
	if playing > 0: _wait(playing); _open = open
	_weigh(actors, true); _settle(actors)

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

func forget(id: String) -> void:
	_burns.erase(id); _marks.erase(id); _closing = _closing.filter(func(one) -> bool: return one.actor.id != id); _cuts = _cuts.filter(func(cut) -> bool: return cut.actor.id != id)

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
	var wet := {}
	for cut in _cuts: cut.clock += dt; wet[cut.actor.id] = cut.actor
	_cuts = _cuts.filter(func(cut) -> bool: return cut.clock < DRY[cut.mark.kind])
	for one in _closing: one.mark.left = move_toward(one.mark.left, one.to, dt / HEALS); wet[one.actor.id] = one.actor
	_closing = _closing.filter(func(one) -> bool: return one.mark.left > one.to)
	for id in wet: if not _burns.has(id) or _burns[id].clock >= DONE: _wear(wet[id])
	if busy or not wet.is_empty() or _drops.visible_instance_count > 0 or _flames.visible_instance_count > 0 or _smoke.visible_instance_count > 0: _draw()

func _show(burn: Dictionary) -> void:
	var body = burn.actor.body; var t: float = burn.clock
	_wear(burn.actor); body.setp("harm_spread", CREATURE.at(COURSE.spread, t)); body.setp("harm_heat", CREATURE.at(COURSE.skin, t)); body.setp("harm_char", CREATURE.at(COURSE.char, t)); body.setp("harm_beat", floorf(t * 12.0))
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
	_give(tongues, puffs, sparks, lights); _spill()

## What flies off a blade as it goes through, the way it went: blood from flesh
## and through cloth, chips from bone, sparks from metal. And the water that
## breaks on whom the sea strikes.
func _spill() -> void:
	var data := PackedFloat32Array(); data.resize(_drops.instance_count * 20); var n := 0; var eye := _cam.global_position; var out := _cam.global_basis.z
	for cut in _cuts:
		var body = cut.actor.body
		if cut.clock > 1.1 or cut.mark.kind == "sear" or not is_instance_valid(body) or not body.is_inside_tree() or not body.visible: continue
		var mark: Dictionary = cut.mark; var grown: float = cut.actor.height * 0.5; var base: Basis = (body.skel if body is CREATURE else body.card).global_basis.orthonormalized(); var way: Vector3 = base * mark.way; var off: Vector3 = base * mark.out; var sea: bool = KINDS.has(mark.kind); var across := off.cross(way)
		for i in DROPS:
			if n >= _drops.instance_count: break
			var one: float = i * 1.93 + mark.seed; var t: float = cut.clock - 0.02 - 0.09 * CREATURE.rnd(one * 1.3); if t <= 0.0 or not sea and CREATURE.rnd(one * 7.7) > 0.35 + mark.broad / mark.long * 9.0: continue
			var from: Vector3 = cut.actor.chest() + base * (mark.at - Vector3(cut.actor.middle().x, cut.actor.middle().y, cut.actor.middle().z)) * body.scale.x + way * mark.long * (CREATURE.rnd(one * 2.1) - 0.3) * body.scale.x
			if sea: from += (across * lerpf(-1.0, 1.0, CREATURE.rnd(one * 2.7)) * mark.long + off * minf(mark.long, mark.far * 0.4)) * body.scale.x
			var go: Vector3 = (way * lerpf(0.9, 2.6, CREATURE.rnd(one * 3.7)) + off * lerpf(0.3, 1.3, CREATURE.rnd(one * 4.3)) + Vector3.UP * lerpf(0.1, 1.5, CREATURE.rnd(one * 5.9))) * grown
			if sea: go = (off * lerpf(0.5, 1.8, CREATURE.rnd(one * 4.3)) + across * lerpf(-1.4, 1.4, CREATURE.rnd(one * 3.7)) + Vector3.UP * lerpf(0.2, 2.2, CREATURE.rnd(one * 5.9))) * grown
			var at := from + go * t + Vector3.DOWN * 4.9 * t * t; if at.y < 0.02: continue
			var speed := go + Vector3.DOWN * 9.8 * t; var size := lerpf(0.010, 0.026, pow(CREATURE.rnd(one * 6.1), 2.0)) * grown; var kind := 1.0
			if not sea:
				var pick := CREATURE.rnd(one * 4.7); kind = 2.0 if pick < mark.made.y else 3.0 if pick < mark.made.y + mark.made.w else 0.0
				if kind == 2.0: speed *= 1.7; size *= 0.45 * clampf(1.4 - t * 2.2, 0.0, 1.0)
				if size < 0.0008 * grown: continue
			var along := speed.normalized() * size * (1.2 + 0.55 * speed.length())
			_place(data, n, along, (eye - at).cross(along).normalized() * size, out, at); _more(data, n, Vector4.ZERO, Vector4(CREATURE.rnd(one * 8.9), kind, t, 0.0)); n += 1
	_drops.buffer = data; _drops.visible_instance_count = n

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
