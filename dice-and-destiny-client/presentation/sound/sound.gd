extends Node
## Everything the game lets one hear. Whoever shows something says so at that
## moment: `hear("cut_flesh", {"at": place on the screen})`; what a name sounds
## like stands in bank.json and bank/ (made by the sound workshop, see
## docs/game-design/sound.md). Nothing here knows a rule, and nothing is ever
## heard that the screen does not show.
##
## It is an autoload (/root/Sound). The functions are static, so that a script
## that runs without autoloads can use them as well.

const BANK := "res://presentation/sound/bank/"
const LIST := "res://presentation/sound/bank.json"
const FILE := "sound.cfg"
const VOICES := 32
## Loudness at the slider's middle and at its end, in decibels.
const HALF := -12.0
const FULL := 3.0
## What the walls of a place do to what happens in it: size, share of echo, how dull.
const ROOMS := {"hall": [0.82, 0.20, 0.45], "field": [0.25, 0.03, 0.8], "swamp": [0.40, 0.06, 0.7], "": [0.2, 0.0, 0.8]}
const FADE := 1.6
## The same sound twice within this many seconds is one sound.
const DOUBLE := 0.035

signal changed    # the settings, by a key

static var _one: Node

var on := true
## 0 to 100, as the sliders in the settings show them.
var volume := 70
var surroundings := 70
## What was heard lately, for tests, also where the player itself is still
## because nobody could hear it: [{name, ms, blow}], `blow` being the moment its
## own blow falls, in the milliseconds of the clock.
var heard: Array[Dictionary] = []
var _list: Dictionary = {}
var _streams: Dictionary = {}
var _voices: Array[AudioStreamPlayer2D] = []
var _next := 0
var _last: Dictionary = {}      # name -> [when, which of its versions]
var _done: Dictionary = {}      # keys of `once`
var _waiting: Array = []        # [seconds left, name, options]
var _kept: Dictionary = {}      # key -> {voice, goal, level, name}
var _place := ""
var _whose := 0
var _places: Dictionary = {}    # room name -> its player
var _echo: AudioEffectReverb
var _silent := false

# --- What others call ----------------------------------------------------------------

## The player. It adds itself where the game runs without its autoloads.
static func it() -> Node:
	if is_instance_valid(_one): return _one
	var tree := Engine.get_main_loop() as SceneTree
	if tree == null: return null
	_one = (load("res://presentation/sound/sound.gd") as GDScript).new(); _one.name = "Sound"
	tree.root.add_child.call_deferred(_one)
	return _one

## Lets a sound be heard. Options: `at` where on the screen (design pixels),
## `db` louder or softer, `pitch` higher or lower, `after` seconds to wait, `lands`
## seconds until the blow that belongs to it: the sound is started early or in
## its middle, so that its own blow falls on that moment.
static func hear(name_: String, options := {}) -> void:
	var one := it()
	if one != null: one._hear(name_, options)

## The same, but only the first time this key comes: for what is drawn again
## and again, like dice that go on rolling while the board is rebuilt.
static func once(key: String, name_: String, options := {}) -> void:
	var one := it()
	if one == null or one._done.has(key): return
	if one._done.size() > 400: one._done.clear()
	one._done[key] = true; one._hear(name_, options)

## Keeps a sound going as long as this is called every frame; `level` 0 to 1.
static func keep(key: String, name_: String, level: float, at = null) -> void:
	var one := it()
	if one != null: one._keep(key, name_, level, at)

## Where the screen `whose` is: "hall", "field", "swamp" or "" for nowhere.
static func place(name_: String, whose: Object = null) -> void:
	var one := it()
	if one != null: one._whose = whose.get_instance_id() if whose != null else 0; one._go(name_)

## That screen closes. Another one may have said by then where it is.
static func leave(whose: Object) -> void:
	if is_instance_valid(_one) and _one._whose == whose.get_instance_id(): _one._whose = 0; _one._go("")

static func known(name_: String) -> bool:
	var one := it()
	return one != null and one._names().has(name_)

# --- Settings --------------------------------------------------------------------------

func set_on(value: bool) -> void: on = value; _level(); _save()
func set_volume(value: float) -> void: volume = clampi(roundi(value), 0, 100); _level()
func set_surroundings(value: float) -> void: surroundings = clampi(roundi(value), 0, 100); _level()

## A slider's step in decibels: the ear hears shares, not sums.
static func decibels(value: float) -> float:
	if value <= 0.0: return -80.0
	return lerpf(HALF, FULL, (value - 50.0) / 50.0) if value >= 50.0 else HALF + 40.0 * log(value / 50.0) / log(10.0)

