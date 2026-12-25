extends Node
## The drawn grid's 3D view (docs/ui-mockups/art-angles-2026-12-21/
## grid-kit-2026-12-23/README.md): the board, the fighters, the chalk marks
## and the effects, in one small view of its own. The battle screen rebuilds
## its controls after every step, so the screen keeps this one node and the
## grid control of the moment (ink_battlefield.gd) shows its picture. Every
## frame it takes over what that control was given: who stands where, which
## squares are marked, which paths are shown. It never computes a rule.

const BOARD := preload("res://presentation/battle/ink_grid/ink_board.gd")
const CREATURE := preload("res://presentation/battle/ink_grid/kit/creature.gd")
const FX := preload("res://presentation/battle/ink_grid/kit/fx.gd")
const ACTOR := preload("res://presentation/battle/ink_grid/ink_actor.gd")
const ROUND := preload("res://presentation/battle/ink_grid/ink_round.gd")
const VIEW := preload("res://presentation/battle/ink_grid/ink_view.gd")
const FIREBALL := preload("res://presentation/battle/ink_grid/ink_fireball.gd")
const HARM := preload("res://presentation/battle/ink_grid/ink_harm.gd")
const SCARS := preload("res://presentation/battle/ink_grid/ink_scars.gd")
const SOUNDS := preload("res://presentation/battle/ink_grid/ink_sounds.gd")
## Colours of the marks on the floor.
const GOLD := Color("e8c069")
const TARGET := Color("fff07a")
const FOCUS := Color("a68b51")
## The picture has a dot for every dot of the screen. Where that leaves room it
## is drawn half as large again and shrunk, for clean pen lines; a picture that
## fills a dense screen has fine enough dots by itself and gets smoother edges
## instead. Nothing in between: shrinking by an odd amount blurs the lines.
## Above MOST dots (a whole 4K screen) it is drawn smaller than it is shown, to
## spare the graphics card.
const LARGER := 1.5
const MOST := 8.8e6
const BESIDE := 0.9   # somebody in the middle of a burst burns on the side it came from: as if the fire were that far beside it
## A blow carries round the body it strikes, this far at most (radians), to the
## side the board is seen from when a battle opens. Else whoever struck would
## stand before its mark.
const CARRIES := 1.25
const COLOUR_SECONDS := 0.45
## How strong the chalk cracks in the floor are drawn: close up, and in the
## overview, where they would else be as loud as the small figures.
const CRACKS := Vector2(0.62, 0.44)
## How much is left of a pillar's shaft while it covers somebody, how tall a
## pillar is, and how high up a fighter must be covered to count as hidden:
## one whose feet alone are behind the stone is seen well enough.
const THINNED := 0.22
const PILLAR := 1.25
const KNEE := 0.4
## A fighter that is still a picture leans back with the camera: this share of
## its angle (the kit's own lean at the kit's own angle).
const PICTURE_LEAN := 0.456
## The arenas that lie inside a building and get its walls.
const HALLS := ["pillar_hall", "doorway"]
## Those under the open sky, with what is left of theirs.
const RUINS := ["open_field", "swamp_crossing"]

var grid
var view: SubViewport
var camera: Camera3D
var world: Node3D
var board: Node3D
var fx: Node3D
var harm: Node3D
var scars: RefCounted
var sounds := SOUNDS.new(self)
var actors: Dictionary = {}
## The sizes the player chose in place of the game's own: kind -> size. The
## screen hands this over and saves it.
var sizes: Dictionary = {}
var eyes := VIEW.new()
var tint := 1.0
var tint_goal := 1.0
var _terrain: Array = []
var _marks_shown := ""
var _lines_shown := ""
var _lines: Array[Node3D] = []
var _rings_shown := ""
var _ghosts: Array[Node3D] = []
var _see: Dictionary = {}
var _cues: Array = []
var _movement: Dictionary = {}   # the round that is played back
var _struck: Array = []   # its blows that leave marks
var _next_cue := 0
var _clock := 0.0
var _clock_goal := -1.0
var _pending: Array = []
var _wet: Dictionary = {}
var _fires: Array[Node3D] = []
var _keep: Array = []   # the loaded models, so that an equal creature shares them

