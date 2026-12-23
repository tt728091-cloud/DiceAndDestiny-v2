extends "res://main.gd"
## The exploration map, live: tiles rise bare from the dark as you come near and take their colour from your steps.
## Click a neighbouring tile to walk. N switches day and night. Drag to look around, wheel to zoom, Space to start again.
const N := 9
const BITS := {moor = ["stump", "milestone", "p26-standing-stones", "p25-thorns"], root = ["dead-tree", "dead-tree", "stump", "p16-mushrooms"], bog = ["p16-mushrooms", "stump", "p17-fence"], sand = ["p20-ribs", "pillar", "p25-thorns"], rock = ["pillar", "p22-statue", "p26-standing-stones"], slate = ["p17-fence", "gallows", "dead-tree"]}
const TX := {moor = "t6-ash", root = "t18-roots", bog = "t14-blackwater", sand = "t12-redsand", rock = "t19-greystone", slate = "t1b-slate"}
const SEEDS := [[0, 0, "moor"], [-3, 1, "root"], [-1, 4, "bog"], [-2, -2, "rock"], [3, 1, "sand"], [1, -3, "slate"], [4, -3, "root"], [5, -1, "moor"], [2, 3, "bog"], [-5, 3, "sand"], [-4, -1, "slate"], [3, -6, "rock"], [0, 6, "root"], [-6, 5, "moor"], [7, -2, "slate"], [6, -6, "bog"], [5, 3, "root"], [8, -5, "sand"], [-2, -6, "bog"], [-7, 1, "rock"], [7, 1, "rock"]]
const BUILD := {Vector2i(0, 0): [["milestone", 0.9, 0.45, -0.35]], Vector2i(-1, 0): [["p15-well", 1.0, 0, -0.1]], Vector2i(1, -1): [["p24-gate", 1.6, 0.0, -0.2]], Vector2i(-1, -1): [["p26-standing-stones", 1.15, 0, -0.1]], Vector2i(-2, 1): [["p16-mushrooms", 1.0, 0, 0]], Vector2i(0, 1): [], Vector2i(1, 0): [], Vector2i(-1, 2): [["p18-cart", 0.9, 0, 0]], Vector2i(2, 0): [["p20-ribs", 1.0, 0.1, -0.35]], Vector2i(3, -1): [], Vector2i(3, 0): [["p22-statue", 1.35, 0.2, -0.3]], Vector2i(2, 1): [["gallows", 1.35, 0.1, -0.2]], Vector2i(4, -2): [["dead-tree", 1.5, -0.3, -0.35], ["stump", 0.6, 0.4, 0.3]], Vector2i(4, -3): [["dead-tree", 1.7, 0.1, -0.3], ["p16-mushrooms", 0.7, -0.4, 0.35]], Vector2i(3, -2): [["p25-thorns", 0.9, 0.2, -0.3]], Vector2i(2, -2): [["pillar", 1.4, -0.3, -0.3]], Vector2i(1, -2): [["p17-fence", 0.8, 0, -0.2]], Vector2i(5, -2): [["p16-mushrooms", 0.6, 0.35, 0.2]], Vector2i(4, 0): [["p20-ribs", 1.1, 0, 0]], Vector2i(5, -4): [["dead-tree", 1.6, 0, 0]], Vector2i(4, -4): [["p22-statue", 1.3, 0, 0]], Vector2i(3, -3): [["stump", 0.8, 0.2, 0]], Vector2i(-2, 0): [["stump", 0.8, 0, 0], ["dead-tree", 1.4, -0.4, -0.4]], Vector2i(-3, 1): [["dead-tree", 1.6, 0, 0]], Vector2i(-2, 2): [["p25-thorns", 0.9, 0, 0]], Vector2i(0, -2): [["p22-statue", 1.2, 0, 0]]}
const FOES := {Vector2i(2, -1): ["bishop", 1.9], Vector2i(-2, -1): ["coffin", 1.8], Vector2i(4, -1): ["belltree", 2.3], Vector2i(0, 2): ["toad", 1.25], Vector2i(0, -1): ["rook", 1.8], Vector2i(5, -3): ["stag", 2.0], Vector2i(-3, 3): ["heap", 1.9], Vector2i(3, 1): ["ladder", 2.4], Vector2i(6, -4): ["warden", 3.1]}
var tiles := {}
var here := Vector2i(0, 1)
var hero: Node3D
var hmesh: MeshInstance3D
var cache := {}
var key: SpotLight3D
var rimd: DirectionalLight3D
var fillo: OmniLight3D
var night := 0.0
var look := Vector3.ZERO
var busy := false
var rl := {}
var warlord: Node3D
var crow := Color(1, 1, 1)
var hover := Vector2i(99, 99)

