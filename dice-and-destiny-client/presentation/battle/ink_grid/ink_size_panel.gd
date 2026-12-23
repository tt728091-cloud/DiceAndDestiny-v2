extends "res://presentation/battle/ink_grid/ink_panel.gd"
## How large each kind of creature on the board stands, to find the size that
## suits it while playing. 100 % is the game's own size (`board.size` in its
## info.json); equal creatures share one row. The 3D view does the resizing.

const ACTOR := preload("res://presentation/battle/ink_grid/ink_actor.gd")
## How many per cent one press of − or + changes.
const STEP := 5.0

var stage: Node
var _kinds: Dictionary = {}   # kind -> one actor of it
var _sliders: Dictionary = {}
var _values: Dictionary = {}

## `names` says what each kind is called.
func setup(value: Node, names: Dictionary, wide: float, inspector: Callable) -> void:
	stage = value; _kinds = stage.kinds()
	custom_minimum_size.x = wide
	begin("Sizes", "battle.tactics.sizes", inspector, "Close the sizes. What you set stays.")
	for kind in _kinds:
		var lines := VBoxContainer.new(); lines.add_theme_constant_override("separation", 0); box.add_child(lines)
		var top := HBoxContainer.new(); lines.add_child(top)
		label(top, str(names.get(kind, kind)), 18).size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_values[kind] = label(top, "", 18)
		var row := HBoxContainer.new(); row.add_theme_constant_override("separation", 8); lines.add_child(row)
		_step(row, "−", "Make it %d%% smaller." % STEP, kind + ".less", [kind], -1)
		_sliders[kind] = slider(row, kind, ACTOR.SIZES * 100.0, 1.0, "How large it stands on the board. Only the look: it still takes one square.", _moved.bind(kind))
		_step(row, "+", "Make it %d%% larger." % STEP, kind + ".more", [kind], 1)
	var all := HBoxContainer.new(); all.add_theme_constant_override("separation", 8); box.add_child(all)
	label(all, "Everyone", 18).size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_step(all, "−", "Make everyone here %d%% smaller." % STEP, "everyone.less", _kinds.keys(), -1)
	_step(all, "+", "Make everyone here %d%% larger." % STEP, "everyone.more", _kinds.keys(), 1)
	note("What the numbers mean").text = "100% is the game's own size; the second number is the height in squares. Saved for your next battles."
	button(box, "Start values", "Back to the game's own sizes for everyone here.", "reset", func(): _make(_kinds.keys(), func(_now): return 100.0); settled.emit())
	refresh()

func _step(parent: Container, text: String, tip: String, key: String, kinds: Array, way: int) -> void:
	var made := button(parent, text, tip, key, func():
		_make(kinds, func(now: float): return (floorf(now / STEP + 0.01) + 1.0) * STEP if way > 0 else (ceilf(now / STEP - 0.01) - 1.0) * STEP)
		settled.emit())
	made.custom_minimum_size.x = 40

func _moved(value: float, kind: String) -> void: _make([kind], func(_now): return value)

func _make(kinds: Array, to: Callable) -> void:
	for kind in kinds: stage.resize(kind, to.call(per_cent(kind)) / 100.0 * _kinds[kind].own)
	refresh(); changed.emit()

func per_cent(kind: String) -> float: return _kinds[kind].grown() * 100.0

func refresh() -> void:
	for kind in _kinds:
		_sliders[kind].set_value_no_signal(per_cent(kind))
		_values[kind].text = "%d%% · %.1f" % [roundi(per_cent(kind)), _kinds[kind].height]