static func can_draw() -> bool: return DisplayServer.get_name() != "headless"

func _init() -> void:
	name = "InkStage"
	view = SubViewport.new(); view.own_world_3d = true; view.size = Vector2i(64, 64)
	view.msaa_3d = Viewport.MSAA_2X; view.anisotropic_filtering_level = Viewport.ANISOTROPY_16X
	view.positional_shadow_atlas_size = 2048; view.gui_disable_input = true; view.transparent_bg = true
	view.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(view)
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR; environment.background_color = Color("050506")
	environment.tonemap_mode = Environment.TONE_MAPPER_LINEAR; environment.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED
	var air := WorldEnvironment.new(); air.environment = environment; view.add_child(air)
	camera = Camera3D.new(); view.add_child(camera); camera.current = true
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-50, -38, 0); sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; sun.directional_shadow_max_distance = 40; sun.shadow_blur = 0.5
	view.add_child(sun)

func _exit_tree() -> void:
	# The kit remembers every picture it loaded; let them go with the battle.
	if is_queued_for_deletion() or (get_parent() != null and get_parent().is_queued_for_deletion()):
		CREATURE._tex.clear(); BOARD._tex.clear(); ACTOR.forget()

func picture() -> Texture2D: return view.get_texture()

# --- Setting up -------------------------------------------------------------------

func set_terrain(rows: Array, arena := "") -> void:
	var inside := arena in HALLS or arena in RUINS
	if rows == _terrain and board != null and inside == walled(): return
	_terrain = rows.duplicate(true)
	if world != null: world.queue_free()
	actors.clear(); _fires.clear(); _lines.clear(); _ghosts.clear(); _see.clear(); _pending.clear(); _wet.clear()
	_marks_shown = ""; _lines_shown = ""; _rings_shown = ""
	world = Node3D.new(); view.add_child(world)
	board = BOARD.new(rows); world.add_child(board)
	if inside: board.enclose(arena if arena in RUINS else "")
	fx = FX.new(camera); world.add_child(fx)
	harm = HARM.new(camera); world.add_child(harm)
	scars = SCARS.new(board)
	_paint()

func walled() -> bool: return board != null and board.walls != null

## Fits the picture to a part of the screen. `dots` is how many real dots one
## design pixel has.
func frame(from, rect: Rect2, dots: float) -> void:
	eyes = from
	eyes.aim(camera, rect)
	var size := Vector2i((rect.size * dots).round()).max(Vector2i(16, 16))
	if view.size != size: view.size = size
	var over := larger(size)
	if not is_equal_approx(view.scaling_3d_scale, over): view.scaling_3d_scale = over
	var edges := Viewport.MSAA_2X if over > 1.0 else Viewport.MSAA_4X
	if view.msaa_3d != edges: view.msaa_3d = edges

## How much larger than shown a picture of this size is drawn.
static func larger(size: Vector2i) -> float:
	var room := sqrt(MOST / float(size.x * size.y))
	return LARGER if room >= LARGER else minf(1.0, floorf(room / 0.05) * 0.05)

func set_colour(on: bool, at_once := false) -> void:
	tint_goal = 1.0 if on else 0.0
	if at_once: tint = tint_goal; _paint()

func _paint() -> void:
	if board != null: board.colour(tint)
	if fx != null: fx.colour(tint)
	if harm != null: harm.colour(tint)
	for fire in _fires: fire.colour(tint)
	for id in actors: actors[id].body.colour(tint)

