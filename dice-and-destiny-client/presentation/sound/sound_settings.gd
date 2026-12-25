extends RefCounted
## The sound's line in a settings panel: on or off, how loud everything is and
## how loud the place itself. They count at once and are kept for the next time.

const SOUND := preload("res://presentation/sound/sound.gd")

static func add(parent: Container, inspect: Callable) -> void:
	var sound := SOUND.it()
	var row := HBoxContainer.new(); row.name = "SoundSettings"; row.add_theme_constant_override("separation", 10); parent.add_child(row)
	var box := preload("res://presentation/battle/tooltip_check_box.gd").new(); box.text = "Sound"; box.set_pressed_no_signal(sound.on)
	box.tooltip_text = "Everything one can hear. Key: M. Saved for future battles."
	box.set_meta("battle_utility", true); box.toggled.connect(sound.set_on); row.add_child(box); inspect.call(box, "battle.sound.on", box.tooltip_text)
	var follow := func(): box.set_pressed_no_signal(sound.on)
	sound.changed.connect(follow); box.tree_exiting.connect(func(): if sound.changed.is_connected(follow): sound.changed.disconnect(follow))
	_slider(row, inspect, "Loudness", "volume", "How loud everything is.", sound.volume, sound.set_volume)
	_slider(row, inspect, "Surroundings", "surroundings", "How loud the place itself is: the wind, the dripping hall, the swamp.", sound.surroundings, sound.set_surroundings)

static func _slider(row: Container, inspect: Callable, title: String, key: String, tip: String, value: int, moved: Callable) -> void:
	var name_label := Label.new(); name_label.text = title; row.add_child(name_label)
	var knob := HSlider.new(); knob.min_value = 0; knob.max_value = 100; knob.step = 1; knob.value = value; knob.scrollable = false; knob.focus_mode = Control.FOCUS_NONE
	knob.custom_minimum_size = Vector2(120, 28); knob.size_flags_horizontal = Control.SIZE_EXPAND_FILL; knob.size_flags_vertical = Control.SIZE_SHRINK_CENTER; knob.tooltip_text = tip; knob.set_meta("battle_utility", true); row.add_child(knob)
	var number := Label.new(); number.text = str(value); number.custom_minimum_size.x = 40; row.add_child(number)
	knob.value_changed.connect(func(now: float): moved.call(now); number.text = str(roundi(now)))
	# A sound to judge it by, once it is let go.
	knob.drag_ended.connect(func(_any): SOUND.it().save(); SOUND.hear("choose"))
	inspect.call(knob, "battle.sound." + key, tip)
