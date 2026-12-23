extends Node3D
## The fight on the grid. Tiles are 1 unit; the board is 10 x 7.
var S: Node3D; var rg: Regent; var floors: Array[ShaderMaterial] = []; var rings: Array = []; var ri := 0; var units := {}; var hl: Node3D; var now := 0.0; var drips: GPUParticles3D; var spray: GPUParticles3D; var dome: ShaderMaterial; var seam: ShaderMaterial; const K := 1.18
func at(c: float, r: float) -> Vector3: return Vector3(c + .5 - 5.0, 0, r + .5 - 3.5)
func meshes(n: Node) -> Array: return n.find_children("*", "MeshInstance3D", true, false) + ([n] if n is MeshInstance3D else [])
func floor_mat(t: String, g: float, fl: float, ro: float) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://floor.gdshader"); m.set_shader_parameter("col", load("res://stage/" + t + ".png")); m.set_shader_parameter("nrm", load("res://stage/" + t + "_n.png")); m.set_shader_parameter("gain", g); m.set_shader_parameter("flood", fl); m.set_shader_parameter("rough", ro); m.set_shader_parameter("rings", [Vector4(), Vector4(), Vector4(), Vector4(), Vector4(), Vector4(), Vector4(), Vector4()]); floors.append(m); return m
func ring(p: Vector3, s := 1.0) -> void:
	if rings.size() < 8: rings.append(Vector4())
	rings[ri % 8] = Vector4(p.x, p.z, now, s); ri += 1
	var a := rings.duplicate()
	while a.size() < 8: a.append(Vector4())
	for m in floors: m.set_shader_parameter("rings", a)
func pool(p: Vector3, r: float, g := 0.0) -> void:
	for m in floors: m.set_shader_parameter("pool", Vector4(p.x, p.z, r, g))
func unit(n: String, h: float, pos: Vector3, turn: float, disc: Color, gain := 1.0) -> Node3D:
	var g := Node3D.new(); add_child(g); var q: Node3D = load("res://old/%s.glb" % n).instantiate(); var ab := AABB(); var f := true
	for m: MeshInstance3D in meshes(q): var a: AABB = m.transform * m.mesh.get_aabb(); ab = a if f else ab.merge(a); f = false
	var k := h / ab.size.y; var inner := Node3D.new(); inner.add_child(q); q.position = Vector3(-ab.get_center().x, -ab.position.y, -ab.get_center().z); inner.scale = Vector3.ONE * k; g.add_child(inner); g.position = pos; g.rotation_degrees.y = turn; inner.position.y = .05 if disc.a > 0 else 0.0
	for m: MeshInstance3D in meshes(q):
		for i in m.mesh.get_surface_count():
			var o: BaseMaterial3D = m.mesh.surface_get_material(i).duplicate(); o.albedo_color = Color(gain, gain, gain); o.cull_mode = BaseMaterial3D.CULL_DISABLED; o.metallic_specular = .4; o.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC; m.set_surface_override_material(i, o)
	if disc.a > 0:
		var d := MeshInstance3D.new(); var cy := CylinderMesh.new(); cy.top_radius = .40; cy.bottom_radius = .43; cy.height = .05; cy.radial_segments = 64; d.mesh = cy; d.position.y = .025; var m := StandardMaterial3D.new(); m.albedo_color = Color(.012, .012, .013); m.roughness = .75; m.metallic_specular = .15; d.material_override = m; g.add_child(d)
		var rgm := MeshInstance3D.new(); var to := TorusMesh.new(); to.inner_radius = .415; to.outer_radius = .438; to.rings = 64; rgm.mesh = to; rgm.position.y = .03; var rm := StandardMaterial3D.new(); rm.albedo_color = disc; rm.emission_enabled = true; rm.emission = disc; rm.emission_energy_multiplier = .5; rgm.material_override = rm; g.add_child(rgm)
	units[n] = g; return g
func tiles(L: Array, c: Color) -> void:
	for q in L:
		var mi := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(.94, .94); mi.mesh = pm; var sm := ShaderMaterial.new(); var sh := Shader.new(); sh.code = "shader_type spatial; render_mode unshaded, blend_add, depth_draw_never, shadows_disabled; uniform vec4 c : source_color; uniform float k = 1.0; void fragment(){ vec2 d = abs(UV - .5) * 2.0; float m = max(d.x, d.y); float e = smoothstep(.90, .95, m) * smoothstep(1.0, .97, m); ALBEDO = c.rgb * k * (e * 1.3 + .07 * smoothstep(.2, 1.0, m)); }"; sm.shader = sh; sm.set_shader_parameter("c", c); mi.material_override = sm; mi.position = at(q[0], q[1]) + Vector3(0, .012, 0); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; hl.add_child(mi)
