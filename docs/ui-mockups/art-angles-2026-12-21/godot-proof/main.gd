extends Node3D
## The carved board running live in Godot 4.6 (Forward+): cut-out paintings with real depth, real lights,
## paint loss in a shader, and dice thrown with physics.
var C := 10
var R := 7
var noise: Image
var noise_tex: ImageTexture
var cam: Camera3D
var env: Environment
var pieces := {}
var t := 0.0
var frames := 0
var t0 := 0
var dice: Array[RigidBody3D] = []
var rings: Array[MeshInstance3D] = []
var hit_light: OmniLight3D
var done := {}
var mode := "play"
var yaw := 0.0
var pit := 27.0
var dist := 17.0
var free_cam := false
var want_fov := 30.0
var look_y := 0.75
var floor_t := "t19-greystone"
var back_t := "b20-moor"
var rim_c := Color(1.0, 0.32, 0.26)

func at(x: float, y: float) -> Vector3: return Vector3(x - C / 2.0, 0, y - R / 2.0)
func img(n: String) -> Image: return Image.load_from_file(ProjectSettings.globalize_path("res://a/%s.png" % n))
func tex(n: String) -> ImageTexture:
	var i := img(n); i.generate_mipmaps(); return ImageTexture.create_from_image(i)

func relief(n: String, h: float, thick := 0.3) -> MeshInstance3D:
	var col := img(n); var dep := img(n + "_d"); var s := 260.0 / maxi(col.get_width(), col.get_height())
	var w := int(col.get_width() * s); var hh := int(col.get_height() * s)
	var a := col.duplicate() as Image; a.resize(w, hh, Image.INTERPOLATE_BILINEAR); a.convert(Image.FORMAT_RGBA8); var ad := a.get_data()
	dep.resize(w, hh, Image.INTERPOLATE_BILINEAR); dep.convert(Image.FORMAT_L8); var dd := dep.get_data()
	var y0 := hh; var y1 := 0
	for y in hh:
		for x in w:
			if ad[(y * w + x) * 4 + 3] > 110: y0 = mini(y0, y); y1 = maxi(y1, y)
	var fx0 := w; var fx1 := 0
	for y in range(int(y1 - (y1 - y0) * 0.12), y1 + 1):
		for x in w:
			if ad[(y * w + x) * 4 + 3] > 110: fx0 = mini(fx0, x); fx1 = maxi(fx1, x)
	var cx := (fx0 + fx1) / 2.0; var u := 1.0 / (y1 - y0)
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_smooth_group(0)
	var id := PackedInt32Array(); id.resize(w * hh); id.fill(-1); var cnt := 0
	for y in hh - 1:
		for x in w - 1:
			if ad[(y * w + x) * 4 + 3] > 12 or ad[(y * w + x + 1) * 4 + 3] > 12 or ad[((y + 1) * w + x) * 4 + 3] > 12 or ad[((y + 1) * w + x + 1) * 4 + 3] > 12:
				var q := [y * w + x, y * w + x + 1, (y + 1) * w + x, (y + 1) * w + x + 1]
				for i in q:
					if id[i] < 0:
						id[i] = cnt; cnt += 1
						var px: int = i % w; var py: int = i / w
						st.set_uv(Vector2((px + 0.5) / w, (py + 0.5) / hh)); st.add_vertex(Vector3((px - cx) * u * h, (y1 - py) * u * h, dd[i] / 255.0 * h * thick))
				for i in [q[0], q[1], q[2], q[1], q[3], q[2]]: st.add_index(id[i])
	st.generate_normals()
	var m := MeshInstance3D.new(); m.mesh = st.commit(); var mat := ShaderMaterial.new(); mat.shader = load("res://piece.gdshader")
	mat.set_shader_parameter("map", tex(n)); mat.set_shader_parameter("bare", tex(n + "_b")); mat.set_shader_parameter("nz", noise_tex); m.material_override = mat
	# lookup so that "40 % of the paint gone" is really 40 % of the piece
	var q2 := PackedFloat32Array()
	for y in range(0, hh, 2):
		for x in range(0, w, 2):
			if ad[(y * w + x) * 4 + 3] > 110: q2.append(noise.get_pixel(int(fposmod(float(x) / w * 0.62 + 0.13, 1.0) * 1023), int(fposmod(float(y) / hh * 0.62 + 0.13, 1.0) * 1023)).r)
	q2.sort(); m.set_meta("lut", q2); m.set_meta("foot", (fx1 - fx0) * u * h / 2.0); return m

