extends "res://main.gd"
## The Hollow Dark, live. Down here it runs backwards: the giants are bare and every hit leaves the heroes' colour on them.
## "The Hand only lifts what is painted", so paint a giant completely and hold on.
var hand_o: Node3D
var hand_p: Node3D
var black: ColorRect
var riders: Array[Node3D] = []
func _init() -> void: C = 12; R = 9
func board() -> void:
	var rng := RandomNumberGenerator.new(); rng.seed = 11; var ftex := tex("t7d-hollow")
	for y in R:
		for x in C:
			var e := pow((x - (C - 1) / 2.0) / (C / 2.0), 2) + pow((y - (R - 1) / 2.0) / (R / 2.0), 2)
			if e > 1.32 or (e > 0.95 and rng.randf() < 0.5): continue
			var hh := rng.randf_range(0.5, 1.5); var b := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3(0.965, hh, 0.965); b.mesh = bm; var m := StandardMaterial3D.new(); m.albedo_texture = ftex; m.uv1_triplanar = true; m.uv1_scale = Vector3(0.3, 0.3, 0.3); m.uv1_offset = Vector3(rng.randf(), rng.randf(), rng.randf()); m.albedo_color = Color.from_hsv(0.09, 0.12, rng.randf_range(0.5, 0.75)); m.roughness = 0.95; b.material_override = m
			b.position = at(x + 0.5, y + 0.5) + Vector3(0, -hh / 2.0 - rng.randf() * 0.05, 0); b.rotation = Vector3(rng.randf_range(-0.014, 0.014), 0, rng.randf_range(-0.014, 0.014)); add_child(b)
	var fl := StaticBody3D.new(); var cs := CollisionShape3D.new(); var bs := BoxShape3D.new(); bs.size = Vector3(C, 1, R); cs.shape = bs; cs.position.y = -0.5; fl.add_child(cs); add_child(fl)
	for s in [[Vector3(0, 1, R / 2.0 - 0.7), Vector3(C, 6, 0.1)], [Vector3(C / 2.0 - 1.5, 1, 0), Vector3(0.1, 6, R)]]:
		var w := CollisionShape3D.new(); var ws := BoxShape3D.new(); ws.size = s[1]; w.shape = ws; w.position = s[0]; fl.add_child(w)
func lights() -> void:
	super.lights()
	for c in get_children(): if c is Light3D and c != hit_light: c.queue_free()
	var k := SpotLight3D.new(); k.position = Vector3(-5.0, 13.5, 8.5); add_child(k); k.look_at(Vector3(0.3, 0.8, -0.6)); k.light_color = Color(1, 0.95, 0.86); k.light_energy = 16; k.spot_range = 40; k.spot_angle = 25; k.spot_angle_attenuation = 1.3; k.spot_attenuation = 0.5; k.shadow_enabled = true; k.light_size = 0.2; k.shadow_bias = 0.04; k.shadow_normal_bias = 1.2
	var r := DirectionalLight3D.new(); add_child(r); r.rotation = Vector3(deg_to_rad(-14), deg_to_rad(158), 0); r.light_color = Color(0.7, 0.78, 0.95); r.light_energy = 0.35
	var f := DirectionalLight3D.new(); add_child(f); f.rotation = Vector3(deg_to_rad(-18), deg_to_rad(-20), 0); f.light_color = Color(0.85, 0.88, 1.0); f.light_energy = 0.13
	env.ambient_light_energy = 0.02; env.background_color = Color.BLACK
func giant(k: String, n: String, x: float, y: float, h: float, lift := 0.0) -> void:
	piece(k, [n], x, y, h, false); pieces[k].g.position.y += lift; pieces[k].home = pieces[k].g.position; pieces[k].lift = lift
	for m in pieces[k].ms: m.material_override.set_shader_parameter("stain", 1.0); m.material_override.set_shader_parameter("emis", 0.05)