func hl_power(k: float) -> void:
	for m in hl.get_children(): m.material_override.set_shader_parameter("k", k)
func parts(n: int, life: float, box: Vector3, dir: Vector3, v0: float, v1: float, spread: float, size: float, col: Color) -> GPUParticles3D:
	var g := GPUParticles3D.new(); g.amount = n; g.lifetime = life; g.fixed_fps = 0; g.interpolate = true; g.local_coords = false; g.visibility_aabb = AABB(Vector3(-6, -6, -6), Vector3(12, 12, 12)); var p := ParticleProcessMaterial.new(); p.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; p.emission_box_extents = box; p.direction = dir; p.spread = spread; p.initial_velocity_min = v0; p.initial_velocity_max = v1; p.gravity = Vector3(0, -9.0, 0); p.scale_min = .5; p.scale_max = 1.3; p.particle_flag_align_y = true; g.process_material = p
	var q := QuadMesh.new(); q.size = Vector2(size * .55, size); var m := ShaderMaterial.new(); m.shader = load("res://drop.gdshader"); m.set_shader_parameter("bright", col.a); q.material = m; g.draw_pass_1 = q; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; p.scale_min = .25; p.scale_max = 1.15; fade(p, [[0, 1], [.8, 1], [1, 0]]); add_child(g); return g
func fade(p: ParticleProcessMaterial, k: Array) -> void:
	var gr := Gradient.new(); gr.offsets = PackedFloat32Array(k.map(func(x): return x[0])); gr.colors = PackedColorArray(k.map(func(x): return Color(1, 1, 1, x[1]))); var gt := GradientTexture1D.new(); gt.gradient = gr; p.color_ramp = gt
func puff(n: int, life: float, box: Vector3, v0: float, v1: float, size: float, strength: float) -> GPUParticles3D:
	var g := GPUParticles3D.new(); g.amount = n; g.lifetime = life; g.fixed_fps = 0; g.interpolate = true; g.local_coords = false; g.visibility_aabb = AABB(Vector3(-6, -6, -6), Vector3(12, 12, 12)); g.one_shot = true; g.explosiveness = .9; g.emitting = false; var p := ParticleProcessMaterial.new(); p.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX; p.emission_box_extents = box; p.direction = Vector3(0, 1, 0); p.spread = 70; p.initial_velocity_min = v0; p.initial_velocity_max = v1; p.gravity = Vector3(0, -.5, 0); p.damping_min = 1.2; p.damping_max = 2.2; p.scale_min = .5; p.scale_max = 1.2
	var c := Curve.new(); c.add_point(Vector2(0, .35)); c.add_point(Vector2(1, 1.0)); var ct := CurveTexture.new(); ct.curve = c; p.scale_curve = ct; fade(p, [[0, 0], [.08, 1], [.4, .5], [1, 0]]); g.process_material = p; var q := QuadMesh.new(); q.size = Vector2.ONE * size; var m := ShaderMaterial.new(); m.shader = load("res://mist.gdshader"); m.set_shader_parameter("strength", strength); q.material = m; g.draw_pass_1 = q; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(g); return g
var pops: Array = []; var mpops: Array = []; var pi_ := 0; var bigmist: GPUParticles3D; var veils: Array = []
func splash(p: Vector3) -> void:  # a small burst where a tentacle hits the deck
	if pops.is_empty():
		for i in 8: var q := parts(150, .62, Vector3(.10, .02, .10), Vector3(0, 1, 0), 1.0, 3.2, 42, .085, Color(1, 1, 1, .30)); q.one_shot = true; q.explosiveness = .95; q.emitting = false; pops.append(q); mpops.append(puff(7, .9, Vector3(.10, .03, .10), .2, .9, .8, .16))
	for l in [pops, mpops]: var g: GPUParticles3D = l[pi_ % 8]; g.position = p; g.restart(); g.emitting = true
	pi_ += 1
func burst(p: Vector3) -> void:
	for g in [spray, bigmist]: g.position = p; g.restart(); g.emitting = true
