extends "res://main.gd"
## Every boss already in the game with its own minions, live. Left / Right = next boss, click a monster = strike it.
static var idx := 0
static var film_t := 0.0
var P: Array
var foes: Array[String] = []
var heroes: Array[String] = []
var busy := false
var turn_n := 0
var lab: Label
func _init() -> void:
	if film_t == 0.0: for a in OS.get_cmdline_user_args(): if a.is_valid_int(): idx = int(a)
	P = JSON.parse_string(FileAccess.get_file_as_string("res://packs.json")); idx = posmod(idx, P.size())
	var p: Dictionary = P[idx]; floor_t = p.floor; back_t = p.back; rim_c = Color(p.rim[0], p.rim[1], p.rim[2])
func _ready() -> void:
	for a in OS.get_cmdline_user_args(): if not a.is_valid_int(): mode = a
	noise = img("noise"); noise.convert(Image.FORMAT_L8); noise_tex = ImageTexture.create_from_image(noise)
	var p: Dictionary = P[idx]; lights(); board(); env.ambient_light_energy = 0.16; for q in get_children(): if q is SpotLight3D and q.light_energy > 10.0: q.light_energy = 14.5
	var spots := [[2.7, 3.0], [8.1, 3.1], [1.1, 1.5], [9.3, 1.5]]
	piece("boss", [p.boss[0]], 5.45, 2.0, p.boss[1] * 0.94); foes.append("boss")
	for i in p.minions.size(): piece("m%d" % i, [p.minions[i][0]], spots[i][0], spots[i][1], p.minions[i][1] * 0.94); foes.append("m%d" % i)
	for i in 2: piece("h%d" % i, [p.heroes[i] + "-back", p.heroes[i] + "-strike"], [3.6, 6.7][i], 5.5, 1.8); heroes.append("h%d" % i)
	for i in p.props.size(): piece("p%d" % i, [p.props[i][0]], [0.7, 9.4][i], [4.4, 4.8][i], p.props[i][1] * 0.8, false)
	var fc := GPUParticlesCollisionBox3D.new(); fc.size = Vector3(C + 1, 1, R + 1); fc.position.y = -0.5; add_child(fc)
	cam = Camera3D.new(); cam.fov = 45; add_child(cam); pit = 27; dist = 17; view(0)
	var cl := CanvasLayer.new(); add_child(cl); lab = Label.new(); var f := SystemFont.new(); f.font_names = PackedStringArray(["Baskerville", "Georgia"]); lab.add_theme_font_override("font", f); lab.add_theme_font_size_override("font_size", 58); lab.add_theme_color_override("font_color", Color(0.92, 0.88, 0.8)); lab.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8)); lab.add_theme_constant_override("shadow_offset_y", 3)
	lab.text = p.name; lab.set_anchors_preset(Control.PRESET_BOTTOM_WIDE); lab.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; lab.offset_top = -104; lab.offset_bottom = -30; cl.add_child(lab)
	if mode == "play":
		var h := Label.new(); h.add_theme_font_override("font", f); h.add_theme_font_size_override("font_size", 24); h.add_theme_color_override("font_color", Color(0.7, 0.66, 0.6)); h.text = "Left / Right: next boss     Click a monster: strike     1 2 3 4: cameras     Drag: look around"; h.set_anchors_preset(Control.PRESET_TOP_WIDE); h.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; h.offset_top = 22; cl.add_child(h)
func view(tt: float) -> void:
	var k := ez(1.35, 2.75, tt) if mode != "play" else 0.0; var s := -1.0 if idx % 2 else 1.0
	var az := s * lerpf(-9 + tt * 1.6, 7 + tt * 0.9, k); var el := lerpf(7.5, 31, k); var d := lerpf(9.9 - tt * 0.28, 15.6 - tt * 0.18, k); var l := Vector3(0.1, lerpf(1.62, 0.75, k), lerpf(0.1, 0.0, k)); cam.fov = lerpf(46, 32, k)
	var ra := deg_to_rad(az); var re := deg_to_rad(el); cam.position = l + Vector3(sin(ra) * cos(re), sin(re), cos(ra) * cos(re)) * d; cam.look_at(l)
func strike(h: String, foe: String) -> void:
	if busy: return
	busy = true; var q: Vector3 = pieces[foe].g.position; var x := q.x + C / 2.0; var y := q.z + R / 2.0; var a: Vector3 = pieces[h].home
	pose(h, 1); hop(h, clampf(x + (0.9 if a.x > q.x else -0.9), 0.6, 9.4), y + 1.1); var big: bool = foe == "boss"
	get_tree().create_timer(0.35).timeout.connect(func(): hit(foe, 0.26 if big else 0.5, rim_c, Color(0.3, 0.05, 0.05), 1.7 if big else 1.0))
	get_tree().create_timer(1.1).timeout.connect(func(): pose(h, 0); hop(h, a.x + C / 2.0, a.z + R / 2.0))
	get_tree().create_timer(1.6).timeout.connect(func():
		if pieces[foe].peel >= 0.97: lift(foe)
		if foes.has("boss") and pieces["boss"].peel < 0.97:
			var b: Vector3 = pieces["boss"].home; hop("boss", b.x + C / 2.0 + (a.x - b.x) * 0.3, b.z + R / 2.0 + 0.9)
			get_tree().create_timer(0.36).timeout.connect(func(): hit(h, 0.2, Color(0.8, 0.8, 0.9), Color(0.25, 0.06, 0.06), 1.0))
			get_tree().create_timer(1.0).timeout.connect(func(): hop("boss", b.x + C / 2.0, b.z + R / 2.0); busy = false)
		else: busy = false)
