extends "res://stage.gd"
## Turn it yourself: drag to turn, scroll to zoom, 1-5 moves. C colour on / off, M sound on / off. "check" presses everything by itself.
var MV := ["idle", "walk", "attack", "hurt", "death"] # the hero can also run, cast and guard: 6, 7, 8
var yaw := 0.0; var pit: float = TILT; var dist := 9.0; var y := 0.0; var p: float = TILT; var dd := 9.0; var spin := false; var both := true; var info: Label; var pic_: TextureRect; var names: Array[Label] = []; var n := 0; var shift := .44
static var HX: float = INFO.get("close", [INFO.tx, INFO.ty])[0]; static var HY: float = INFO.get("close", [INFO.tx, INFO.ty])[1]
var colour := true; var much := 1.0; var c_now := 0.0; var split := false; var line: ColorRect; var sound := true; var air: AudioStreamPlayer; var voice: AudioStreamPlayer; var wav := {}
func _ready() -> void:
	for a in OS.get_cmdline_user_args(): var q := a.split("=", true, 1); A[q[0]] = q[1] if q.size() > 1 else true
	setup(Vector2i(1920, 1080), true); d = Creature.new(str(arg("tex", ""))); add_child(d); d.play("idle", 0.0)
	for k: String in ["run", "cast", "guard"]: if d.ap.has_animation(k): MV.append(k)
	var c := CanvasLayer.new(); add_child(c); pic_ = sheet_("drawing"); var add := ShaderMaterial.new(); add.shader = Shader.new(); add.shader.code = "shader_type canvas_item; render_mode blend_add; void fragment() { COLOR.rgb = max(texture(TEXTURE, UV).rgb - vec3(.0314), vec3(0.0)) * 1.0323; }"; pic_.material = add; c.add_child(pic_)
	for s: String in ["The drawing", "The 3D model"]: var l := label(c, 24); l.text = s; names.append(l)
	line = ColorRect.new(); line.color = Color(.95, .93, .86, .8); line.size = Vector2(2, 1080); c.add_child(line); info = label(c, 16); air = AudioStreamPlayer.new(); voice = AudioStreamPlayer.new(); add_child(air); add_child(voice)
	for k: String in ["air"] + MV.slice(1): wav[k] = AudioStreamWAV.load_from_file(ProjectSettings.globalize_path("res://m/%s.wav" % k))
	var w: AudioStreamWAV = wav.air; w.loop_mode = AudioStreamWAV.LOOP_FORWARD; w.loop_begin = 0; w.loop_end = int(w.get_length() * w.mix_rate); air.stream = w; var k_: AudioStreamWAV = wav.walk; k_.loop_mode = AudioStreamWAV.LOOP_FORWARD; k_.loop_begin = 0; k_.loop_end = int(k_.get_length() * k_.mix_rate)
	if wav.has("run"): var r_: AudioStreamWAV = wav.run; r_.loop_mode = AudioStreamWAV.LOOP_FORWARD; r_.loop_begin = 0; r_.loop_end = int(r_.get_length() * r_.mix_rate)
	air.volume_db = -7.0; voice.volume_db = -4.0; air.play(); say()
	if A.has("check"): check()
func on(v: bool) -> String: return "on" if v else "off"
func say() -> void:
	info.text = "1 rest   2 walk   3 attack\n4 take damage   5 die%s\nC colour: %s   Left / Right: %d%%\nS half and half: %s   M sound: %s\nD drawing   F front   H hide this\nDrag: turn   Scroll: zoom\nSpace: spin   Esc: close" % ["\n6 run   7 cast   8 guard" if MV.size() > 5 else "", on(colour), roundi(much * 100), on(split), on(sound)]
	names[1].text = "The 3D model, in colour" if colour else "The 3D model"
func label(c: Node, s: int) -> Label: var l := Label.new(); l.add_theme_font_size_override("font_size", s); l.add_theme_color_override("font_color", Color(.9, .88, .8, .9)); l.add_theme_color_override("font_outline_color", Color(.03, .035, .03)); l.add_theme_constant_override("outline_size", 6); c.add_child(l); return l
func front() -> void: yaw = 360.0 * roundf(yaw / 360.0); pit = TILT; dist = 9.0; spin = false
func move(k: int) -> void:
	d.play(MV[k]); dead = 0.0; voice.stop()
	if sound and k: voice.stream = wav[MV[k]]; voice.play()
var dead := 0.0; var hide_ := 0.0 # the beam would cross the drawing
func _input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT: yaw -= e.relative.x * .3; pit = clampf(pit + e.relative.y * .25, -20, 80)
	elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_WHEEL_UP: dist = maxf(dist * .93, 1.8)
	elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_WHEEL_DOWN: dist = minf(dist * 1.07, 24.0)
	elif e is InputEventPanGesture: dist = clampf(dist * (1.0 + e.delta.y * .03), 1.8, 24.0)
	elif e is InputEventMagnifyGesture: dist = clampf(dist / e.factor, 1.8, 24.0)
	elif e is InputEventKey and e.pressed and e.keycode == KEY_RIGHT: much = minf(much + .1, 1.0); colour = true; say()
	elif e is InputEventKey and e.pressed and e.keycode == KEY_LEFT: much = maxf(much - .1, .1); colour = true; say()
	elif e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_C: colour = not colour; split = false; say()
			KEY_S: split = not split; colour = colour or split; say()
			KEY_M:
				sound = not sound; air.stream_paused = not sound; say()
				if not sound: voice.stop()
			KEY_SPACE: spin = not spin
			KEY_D: both = not both
			KEY_F: front()
			KEY_H: info.visible = not info.visible
			KEY_ESCAPE: get_tree().quit()
			_:
				var k: int = e.keycode - KEY_1
				if k >= 0 and k < MV.size(): move(k)