func _ready() -> void:
	for a in OS.get_cmdline_user_args(): mode = a
	noise = img("noise"); noise.convert(Image.FORMAT_L8); noise_tex = ImageTexture.create_from_image(noise)
	var s := Time.get_ticks_msec(); lights(); board()
	giant("burden", "burden", 6.3, 3.1, 5.6); giant("moon", "moontick", 14.2, -4.0, 5.4, 2.0); giant("mourn", "mourning", -2.0, -3.2, 6.4, 0.6); giant("veil", "veil", 8.6, -9.0, 6.0, 0.8)
	piece("smith", ["smith-back", "smith-strike"], 3.6, 5.6, 1.55); piece("wanderer", ["wanderer-back", "wanderer-strike"], 5.0, 6.5, 1.55); piece("widow", ["ashwidow-back", "ashwidow-strike"], 7.6, 6.3, 1.5); piece("reader", ["reader-back", "reader-strike"], 8.8, 5.3, 1.5)
	var fc := GPUParticlesCollisionBox3D.new(); fc.size = Vector3(C + 1, 1, R + 1); fc.position.y = -0.5; add_child(fc)
	hand_o = Node3D.new(); hand_o.add_child(relief("hand-open", 8.0, 0.14)); add_child(hand_o); hand_p = Node3D.new(); hand_p.add_child(relief("hand-pinch", 8.0, 0.14)); add_child(hand_p)
	for q in [hand_o, hand_p]: q.visible = false; q.get_child(0).material_override.set_shader_parameter("emis", 0.06)
	var cl := CanvasLayer.new(); add_child(cl); black = ColorRect.new(); black.color = Color(0, 0, 0, 1); black.set_anchors_preset(Control.PRESET_FULL_RECT); black.mouse_filter = Control.MOUSE_FILTER_IGNORE; cl.add_child(black); create_tween().tween_property(black, "color:a", 0.0, 1.2)
	cam = Camera3D.new(); cam.fov = 45; add_child(cam); view(0); print("built in %d ms" % (Time.get_ticks_msec() - s)); t0 = Time.get_ticks_usec(); dist = 21; pit = 24; look_y = 1.7
func view(tt: float) -> void:
	var k := ez(3.6, 7.4, tt); var k2 := ez(18.6, 21.4, tt); var az := lerpf(lerpf(-11, -7, ez(0, 4, tt)), 6, k) + lerpf(0, -9, k2); var el := lerpf(lerpf(5, 27, k), 13, k2); var d := lerpf(lerpf(10.5, 22.5, k), 24.5, k2) - ez(0, 3.6, tt) * 0.8; var l := Vector3(0.3, lerpf(lerpf(2.35, 1.95, k), 3.5, k2), lerpf(0.4, 0.0, k)); cam.fov = lerpf(50, 33, k)
	var ra := deg_to_rad(az); var re := deg_to_rad(el); cam.position = l + Vector3(sin(ra) * cos(re), sin(re), cos(ra) * cos(re)) * d; cam.look_at(l)
func strike(k: String, tx: float, ty: float, at_t: float, amt: float, col: Color) -> void:
	if once(k + "s%d" % int(at_t), at_t): pose(k, 1); hop(k, tx, ty)
	if once(k + "h%d" % int(at_t), at_t + 0.34): hit("burden", amt, Color(0.5, 0.08, 0.06), col, 1.7)
	if once(k + "b%d" % int(at_t), at_t + 0.95): pose(k, 0); var h: Vector3 = pieces[k].home; hop(k, h.x + C / 2.0, h.z + R / 2.0)