func lift(k: String) -> void:
	foes.erase(k); var g: Node3D = pieces[k].g; var hh := 3.4; var top := 0.0
	for m in pieces[k].ms: top = maxf(top, m.get_aabb().end.y)
	var hd := relief("hand-pinch", hh, 0.25); add_child(hd); hd.position = g.position + Vector3(0, 9, 0.25); var tw := create_tween().set_trans(Tween.TRANS_SINE)
	tw.tween_property(hd, "position:y", top - 0.3, 1.0); tw.tween_interval(0.3); tw.tween_property(hd, "position:y", 11.0, 1.8).set_ease(Tween.EASE_IN); var tg := create_tween().set_trans(Tween.TRANS_SINE); tg.tween_interval(1.3); tg.tween_property(g, "position:y", 11.3 - top, 1.8).set_ease(Tween.EASE_IN); tg.tween_callback(g.hide); tg.tween_callback(hd.queue_free)
func _process(dt: float) -> void:
	t += dt; frames += 1; film_t += dt
	if free_cam: var a := deg_to_rad(yaw); var e := deg_to_rad(pit); var l := Vector3(0.2, look_y, 0.1); cam.fov = lerpf(cam.fov, want_fov, 1.0 - exp(-6.0 * dt)); cam.position = cam.position.lerp(l + Vector3(sin(a) * cos(e), sin(e), cos(a) * cos(e)) * dist, 1.0 - exp(-10.0 * dt)); cam.look_at(l)
	else: view(t if mode != "play" else 0.0)
	for k in foes:
		for m in pieces[k].ms: m.rotation.z = sin(t * 0.9 + k.hash() % 7) * 0.014; m.rotation.x = sin(t * 0.7 + k.hash() % 5) * 0.012
	if mode == "bench":
		if t > 1.0 and not done.has("b"): done["b"] = true; frames = 0; t0 = Time.get_ticks_usec()
		if t > 6.0: print("bench: %.1f frames a second at %s" % [frames / ((Time.get_ticks_usec() - t0) / 1e6), get_viewport().get_visible_rect().size]); get_tree().quit()
	if once("r", 2.5 if mode != "play" else 0.6): for q in [[3, 4], [2, 5], [4, 5], [2, 4], [4, 4], [3, 6], [1, 5], [5, 5]]: ring(q[0], q[1], Color(0.5, 0.82, 1.0))
	if mode != "play" and once("r2", 2.8): for q in [[4, 3], [5, 3], [6, 3], [5, 4]]: ring(q[0], q[1], Color(1.0, 0.36, 0.24))
	if mode == "demo":
		if once("d0", 0.05): free_cam = true; yaw = -10; pit = 19; dist = 12.6; want_fov = 37.0; look_y = 1.15; cam.fov = 37.0
		yaw += dt * 1.3
		if once("d1", 1.2): strike("h0", "m1")
		if once("d2", 4.6): strike("h1", "m1")
		if once("d3", 9.2): strike("h0", "boss")
		if t > 12.6: get_tree().quit()
	lab.modulate.a = clampf(minf(t * 4.0, (3.5 - t) * 5.0), 0, 1) if mode == "film" else 1.0
	if mode.begins_with("shot"):
		if t >= 0.6 and once("s1", 0.6): snap("eye")
		if t >= 3.3: snap("top"); step(1)
	if mode == "film" and t >= 3.5: step(1)
func snap(v: String) -> void: get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://shot_pk_%d_%s.png" % [idx, v]))
func step(d: int) -> void:
	if mode != "play" and idx + d >= P.size(): get_tree().quit(); return
	idx = posmod(idx + d, P.size()); get_tree().reload_current_scene()
func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and e.keycode == KEY_RIGHT: step(1); return
	if e is InputEventKey and e.pressed and e.keycode == KEY_LEFT: step(-1); return
	if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT:
		var o := cam.project_ray_origin(e.position); var q := PhysicsRayQueryParameters3D.create(o, o + cam.project_ray_normal(e.position) * 60); var r := get_world_3d().direct_space_state.intersect_ray(q)
		if r:
			for k in foes: if r.collider.get_parent() == pieces[k].g: turn_n += 1; strike(heroes[turn_n % 2], k); return
	super(e)