func xz(q: Vector2i) -> Vector3: return Vector3(1.5 * q.x, 0, sqrt(3.0) * (q.y + q.x / 2.0))
func gap(a: Vector2i, b: Vector2i) -> int: var d := a - b; return maxi(absi(d.x), maxi(absi(d.y), absi(d.x + d.y)))
func hexmesh() -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var n := 22; var R0 := 0.975
	for s in 6:
		var a := Vector3(cos(s * PI / 3), 0, sin(s * PI / 3)) * R0; var b := Vector3(cos((s + 1) * PI / 3), 0, sin((s + 1) * PI / 3)) * R0
		var put := func(i: int, j: int):
			var e := 1.0 - (i + j) / float(n); st.set_color(Color(clampf(e * 7.0, 0, 1), 1, 0)); st.set_normal(Vector3.UP); st.add_vertex(a * (i / float(n)) + b * (j / float(n)) - Vector3(0, 0.035 * (1.0 - clampf(e * 12.0, 0, 1)), 0))
		for i in n:
			for j in n - i:
				put.call(i, j); put.call(i + 1, j); put.call(i, j + 1)
				if i + j < n - 1: put.call(i + 1, j); put.call(i + 1, j + 1); put.call(i, j + 1)
		var nn := (a + b).normalized(); var dn := Vector3(0, -0.9, 0); var tp := Vector3(0, -0.035, 0)
		for v in [a + tp, a + dn, b + tp, b + tp, a + dn, b + dn]: st.set_color(Color(0.6, 0, 0)); st.set_normal(nn); st.add_vertex(v)
	return st.commit()
func thing(n: String, h: float) -> MeshInstance3D:
	if not cache.has(n): cache[n] = relief(n, 1.0, 0.4)
	var b: MeshInstance3D = cache[n]; var m := MeshInstance3D.new(); m.mesh = b.mesh; m.material_override = b.material_override.duplicate(); m.set_meta("lut", b.get_meta("lut")); m.set_meta("foot", b.get_meta("foot") * h); m.scale = Vector3.ONE * h; peel(m, 1.0); return m
func peel(m: MeshInstance3D, v: float) -> void:
	var l: PackedFloat32Array = m.get_meta("lut"); m.material_override.set_shader_parameter("pk", -0.02 if v <= 0.001 else 1.02 if v >= 0.999 else l[int(v * (l.size() - 1))])
func disc(r: float, z: float) -> MeshInstance3D:
	var d := MeshInstance3D.new(); var cm := CylinderMesh.new(); cm.top_radius = r; cm.bottom_radius = r * 1.05; cm.height = 0.07; cm.radial_segments = 48; d.mesh = cm; var sm := StandardMaterial3D.new(); sm.albedo_color = Color(0.02, 0.018, 0.02); sm.roughness = 0.3; d.material_override = sm; d.position = Vector3(0, 0.07, z); return d