func _actor(id: String, data: Dictionary):
	if not actors.has(id):
		var actor := ACTOR.new(id, str(data.get("definition", "")))
		if not actor.model.is_empty():
			var path := "%s%s/body.glb" % [CREATURE.DIR, actor.model]
			var scene := load(path)
			if not scene in _keep: _keep.append(scene)
		world.add_child(actor.body); actor.body.colour(tint)
		actor.ring = board.ring(team_colour(data))
		actor.aura = board.ring(GOLD, 1.2); actor.aura.get_child(0).visible = false
		actor.put(eyes.at(data.get("square", Vector2.ZERO)))
		# Sized while it was still a picture: its model is made as tall as that was.
		var former := str(data.get("definition", ""))
		if not actor.model.is_empty() and sizes.has(former):
			if not sizes.has(actor.kind): sizes[actor.kind] = float(actor.body.info.get("board", {}).get("as_picture", actor.own)) * float(sizes[former])
			sizes.erase(former)
		actor.resize(float(sizes.get(actor.kind, actor.own)))
		if is_equal_approx(actor.body.size, actor.own): sizes.erase(actor.kind)
		actors[id] = actor
	return actors[id]

## Everybody on the board, one of each kind: kind -> its actor.
func kinds() -> Dictionary:
	var found := {}
	if grid == null or board == null: return found
	for id in grid.creatures:
		var actor = _actor(str(id), grid.creatures[id])
		if not found.has(actor.kind): found[actor.kind] = actor
	return found

func resize(kind: String, size: float) -> void:
	for id in actors:
		var actor = actors[id]
		if actor.kind != kind: continue
		if is_equal_approx(size, actor.own): sizes.erase(kind)
		else: sizes[kind] = size
		actor.resize(size)

## How much larger than the game's own size anybody stands; the picture needs
## that much more room above and beside the board.
func grown() -> float:
	return kinds().values().reduce(func(most: float, actor) -> float: return maxf(most, actor.grown()), 1.0)

func team_colour(data: Dictionary) -> Color:
	return grid.TEAM_COLORS.get(str(data.get("team", "")), Color.GRAY) if grid != null else Color.GRAY

# --- A played-back round ------------------------------------------------------------

## Reads one round's record and sets everybody back to its start. Returns the
## seconds the clock must run before movement starts.
func begin_round(movement: Dictionary, seconds: float, place: Callable) -> Dictionary:
	var plan := ROUND.plan(movement, seconds, func(id: String, move: String) -> float: return actors[id].body.hit_time(move) if actors.has(id) else 0.6, place)
	_movement = movement; _cues = plan.cues; _next_cue = 0; _pending.clear(); _wet.clear()
	_clock = -float(plan.lead); _clock_goal = _clock
	for effect in fx.live: effect.n.queue_free()
	fx.live.clear()
	for fire in _fires: fire.queue_free()
	_fires.clear(); board.setp("room", 1.0); board.setp("fire", Vector4.ZERO)
	for id in actors: actors[id].revive()
	_struck = _blows(movement); harm.begin_round(int(movement.get("round", 0)), _struck, actors, movement.get("wounds")); scars.begin_round(int(movement.get("round", 0)))
	return plan

## The playback's clock, in seconds from the start of movement.
func show_round(clock: float) -> void: _clock_goal = clock

func end_round() -> void:
	_cues = []; _next_cue = 0; _clock_goal = -1.0; _pending.clear()
	if harm != null: harm.end_round(actors); scars.end_round()

func playing() -> bool: return not _cues.is_empty() or grid != null and grid.in_round

