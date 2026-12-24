extends RefCounted
## What fires leave on the room: soot on floor, pillars and walls that stays
## for the whole battle and adds up, and cracks that glow until they have
## cooled. One effect for all stone: every surface of the room asks
## harm/scars.gdshaderinc, which knows where the fires burst. Only for the
## look; no rule knows of it.

const SKIN := preload("res://presentation/battle/ink_grid/harm/skin.res")
const GROUND := preload("res://presentation/battle/ink_grid/fireball/ground.res")
## As many as the shader holds; beyond that the oldest give way.
const SCARS := 12
const SHADES := 6
## How far soot reaches from a burst over upright stone, in squares (over the
## floor less, see the shader), and when its cracks are cold.
const REACH := 3.4
const COLD := 6.0

var _board: Node3D
var _scars: Array = []   # {round, by, at, turn, shades, clock}, the oldest first; clock < 0: it has not burst yet in this playback
var _round := 0
var _all := true

func _init(board: Node3D) -> void:
	_board = board
	_board.keep("scar_sheet", SKIN); _board.keep("scar_ground", GROUND)

## A fire bursts: {round, by, at, turn, shades}. Seen again, it leaves the same scar.
func strike(scar: Dictionary) -> void:
	_scars = _scars.filter(func(old) -> bool: return old.round != scar.round or old.by != scar.by)
	scar.clock = 0.0; _scars.append(scar)
	_scars.sort_custom(func(a, b) -> bool: return a.round < b.round or a.round == b.round and a.by < b.by)
	_send()

## The scars there are to be seen now.
func shown() -> Array: return _scars.filter(func(scar) -> bool: return _all or scar.clock >= 0.0 and scar.round <= _round)

## A round is played back, for the first time or again: the room is as it was before it.
func begin_round(round_: int) -> void:
	_round = round_; _all = false
	for scar in _scars: scar.clock = -1.0 if scar.round == round_ else COLD
	_send()

func end_round() -> void:
	if _all: return
	_all = true
	for scar in _scars: if scar.clock < 0.0: scar.clock = COLD
	_send()

## The scars of rounds that nobody has seen here, when a battle is opened again.
func remember(scars: Array, playing: int) -> void:
	_scars = scars; _all = playing == 0
	for scar in _scars: scar.clock = COLD
	if playing > 0: begin_round(playing)
	else: _send()

func tick(dt: float) -> void:
	var warm := false
	for scar in _scars:
		if scar.clock >= 0.0 and scar.clock < COLD: scar.clock = minf(COLD, scar.clock + dt); warm = true
	if warm: _send()

func _send() -> void:
	var worn := shown().slice(-SCARS)
	var at := PackedVector4Array(); var how := PackedVector4Array(); var shades := PackedVector4Array()
	at.resize(SCARS); how.resize(SCARS); shades.resize(SCARS * SHADES)
	for i in worn.size():
		var scar: Dictionary = worn[i]; var t: float = scar.clock
		at[i] = Vector4(scar.at.x, scar.at.y, scar.at.z, REACH)
		how[i] = Vector4(smoothstep(0.0, 0.14, t), (0.80 + 2.9 * exp(-t / 0.8)) * (1.0 - smoothstep(COLD - 2.4, COLD, t)), cos(scar.turn), sin(scar.turn))
		for k in mini(SHADES, scar.shades.size()): shades[i * SHADES + k] = scar.shades[k]
	_board.keep("scars", worn.size())
	if not worn.is_empty(): _board.keep("scar_at", at); _board.keep("scar_is", how); _board.keep("scar_shades", shades)
	if not worn.is_empty() and _board.kept.get("heat_of") == null: _board.keep("heat_of", preload("res://presentation/battle/ink_grid/ink_fireball.gd").heat_sheet())