func world() -> void:
	var rng := RandomNumberGenerator.new(); rng.seed = 5; var mesh := hexmesh(); var sh := load("res://tile.gdshader"); var bone := tex("t20-bonewhite"); var tt := {}
	for k in TX: tt[k] = tex(TX[k])
	for q in range(-N, N + 1):
		for r in range(maxi(-N, -q - N), mini(N, -q + N) + 1):
			var c := Vector2i(q, r); var best := 99.0; var k := "moor"
			for s in SEEDS:
				var d: float = gap(c, Vector2i(s[0], s[1])) + rng.randf() * 1.2
				if d < best: best = d; k = s[2]
			var g := Node3D.new(); var hh: float = {rock = 0.42, slate = 0.26, bog = -0.12, sand = 0.1}.get(k, 0.05) + rng.randf_range(-0.04, 0.07); g.position = xz(c) + Vector3(0, -2.6, 0); g.visible = false; add_child(g)
			var m := MeshInstance3D.new(); m.mesh = mesh; var mt := ShaderMaterial.new(); mt.shader = sh; mt.set_shader_parameter("paint", tt[k]); mt.set_shader_parameter("bone", bone); mt.set_shader_parameter("nz", noise_tex); mt.set_shader_parameter("off", Vector2(rng.randf(), rng.randf())); mt.set_shader_parameter("wet", 1.0 if k == "bog" else 0.15); mt.set_shader_parameter("amp", {rock = 0.42, root = 0.26, slate = 0.24, bog = 0.12, sand = 0.18}.get(k, 0.13)); m.material_override = mt; g.add_child(m)
			var ps := []
			var bl: Array = BUILD.get(c, []).duplicate()
			if not FOES.has(c) and not c in [Vector2i(0, 1), Vector2i(1, 0)]:
				var bits: Array = BITS[k]
				if bl.is_empty() and rng.randf() < 0.85: bl.append([bits[rng.randi() % bits.size()], rng.randf_range(0.85, 1.25), rng.randf_range(-0.1, 0.45), rng.randf_range(-0.5, -0.3)])
				if rng.randf() < 0.7: bl.append([bits[rng.randi() % bits.size()], rng.randf_range(0.45, 0.75), rng.randf_range(-0.6, -0.35), rng.randf_range(-0.35, 0.1)])
				if rng.randf() < 0.35: bl.append([bits[rng.randi() % bits.size()], rng.randf_range(0.35, 0.5), rng.randf_range(0.35, 0.6), rng.randf_range(0.1, 0.35)])
			for b in bl:
				var p := thing(b[0], b[1]); p.position = Vector3(b[2], 0.0 - 0.05 * b[1], b[3]); g.add_child(p); ps.append(p)
			if FOES.has(c): var p := thing(FOES[c][0], FOES[c][1]); p.position = Vector3(0, 0.1, 0); g.add_child(p); g.add_child(disc(clampf(p.get_meta("foot"), 0.3, 0.7), 0.1)); ps.append(p)
			tiles[c] = {g = g, m = mt, ps = ps, h = hh, up = false, painted = false}
func rise(c: Vector2i, d := 0.0, quick := false) -> void:
	var x: Dictionary = tiles[c]
	if x.up: return
	x.up = true
	if quick: x.g.visible = true
	if quick: x.g.position.y = x.h; return
	var tw := create_tween(); tw.tween_interval(d + 0.001); tw.tween_callback(func(): x.g.visible = true); tw.tween_property(x.g, "position:y", x.h, 0.9).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
func paint(c: Vector2i, from: Vector2i, d := 0.0, quick := false) -> void:
	var x: Dictionary = tiles[c]
	if x.painted: return
	x.painted = true; var a := xz(c); var b := xz(from); var o := a.lerp(b, 0.62 if c != from else 0.0); x.m.set_shader_parameter("org", Vector2(o.x, o.z))
	if quick:
		x.m.set_shader_parameter("rad", 9.0)
		for p in x.ps: peel(p, 0.0)
		return
	var tw := create_tween(); tw.tween_interval(d + 0.001); tw.tween_method(func(v: float): x.m.set_shader_parameter("rad", v), -0.7, 3.4, 2.1).set_trans(Tween.TRANS_SINE)
	for p in x.ps: var t2 := create_tween(); t2.tween_interval(d + 0.9); t2.tween_method(func(v: float): peel(p, v), 1.0, 0.0, 1.3)
func near(c: Vector2i, n: int) -> Array: return tiles.keys().filter(func(k): return gap(k, c) == n)
func outline(c: Vector2i, col: Color, d := 0.0) -> void:
	var m := MeshInstance3D.new(); var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for s in 6:
		var a := Vector3(cos(s * PI / 3), 0, sin(s * PI / 3)); var b := Vector3(cos((s + 1) * PI / 3), 0, sin((s + 1) * PI / 3))
		for v in [a * 0.9, b * 0.9, b * 0.868, a * 0.9, b * 0.868, a * 0.868]: st.set_normal(Vector3.UP); st.add_vertex(v)
	m.mesh = st.commit(); var sm := StandardMaterial3D.new(); sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; sm.albedo_color = col; sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; sm.cull_mode = BaseMaterial3D.CULL_DISABLED; m.material_override = sm; m.position = xz(c) + Vector3(0, tiles[c].h + 0.11, 0); m.scale = Vector3.ONE * 0.01; add_child(m); rings.append(m); rl[c] = sm
	create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).tween_property(m, "scale", Vector3.ONE, 0.35).set_delay(d)