func _level() -> void:
	if AudioServer.get_bus_index("Fight") < 0: return
	AudioServer.set_bus_mute(0, not on)
	AudioServer.set_bus_volume_db(0, decibels(volume))
	AudioServer.set_bus_volume_db(AudioServer.get_bus_index("Room"), decibels(surroundings) - FULL)

func save() -> void: _save()
func _save() -> void:
	var file := ConfigFile.new()
	file.set_value("sound", "on", on); file.set_value("sound", "volume", volume); file.set_value("sound", "surroundings", surroundings)
	if file.save(WorkspacePaths.persistent_file(FILE)) != OK: push_warning("Could not save the sound settings; they stay until the game closes.")

func _load() -> void:
	var file := ConfigFile.new()
	if file.load(WorkspacePaths.persistent_file(FILE)) != OK: return
	on = bool(file.get_value("sound", "on", on))
	volume = clampi(int(file.get_value("sound", "volume", volume)), 0, 100)
	surroundings = clampi(int(file.get_value("sound", "surroundings", surroundings)), 0, 100)

# --- The player -------------------------------------------------------------------------

func _init() -> void:
	if not is_instance_valid(_one): _one = self
	process_mode = Node.PROCESS_MODE_ALWAYS

func _enter_tree() -> void: _one = self

func _ready() -> void:
	# Nobody listens to a run without a display. A film that is recorded has a
	# silent driver too, and still wants its sound.
	_silent = DisplayServer.get_name() == "headless" and not OS.has_feature("movie")
	_load()
	for bus in ["Fight", "Table", "Room"]:
		if AudioServer.get_bus_index(bus) >= 0: continue
		AudioServer.add_bus(); AudioServer.set_bus_name(AudioServer.bus_count - 1, bus); AudioServer.set_bus_send(AudioServer.bus_count - 1, "Master")
		if bus == "Fight":
			_echo = AudioEffectReverb.new(); _echo.hipass = 0.12; _echo.predelay_msec = 28.0; AudioServer.add_bus_effect(AudioServer.bus_count - 1, _echo)
	if AudioServer.get_bus_effect_count(0) == 0:
		var top := AudioEffectHardLimiter.new(); top.ceiling_db = -1.0; AudioServer.add_bus_effect(0, top)
	_ring(_place); _level()
	if not _silent:
		for i in VOICES:
			var voice := AudioStreamPlayer2D.new(); voice.max_distance = 100000.0; voice.attenuation = 1.0; voice.panning_strength = 1.3
			add_child(voice); _voices.append(voice)
	get_tree().node_added.connect(_meet)

func _exit_tree() -> void:
	for voice in _voices: voice.stop(); voice.stream = null
	for player in _places.values(): player.stop(); player.stream = null
	if _one == self: _one = null

## Every button that is pressed can be heard. One that sounds different has the
## sound's name in its meta "sound", and "" there if it sounds by itself.
func _meet(node: Node) -> void:
	if node is BaseButton and not node.has_meta("heard"): node.set_meta("heard", true); node.pressed.connect(_pressed.bind(node))

func _pressed(button: BaseButton) -> void:
	var name_ := str(button.get_meta("sound", "button"))
	if not name_.is_empty(): _hear(name_, {})

## M turns the sound off and on, unless somebody is typing.
func _unhandled_key_input(event: InputEvent) -> void:
	if not (event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_M) or event.ctrl_pressed or event.meta_pressed or event.alt_pressed: return
	set_on(not on); changed.emit(); get_viewport().set_input_as_handled()

func _names() -> Dictionary:
	if _list.is_empty():
		var read = JSON.parse_string(FileAccess.get_file_as_string(LIST))
		_list = read if read is Dictionary else {}
	return _list

func _stream(name_: String, which: int) -> AudioStream:
	var key := "%s_%d" % [name_, which]
	if not _streams.has(key):
		_streams[key] = load("%s%s.ogg" % [BANK, key]) if ResourceLoader.exists("%s%s.ogg" % [BANK, key]) else null
		if _streams[key] is AudioStreamOggVorbis and _names()[name_].get("loop", false): _streams[key].loop = true
	return _streams[key]