func _perform(cue: Dictionary) -> void:
	var actor = actors.get(str(cue.id))
	if actor == null: return
	if not cue.do in ["hit", "hurt"]: sounds.cue(cue, actor)
	var floor_of := func(square: Vector2) -> Vector3: return eyes.at(square)
	match str(cue.do):
		"act":
			var target = actors.get(str(cue.target))
			var goal: Vector3 = floor_of.call(cue.square)
			actor.start(str(cue.move), float(cue.rate), {"lands": float(cue.lands), "follow": float(cue.follow), "effect": cue.effect,
				"target": func(): return target.chest() if target != null else goal + Vector3.UP * 0.4})
		"missiles":
			var to: Vector3 = actors[cue.target].chest() if actors.has(cue.target) else floor_of.call(cue.square) + Vector3.UP * 0.9
			fx.missiles(actor.hand(), to)
		"kindle":
			var burning: Array = cue.squares.filter(func(s): return board.kind(int(s.x), int(s.y)) in ["floor", "swamp"]).map(func(s): return floor_of.call(s))
			var fire := FIREBALL.new(camera, hash([cue.square, cue.id, cue.flight]), burning)
			world.add_child(fire); fire.colour(tint); _fires.append(fire)
			fire.turn = _turn_of(_movement, str(cue.id))
			fire.begin(floor_of.call(cue.square), actor.hand, float(cue.before) - (_clock - float(cue.at)), float(cue.flight))
			fire.shades = _shades
			fire.hits = cue.hits; fire.by = str(cue.id)
		"slash":
			var struck = actors.get(str(cue.target))
			fx.slash(struck.chest() if struck != null else floor_of.call(cue.square) + Vector3.UP, 1.3)
		"tide":
			var wet: Array = cue.squares.map(func(s): return floor_of.call(s))
			fx.splash(floor_of.call(cue.square), 2.2)
			for at in wet: fx.splash(at, 0.85, FX.WATER, at.distance_to(floor_of.call(cue.square)) * 0.07)
		"hit":
			var from = actors.get(str(cue.from))
			var at: Vector3 = actor.chest()
			if from != null: at += (from.chest() - at).limit_length(0.3)
			var brine: bool = cue.effect in ["beam", "beam_splash", "water_hit", "tide", "hit_splash"]
			fx.hit(at, float(cue.strong), FX.WATER if brine and cue.effect != "hit_splash" else FX.STEEL)
			if cue.effect in ["beam_splash", "hit_splash", "tide"]: fx.splash(actor.place, 1.0)
			for blow in _struck: if blow.kind != "fire" and blow.by == str(cue.from) and blow.ability == str(cue.ability) and blow.actor == actor: harm.land(blow)
			sounds.cue(cue, actor)   # what a blade goes through is known once it has left its mark
		"guard":
			var foe = actors.get(str(cue.against))
			if not actor.busy() and actor.body.has_move("guard"):
				actor.start("guard", 1.0, {"stop": 1.1, "blend": 0.12, "target": func(): return foe.chest() if foe != null else null})
			_pending.append({"at": float(cue.at) + 0.30, "do": "ward", "id": cue.id, "defense": cue.defense})
		"ward":
			if cue.defense == "slip_the_current": fx.splash(actor.place, 1.0)
			else: fx.pulse(actor.place, FX.STEEL, 1.9)
		"hurt":
			# A blow struck at the same moment is still finished first.
			if actor.busy() and cue.get("waited") != true: _pending.append({"at": _clock + (actor.act.lands + actor.act.follow - actor.act.x) / actor.act.rate, "do": "hurt", "id": cue.id, "waited": true})
			elif not actor.dead: actor.start("hurt", 1.15, {"blend": 0.06}); sounds.cue(cue, actor)
		"death": actor.start("death", 1.5, {"blend": 0.08})

# --- Every frame ----------------------------------------------------------------------

func _process(delta: float) -> void:
	var shown: bool = is_instance_valid(grid) and grid.is_visible_in_tree() and board != null
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS if shown and can_draw() else SubViewport.UPDATE_DISABLED
	if not shown: return
	var dt := minf(delta, 0.25)
	if grid.in_round:
		dt = clampf(_clock_goal - _clock, 0.0, 1.0)
		sounds.pace = grid.pace if grid.pace > 0.0 else 1.0; sounds.turn(dt / sounds.pace)
		_clock = _clock_goal
		while _next_cue < _cues.size() and _cues[_next_cue].at <= _clock:
			_perform(_cues[_next_cue]); _next_cue += 1
		var due := _pending.filter(func(cue): return cue.at <= _clock)
		_pending = _pending.filter(func(cue): return cue.at > _clock)
		for cue in due: _perform(cue)
	if not is_equal_approx(tint, tint_goal): tint = move_toward(tint, tint_goal, delta / COLOUR_SECONDS); _paint()
	_move(dt)
	_mark()
	fx.tick(dt); board.tick(dt)
	_burn(dt); harm.tick(dt); scars.tick(dt); sounds.tick(delta)
	board.seen_from(eyes.front)
	board.setp("line", lerpf(CRACKS.x, CRACKS.y, ACTOR.smallness(eyes.scale_at(eyes.focus) * 2.0)))
	_thin_out(delta)
	if walled(): board.walls.seen_from(eyes, delta)