func arrive() -> void:
	busy = false; clear_rings(); rl.clear(); var i := 0
	for c in near(here, 1): paint(c, here, 0.05 * i); i += 1
	for r in [2, 3, 4]:
		for c in near(here, r): rise(c, 0.04 * i); i += 1
	i = 0
	for c in near(here, 1): outline(c, Color(1.0, 0.42, 0.26) if FOES.has(c) else Color(0.55, 0.84, 1.0), 0.5 + 0.04 * i); i += 1
func walk(to: Vector2i) -> void:
	if busy or gap(here, to) != 1 or not tiles.has(to): return
	busy = true; clear_rings(); rl.clear(); var a := hero.position; var foe := FOES.has(to); var b := xz(to) + Vector3(0, tiles[to].h + 0.08, 0) + (Vector3(-0.35, 0, 0.75) if foe else Vector3(-0.12, 0, 0.32)); here = to
	hmesh.visible = b.z <= a.z + 0.4; hero.get_child(1).visible = not hmesh.visible
	var tw := create_tween(); tw.tween_method(func(v: float): hero.position = a.lerp(b, v) + Vector3(0, sin(v * PI) * 0.6, 0), 0.0, 1.0, 0.46); tw.tween_callback(arrive)
func fall(v: float) -> void:
	night = v; key.light_color = Color(1, 0.92, 0.82).lerp(Color(0.62, 0.74, 1.0), v); key.light_energy = lerpf(13.0, 5.2, v); rimd.light_color = Color(0.55, 0.65, 0.9).lerp(Color(1.0, 0.16, 0.1), v); rimd.light_energy = lerpf(0.7, 0.75, v); fillo.light_energy = lerpf(0.5, 0.9, v); env.ambient_light_energy = lerpf(0.08, 0.05, v)
func dusk() -> void: create_tween().tween_method(fall, night, 0.0 if night > 0.5 else 1.0, 2.4).set_trans(Tween.TRANS_SINE)
func lights() -> void:
	super.lights()
	for c in get_children(): if c is Light3D and c != hit_light: c.queue_free()
	key = SpotLight3D.new(); add_child(key); key.spot_range = 40; key.spot_angle = 27; key.spot_angle_attenuation = 1.6; key.spot_attenuation = 0.5; key.shadow_enabled = true; key.light_size = 0.3; key.shadow_bias = 0.04; key.shadow_normal_bias = 1.2
	rimd = DirectionalLight3D.new(); add_child(rimd); rimd.rotation = Vector3(deg_to_rad(-11), deg_to_rad(160), 0); rimd.shadow_enabled = true; rimd.directional_shadow_max_distance = 40
	fillo = OmniLight3D.new(); fillo.light_color = Color(1.0, 0.7, 0.45); fillo.omni_range = 5; fillo.shadow_enabled = false; add_child(fillo)
	env.fog_enabled = true; env.fog_light_color = Color(0.004, 0.004, 0.006); env.fog_density = 0.0; env.fog_mode = Environment.FOG_MODE_DEPTH; env.fog_depth_begin = 20; env.fog_depth_end = 34; env.fog_depth_curve = 1.0; env.background_color = Color(0.004, 0.004, 0.006); fall(0.0)