func _process(dt: float) -> void:
	dt = minf(dt, .1); n += 1; d.tick(dt); c_now = move_toward(c_now, much if colour else 0.0, dt * 1.6); d.colour(c_now)
	if not d.ap.is_playing():
		dead += dt
		if d.cur != "death" or dead > 3.5: d.play("idle", .6 if d.cur == "death" else .3); dead = 0.0
	if spin: yaw += dt * 30.0
	var k2 := clampf((6.5 - dd) / 3.5, 0, 1); var k := 1.0 - exp(-10.0 * dt); y = lerpf(y, yaw, k); p = lerpf(p, pit, k); dd = lerpf(dd, dist, k); shift = lerpf(shift, .44 if both else 0.0, k)
	view([y, p, dd, lerpf(TX, HX, k2), lerpf(TY, HY, k2), lerpf(TZ, .1, k2)], shift)
	var w := get_viewport().get_visible_rect().size; hide_ = move_toward(hide_, 1.0 if d.cur == "attack" and INFO.get("wide", false) else 0.0, dt * 2.5); pic_.modulate.a = shift / .44 * (1.0 - hide_); pic_.visible = shift > .01; lay(pic_, w, -.44)
	for q in 2: names[q].modulate.a = pic_.modulate.a; names[q].position = Vector2(w.x * .5 + (-.44 if q == 0 else .44) * w.y - names[q].size.x * .5, w.y - 44.0)
	info.position = Vector2(18, w.y - info.size.y - 12); var mx := clampf(get_viewport().get_mouse_position().x, 0.0, w.x); line.visible = split; line.position.x = mx - 1; line.size.y = w.y; d.setp("cut", mx / w.x if split else -1.0)
func press(k: int) -> void: var e := InputEventKey.new(); e.keycode = k; e.pressed = true; Input.parse_input_event(e)
func snap(s: String) -> void: await get_tree().process_frame; RenderingServer.force_draw(false, .016); get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://shot/%s.png" % s))
func ok(s: String, v: bool) -> void: print("check %s: %s" % [s, "OK" if v else "WRONG"])
func wait(t: float) -> void: await get_tree().create_timer(t).timeout
func check() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); await wait(1.0); await snap("pc_0"); ok("starts in colour", c_now == 1.0); ok("sound plays", air.playing and not air.stream_paused); var c := 0
	for q: Array in [[KEY_2, "walk"], [KEY_4, "hurt"], [KEY_3, "attack"], [KEY_5, "death"]] + ([[KEY_6, "run"], [KEY_7, "cast"], [KEY_8, "guard"]] if MV.size() > 5 else []) + [[KEY_1, "idle"]]:
		press(q[0]); var n0 := n; var u := Time.get_ticks_usec(); await wait(1.7 if q[1] == "attack" else .7); c += 1; ok("move %s (%.0f pictures a second)" % [q[1], (n - n0) * 1e6 / (Time.get_ticks_usec() - u)], q[1] == d.cur and true)
		if q[1] == "attack": await snap("pc_2")
	press(KEY_LEFT); press(KEY_LEFT); press(KEY_LEFT); await wait(.6); ok("less colour", absf(c_now - .7) < .01); press(KEY_RIGHT); press(KEY_RIGHT); press(KEY_RIGHT); await wait(.6); ok("more colour", c_now > .99)
	press(KEY_C); await wait(.9); ok("colour off", c_now == 0.0); await snap("pc_3"); press(KEY_C); await wait(.8); ok("colour on again", c_now == 1.0)
	press(KEY_S); await wait(.2); ok("half and half", split and line.visible); await snap("pc_4"); press(KEY_S); await wait(.2); ok("half and half off", not split and not line.visible)
	press(KEY_M); await wait(.1); ok("sound off", air.stream_paused and not voice.playing); press(KEY_M); await wait(.1); ok("sound on", not air.stream_paused)
	press(KEY_D); await wait(.6); ok("drawing hidden", not both and not pic_.visible)
	var y0 := yaw; var d0 := dist; var m := InputEventMouseMotion.new(); m.relative = Vector2(200, 40); m.button_mask = MOUSE_BUTTON_MASK_LEFT; Input.parse_input_event(m); var w := InputEventMouseButton.new(); w.button_index = MOUSE_BUTTON_WHEEL_UP; w.pressed = true; for q in 6: Input.parse_input_event(w.duplicate())
	await wait(.7); await snap("pc_1"); ok("drag and zoom (turned %.1f, distance %.2f to %.2f)" % [yaw - y0, d0, dist], absf(yaw - y0 + 60.0) < .5 and dist < d0); var y1 := yaw; press(KEY_SPACE); await wait(.5); ok("turns by itself", yaw > y1 + 5); press(KEY_F); await wait(.8); ok("back to the front", fposmod(y + 1.0, 360.0) < 2.0 and absf(dist - 9.0) < .01)
	print("memory for pictures %.0f MB" % [RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576.0]); get_tree().quit()