func piece(key: String, poses: Array, x: float, y: float, h: float, disc := true) -> Node3D:
	var g := Node3D.new(); g.position = at(x, y); add_child(g); var ms := []
	for n in poses:
		var m := relief(n, h); m.position.y = 0.07 if disc else -0.1; m.visible = ms.is_empty(); g.add_child(m); ms.append(m)
	if disc:
		var r := clampf(ms[0].get_meta("foot") * 1.02, 0.33, 1.0); var d := MeshInstance3D.new(); var cm := CylinderMesh.new(); cm.top_radius = r; cm.bottom_radius = r * 1.04; cm.height = 0.08; cm.radial_segments = 64; d.mesh = cm
		var sm := StandardMaterial3D.new(); sm.albedo_color = Color(0.02, 0.018, 0.02); sm.roughness = 0.3; d.material_override = sm; d.position = Vector3(0, 0.04, h * 0.1); g.add_child(d)
	var bdy := StaticBody3D.new(); var ccs := CollisionShape3D.new(); var cy := CylinderShape3D.new(); cy.height = 1.2; cy.radius = clampf(ms[0].get_meta("foot"), 0.3, 1.0); ccs.shape = cy; ccs.position.y = 0.6; bdy.add_child(ccs); g.add_child(bdy)
	pieces[key] = {g = g, ms = ms, peel = 0.0, home = g.position}; return g

func set_peel(k: String, v: float) -> void:
	pieces[k].peel = v
	for m in pieces[k].ms:
		var l: PackedFloat32Array = m.get_meta("lut"); m.material_override.set_shader_parameter("pk", -0.02 if v <= 0.001 else 1.02 if v >= 0.999 else l[int(v * (l.size() - 1))])
func pose(k: String, i: int) -> void:
	for j in pieces[k].ms.size(): pieces[k].ms[j].visible = j == mini(i, pieces[k].ms.size() - 1)
func flash(k: String, c: Color, d := 0.35) -> void:
	for m in pieces[k].ms:
		m.material_override.set_shader_parameter("flash", c); create_tween().tween_method(func(q: Color): m.material_override.set_shader_parameter("flash", q), c, Color.BLACK, d)

func std(n: String, uvs: float, rough := 0.8) -> StandardMaterial3D:
	var m := StandardMaterial3D.new(); m.albedo_texture = tex(n); m.roughness = rough; m.uv1_scale = Vector3(uvs, uvs, uvs); m.normal_enabled = false; return m

func board() -> void:
	var rng := RandomNumberGenerator.new(); rng.seed = 7; var ftex := tex(floor_t)
	for y in R:
		for x in C:
			var b := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3(0.965, 0.3, 0.965); b.mesh = bm; var m := StandardMaterial3D.new(); m.albedo_texture = ftex; m.uv1_triplanar = true; m.uv1_scale = Vector3(0.33, 0.33, 0.33); m.uv1_offset = Vector3(rng.randf(), rng.randf(), rng.randf()); m.albedo_color = Color.from_hsv(0.06, 0.1, rng.randf_range(0.42, 0.72)); m.roughness = rng.randf_range(0.55, 0.85); b.material_override = m
			b.position = at(x + 0.5, y + 0.5) + Vector3(0, -0.15 - rng.randf() * 0.02, 0); b.rotation = Vector3(rng.randf_range(-0.006, 0.006), 0, rng.randf_range(-0.006, 0.006)); add_child(b)
	for s in [[Vector3(0, -0.12, -R / 2.0 - 0.17), Vector3(C + 0.68, 0.55, 0.34)], [Vector3(0, -0.12, R / 2.0 + 0.17), Vector3(C + 0.68, 0.55, 0.34)], [Vector3(-C / 2.0 - 0.17, -0.12, 0), Vector3(0.34, 0.55, R)], [Vector3(C / 2.0 + 0.17, -0.12, 0), Vector3(0.34, 0.55, R)]]:
		var b := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = s[1]; b.mesh = bm; b.position = s[0]; var m := std("t8b-rim", 0.4, 0.4); m.uv1_triplanar = true; b.material_override = m; add_child(b)
	var tb := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(60, 40); tb.mesh = pm; tb.position = Vector3(0, -1.0, 0); var tm := StandardMaterial3D.new(); tm.albedo_color = Color(0.02, 0.016, 0.014); tm.roughness = 0.45; tb.material_override = tm; tb.layers = 2; add_child(tb)
	var bd := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(44, 18.3); bd.mesh = qm; bd.position = Vector3(0, 2.6, -12.5); var bmm := StandardMaterial3D.new(); bmm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; bmm.albedo_texture = tex(back_t); bmm.albedo_color = Color(1.0, 0.92, 0.92); bd.material_override = bmm; add_child(bd)
	var fl := StaticBody3D.new(); var cs := CollisionShape3D.new(); var bs := BoxShape3D.new(); bs.size = Vector3(C, 1, R); cs.shape = bs; cs.position.y = -0.5; fl.add_child(cs); add_child(fl)
	for s in [[Vector3(0, 1, -R / 2.0), Vector3(C, 6, 0.1)], [Vector3(0, 1, R / 2.0), Vector3(C, 6, 0.1)], [Vector3(-C / 2.0, 1, 0), Vector3(0.1, 6, R)], [Vector3(C / 2.0, 1, 0), Vector3(0.1, 6, R)]]:
		var w := CollisionShape3D.new(); var ws := BoxShape3D.new(); ws.size = s[1]; w.shape = ws; w.position = s[0]; fl.add_child(w)