func _ready() -> void:
	for a in OS.get_cmdline_user_args(): mode = a
	noise = img("noise"); noise.convert(Image.FORMAT_L8); noise_tex = ImageTexture.create_from_image(noise); var s := Time.get_ticks_msec(); lights(); world()
	var tb := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(90, 70); tb.mesh = pm; tb.position.y = -0.62; var tm := StandardMaterial3D.new(); tm.albedo_color = Color(0.006, 0.006, 0.008); tm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; tb.material_override = tm; add_child(tb)
	hero = Node3D.new(); add_child(hero); hmesh = thing("wanderer-back", 1.25); hero.add_child(hmesh); var fr := thing("wanderer", 1.25); fr.visible = false; hero.add_child(fr); peel(hmesh, 0.0); peel(fr, 0.0); hero.add_child(disc(0.36, 0.1)); hmesh.position.y = 0.1; fr.position.y = 0.1; hero.position = xz(here) + Vector3(-0.12, tiles[here].h + 0.08, 0.32)
	for c in tiles:
		if gap(c, here) <= 1: rise(c, 0, true); paint(c, here, 0, true)
		elif gap(c, here) == 2: rise(c, 0, true)
	cam = Camera3D.new(); cam.fov = 30; var ca := CameraAttributesPractical.new(); ca.dof_blur_far_enabled = true; ca.dof_blur_near_enabled = true; ca.dof_blur_amount = 0.07; cam.attributes = ca; add_child(cam); look = hero.position; yaw = -8; pit = 40; dist = 19; aim(1.0); print("map built in %d ms, %d tiles" % [Time.get_ticks_msec() - s, tiles.size()]); t0 = Time.get_ticks_usec()
	if mode == "test": mode = "play"; testing = true
	if mode == "play": free_cam = true; arrive()
func aim(k: float) -> void:
	var tgt := hero.position + Vector3(0.2, 0.3, -0.5); tgt.y = 0.5; look = look.lerp(tgt, k); var a := deg_to_rad(yaw); var e := deg_to_rad(pit); cam.position = look + Vector3(sin(a) * cos(e), sin(e), cos(a) * cos(e)) * dist; cam.look_at(look); cam.attributes.dof_blur_far_distance = dist + 2.2; cam.attributes.dof_blur_far_transition = 7.0; cam.attributes.dof_blur_near_distance = dist - 3.0; cam.attributes.dof_blur_near_transition = 5.0; fillo.position = hero.position + Vector3(0.2, 1.9, 1.0); key.position = look + Vector3(-9.5, 13.5, 8.5); key.look_at(look + Vector3(0.6, 0, -0.6))
func _process(dt: float) -> void:
	t += dt; frames += 1
	if mode != "play":
		yaw = lerpf(-16, -4, ez(0, 6, t)) + lerpf(0, 13, ez(8, 14, t)) + lerpf(0, -9, ez(15, 20, t)); pit = lerpf(56, 41, ez(0.2, 5, t)) - 17 * ez(15.2, 19.5, t); dist = lerpf(23, 18, ez(0.2, 5, t)) - 6.5 * ez(15.2, 19.5, t)
	aim(1.0 - exp(-(2.2 if mode != "play" else 5.0) * dt))
	if mode == "bench":
		if once("ba", 0.3): arrive()
		if t > 2.0 and not done.has("b"): done["b"] = true; frames = 0; t0 = Time.get_ticks_usec()
		if t > 7.0: print("bench: %.1f frames a second at %s on %s" % [frames / ((Time.get_ticks_usec() - t0) / 1e6), get_viewport().get_visible_rect().size, RenderingServer.get_video_adapter_name()]); get_tree().quit()
		return
	if testing: test()
	if mode == "play": return
	if once("a", 0.9): arrive()
	if once("w1", 3.6): walk(Vector2i(1, 0))
	if once("w2", 6.3): walk(Vector2i(2, 0))
	if once("w3", 9.0): walk(Vector2i(3, -1))
	if once("nt", 11.4): dusk()
	if once("w4", 13.2): walk(Vector2i(4, -2))
	if once("w5", 15.6): walk(Vector2i(5, -3))
	if mode.begins_with("shot") and t >= float(mode.substr(4)): get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://shot_m%s.png" % mode.substr(4))); get_tree().quit()
	if mode == "film" and t > 20.5: get_tree().quit()
func pick(p: Vector2) -> Vector2i:
	var o := cam.project_ray_origin(p); var d := cam.project_ray_normal(p); var h := o + d * ((0.1 - o.y) / d.y); var q := h.x / 1.5; var r := h.z / sqrt(3.0) - q / 2.0; var s := -q - r; var rq := roundf(q); var rr := roundf(r); var rs := roundf(s)
	if absf(rq - q) > absf(rr - r) and absf(rq - q) > absf(rs - s): rq = -rr - rs
	elif absf(rr - r) > absf(rs - s): rr = -rq - rs
	return Vector2i(int(rq), int(rr))