func _hear(name_: String, options: Dictionary) -> void:
	var sound: Dictionary = _names().get(name_, {})
	if sound.is_empty(): return
	var wait := float(options.get("after", 0.0)); var from := 0.0
	if options.has("lands"):
		from = float(sound.get("lands", 0.0)) - float(options.lands)
		if from < 0.0: wait -= from; from = 0.0
	if wait > 0.004:
		var later := options.duplicate(); later.erase("after"); later.erase("lands"); later["from"] = from
		_waiting.append([wait, name_, later]); return
	from = float(options.get("from", from))
	var now := Time.get_ticks_msec() / 1000.0; var before: Array = _last.get(name_, [-1.0, -1])
	if now - before[0] < DOUBLE and not options.has("from"): return
	_note(name_, float(sound.get("lands", 0.0)) - from)
	var many := int(sound.get("n", 1))
	# Never the same version twice in a row.
	var which: int = 0 if many < 2 else (int(before[1]) + 1 + randi() % (many - 1)) % many if before[1] >= 0 else randi() % many
	_last[name_] = [now, which]
	if _silent or not on: return
	var voice := _voice(); voice.stream = _stream(name_, which)
	if voice.stream == null: return
	voice.bus = _bus(sound); voice.volume_db = float(sound.get("db", 0.0)) + float(options.get("db", 0.0))
	voice.pitch_scale = clampf(float(options.get("pitch", 1.0)) * (1.0 + randf_range(-1.0, 1.0) * float(sound.get("p", 0.03))), 0.3, 3.0)
	voice.position = _spot(options.get("at")); voice.play(from)

func _note(name_: String, blow := 0.0) -> void:
	heard.append({"name": name_, "ms": Time.get_ticks_msec(), "blow": Time.get_ticks_msec() + roundi(blow * 1000.0)})
	if heard.size() > 600: heard = heard.slice(300)

static func _bus(sound: Dictionary) -> StringName: return StringName({"fight": "Fight", "table": "Table", "room": "Room"}.get(sound.get("bus", "table"), "Table"))

func _spot(at) -> Vector2:
	var size := get_viewport().get_visible_rect().size
	return at.clamp(Vector2.ZERO, size) if at is Vector2 else size * 0.5

## A voice that is free, or else the one that has been speaking the longest.
func _voice() -> AudioStreamPlayer2D:
	for i in _voices.size():
		var voice := _voices[(_next + i) % _voices.size()]
		if not voice.playing: _next = (_next + i + 1) % _voices.size(); return voice
	_next = (_next + 1) % _voices.size()
	return _voices[_next]

func _keep(key: String, name_: String, level: float, at) -> void:
	if not _names().has(name_): return
	if not _kept.has(key):
		if level <= 0.0: return
		_note(name_); _kept[key] = {"voice": null, "goal": 0.0, "level": 0.0, "name": name_, "at": null}
		if not _silent:
			var voice := AudioStreamPlayer2D.new(); voice.max_distance = 100000.0; voice.panning_strength = 1.3
			voice.stream = _stream(name_, 0); voice.bus = _bus(_names()[name_]); voice.volume_db = -80.0; add_child(voice)
			voice.position = _spot(at); voice.play(randf() * 0.8 * float(_names()[name_].get("s", 1.0))); _kept[key].voice = voice
	_kept[key].goal = maxf(_kept[key].goal, clampf(level, 0.0, 1.0)); _kept[key].at = at

func _go(name_: String) -> void:
	if name_ == _place: return
	_place = name_; _ring(name_)
	if name_.is_empty() or not _names().has("room_" + name_): return
	_note("room_" + name_)
	if _silent or _places.has(name_): return
	var player := AudioStreamPlayer.new(); player.stream = _stream("room_" + name_, 0); player.bus = &"Room"; player.volume_db = -60.0
	add_child(player); player.play(randf() * 0.8 * float(_names()["room_" + name_].get("s", 1.0))); _places[name_] = player

func _ring(name_: String) -> void:
	if _echo == null: return
	var how: Array = ROOMS.get(name_, ROOMS[""])
	_echo.room_size = how[0]; _echo.wet = how[1]; _echo.damping = how[2]; _echo.dry = 1.0

func _process(delta: float) -> void:
	for entry in _waiting: entry[0] -= delta
	var due := _waiting.filter(func(entry): return entry[0] <= 0.0)
	if not due.is_empty(): _waiting = _waiting.filter(func(entry): return entry[0] > 0.0)
	for entry in due: _hear(entry[1], entry[2])
	for key in _kept.keys():
		var one: Dictionary = _kept[key]
		one.level = move_toward(one.level, one.goal, delta / 0.35); one.goal = 0.0
		if one.voice != null:
			one.voice.volume_db = float(_names()[one.name].get("db", 0.0)) + linear_to_db(maxf(0.0001, one.level)); one.voice.position = _spot(one.at)
		if one.level <= 0.0:
			if one.voice != null: one.voice.queue_free()
			_kept.erase(key)
	for name_ in _places.keys():
		var player: AudioStreamPlayer = _places[name_]; var here: bool = name_ == _place
		var level := move_toward(db_to_linear(player.volume_db), db_to_linear(float(_names()["room_" + name_].get("db", 0.0))) if here else 0.0, delta / FADE)
		player.volume_db = linear_to_db(maxf(0.0001, level))
		if not here and level <= 0.0002: player.queue_free(); _places.erase(name_)