func lights() -> void:
	var k := SpotLight3D.new(); k.position = Vector3(-6.5, 10.5, 8.5); add_child(k); k.look_at(Vector3(0.2, 0.4, -0.3)); k.light_color = Color(1, 0.86, 0.68); k.light_energy = 17; k.spot_range = 32; k.spot_angle = 30; k.spot_attenuation = 0.6; k.shadow_enabled = true; k.light_size = 0.25; k.shadow_bias = 0.04; k.shadow_normal_bias = 1.2
	var r := SpotLight3D.new(); r.position = Vector3(7.5, 6.5, -9.0); add_child(r); r.look_at(Vector3(0, 0.8, 0)); r.light_color = rim_c; r.light_energy = 4.0; r.spot_range = 30; r.spot_angle = 34; r.spot_attenuation = 0.6; r.shadow_enabled = true; r.light_cull_mask = 1
	var f := OmniLight3D.new(); f.position = Vector3(7, 5, 9); f.light_color = Color(0.5, 0.6, 0.85); f.light_energy = 0.7; f.omni_range = 26; add_child(f)
	hit_light = OmniLight3D.new(); hit_light.omni_range = 6; hit_light.light_energy = 0; hit_light.light_cull_mask = 1; hit_light.light_color = Color(1, 0.55, 0.35); add_child(hit_light)
	env = Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(0.004, 0.003, 0.004); env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(0.5, 0.45, 0.55); env.ambient_light_energy = 0.05
	env.tonemap_mode = Environment.TONE_MAPPER_ACES; env.tonemap_exposure = 1.0; env.ssao_enabled = true; env.ssao_radius = 0.7; env.ssao_intensity = 3.0; env.ssr_enabled = false; env.glow_enabled = true; env.glow_intensity = 0.3; env.glow_bloom = 0.04; env.glow_hdr_threshold = 1.0
	env.volumetric_fog_enabled = false; env.volumetric_fog_density = 0.003; env.volumetric_fog_albedo = Color(0.7, 0.6, 0.6); env.volumetric_fog_length = 40
	var we := WorldEnvironment.new(); we.environment = env; add_child(we)

func ring(x: int, y: int, c: Color) -> void:
	var m := MeshInstance3D.new(); var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var s := 0.41; var w := 0.045
	for r in [[-s, -s, s, -s + w], [-s, s - w, s, s], [-s, -s + w, -s + w, s - w], [s - w, -s + w, s, s - w]]:
		for p in [Vector3(r[0], 0, r[1]), Vector3(r[2], 0, r[1]), Vector3(r[2], 0, r[3]), Vector3(r[0], 0, r[1]), Vector3(r[2], 0, r[3]), Vector3(r[0], 0, r[3])]: st.set_normal(Vector3.UP); st.add_vertex(p)
	m.mesh = st.commit(); var sm := StandardMaterial3D.new(); sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; sm.albedo_color = c; sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; sm.cull_mode = BaseMaterial3D.CULL_DISABLED; m.material_override = sm; m.position = at(x + 0.5, y + 0.5) + Vector3(0, 0.02, 0); m.scale = Vector3.ONE * 0.01; add_child(m); rings.append(m)
	create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).tween_property(m, "scale", Vector3.ONE, 0.3).set_delay(rings.size() * 0.03)