func _ready() -> void:
	var e: Environment = S.env; e.ambient_light_energy = .055; e.tonemap_exposure = 1.22; e.background_color = Color(.0025, .007, .008); e.ssr_enabled = true; e.ssr_max_steps = 96; e.ssr_fade_in = .1; e.ssr_fade_out = 2.0; e.volumetric_fog_enabled = true; e.volumetric_fog_density = .0045; e.volumetric_fog_albedo = Color(.55, .80, .80); e.volumetric_fog_anisotropy = .35; e.volumetric_fog_length = 34.0; e.volumetric_fog_ambient_inject = .0; e.fog_enabled = true; e.fog_mode = Environment.FOG_MODE_DEPTH; e.fog_depth_begin = 19.5; e.fog_depth_end = 46.0; e.fog_depth_curve = .75; e.fog_light_color = Color(.017, .036, .034); e.fog_density = 1.0; e.fog_light_energy = 8.0; e.fog_sky_affect = 0.0
	# figures (layer 1) and the board (layer 2) are lit apart, like a film set
	var L: Array = [[Vector3(-6.0, 8.5, 6.5), 6.0, Color(1, .75, .50), 24.0, true, 1, .30, .8], [Vector3(6.0, 7.0, -7.5), 7.0, Color(.34, .78, .72), 34.0, true, 1, .7, .6], [Vector3(-7.0, 5.5, -6.5), 1.7, Color(.46, .62, .92), 34.0, false, 1, .2, .6], [Vector3(3.0, 3.0, 9.0), .45, Color(.55, .80, .85), 40.0, false, 1, 0.0, .3],
		[Vector3(-5.0, 9.5, 5.0), 8.5, Color(1, .78, .55), 21.0, true, 2, 0.0, .5], [Vector3(6.0, 7.5, -7.5), 4.5, Color(.20, .75, .75), 30.0, true, 2, 0.0, 0.0], [Vector3(-7.0, 6.5, -6.5), 1.0, Color(.45, .62, .85), 34.0, false, 2, 0.0, 0.0]]
	for q in L: var l: SpotLight3D = S.spot(q[0], Vector3(0, .6, -.2), q[1], q[2], q[3], q[4], .28, q[6]); l.light_cull_mask = q[5]; l.light_specular = q[7]
	var b: Node3D = load("res://stage/board_planks.glb").instantiate(); add_child(b); var fl := floor_mat("floor_wood", .52, .50, .62); var fr := floor_mat("floor_red", .55, .15, .5)
	var ba := StandardMaterial3D.new(); ba.albedo_color = Color(.42, .29, .13); ba.metallic = .8; ba.roughness = .42; ba.normal_enabled = true; ba.normal_texture = load("res://stage/grit_n.png"); ba.uv1_triplanar = true; ba.roughness_texture = load("res://stage/grit.png")
	for m: MeshInstance3D in meshes(b):
		m.layers = 2
		for i in m.mesh.get_surface_count():
			var n: String = m.mesh.surface_get_material(i).resource_name if m.mesh.surface_get_material(i) else ""
			if n.begins_with("floor"): m.set_surface_override_material(i, fl)
			elif n.begins_with("frame"): m.set_surface_override_material(i, fr)
			elif n.begins_with("brass"): m.set_surface_override_material(i, ba)
	var sea := MeshInstance3D.new(); var sp := PlaneMesh.new(); sp.size = Vector2(120, 120); sea.mesh = sp; sea.position.y = -.55; seam = ShaderMaterial.new(); seam.shader = load("res://sea.gdshader"); sea.material_override = seam; sea.layers = 2; add_child(sea)
	# the drowned ship and the lit mist behind it
	var dm := MeshInstance3D.new(); var sph := SphereMesh.new(); sph.radius = 46; sph.height = 92; dm.mesh = sph; dome = ShaderMaterial.new(); dome.shader = load("res://dome.gdshader"); dm.material_override = dome; dm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(dm)
	var wk: Node3D = load("res://stage/wreck.glb").instantiate(); add_child(wk); wk.position = Vector3(.9, -.75, -20.5); wk.rotation_degrees = Vector3(-4, 84, 5); wk.scale = Vector3.ONE * 1.9
	for m: MeshInstance3D in meshes(wk):
		m.layers = 8; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		if String(m.name).begins_with("sail"): var w := StandardMaterial3D.new(); w.albedo_texture = load("res://r/burlap.png"); w.albedo_color = Color(.10, .13, .12); w.normal_enabled = true; w.normal_texture = load("res://r/burlap_n.png"); w.roughness = .9; w.cull_mode = BaseMaterial3D.CULL_DISABLED; w.uv1_scale = Vector3.ONE * 2.0; w.backlight_enabled = true; w.backlight = Color(.05, .08, .075); m.material_override = w
		else: m.material_override = wood_mat(.40, 1.0, -.55)
	for i in 6:
		var v := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(34 + i * 6, 4.6 + i * .5); v.mesh = qm; var vm := ShaderMaterial.new(); vm.shader = load("res://veil.gdshader"); vm.set_shader_parameter("seed", i * 1.37); vm.set_shader_parameter("strength", .62); v.material_override = vm; v.position = Vector3([-3, 5, -6, 3, -2, 2][i], 1.5 + i * .25, -6.8 - i * 4.4); v.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(v); veils.append(vm)
	# barrels and the ship's bell, built in Blender too
	var pp: Node3D = load("res://stage/props.glb").instantiate(); add_child(pp); pp.position = at(8.5, 1.0); pp.rotation_degrees.y = -20
	for m: MeshInstance3D in meshes(pp):
		m.layers = 1; var nm := String(m.name)
		if nm.begins_with("stave"): m.material_override = wood_mat(.42, .35, -.9)
		else:
			var pre := "res://stage/" + ("verdigris" if nm.begins_with("bell") else "rust"); var w := StandardMaterial3D.new(); w.albedo_texture = load(pre + "_c.jpg"); w.normal_enabled = true; w.normal_texture = load(pre + "_n.jpg"); w.orm_texture = null; w.roughness_texture = load(pre + "_r.jpg"); w.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_GREEN; w.metallic = .55 if nm.begins_with("bell") else .5; w.metallic_specular = .5; w.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC; w.albedo_color = Color(1.0, .86, .66) if nm.begins_with("bell") else Color(.5, .45, .42); m.material_override = w
			if nm.begins_with("bell"): var bz := ShaderMaterial.new(); bz.shader = load("res://bronze.gdshader"); bz.set_shader_parameter("grit", load("res://stage/grit.png")); bz.set_shader_parameter("grit_n", load("res://stage/grit_n.png")); m.material_override = bz; m.top_level = true; m.global_position = at(.55, .55) + Vector3(0, .31, 0); m.rotation_degrees = Vector3(72, 118, 0); m.scale = Vector3.ONE * .88; w.cull_mode = BaseMaterial3D.CULL_DISABLED
	for q in [[Vector3(9, 15, -38), 9.0, Color(.42, .74, .68)], [Vector3(-9, 6, -3), .7, Color(.45, .60, .66)]]: var l: SpotLight3D = S.spot(q[0], Vector3(0, 2, -18), q[1], q[2], 46, false, .2, 0.0); l.light_cull_mask = 8
	hl = Node3D.new(); add_child(hl); rg = Regent.new(); add_child(rg); rg.scale = Vector3.ONE * K; S.rg = rg
	unit("wanderer-s", 1.85, at(3, 5), 160, Color(.10, .30, .60)); unit("ashwidow-s", 1.85, at(6, 5), 195, Color(.10, .30, .60))
	drips = parts(110, .75, Vector3(.55, .9, .4), Vector3(0, -1, 0), .1, .5, 8, .075, Color(1, 1, 1, .34)); drips.emitting = false
	spray = parts(900, .95, Vector3(.7, .05, .7), Vector3(0, 1, 0), 1.4, 4.6, 36, .10, Color(1, 1, 1, .32)); spray.one_shot = true; spray.explosiveness = .85; spray.emitting = false; bigmist = puff(18, 1.6, Vector3(.7, .05, .7), .3, 1.6, 1.7, .15)
	S.place(); rg.position = at(5, 2); S.tweak(); S.dof = true; S.place()
	if S.A.has("film"): var f: Node = load("res://film.gd").new(); f.B = self; f.S = S; add_child(f); f.run()
	elif S.A.has("play") or OS.get_cmdline_user_args().is_empty(): var p: Node = load("res://play.gd").new(); p.B = self; p.S = S; add_child(p); p.start()
	elif S.A.has("bench"):
		S.yaw = -9; S.pit = 34; S.dist = 16.2; S.look = Vector3(.1, .7, .1); S.fov = 24; S.place(); S.bench(self)
	elif S.A.has("shot"):
		tiles([[4, 2], [4, 3], [5, 3], [6, 3], [6, 2], [4, 1], [6, 1]], Color(1.0, .22, .10)); hl_power(.8)
		if S.A.has("near"): units["wanderer-s"].position = at(5, 4); units["wanderer-s"].rotation_degrees.y = 180
		S.shot()
func wood_mat(gain: float, slime: float, water: float) -> ShaderMaterial:
	var w := ShaderMaterial.new(); w.shader = load("res://wood.gdshader"); w.set_shader_parameter("col", load("res://stage/rough_wood.jpg")); w.set_shader_parameter("nrm", load("res://stage/rough_wood_n.jpg")); w.set_shader_parameter("gain", gain); w.set_shader_parameter("slime", slime); w.set_shader_parameter("water", water); return w
func tick(dt: float) -> void:
	now += dt
	seam.set_shader_parameter("now", now)
	for v in veils: v.set_shader_parameter("now", now)
	for m in floors: m.set_shader_parameter("now", now)
	dome.set_shader_parameter("now", now)
	if rg: rg.ap.advance(dt)