func _move(dt: float) -> void:
	for id in grid.creatures: _actor(str(id), grid.creatures[id])
	for id in actors.keys():
		if grid.creatures.has(id): continue
		var gone = actors[id]; gone.body.queue_free(); _drop(gone.ring); _drop(gone.aura); harm.forget(id); actors.erase(id)
	var pulse := 0.75 + 0.25 * sin(Time.get_ticks_msec() / 1000.0 * TAU / 1.2)
	for id in actors:
		var actor = actors[id]
		var data: Dictionary = grid.creatures[id]
		var standing: bool = not data.get("defeated", false)
		if standing and actor.dead and not grid.in_round: actor.revive()
		var fading: float = clampf((actor.dead_for - actor.body.length("death")) / 0.9, 0.0, 1.0) if actor.dead else 0.0
		actor.body.visible = standing or (actor.dead and fading < 1.0)
		if actor.dead: actor.body.setp("fade", fading)
		actor.ring.visible = standing and not actor.dead
		var here: Vector3 = eyes.at(data.get("square", Vector2.ZERO))
		actor.turn = eyes.turn
		actor.seen(eyes.scale_at(here) * actor.height, tint)
		if actor.model.is_empty(): actor.body.tilt = deg_to_rad(eyes.angle) * PICTURE_LEAN
		actor.tick(dt, here if not actor.dead or standing else actor.place, data.get("running", false), _look_at(str(id), data))
		var tone := Color.TRANSPARENT
		if grid.clickable_creatures.get(id, false): tone = Color(TARGET, pulse)
		elif data.get("focused", false): tone = Color(FOCUS, 0.9)
		elif data.get("viewer", false): tone = Color(GOLD, 0.8)
		actor.aura.visible = actor.ring.visible and tone.a > 0.0
		if actor.aura.visible: (actor.aura.get_child(1) as MeshInstance3D).material_override.set_shader_parameter("tone", tone)
		var square := Vector2i(Vector2(data.get("square", Vector2.ZERO)).round())
		if actor.body.visible and grid.in_round and board.kind(square.x, square.y) == "swamp" and _wet.get(id) != square and actor.speed > 0.05:
			_wet[id] = square; fx.splash(eyes.at(Vector2(square)), 0.9); sounds.splash(actor)

## Whom somebody looks at while standing: the one it was told to, or the
## nearest foe.
func _look_at(id: String, data: Dictionary):
	var told := str(data.get("facing", ""))
	if actors.has(told) and not grid.creatures[told].get("defeated", false): return actors[told].place
	if data.get("facing_square") is Vector2: return eyes.at(data.facing_square)
	var best = null
	for other in actors:
		var them: Dictionary = grid.creatures[other]
		if other == id or them.get("team") == data.get("team") or them.get("defeated", false): continue
		if best == null or actors[other].place.distance_squared_to(actors[id].place) < best.distance_squared_to(actors[id].place): best = actors[other].place
	return best

## The attacks of a round that burst in fire.
static func _fires_of(movement: Dictionary) -> Array:
	return movement.get("attacks", []).filter(func(attack) -> bool: return ROUND.ABILITIES.get(str(attack.ability_id), ROUND.DEFAULT)[1] == "fireball" and attack.get("square") is Dictionary)

func _burst(attack: Dictionary) -> Vector3: return eyes.at(ROUND.square(attack.square)) + Vector3.UP * FIREBALL.HIGH

## Where somebody stood at a moment of a round's movement (0..1).
func _stood(id: String, movement: Dictionary, when := 1.0) -> Vector3:
	var path = movement.get("paths", {}).get(id)
	if not path is Array or path.is_empty(): return eyes.at(ROUND.square(movement.get("start", {}).get(id)))
	return eyes.at(ROUND.place(path, when))