func clear_rings() -> void:
	for r in rings: r.queue_free()
	rings.clear()

func die_mesh() -> ArrayMesh:
	var bm := BoxMesh.new(); bm.size = Vector3.ONE * 2; bm.subdivide_depth = 14; bm.subdivide_width = 14; bm.subdivide_height = 14; var arr := bm.surface_get_arrays(0); var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]; var nn: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]
	for i in v.size():
		var p := v[i]; var c := p.clamp(Vector3.ONE * -0.78, Vector3.ONE * 0.78); var d := (p - c); var dir := d.normalized() if d.length() > 0.001 else nn[i]; v[i] = (c + dir * 0.22) * 0.17; nn[i] = dir
	arr[Mesh.ARRAY_VERTEX] = v; arr[Mesh.ARRAY_NORMAL] = nn; arr[Mesh.ARRAY_TANGENT] = null; var am := ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr); return am
func throw_dice(sd := 11, sym := false) -> void:
	var me := die_mesh(); var rng := RandomNumberGenerator.new(); rng.seed = sd
	for i in 5:
		var b := RigidBody3D.new(); var m := MeshInstance3D.new(); m.mesh = me; var sm := ShaderMaterial.new(); sm.shader = load("res://die.gdshader"); m.material_override = sm
		if sym: sm.set_shader_parameter("use_sym", true); sm.set_shader_parameter("sym", tex("symbols"))
		b.add_child(m); var cs := CollisionShape3D.new(); var bs := BoxShape3D.new(); bs.size = Vector3.ONE * 0.33; cs.shape = bs; b.add_child(cs); b.mass = 0.4; b.angular_damp = 0.6
		var pm := PhysicsMaterial.new(); pm.friction = 0.7; pm.bounce = 0.32; b.physics_material_override = pm; add_child(b); b.position = Vector3(-4.3 + rng.randf() * 0.5, 2.1 + i * 0.36, 2.7 - i * 0.12); b.rotation = Vector3(rng.randf() * 6, rng.randf() * 6, rng.randf() * 6); b.linear_velocity = Vector3(rng.randf_range(4.6, 7.6), 0.4, rng.randf_range(-0.7, 0.2)); b.angular_velocity = Vector3(rng.randf_range(-14, 14), rng.randf_range(-14, 14), rng.randf_range(-20, -8)); dice.append(b)

func shard() -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var p := [Vector3(-0.05, -0.02, 0.006), Vector3(0.01, -0.045, 0), Vector3(0.055, -0.005, 0.01), Vector3(0.02, 0.04, 0), Vector3(-0.035, 0.03, 0.008)]
	for i in 5:
		for v in [Vector3.ZERO, p[i], p[(i + 1) % 5]]: st.add_vertex(v * 0.85)
	st.generate_normals(); return st.commit()
func flakes(p: Vector3, c: Color, n := 260) -> void:
	for w in [[c, n], [Color(0.7, 0.67, 0.6), n / 4]]:
		var g := GPUParticles3D.new(); g.amount = w[1]; g.lifetime = 7.0; g.one_shot = true; g.explosiveness = 1.0; g.fixed_fps = 60; g.position = p; g.visibility_aabb = AABB(Vector3(-8, -5, -8), Vector3(16, 12, 16)); var pm := ShaderMaterial.new(); pm.shader = load("res://flakes.gdshader"); g.process_material = pm
		var q := shard(); var sm := StandardMaterial3D.new(); sm.albedo_color = w[0]; sm.cull_mode = BaseMaterial3D.CULL_DISABLED; sm.roughness = 0.45; g.draw_pass_1 = q; g.material_override = sm; add_child(g); g.emitting = true
