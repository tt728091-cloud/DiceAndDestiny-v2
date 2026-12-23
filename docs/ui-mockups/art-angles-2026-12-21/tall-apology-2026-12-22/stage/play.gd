extends "res://stage.gd"
## Turn it yourself: drag to turn, scroll to zoom, 1-5 moves, C puts the drawing beside it. "check" presses everything by itself.
const MV := ["idle", "look", "reach", "bow", "flinch"]
var yaw := 0.0; var pit := 2.5; var dist := 9.0; var y := 0.0; var p := 2.5; var dd := 9.0; var spin := false; var both := true; var info: Label; var pic_: TextureRect; var names: Array[Label] = []; var n := 0; var shift := .42
func _ready() -> void:
	for a in OS.get_cmdline_user_args(): var q := a.split("=", true, 1); A[q[0]] = q[1] if q.size() > 1 else true
	setup(Vector2i(1920, 1080), true); d = Apology.new(str(arg("tex", ""))); add_child(d); d.setp("wind", .5); d.play("idle", 0.0)
	var c := CanvasLayer.new(); add_child(c); pic_ = sheet_("drawing"); c.add_child(pic_)
	for s: String in ["The drawing", "The 3D model"]: var l := label(c, 24); l.text = s; names.append(l)
	info = label(c, 18); info.text = "Drag: turn it   Scroll: zoom   Space: turn by itself   C: drawing beside it on / off   F: back to the drawing's view\n1 breathe   2 look   3 reach   4 bow   5 flinch   H: hide this   Esc: close"
	if A.has("check"): check()
func label(c: Node, s: int) -> Label: var l := Label.new(); l.add_theme_font_size_override("font_size", s); l.add_theme_color_override("font_color", Color(.9, .88, .8, .9)); l.add_theme_color_override("font_outline_color", Color(.03, .035, .03)); l.add_theme_constant_override("outline_size", 6); c.add_child(l); return l
func front() -> void: yaw = 360.0 * roundf(yaw / 360.0); pit = 2.5; dist = 9.0; spin = false
func _input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT: yaw -= e.relative.x * .3; pit = clampf(pit + e.relative.y * .25, -3, 80)
	elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_WHEEL_UP: dist = maxf(dist * .93, 1.8)
	elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_WHEEL_DOWN: dist = minf(dist * 1.07, 24.0)
	elif e is InputEventPanGesture: dist = clampf(dist * (1.0 + e.delta.y * .03), 1.8, 24.0)
	elif e is InputEventMagnifyGesture: dist = clampf(dist / e.factor, 1.8, 24.0)
	elif e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_SPACE: spin = not spin
			KEY_C: both = not both
			KEY_F: front()
			KEY_H: info.visible = not info.visible
			KEY_ESCAPE: get_tree().quit()
			_:
				var k: int = e.keycode - KEY_1
				if k >= 0 and k < MV.size(): d.play(MV[k])
func _process(dt: float) -> void:
	dt = minf(dt, .1); n += 1; d.tick(dt)
	if not d.ap.is_playing(): d.play("idle")
	if spin: yaw += dt * 30.0
	var k := 1.0 - exp(-10.0 * dt); y = lerpf(y, yaw, k); p = lerpf(p, pit, k); dd = lerpf(dd, dist, k); shift = lerpf(shift, .42 if both else 0.0, k)
	view([y, p, dd, 0, lerpf(.9565, 1.35, clampf((6.0 - dd) / 4.0, 0, 1)), 0], shift)
	var w := get_viewport().get_visible_rect().size; pic_.modulate.a = shift / .42; pic_.visible = shift > .01; lay(pic_, w, -.42)
	for q in 2: names[q].modulate.a = pic_.modulate.a; names[q].position = Vector2(w.x * .5 + (-.42 if q == 0 else .42) * w.y - names[q].size.x * .5, w.y - 44.0)
	info.position = Vector2(24, 14)
func press(k: int) -> void: var e := InputEventKey.new(); e.keycode = k; e.pressed = true; Input.parse_input_event(e)
func snap(s: String) -> void: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://shot/%s.png" % s))
func check() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); await get_tree().create_timer(.8).timeout; await snap("pc_0"); var c := 0
	for q: Array in [[KEY_2, "look"], [KEY_3, "reach"], [KEY_4, "bow"], [KEY_5, "flinch"], [KEY_1, "idle"]]:
		press(q[0]); var n0 := n; var u := Time.get_ticks_usec(); await get_tree().create_timer(.9).timeout; c += 1; print("check %d: %s %s, %.0f pictures a second" % [c, d.cur, "OK" if q[1] == d.cur else "WRONG", (n - n0) * 1e6 / (Time.get_ticks_usec() - u)])
	press(KEY_C); await get_tree().create_timer(.6).timeout; print("check drawing hidden: ", "OK" if not both and not pic_.visible else "WRONG")
	var y0 := yaw; var d0 := dist; var m := InputEventMouseMotion.new(); m.relative = Vector2(200, 40); m.button_mask = MOUSE_BUTTON_MASK_LEFT; Input.parse_input_event(m); var w := InputEventMouseButton.new(); w.button_index = MOUSE_BUTTON_WHEEL_UP; w.pressed = true; for q in 6: Input.parse_input_event(w.duplicate())
	await get_tree().create_timer(.7).timeout; await snap("pc_1"); print("check drag turned %.0f, scroll zoomed %.1f to %.1f" % [yaw - y0, d0, dist]); var y1 := yaw; press(KEY_SPACE); await get_tree().create_timer(.5).timeout; print("check turns by itself: ", "OK" if yaw > y1 + 5 else "WRONG"); press(KEY_F); await get_tree().create_timer(.8).timeout; print("check back to the front: ", "OK" if fposmod(y + 1.0, 360.0) < 2.0 and absf(dist - 9.0) < .01 else "WRONG")
	print("memory for pictures %.0f MB, triangles %d" % [RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576.0, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)]); get_tree().quit()