static func _turn_of(movement: Dictionary, by: String) -> float: return float(absi(hash([int(movement.get("round", 0)), by])) % 360) * PI / 180.0

## What the fires of a round leave on the room: [{round, by, at, turn, shades}].
## The pillars and whoever stood round a burst kept its soot off what lies
## behind them; the nearest count.
func _scars_of(movement: Dictionary) -> Array:
	var found: Array = []
	for attack in _fires_of(movement):
		var burst := _burst(attack); var shades: Array = []
		for square in board.props: var at: Vector3 = board.at(square.x, square.y); shades.append(Vector4(at.x, at.z, 0.42, PILLAR))
		for id in movement.get("start", {}):
			if not grid.creatures.has(id) or int(movement.get("health_before", {}).get(id, 1)) <= 0: continue
			var actor = _actor(id, grid.creatures[id]); var at: Vector3 = _stood(id, movement); shades.append(Vector4(at.x, at.z, actor.height * 0.25, actor.height * 0.92))
		var off := func(shade: Vector4) -> float: return Vector2(shade.x - burst.x, shade.y - burst.z).length()
		shades = shades.filter(func(shade: Vector4) -> bool: return off.call(shade) > 0.5 and off.call(shade) < SCARS.REACH)
		shades.sort_custom(func(a: Vector4, b: Vector4) -> bool: return off.call(a) < off.call(b))
		found.append({"round": int(movement.get("round", 0)), "by": str(attack.attacker), "at": burst, "turn": _turn_of(movement, str(attack.attacker)), "shades": shades.slice(0, SCARS.SHADES)})
	return found

## The blows of a round that leave marks, in the order they land: [{kind, by,
## ability, actor, round, way, cost, wounds, open}] (ink_harm.gd). `way` points to where the
## blow came from, on the body as it stands now. It follows from the record
## alone, not from how somebody happened to move just then, so that a battle
## that is opened again has its marks in the same places.
func _blows(movement: Dictionary) -> Array:
	var start: Dictionary = movement.get("start", {}); var blows: Array = []; var attacks: Array = movement.get("attacks", []).duplicate()
	var order := {}
	for i in attacks.size(): order[attacks[i]] = [ROUND.landing(attacks[i], 1.0), i]
	attacks.sort_custom(func(a, b) -> bool: return order[a] < order[b])
	for attack in attacks:
		var kind := ROUND.leaves(str(attack.ability_id))
		if kind.is_empty() or kind == "fire" and not attack.get("square") is Dictionary: continue
		var by := str(attack.attacker); var when := ROUND.landing(attack, 1.0); var stood := func(id: String) -> Vector3: return _stood(id, movement, when)
		var hits: Array = movement.get("hits", []).filter(func(hit) -> bool: return str(hit.attacker) == by and str(hit.ability_id) == str(attack.ability_id))
		var taken := ROUND.taken_by(hits)
		for id in taken:
			if taken[id] <= 0 or not grid.creatures.has(id) or not start.has(id): continue
			# It looked at what it attacked, or else at the nearest foe.
			var here: Vector3 = stood.call(id); var seen = null
			for own in movement.get("attacks", []):
				if str(own.attacker) != id: continue
				if start.has(str(own.get("target", ""))): seen = stood.call(str(own.target))
				elif own.get("square") is Dictionary: seen = eyes.at(ROUND.square(own.square))
			if seen == null:
				for other in start:
					if not grid.creatures.has(other) or grid.creatures[other].get("team") == grid.creatures[id].get("team") or int(movement.get("health_before", {}).get(other, 1)) <= 0: continue
					var there: Vector3 = stood.call(other)
					if seen == null or there.distance_squared_to(here) < seen.distance_squared_to(here): seen = there
			var actor = _actor(id, grid.creatures[id]); var chest: Vector3 = here + actor.chest() - actor.place
			var way: Vector3 = stood.call(by) - here
			if kind != "fire": way = way.rotated(Vector3.UP, clampf(way.signed_angle_to(Vector3.BACK, Vector3.UP), -CARRIES, CARRIES))
			if kind == "fire": var burst := _burst(attack); way = burst + (stood.call(by) + Vector3.UP - burst).limit_length(BESIDE) - chest
			var flat := Vector3(way.x, 0.0, way.z)
			var looks: Vector3 = actor.body.global_basis * actor.body.forward; looks.y = 0.0
			var turned: float = (seen - here).signed_angle_to(flat, Vector3.UP) if seen != null and seen.distance_to(here) > 0.01 and flat.length() > 0.01 else 0.0
			# The authority records the wound under the ID of the hit that made it.
			var wounds := {}
			for hit in hits: if str(hit.target) == id and int(hit.get("final", 0)) > 0 and not str(hit.get("source_id", "")).is_empty(): wounds[str(hit.source_id)] = maxi(1, int(hit.get("removed", 0)))
			blows.append({"wounds": wounds, "open": movement.get("wounds"), "kind": kind, "actor": actor, "by": by, "ability": str(attack.ability_id), "round": int(movement.get("round", 0)), "way": looks.normalized().rotated(Vector3.UP, turned) * maxf(flat.length(), 0.1) + Vector3.UP * way.y, "cost": taken[id] / maxf(1.0, float(grid.creatures[id].get("max_hp", 20)))})
	return blows

