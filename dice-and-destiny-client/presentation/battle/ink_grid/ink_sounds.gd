extends RefCounted
## What one hears of the fighters on the drawn grid: the same cues that move
## them (ink_round.gd) also sound, each at the moment its blow is seen, however
## fast the round is played. What a name sounds like is in
## presentation/sound (docs/game-design/sound.md). Every figure has sounds of its
## own, "<model>_attack", "_hurt", "_step" …; one without them uses "someone_…".

const SOUND := preload("res://presentation/sound/sound.gd")
const ROUND := preload("res://presentation/battle/ink_grid/ink_round.gd")
## What an effect sounds like where it strikes. "cut" follows what the blow
## went through (MADE); what is missing here has its sound elsewhere.
const STRIKES := {"slash": ["cut"], "beam": ["sear"], "beam_splash": ["sear", "water_hit"], "hit_splash": ["toll", "crush"], "water_hit": ["crush", "water_hit"], "tide": [], "hit": ["crush"], "missiles": ["missile_hit"], "fireball": ["fire_burst"]}
## The ones an ability has instead, by the mark it leaves.
const LEFT := {"coil": ["coil", "water_hit"]}
## What a body is made of (ink_actor.gd), in the order of the numbers.
const MADE := ["cut_flesh", "cut_metal", "cut_cloth", "cut_bone"]
## When feet come down, as shares of a stride, if the model does not say
## ("feet" in its info.json).
const FEET := [0.0, 0.5]
## A clock that runs on by more than this in one frame was moved by hand.
const LEAP := 0.4
## Seconds between two breaths of somebody who only stands there.
const BREATHS := Vector2(6.0, 13.0)

var stage
## How much faster than life the round is played.
var pace := 1.0
var _phase: Dictionary = {}    # id -> [gait, where in its stride]
var _far: Dictionary = {}      # id -> how far one without a stride has come
var _breath := 5.0
var _burnt: Array = []         # who burned a moment ago
var _healed: Array = []        # whose mark was closing a moment ago
var _leapt := false

func _init(value) -> void: stage = value

# --- What an ability sounds like ------------------------------------------------------

## The sounds of a blow that got through, for a grid without figures too.
static func struck(ability: String, made := Vector4(1, 0, 0, 0)) -> Array:
	var sounds: Array = LEFT.get(ROUND.leaves(ability), STRIKES.get(ROUND.ABILITIES.get(ability, ROUND.DEFAULT)[1], ["crush"]))
	return sounds.map(func(name: String) -> String: return through(made) if name == "cut" else name)

## What a blade went through for the most part.
static func through(made: Vector4) -> String:
	var most := 0
	for i in 4: if made[i] > made[most]: most = i
	return MADE[most]

## The sound a figure has for something, or the one that anybody has.
static func voice(model: String, what: String) -> String:
	if what == "cast" and not SOUND.known(model + "_cast"): what = "attack"
	return model + "_" + what if not model.is_empty() and SOUND.known(model + "_" + what) else "someone_" + what

# --- What is told -----------------------------------------------------------------------

func _at(place: Vector3) -> Vector2: return stage.grid.get_global_transform_with_canvas() * stage.eyes.project(place)

func _hear(name: String, place: Vector3, options := {}) -> void: options["at"] = _at(place); SOUND.hear(name, options)

func _say(actor, what: String, options := {}) -> void: _hear(voice(actor.model, what), actor.chest(), options)

## A cue that is performed just now (ink_stage.gd _perform). It may come a
## little late, a frame at the most.
func cue(what: Dictionary, actor) -> void:
	if _leapt: return
	var late: float = stage._clock - float(what.at)
	match str(what.do):
		"act":
			var left: float = (float(what.lands) / float(what.rate) - late) / pace
			_say(actor, "cast" if what.move == "cast" else "attack", {"lands": left})
			if what.effect == "tide": _hear("tide", stage.eyes.at(what.square), {"lands": left})
		"kindle":
			var left: float = (float(what.before) - late) / pace; var flies: float = float(what.flight) / pace
			_hear("fire_kindle", actor.chest(), {"lands": left - flies}); _hear("fire_fly", stage.eyes.at(what.square), {"lands": left})
		"missiles":
			var to: Vector3 = stage.actors[what.target].chest() if stage.actors.has(what.target) else stage.eyes.at(what.square)
			var flight: float = clampf(actor.hand().distance_to(to) * ROUND.FLIGHT.missiles[0], ROUND.FLIGHT.missiles[1], ROUND.FLIGHT.missiles[2])
			for i in 3:
				_hear("missile_fly", actor.hand(), {"after": i * 0.09 / pace})
				if what.hit: _hear("missile_hit", to, {"after": (i * 0.09 + flight * 0.97) / pace, "db": -3.0})
		"slash": _hear("slash", stage.eyes.at(what.square), {"lands": (0.10 - late) / pace})
		"hit":
			# Whoever kept a blow off with a defense has been heard doing it.
			if _taken(what) <= 0:
				if str(what.get("defense", "")).is_empty(): _hear("ward", actor.chest())
			else:
				var made := Vector4(1, 0, 0, 0); var left := ROUND.leaves(str(what.ability))
				for mark in stage.harm.marks_of(actor.id, left):
					if mark.has("made") and mark.round == int(stage._movement.get("round", 0)): made = mark.made
				for name in struck(str(what.ability), made): _hear(name, actor.chest())
				if left == "blade" and through(made) == "cut_flesh":
					for i in 3: _hear("drip", actor.place, {"after": (0.7 + i * 0.55) / pace})
				if left in ["sear", "tide", "coil"]: _hear("salt", actor.chest(), {"after": 1.3 / pace})
		"guard": _say(actor, "guard")
		"ward": _hear("slip" if what.defense == "slip_the_current" else "ward", actor.chest())
		"hurt": _say(actor, "hurt")
		"death": _say(actor, "death")