func hit(k: String, amount: float, c: Color, paint: Color, h: float) -> void:
	var p: Vector3 = pieces[k].g.position + Vector3(0, h, 0.5); flash(k, c); hit_light.position = p + Vector3(0, 0, 0.7); hit_light.light_energy = 5; create_tween().tween_property(hit_light, "light_energy", 0.0, 0.4); flakes(p, paint)
	var a: float = pieces[k].peel; create_tween().tween_method(func(v: float): set_peel(k, v), a, a + amount, 0.7).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	var g: Node3D = pieces[k].g; var b := g.position; var tw := create_tween(); tw.tween_property(g, "position", b + Vector3(0.12 if h > 1.2 else -0.1, 0, -0.1 if h > 1.2 else 0.16), 0.06); tw.tween_property(g, "position", b, 0.25)
func hop(k: String, x: float, y: float, d := 0.0) -> void:
	var g: Node3D = pieces[k].g; var tw := create_tween(); var a := [g.position]; tw.tween_interval(d + 0.001); tw.tween_callback(func(): a[0] = g.position)
	tw.tween_method(func(v: float): g.position = a[0].lerp(at(x, y), v) + Vector3(0, sin(v * PI) * 0.42, 0), 0.0, 1.0, 0.34)

func _ready() -> void:
	for a in OS.get_cmdline_user_args(): mode = a
	noise = img("noise"); noise.convert(Image.FORMAT_L8); noise_tex = ImageTexture.create_from_image(noise)
	var s := Time.get_ticks_msec(); lights(); board()
	piece("cairn", ["cairn"], 6.0, 2.6, 3.3); piece("smith", ["smith-back", "smith-strike"], 3.5, 4.5, 1.85); piece("wanderer", ["wanderer-back", "wanderer-strike"], 2.5, 5.5, 1.85); piece("curse", ["curse-back"], 8.5, 4.5, 1.85)
	piece("stones", ["p26-standing-stones"], 1.0, 1.4, 1.9, false); piece("gate", ["p24-gate"], 9.2, 1.2, 2.0, false)
	var fc := GPUParticlesCollisionBox3D.new(); fc.size = Vector3(C + 1, 1, R + 1); fc.position.y = -0.5; add_child(fc)
	cam = Camera3D.new(); cam.fov = 30; add_child(cam); view(0); print("built in %d ms" % (Time.get_ticks_msec() - s)); t0 = Time.get_ticks_usec()

func ez(a: float, b: float, x: float) -> float: var q := clampf((x - a) / (b - a), 0, 1); return q * q * q * (q * (6 * q - 15) + 10)
func view(tt: float) -> void:
	# 0-6 side-on, 6-9.5 rise to overview, 13-15.5 rise to the high view
	var k := ez(5.6, 8.8, tt); var k2 := ez(13.0, 15.4, tt); var az := lerpf(0, -8, k) + lerpf(0, 14, k2) + sin(tt * 0.5) * 0.8; var el := lerpf(lerpf(6, 27, k), 55, k2); var dist := lerpf(lerpf(14.2, 17.0, k), 17.6, k2) - ez(1.2, 5.2, tt) * 0.9 * (1 - k); var look := Vector3(0.2, lerpf(lerpf(1.55, 0.75, k), 0.0, k2), 0.1)
	var ra := deg_to_rad(az); var re := deg_to_rad(el); cam.position = look + Vector3(sin(ra) * cos(re), sin(re), cos(ra) * cos(re)) * dist; cam.look_at(look)
func once(k: String, at_t: float) -> bool:
	if t >= at_t and not done.has(k): done[k] = true; return true
	return false