## What earlier rounds left on everybody and on the room, from the authority's record of them:
## for a battle that is opened again. `playing`: the round about to be played.
func remember(rounds: Array, playing := 0) -> void:
	if harm == null or eyes == null: return
	var blows: Array = []; var left: Array = []
	for movement in rounds: blows.append_array(_blows(movement)); left.append_array(_scars_of(movement))
	var played: Array = rounds.filter(func(movement) -> bool: return int(movement.get("round", 0)) == playing)
	if not blows.is_empty(): harm.remember(blows, playing, actors, played[0].get("wounds") if not played.is_empty() else null)
	if not left.is_empty(): scars.remember(left, playing)

## The wounds that are open now: the hit's ID -> cards lost to it. The marks of
## one that heals close with it.
func heal(open: Dictionary) -> void: if harm != null: harm.heal(open, actors)

## The fires still burning. A burst shakes the picture, never the marks and
## names laid over it.
func _burn(dt: float) -> void:
	var shaken := Vector2.ZERO
	for fire in _fires.duplicate():
		var before: float = fire.clock
		fire.tick(dt); shaken += fire.shake
		# A blow that was kept off entirely burns nobody.
		if before < 0.0 and fire.clock >= 0.0:
			sounds.burst(fire)
			for blow in _struck: if blow.kind == "fire" and blow.by == fire.by: harm.land(blow)
			for scar in _scars_of(_movement): if scar.by == fire.by: scars.strike(scar)
		for id in fire.hits:
			if not actors.has(id): continue
			if not actors[id].dead: actors[id].body.setp("fade", fire.charred())
		board.setp("room", fire.room); board.setp("fire", fire.light); board.setp("fire_reach", fire.reach)
		if fire.over(): _fires.erase(fire); fire.queue_free(); board.setp("room", 1.0); board.setp("fire", Vector4.ZERO)
	camera.h_offset = shaken.x; camera.v_offset = shaken.y

## Whoever and whatever throws a shadow in a fire's light: middle (x, z), half
## its width, its height, the nearest first.
func _shades(light: Vector3) -> Array:
	var found: Array = []
	for id in actors:
		var actor = actors[id]
		if actor.body.visible: found.append(Vector4(actor.place.x, actor.place.z, 0.34 * actor.breadth(), actor.height * 0.92))
	for square in board.props:
		if board.kind(square.x, square.y) != "wall": var at: Vector3 = eyes.at(Vector2(square)); found.append(Vector4(at.x, at.z, 0.30, 2.2))
	found.sort_custom(func(a: Vector4, b: Vector4) -> bool: return Vector2(a.x - light.x, a.y - light.z).length_squared() < Vector2(b.x - light.x, b.y - light.z).length_squared())
	return found.slice(0, 24)

# --- Chalk --------------------------------------------------------------------------------

