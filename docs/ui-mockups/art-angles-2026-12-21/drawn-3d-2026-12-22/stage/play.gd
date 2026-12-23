extends "res://stage.gd"
## Look at them yourself: drag to turn, scroll to zoom, arrows change the model and the colours. "check" presses every key by itself.
const WHO := ["regent", "apology", "pilgrim", "board"]; const COL := ["white", "thread", "drenched", "gilded", "tide", "drowned", "bruise", "carnival", "ember", "reef", "altar", "night"]
const MV := {"regent": ["idle", "walk", "attack", "hit", "death", "rise"], "apology": ["idle", "walk", "attack", "hit", "death", "rise"], "pilgrim": ["idle", "walk", "attack", "hit", "ready"], "board": ["idle", "attack", "hit"]}
const LOOKS := {"white": "white", "thread": "red", "drenched": "red", "gilded": "gold", "tide": "sea", "reef": "sea", "bruise": "plum", "carnival": "plum", "night": "night"}
var i := 0; var ci := 0; var one := {}; var slab: Board; var W: World; var root: Node3D; var yaw := -20.0; var pit := 8.0; var dist := 8.0; var y := -20.0; var p := 8.0; var dd := 8.0; var spin := false; var info: Label; var n := 0; var top := true
func _ready() -> void:
	for a in OS.get_cmdline_user_args(): var q := a.split("=", true, 1); A[q[0]] = q[1] if q.size() > 1 else true
	setup(Vector2i(1920, 1080), true); sun.directional_shadow_max_distance = 60.0; root = Node3D.new(); add_child(root); slab = Board.new(); slab.bare = true; root.add_child(slab); slab.piece("slab", 0.0, 2.6).scale = Vector3(1.5, 1, 1.5)
	for k in 3: var m := Drawn.new(WHO[k], 2048); root.add_child(m); one[WHO[k]] = m; m.play("idle")
	one.apology.position.z = .2; W = World.new(); add_child(W); W.slab.visible = false; W.apo.position = W.at(8.6, 5); W.reg.position = W.at(6.4, 1); W.blocks[1].position = W.at(8, 0); W.blocks[2].position = W.at(10, 2); W.blocks[0].position = W.at(1, 0); W.h[0].position = W.at(3.6, 5.1); W.h[1].position = W.at(4.1, 1.5); W.h[2].position = W.at(2.2, 3.4)
	var c := CanvasLayer.new(); add_child(c); info = Label.new(); c.add_child(info); info.position = Vector2(24, 18); info.add_theme_font_size_override("font_size", 20); info.add_theme_color_override("font_color", Color(.9, .88, .8, .9)); show_(); 
	if A.has("check"): check()
func show_() -> void:
	var w: String = WHO[i]; root.visible = w != "board"; W.visible = not root.visible; for k: String in one: one[k].visible = k == w
	var s: String = COL[ci]; dist = {"regent": 8.2, "apology": 7.4, "pilgrim": 5.6, "board": 20.0}[w] if top else dist; pit = 26.0 if w == "board" and top else pit; top = false
	if w == "board": W.bd.look(LOOKS.get(s, "paper")); W.reg.paint(s); W.apo.paint(COL[(ci + 3) % 11] if ci and ci < 11 else s); for k in 3: W.h[k].paint(COL[(ci + 4 + k * 2) % 11] if ci and ci < 11 else s)
	else: slab.look("night" if s == "night" else "paper"); one[w].paint(s)
	info.text = "Drag: look around   Scroll: zoom   Up/Down: change model   Left/Right: change colours   Space: turn by itself\n" + "   ".join(range(MV[w].size()).map(func(k: int) -> String: return "%d %s" % [k + 1, MV[w][k]])) + "   H: hide this   Esc: close\n%s, colour version: %s" % [w, s]
func cast() -> Array: return W.all() if WHO[i] == "board" else [one[WHO[i]]]
func _input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT: yaw -= e.relative.x * .3; pit = clampf(pit + e.relative.y * .25, -3, 80)
	elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_WHEEL_UP: dist = maxf(dist * .93, 1.6)
	elif e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_WHEEL_DOWN: dist = minf(dist * 1.07, 34.0)
	elif e is InputEventPanGesture: dist = clampf(dist * (1.0 + e.delta.y * .03), 1.6, 34.0)
	elif e is InputEventMagnifyGesture: dist = clampf(dist / e.factor, 1.6, 34.0)
	elif e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_RIGHT: ci = (ci + 1) % COL.size(); show_()
			KEY_LEFT: ci = (ci + COL.size() - 1) % COL.size(); show_()
			KEY_DOWN: i = (i + 1) % 4; top = true; show_()
			KEY_UP: i = (i + 3) % 4; top = true; show_()
			KEY_SPACE: spin = not spin
			KEY_H: info.visible = not info.visible
			KEY_ESCAPE: get_tree().quit()
			_:
				var k: int = e.keycode - KEY_1
				if k >= 0 and k < MV[WHO[i]].size(): for m: Drawn in cast(): m.play(MV[WHO[i]][k])
func _process(dt: float) -> void:
	dt = minf(dt, .1); n += 1
	for m: Drawn in cast():
		m.tick(dt)
		if not m.ap.is_playing() and m.cur != "death" and m.cur != "": m.play("idle")
	if spin: yaw += dt * 30.0
	var k := 1.0 - exp(-10.0 * dt); y = lerpf(y, yaw, k); p = lerpf(p, pit, k); dd = lerpf(dd, dist, k); var h: float = {"regent": 1.3, "apology": 1.05, "pilgrim": 1.0, "board": .5}[WHO[i]]; var hi: float = {"regent": 2.0, "apology": 1.5, "pilgrim": 1.4, "board": 1.2}[WHO[i]]; aim([y, p, dd, 0, lerpf(h, hi, clampf((5.0 - dd) / 3.0, 0, 1)), 0]); sun.rotation_degrees = Vector3(-40, y - 38, 0)
func press(k: int) -> void: var e := InputEventKey.new(); e.keycode = k; e.pressed = true; Input.parse_input_event(e)
func check() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); var c := 0
	for q: Array in [[KEY_3, "attack"], [KEY_RIGHT, ""], [KEY_4, "hit"], [KEY_DOWN, ""], [KEY_6, "rise"], [KEY_RIGHT, ""], [KEY_5, "death"], [KEY_DOWN, ""], [KEY_5, "ready"], [KEY_RIGHT, ""], [KEY_RIGHT, ""], [KEY_3, "attack"], [KEY_DOWN, ""], [KEY_2, "attack"], [KEY_RIGHT, ""]]:
		press(q[0]); var n0 := n; var u := Time.get_ticks_usec(); await get_tree().create_timer(.9).timeout; c += 1; var a: String = cast()[0].cur; print("check %d: %s, %s, playing %s %s, %.0f pictures a second" % [c, WHO[i], COL[ci], a, "OK" if q[1] == "" or q[1] == a else "WRONG", (n - n0) * 1e6 / (Time.get_ticks_usec() - u)])
		await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://shot/pc_%02d.png" % c))
	var y0 := yaw; var d0 := dist; var d := InputEventMouseMotion.new(); d.relative = Vector2(200, 40); d.button_mask = MOUSE_BUTTON_MASK_LEFT; Input.parse_input_event(d); var w := InputEventMouseButton.new(); w.button_index = MOUSE_BUTTON_WHEEL_UP; w.pressed = true; for q in 6: Input.parse_input_event(w.duplicate())
	await get_tree().create_timer(.6).timeout; print("check drag turned %.0f, scroll zoomed %.1f to %.1f" % [yaw - y0, d0, dist]); get_tree().quit()