func _process(dt: float) -> void:
	t += dt; frames += 1
	if free_cam:
		var a := deg_to_rad(yaw); var e := deg_to_rad(pit); var l := Vector3(0.2, look_y, 0.1); cam.fov = lerpf(cam.fov, want_fov, 1.0 - exp(-6.0 * dt)); cam.position = cam.position.lerp(l + Vector3(sin(a) * cos(e), sin(e), cos(a) * cos(e)) * dist, 1.0 - exp(-10.0 * dt)); cam.look_at(l)
	else: view(t)
	if mode == "bench":
		if t > 1.0 and not done.has("b"): done["b"] = true; frames = 0; t0 = Time.get_ticks_usec()
		if t > 6.0: print("bench: %.1f frames a second at %s on %s" % [frames / ((Time.get_ticks_usec() - t0) / 1e6), get_viewport().get_visible_rect().size, RenderingServer.get_video_adapter_name()]); get_tree().quit()
	if once("dice", 0.7): throw_dice()
	if once("go", 2.9): pose("smith", 1); hop("smith", 4.5, 3.6)
	if once("h1", 3.24): hit("cairn", 0.34, Color(0.9, 0.35, 0.2), Color(0.3, 0.03, 0.04), 1.9)
	if once("back", 4.3): pose("smith", 0); hop("smith", 3.5, 4.5)
	if once("undice", 6.6):
		for b in dice: b.freeze = true; create_tween().tween_property(b.get_child(0), "scale", Vector3.ONE * 0.01, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
	if once("gone", 7.3):
		for b in dice: b.queue_free()
		dice.clear()
	if once("rings", 8.6):
		for q in [[2, 4], [3, 5], [4, 5], [4, 6], [3, 6], [1, 5], [2, 6], [1, 6], [3, 4]]: if not (q[0] == 3 and q[1] == 4): ring(q[0], q[1], Color(0.5, 0.82, 1.0))
	if once("red", 9.2):
		for q in [[4, 3], [5, 3], [6, 3], [4, 4], [5, 4], [6, 4]]: ring(q[0], q[1], Color(1.0, 0.36, 0.24))
	if once("w1", 10.0): hop("wanderer", 3.5, 5.5); hop("wanderer", 4.5, 5.5, 0.4)
	if once("w2", 11.0): pose("wanderer", 1); hop("wanderer", 5.0, 4.3)
	if once("h2", 11.34): hit("cairn", 0.3, Color(0.9, 0.35, 0.2), Color(0.3, 0.03, 0.04), 1.6)
	if once("w3", 12.2): pose("wanderer", 0); hop("wanderer", 4.5, 5.5)
	if once("c1", 13.2): hop("cairn", 5.6, 3.3)
	if once("h3", 13.56): hit("wanderer", 0.5, Color(0.8, 0.8, 0.9), Color(0.32, 0.03, 0.06), 1.0); hit("smith", 0.45, Color(0.8, 0.8, 0.9), Color(0.1, 0.22, 0.18), 1.0)
	if once("c2", 14.5): hop("cairn", 6.0, 2.6); clear_rings()
	if mode.begins_with("shot") and t >= float(mode.substr(4)): get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://shot_%s.png" % mode.substr(4))); get_tree().quit()
	if mode == "film" and t > 17.0: get_tree().quit()
	if mode == "low":
		if once("lo", 0.1): free_cam = true; yaw = -8; pit = 9; dist = 8.2; want_fov = 50.0; look_y = 1.65
		if once("lq", 12.6): get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://shot_low.png")); get_tree().quit()

func _unhandled_input(e: InputEvent) -> void:
	if mode != "play": return
	if e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT: free_cam = true; yaw -= e.relative.x * 0.25; pit = clampf(pit + e.relative.y * 0.2, 4, 78)
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_WHEEL_UP: free_cam = true; dist = maxf(8, dist - 0.5)
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_WHEEL_DOWN: free_cam = true; dist = minf(26, dist + 0.5)
	elif e is InputEventKey and e.pressed and e.keycode == KEY_SPACE: get_tree().reload_current_scene()
	elif e is InputEventKey and e.pressed and e.keycode == KEY_1: free_cam = true; yaw = 0; pit = 6; dist = 14; want_fov = 30.0; look_y = 1.3
	elif e is InputEventKey and e.pressed and e.keycode == KEY_2: free_cam = true; yaw = -8; pit = 27; dist = 17; want_fov = 30.0; look_y = 0.75
	elif e is InputEventKey and e.pressed and e.keycode == KEY_3: free_cam = true; yaw = 6; pit = 60; dist = 18; want_fov = 30.0; look_y = 0.0
	elif e is InputEventKey and e.pressed and e.keycode == KEY_4: free_cam = true; yaw = -8; pit = 9; dist = 8.2; want_fov = 50.0; look_y = 1.65
	elif e is InputEventKey and e.pressed and e.keycode == KEY_ESCAPE: get_tree().quit()