func _process(dt: float) -> void:
	t += dt; frames += 1
	if free_cam: var a := deg_to_rad(yaw); var e := deg_to_rad(pit); var l := Vector3(0.2, look_y, 0.1); cam.fov = lerpf(cam.fov, want_fov, 1.0 - exp(-6.0 * dt)); cam.position = cam.position.lerp(l + Vector3(sin(a) * cos(e), sin(e), cos(a) * cos(e)) * dist, 1.0 - exp(-10.0 * dt)); cam.look_at(l)
	else: view(t)
	for i in 4: var q: Node3D = pieces[["burden", "moon", "mourn", "veil"][i]].g; q.rotation.z = sin(t * (0.5 + i * 0.13) + i) * 0.012; q.rotation.x = sin(t * (0.7 - i * 0.1) + i * 2.0) * 0.014
	pieces["moon"].g.position.y = pieces["moon"].home.y + sin(t * 0.6) * 0.18
	if once("r", 7.2): for q in [[4, 6], [5, 7], [6, 6], [3, 6], [4, 7], [6, 7], [3, 7], [5, 5]]: ring(q[0], q[1], Color(0.5, 0.82, 1.0))
	if once("dice", 7.7): throw_dice(5)
	strike("wanderer", 5.6, 4.7, 9.6, 0.24, Color(0.34, 0.03, 0.05))
	if once("undice", 11.2):
		for b in dice: b.freeze = true; create_tween().tween_property(b.get_child(0), "scale", Vector3.ONE * 0.01, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
	if once("cr", 11.0): clear_rings(); for q in [[2, 4], [3, 4], [4, 4], [2, 5], [3, 5], [4, 5]]: ring(q[0], q[1], Color(1.0, 0.36, 0.24))
	if once("up", 12.1): create_tween().set_trans(Tween.TRANS_SINE).tween_property(pieces["burden"].g, "position", pieces["burden"].home + Vector3(-0.3, 0.55, 0.2), 0.45)
	if once("dn", 12.6): create_tween().set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_IN).tween_property(pieces["burden"].g, "position", pieces["burden"].home + Vector3(-0.7, 0, 0.7), 0.16)
	if once("bh", 12.77): hit("smith", 0.55, Color(0.8, 0.8, 0.85), Color(0.12, 0.2, 0.17), 1.0); hit_light.light_color = Color(1, 1, 1)
	if once("bk", 13.5): clear_rings(); create_tween().set_trans(Tween.TRANS_SINE).tween_property(pieces["burden"].g, "position", pieces["burden"].home, 0.6)
	strike("widow", 7.0, 4.8, 14.3, 0.26, Color(0.3, 0.03, 0.08)); strike("reader", 7.6, 4.3, 15.6, 0.26, Color(0.36, 0.03, 0.04)); strike("smith", 5.0, 4.6, 16.9, 0.26, Color(0.34, 0.03, 0.05))
	if once("hold1", 18.3): hop("wanderer", 5.3, 3.9); hop("widow", 7.3, 3.9, 0.15); hop("reader", 6.7, 4.2, 0.3); hop("smith", 5.9, 4.25, 0.42)
	var top := 5.0
	if once("ho", 18.9): hand_o.position = pieces["burden"].home + Vector3(0, 13, 0.1); hand_o.visible = true; create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT).tween_property(hand_o, "position:y", top - 0.2, 1.5)
	if once("hp", 20.7):
		hand_o.visible = false; hand_p.visible = true; hand_p.position = pieces["burden"].home + Vector3(0, top - 0.2, 0.1)
		for k in ["wanderer", "widow", "reader", "smith"]: riders.append(pieces[k].g)
	if once("lift", 21.1):
		for n in riders + [pieces["burden"].g, hand_p]: create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN).tween_property(n, "position:y", n.position.y + 11.0, 3.2)
	if once("fade", 23.2): create_tween().tween_property(black, "color:a", 1.0, 0.9)
	if mode.begins_with("shot") and t >= float(mode.substr(4)): get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://shot_d%s.png" % mode.substr(4))); get_tree().quit()
	if mode == "film" and t > 24.4: get_tree().quit()
	if mode == "play" and once("again", 26.0): get_tree().reload_current_scene()