## --- the Repainter's tide: everything he walks past is painted over in wet black
var boss: Node3D
var bossat := Vector2i(7, -4)
func pour(m: MeshInstance3D, v: float) -> void:
	var l: PackedFloat32Array = m.get_meta("lut"); m.material_override.set_shader_parameter("ik", -0.02 if v <= 0.001 else 1.02 if v >= 0.999 else l[int(v * (l.size() - 1))])
func take(c: Vector2i, from: Vector2i, d := 0.0) -> void:
	var x: Dictionary = tiles[c]
	if x.get("taken", false): return
	x["taken"] = true; var o := xz(c).lerp(xz(from), 0.62 if c != from else 0.0); x.m.set_shader_parameter("org2", Vector2(o.x, o.z)); x.m.set_shader_parameter("ink", tex("t21d-lacquer"))
	var tw := create_tween(); tw.tween_interval(d + 0.001); tw.tween_method(func(v: float): x.m.set_shader_parameter("rad2", v), -0.8, 3.6, 1.7).set_trans(Tween.TRANS_SINE)
	for p in x.ps: var t2 := create_tween(); t2.tween_interval(d + 0.6); t2.tween_method(func(v: float): pour(p, v), 0.0, 1.0, 1.2)
func summon(c: Vector2i) -> void:
	bossat = c; boss = Node3D.new(); add_child(boss); var m := thing("repainter", 2.7); peel(m, 0.0); m.position.y = 0.1; boss.add_child(m); boss.add_child(disc(0.5, 0.1)); boss.position = xz(c) + Vector3(0, tiles[c].h + 0.08, 0.2); boss.scale.x = 1.0
func stalk(to: Vector2i, spread := 1) -> void:
	var a := boss.position; var b := xz(to) + Vector3(0, tiles[to].h + 0.08, 0.35); var from := bossat; bossat = to
	var tw := create_tween(); tw.tween_method(func(v: float): boss.position = a.lerp(b, v) + Vector3(0, sin(v * PI) * 0.5, 0); boss.rotation.z = sin(v * PI * 2) * 0.06, 0.0, 1.0, 0.6)
	tw.tween_callback(func():
		take(to, from)
		for i in range(1, spread + 1):
			for c in near(to, i): if tiles[c].up: take(c, to, 0.15 + randf() * 0.35 + (i - 1) * 0.5))
var testing := false
var moved := 0.0
func tap(q: Vector2i) -> void:
	var p := cam.unproject_position(xz(q) + Vector3(0, 0.1, 0))
	for d in [true, false]: var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.pressed = d; e.position = p; e.global_position = p; Input.parse_input_event(e)
func keyp(k: int) -> void: var e := InputEventKey.new(); e.keycode = k; e.pressed = true; Input.parse_input_event(e)
func test() -> void:
	if once("t1", 2.0): tap(Vector2i(1, 0))
	if once("t2", 3.5): print("after one click: ", here); tap(Vector2i(2, -1))
	if once("t3", 5.0): print("after clicking a monster's tile: ", here); tap(Vector2i(6, 0)); keyp(KEY_N)
	if once("t4", 8.0): print("after clicking too far away: ", here, "  night: ", night); get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://shot_test.png")); get_tree().quit()
func _unhandled_input(e: InputEvent) -> void:
	if mode != "play": return
	if e is InputEventMouseMotion:
		if e.button_mask & MOUSE_BUTTON_MASK_LEFT: moved += e.relative.length(); if moved > 6: yaw = clampf(yaw - e.relative.x * 0.2, -40, 40); pit = clampf(pit + e.relative.y * 0.2, 12, 75)
		else:
			for c in rl: rl[c].albedo_color.a = 1.0
			var h := pick(e.position); if rl.has(h): rl[h].albedo_color.a = 0.45
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		if e.pressed: moved = 0.0
		elif moved <= 6: walk(pick(e.position))
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_WHEEL_UP: dist = maxf(8, dist - 0.6)
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_WHEEL_DOWN: dist = minf(28, dist + 0.6)
	elif e is InputEventKey and e.pressed and e.keycode == KEY_N: dusk()
	elif e is InputEventKey and e.pressed and e.keycode == KEY_SPACE: get_tree().reload_current_scene()
	elif e is InputEventKey and e.pressed and e.keycode == KEY_ESCAPE: get_tree().quit()
