extends RefCounted
## What the figures do in one played-back round, worked out from the
## authority's record of it: who starts which move when, which drawn effect
## belongs to it, and who is hurt, guards or falls. Every blow lands at the
## moment the playback shows its number (direct at the start of movement, a
## charge at contact, an area attack when movement ends), so the attacker
## starts early by its hit time; `lead` is the run-up the clock needs for
## blows that land at once. No rule is decided here.

const FX := preload("res://presentation/battle/ink_grid/kit/fx.gd")
## Ability -> the attacker's move, the effect, and what it leaves if that is not
## what the effect usually does (LEAVES).
const ABILITIES := {
	"adventurer_strike": ["attack", "slash"], "guarded_strike": ["attack", "slash"], "measured_strike": ["attack", "slash"],
	"decisive_blow": ["attack", "slash"], "charge": ["attack", "slash"],
	"magic_missile": ["cast", "missiles"], "fireball": ["cast", "fireball"],
	"brine_lash": ["attack", "beam"], "brine_slap": ["attack", "beam_splash"],
	"sunken_toll": ["attack", "hit_splash"], "coiling_snare": ["attack", "water_hit", "coil"],
	"tide_crown": ["attack", "tide"], "crown_strike": ["attack", "water_hit"],
}
const DEFAULT := ["attack", "hit"]
## Which effects leave marks on whom they strike, and of what kind (ink_harm.gd).
const LEAVES := {"fireball": "fire", "slash": "blade", "beam": "sear", "beam_splash": "sear", "hit_splash": "crush", "water_hit": "crush", "tide": "tide"}
## Seconds of flight per square, the least and the most (kit fx.gd).
const FLIGHT := {"missiles": [0.085, 0.22, 0.60], "fireball": [0.085, 0.40, 0.62]}
## How long after a blow the move must still be seen before its creature may
## walk on or reel (the Brine Mask's beam stands a while).
const FOLLOW := {"beam": 0.55, "beam_splash": 0.45}
const GUARD_BEFORE := 0.40
const SETTLE := 0.20

## What an ability leaves on whom it strikes, "" for nothing.
static func leaves(ability: String) -> String:
	var known: Array = ABILITIES.get(ability, DEFAULT)
	return str(known[2]) if known.size() > 2 else str(LEAVES.get(known[1], ""))

static func fraction(value) -> float:
	if value is Dictionary and float(value.get("den", 1)) != 0: return float(value.get("num", 0)) / float(value.get("den", 1))
	return 0.0

static func square(value) -> Vector2:
	return Vector2(float(value.get("x", 0)), float(value.get("y", 0))) if value is Dictionary else Vector2.ZERO

## Where a path is at a moment of the movement (0..1).
static func place(path: Array, when: float) -> Vector2:
	var at := square(path[0].square)
	for i in range(1, path.size()):
		var from := fraction(path[i - 1].t); var to := fraction(path[i].t)
		if when >= to: at = square(path[i].square); continue
		if when > from: return square(path[i - 1].square).lerp(square(path[i].square), clampf((when - from) / maxf(0.001, to - from), 0.0, 1.0))
		break
	return at

## When an attack lands, in seconds of the playback (0: movement starts).
static func landing(attack: Dictionary, seconds: float) -> float:
	match str(attack.get("delivery", "")):
		"area": return seconds
		"charge": return fraction(attack.contact_at) * seconds if attack.get("contact_at") is Dictionary else seconds
	return 0.0

## Who is struck -> how much of it gets through.
static func taken_by(hits: Array) -> Dictionary:
	var taken := {}
	for hit in hits: taken[str(hit.target)] = int(taken.get(str(hit.target), 0)) + int(hit.get("final", 0))
	return taken

## `hit_time.call(id, move)` is a creature's seconds until that move lands and
## `place.call(id, t)` its square at the moment t (0..1) of the movement.
## Returns {lead, tail, cues: [{at, do, …}]}, with every time counted from the
## start of movement; cues before it have negative times.
static func plan(movement: Dictionary, seconds: float, hit_time: Callable, place: Callable) -> Dictionary:
	var cues: Array = []
	var where := func(id: String, when: float) -> Vector2: return place.call(id, clampf(when / seconds, 0.0, 1.0))
	var falls := false
	for attack in movement.get("attacks", []):
		var attacker := str(attack.attacker)
		var ability := str(attack.ability_id)
		var move := str(ABILITIES.get(ability, DEFAULT)[0])
		var effect := str(ABILITIES.get(ability, DEFAULT)[1])
		var lands := landing(attack, seconds)
		var hits: Array = movement.get("hits", []).filter(func(hit): return str(hit.attacker) == attacker and str(hit.ability_id) == ability)
		var target := str(attack.get("target", ""))
		var squares: Array = (attack.get("area") if attack.get("area") is Array else []).map(func(s): return square(s))
		var goal: Vector2 = square(attack.square) if attack.get("square") is Dictionary else where.call(target, lands)
		var flight := 0.0
		if FLIGHT.has(effect):
			var limits: Array = FLIGHT[effect]
			# Thrown from the hand, so the way is a little longer than on the floor.
			for i in 2: flight = clampf(Vector2(where.call(attacker, lands - flight).distance_to(goal), 1.0 if effect == "fireball" else 0.3).length() * limits[0], limits[1], limits[2])
		var wind: float = hit_time.call(attacker, move)
		# Someone still on the way winds up faster, so that the feet slide less.
		var rate := 1.0
		if where.call(attacker, lands - flight - wind).distance_to(where.call(attacker, lands - flight)) > 0.05: rate = 1.6
		var start := lands - flight - wind / rate
		cues.append({"at": start, "do": "act", "id": attacker, "move": move, "rate": rate, "lands": wind, "follow": float(FOLLOW.get(effect, 0.30)) * rate, "target": target, "square": goal, "effect": effect})
		match effect:
			"missiles", "fireball":
				if effect == "fireball": cues.append({"at": start, "do": "kindle", "id": attacker, "square": goal, "squares": squares, "before": lands - start, "flight": flight, "hits": taken_by(hits)})
				cues.append({"at": lands - flight, "do": effect, "id": attacker, "target": target, "square": goal, "squares": squares, "hit": not hits.is_empty()})
			"slash": cues.append({"at": lands - 0.10, "do": "slash", "id": attacker, "target": target, "square": goal})
			"tide": cues.append({"at": lands, "do": "tide", "id": attacker, "square": goal, "squares": squares})
		for hit in hits:
			var victim := str(hit.target)
			var defense := str(hit.get("defense", ""))
			if not defense.is_empty(): cues.append({"at": lands - GUARD_BEFORE, "do": "guard", "id": victim, "against": attacker, "defense": defense})
			if not effect in ["missiles", "fireball"]: cues.append({"at": lands, "do": "hit", "id": victim, "from": attacker, "ability": ability, "effect": effect, "defense": defense, "strong": clampf(0.85 + int(hit.get("final", 0)) * 0.05, 0.85, 1.5)})
			var last: bool = hit.get("lethal", false)
			if last:
				falls = true
				cues.append({"at": maxf(lands, seconds), "do": "death", "id": victim, "from": attacker})
			if int(hit.get("final", 0)) > 0 and not (last and lands >= seconds): cues.append({"at": lands, "do": "hurt", "id": victim, "from": attacker})
	cues.sort_custom(func(a, b): return a.at < b.at)
	var first: float = minf(0.0, float(cues[0].at)) if not cues.is_empty() else 0.0
	return {"lead": -first + (SETTLE if first < 0.0 else 0.0), "tail": 3.4 if falls else 2.0, "cues": cues}