## How much of a blow got through.
func _taken(what: Dictionary) -> int:
	var sum := 0
	for hit in stage._movement.get("hits", []):
		if str(hit.attacker) == str(what.from) and str(hit.ability_id) == str(what.ability) and str(hit.target) == str(what.id): sum += int(hit.get("final", 0))
	return sum

func burst(fire) -> void: if not _leapt: _hear("fire_burst", fire.heart)

func splash(actor) -> void: _hear("splash", actor.place)

# --- Every frame ------------------------------------------------------------------------

## Before the cues of a frame: how far its clock went.
func turn(dt: float) -> void: _leapt = dt > LEAP

func tick(delta: float) -> void:
	for id in stage.actors: _steps(id, stage.actors[id], delta)
	var burning: Array = []
	for id in stage.harm._burns:
		var burn: Dictionary = stage.harm._burns[id]
		if burn.clock >= stage.HARM.DONE or not is_instance_valid(burn.actor.body): continue
		burning.append(id); SOUND.keep("burn:" + str(id), "fire_burn", clampf(1.15 - burn.clock / stage.HARM.DONE, 0.0, 1.0), _at(burn.actor.chest()))
	for id in _burnt:
		if not id in burning and stage.actors.has(id): _hear("quench", stage.actors[id].chest())
	_burnt = burning
	for fire in stage._fires:
		if fire.clock > 0.2: SOUND.keep("fire:" + str(fire.get_instance_id()), "fire_burn", clampf(1.0 - fire.clock / 3.0, 0.0, 1.0), _at(fire.heart))
	var closing: Array = stage.harm._closing.map(func(one) -> String: return one.actor.id)
	for id in closing:
		if not id in _healed and stage.actors.has(id): _hear("mend", stage.actors[id].chest())
	_healed = closing
	_breathe(delta)

## A foot that comes down between two frames.
func _steps(id: String, actor, delta: float) -> void:
	var gait: String = actor._gait
	if not gait in ["walk", "run"] or not actor.act.is_empty() or actor.dead or not actor.body.visible: _phase.erase(id); return
	if actor.model.is_empty():
		_far[id] = float(_far.get(id, 0.0)) + actor.speed * delta * pace
		if _far[id] >= 0.5: _far[id] = 0.0; _tread(actor, gait)
		return
	var now: float = actor.body.ap.current_animation_position / maxf(0.01, actor.body.length(gait)); var before: Array = _phase.get(id, ["", 0.0])
	_phase[id] = [gait, now]
	if before[0] != gait: return
	for foot in actor.body.info.get("feet", {}).get(gait, FEET):
		if (before[1] < foot and foot <= now) if before[1] <= now else (foot > before[1] or foot <= now): _tread(actor, gait)

func _tread(actor, gait: String) -> void:
	var square := Vector2i(Vector2(stage.grid.creatures.get(actor.id, {}).get("square", Vector2.ZERO)).round())
	if stage.board.kind(square.x, square.y) == "swamp": _hear("water_step", actor.place)
	_say(actor, "step", {"db": 2.5 if gait == "run" else 0.0, "pitch": 1.06 if gait == "run" else 1.0})

## Whoever stands there breathes, now one and now another, while nothing happens.
func _breathe(delta: float) -> void:
	if stage.playing(): _breath = maxf(_breath, 3.0); return
	_breath -= delta
	if _breath > 0.0: return
	_breath = randf_range(BREATHS.x, BREATHS.y)
	var there: Array = stage.actors.values().filter(func(actor) -> bool: return not actor.dead and actor.body.visible and SOUND.known(actor.model + "_idle"))
	if not there.is_empty(): _say(there.pick_random(), "idle")
