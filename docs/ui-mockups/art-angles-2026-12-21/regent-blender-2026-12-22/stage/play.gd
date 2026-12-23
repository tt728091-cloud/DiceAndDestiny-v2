extends Node
## Look at him yourself: drag to turn, scroll to zoom, number keys to move him. "check" plays every key by itself, saves pictures and stops.
var B: Node3D; var S: Node3D; var F: Node; var t := -1.0; var stop := 0.0; var prev := 0.0; var pos: Vector3; var ty := -6.0; var tp := 7.0; var td := 8.2; var info: Label; var gone := false; var n := 0; var clock := 0.0
# key: move, when it happens in the film, when it ends
const KEYS := {KEY_1: ["idle", -1.0, 0.0], KEY_2: ["walk", -1.0, 0.0], KEY_3: ["attack", 17.9, 20.65], KEY_4: ["hit", 21.95, 22.95], KEY_5: ["death", 24.0, 29.4], KEY_6: ["rise", .7, 5.75]}
func start() -> void:
	F = load("res://film.gd").new(); F.B = B; F.S = S; pos = B.at(5, 2); S.look = Vector3(pos.x, 1.45, pos.z); S.fov = 27; S.yaw = ty; S.pit = tp; S.dist = td; S.place()
	var c := CanvasLayer.new(); add_child(c); info = Label.new(); c.add_child(info); info.position = Vector2(24, 18); info.add_theme_font_size_override("font_size", 20); info.add_theme_color_override("font_color", Color(.85, .82, .72, .85)); info.text = "Drag: look around    Scroll: zoom    1 stand   2 walk   3 attack   4 get hit   5 die   6 climb out    H: hide this    Esc: close"
	move(KEY_6)
	if S.A.has("check"): check()
func move(k: int) -> void:
	var q: Array = KEYS[k]; if gone and k != KEY_6 and k != KEY_5: move(KEY_6); return
	gone = false; B.rg.ap.stop(); B.rg.ap.play(q[0], 0.0 if k == KEY_6 else .15); t = q[1]; prev = t - .001; stop = q[2]
func _input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT: ty -= e.relative.x * .3; tp = clampf(tp + e.relative.y * .25, -3, 80)
	elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_WHEEL_UP: td = maxf(td * .93, 2.0)
	elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_WHEEL_DOWN: td = minf(td * 1.07, 18.0)
	elif e is InputEventPanGesture: td = clampf(td * (1.0 + e.delta.y * .03), 2.0, 18.0)
	elif e is InputEventMagnifyGesture: td = clampf(td / e.factor, 2.0, 18.0)
	elif e is InputEventKey and e.pressed and not e.echo:
		if KEYS.has(e.keycode): move(e.keycode)
		elif e.keycode == KEY_H: info.visible = not info.visible
		elif e.keycode == KEY_ESCAPE: get_tree().quit()
func _process(dt: float) -> void:
	dt = minf(dt, .05); clock += dt; var rg: Regent = B.rg; var g := 1.0; var at_: Vector3 = pos
	if t >= 0.0:
		t += dt
		for r in F.RINGS: if t >= r[0] and prev < r[0]: B.ring(at_ + (Vector3(0, 0, 2.4) if absf(r[0] - 18.86) < .01 else Vector3.ZERO), r[1])
		for q in F.SLAM:
			var ts: float = 2.13 + q[1] * .55; var w := at_ + Vector3(cos(deg_to_rad(q[0])), .02, sin(deg_to_rad(q[0]))) * 1.66
			if t >= ts and prev < ts: B.ring(w, .75); B.splash(w)
		for s in [2.95, 4.05, 18.86, 26.9]: if t >= s and prev < s: B.burst(at_ + (Vector3(0, .05, 2.4) if s == 18.86 else Vector3(0, .05, 0)))
		B.pool(at_, F.ks(t, [[0, 0.0], [.7, 1.20], [3.8, 1.38], [4.5, 1.2], [5.5, 0.0], [25.9, 0.0], [26.7, 1.25], [28.6, 1.1], [29.4, 0.0]]), F.ks(t, [[0, .6], [1.5, 1.0], [3.6, .8], [4.6, 0], [26.6, 0], [27.2, .25], [28.2, 0]]))
		g = F.ks(t, [[0, .55], [4.75, .5], [4.98, 1.7], [5.8, 1.0], [17.9, 1.0], [18.4, .8], [18.75, 2.0], [19.4, 1.7], [20.4, 1.0], [21.95, 1.0], [22.02, .25], [22.5, 1.0], [24.0, 1.0], [24.1, 1.9], [24.9, .55], [25.3, .8], [26.3, .16], [27.4, .03]]); prev = t
		if t >= stop:
			if stop > 29.0: gone = true
			else: rg.ap.play("idle", .35)
			t = -1.0
	elif gone: g = .03
	rg.glow(g); rg.setall("dry", .35); rg.position = pos; B.tick(dt); var k := 1.0 - exp(-10.0 * dt); S.yaw = lerpf(S.yaw, ty, k); S.pit = lerpf(S.pit, tp, k); S.dist = lerpf(S.dist, td, k); S.look.y = lerpf(1.45, 2.05, clampf((6.0 - S.dist) / 3.0, 0, 1)); S.place(); n += 1
func press(k: int) -> void: var e := InputEventKey.new(); e.keycode = k; e.pressed = true; Input.parse_input_event(e)
func check() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	for q in [[0, 3.0, "climb"], [KEY_3, .75, "attack"], [KEY_4, .3, "hit"], [KEY_2, .8, "walk"], [KEY_5, 1.6, "die"], [KEY_1, 5.8, "stand"]]:
		if q[0]: press(q[0])
		var c0 := clock; var n0 := n; var u0 := Time.get_ticks_usec()
		while clock - c0 < q[1]: await get_tree().process_frame
		print("check %s: playing %s, %.0f pictures a second" % [q[2], B.rg.ap.current_animation, (n - n0) * 1e6 / (Time.get_ticks_usec() - u0)])
		await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://shot/play_%s.png" % q[2]))
	var d := InputEventMouseMotion.new(); d.relative = Vector2(300, 60); d.button_mask = MOUSE_BUTTON_MASK_LEFT; var y0 := ty; Input.parse_input_event(d); var w := InputEventMouseButton.new(); w.button_index = MOUSE_BUTTON_WHEEL_UP; w.pressed = true; var d0 := td; for i in 8: Input.parse_input_event(w.duplicate())
	for i in 90: await get_tree().process_frame
	print("check drag turned %.0f degrees, scroll zoomed %.1f to %.1f" % [ty - y0, d0, td]); await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://shot/play_turned.png")); get_tree().quit()