func _mark() -> void:
	var shown := str([grid.areas, grid.highlights, grid.chosen, grid.pointed])
	if shown != _marks_shown:
		_marks_shown = shown
		var tones := {}
		for area in grid.areas:
			for square in area.squares: tones[square] = Color(area.color, clampf(area.color.a * 2.2, 0.0, 0.85))
		for square in grid.highlights: tones[square] = (tones[square] as Color).lerp(Color(GOLD, 0.7), 0.6) if tones.has(square) else Color(GOLD, 0.62)
		for square in grid.chosen: tones[square] = Color(grid.chosen[square], 0.75)
		if grid.pointed.x >= 0: tones[grid.pointed] = Color("fff3d0")
		board.clear_marks()
		var by_tone := {}
		for square in tones:
			if not by_tone.has(tones[square]): by_tone[tones[square]] = []
			by_tone[tones[square]].append(square)
		for tone in by_tone: board.mark(by_tone[tone], tone)
	var lines := str(grid.paths)
	if lines != _lines_shown:
		_lines_shown = lines
		for line in _lines: _drop(line)
		_lines.clear()
		for path in grid.paths:
			if path.points.size() > 1: _lines.append(board.path(path.points, path.color, path.get("dashed", false)))
	var rings := str(grid.ghosts)
	if rings != _rings_shown:
		_rings_shown = rings
		for ghost in _ghosts: _drop(ghost)
		_ghosts.clear()
		for id in grid.ghosts:
			var ghost: Node3D = board.ring(Color(team_colour(grid.creatures.get(id, {})), 0.6), 0.86)
			ghost.position = eyes.at(grid.ghosts[id]); _ghosts.append(ghost)

## Removes chalk, and its material from the board's list.
func _drop(node: Node3D) -> void:
	for part in node.find_children("*", "MeshInstance3D", true, false): board.mats.erase(part.material_override)
	node.queue_free()

## Which of these places is seen closest beside this one.
func _beside(place: Vector3, places: Array[Vector3]) -> Vector3:
	var seen_at := func(at: Vector3) -> float: var from := camera.global_transform.affine_inverse() * at; return from.x / maxf(0.1, -from.z)
	var here: float = seen_at.call(place); var best := places[0]
	for other in places:
		if absf(seen_at.call(other) - here) < absf(seen_at.call(best) - here): best = other
	return best

## A pillar or a wall's block turns see-through while it covers somebody, as
## seen from where the camera is, or a square that is pointed at or planned.
## How much follows from how far it covers them, so that nothing jumps while
## the camera moves.
func _thin_out(delta: float) -> void:
	var hidden: Array[Vector3] = []
	for id in actors:
		if actors[id].body.visible: hidden.append(actors[id].place + Vector3.UP * KNEE)
	for id in grid.ghosts: hidden.append(eyes.at(grid.ghosts[id]) + Vector3.UP * KNEE)
	for square in grid.chosen: hidden.append(eyes.at(Vector2(square)))
	if grid.pointed.x >= 0: hidden.append(eyes.at(Vector2(grid.pointed)))
	var thin: Array = []
	for square in board.props:
		var covers := 0.0
		for place in hidden: covers = maxf(covers, eyes.covered(place, board.at(square.x, square.y), PILLAR))
		var goal := lerpf(1.0, THINNED, covers)
		var now := move_toward(float(_see.get(square, 1.0)), goal, delta * 2.5)
		if now >= 0.999 and not _see.has(square): continue
		_see[square] = now
		thin.append([eyes.nearness(board.at(square.x, square.y)), square])
	thin.sort_custom(func(a, b): return a[0] < b[0])
	var hot: Array[Vector3] = harm.places()
	for fire in _fires: hot.append(Vector3(fire.light.x, fire.light.y, fire.light.z) if fire.clock < 0.0 else fire.heart)
	for i in thin.size():
		var square: Vector2i = thin[i][1]
		board.see_through(square, _see[square], i, not hot.is_empty() and thin[i][0] > eyes.nearness(_beside(board.at(square.x, square.y), hot)))
		if _see[square] >= 0.999: _see.erase(square)
