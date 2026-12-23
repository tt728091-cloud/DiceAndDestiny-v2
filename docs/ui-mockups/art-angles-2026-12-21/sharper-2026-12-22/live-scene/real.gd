extends Node3D
## Real 3D pieces on a real 3D board, live. Drag = turn, wheel = zoom, 1/2/3 = cameras.
var J: Dictionary
var cam: Camera3D
var bd: MeshInstance3D
var yaw := -11.2; var pit := 33.0; var dist := 18.8; var look := Vector3(0, .95, -.05)
var size4 := Vector2i.ZERO; var spin := ""; var spinner: Node3D; var sv: SubViewport; var svc: Camera3D; var board: Node3D; var busy := false
var mode := "play"; var shot := ""; var t := 0.0; var frames := 0; var t0 := 0; var began := false; var up := {}
func rel(p: String) -> String: return ProjectSettings.globalize_path("res://" + p)
func tex(p: String) -> ImageTexture:
	var im := Image.load_from_file(rel(p)); im.generate_mipmaps(); return ImageTexture.create_from_image(im)
func glb(p: String) -> Node3D:
	var d := GLTFDocument.new(); var s := GLTFState.new(); s.handle_binary_image = GLTFState.HANDLE_BINARY_EMBED_AS_UNCOMPRESSED; var e := d.append_from_file(rel(p), s)
	if e:
		push_error(p); return null
	return d.generate_scene(s)
func meshes(n: Node) -> Array:
	var r := []
	if n is MeshInstance3D or n.get_class() == "ImporterMeshInstance3D": r.append(n)
	for c in n.get_children(): r += meshes(c)
	return r
func light(kind: String, pos: Vector3, e: float, c: Color, ang := 40.0, sh := false) -> void:
	var l: Light3D = SpotLight3D.new() if kind == "spot" else OmniLight3D.new()
	add_child(l); l.position = pos; l.light_color = c; l.light_energy = e; l.shadow_enabled = sh
	if l is SpotLight3D: l.spot_range = 30; l.spot_angle = ang; l.spot_attenuation = .6; l.light_size = .25; l.shadow_bias = .02; l.shadow_normal_bias = .6; l.look_at(Vector3(0, .4, 0))
	else: l.omni_range = 26; l.light_size = 0.0
func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("shot="): shot = a.substr(5)
		elif a.begins_with("size="): size4 = Vector2i(int(a.substr(5).split("x")[0]), int(a.substr(5).split("x")[1]))
		elif a.begins_with("pose="): pose = float(a.substr(5))
		elif a.begins_with("spin="): spin = a.substr(5)
		elif a.begins_with("cfg="): J = JSON.parse_string(FileAccess.get_file_as_string("res://" + a.substr(4)))
		elif a.begins_with("cam="):
			var q := a.substr(4).split(","); yaw = float(q[0]); pit = float(q[1]); dist = float(q[2])
			if q.size() > 3: look.y = float(q[3])
			if q.size() > 5: look.x = float(q[4]); look.z = float(q[5])
		else: mode = a
	if J.is_empty(): J = JSON.parse_string(FileAccess.get_file_as_string("res://salt.json"))
	if J.has("start") and not Array(OS.get_cmdline_user_args()).any(func(x): return x.begins_with("cam=")): yaw = J.start[0]; pit = J.start[1]; dist = J.start[2]; look.y = J.start[3]
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(.004, .005, .007); env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; env.ambient_light_color = Color(.55, .62, .8); env.ambient_light_energy = J.get("ambient", .22)
	env.tonemap_mode = Environment.TONE_MAPPER_AGX if J.get("agx", false) else Environment.TONE_MAPPER_FILMIC; env.tonemap_white = 2.2; env.tonemap_exposure = J.get("exposure", 1.0); env.ssao_enabled = true; env.ssao_radius = .5; env.ssao_intensity = 2.2; env.ssr_enabled = false
	var sky := Sky.new(); var pm := ProceduralSkyMaterial.new(); var rc: Array = J.get("rim", [.25, .7, .65]); pm.sky_top_color = Color(.10, .10, .12); pm.sky_horizon_color = Color(rc[0], rc[1], rc[2]) * .55; pm.ground_bottom_color = Color(.02, .02, .02); pm.ground_horizon_color = Color(.12, .08, .05); sky.sky_material = pm; env.sky = sky; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.adjustment_enabled = true; env.adjustment_contrast = J.get("contrast", 1.09); env.adjustment_saturation = J.get("sat", 1.10); env.adjustment_brightness = J.get("bright", .97)
	var we := WorldEnvironment.new(); we.environment = env; add_child(we)
	light("spot", Vector3(-7.5, 8, 5.5), J.get("key", 26.0), (Color(1, .85, .69) if not J.has("key_col") else Color(J.key_col[0], J.key_col[1], J.key_col[2])), 38, true); light("spot", Vector3(6.5, 6, -6), J.get("rimlight", 12.0), Color(rc[0], rc[1], rc[2]), 50, true); light("spot", Vector3(-6, 6, -7), J.get("rimlight", 12.0) * .6, Color(rc[0], rc[1], rc[2]), 50); light("spot", Vector3(2, 9, 10), J.get("fill", 6.0), Color(.86, .88, 1), 45)
	var b := glb(J.board); add_child(b); var fl := StandardMaterial3D.new(); fl.albedo_texture = tex(J.floor + ".png"); fl.normal_enabled = true; fl.normal_texture = tex(J.floor + "_n.png"); fl.normal_scale = 1.0; fl.roughness = .62; fl.vertex_color_use_as_albedo = true; fl.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC; fl.albedo_color = Color(1, 1, 1) * J.get("floor_gain", 1.0)
	var fr := fl.duplicate(); fr.albedo_texture = tex(J.frame + ".png"); fr.normal_texture = tex(J.frame + "_n.png"); fr.roughness = .42; fr.albedo_color = Color(1, 1, 1) * J.get("frame_gain", 1.0)
	var ba := StandardMaterial3D.new(); var bc: Array = J.get("brass", [.62, .42, .19]); ba.albedo_color = Color(bc[0], bc[1], bc[2]); ba.metallic = .65; ba.roughness = .36; ba.normal_enabled = true; ba.normal_texture = tex("grit_n.png"); ba.normal_scale = .7; ba.uv1_triplanar = true; ba.uv1_scale = Vector3(.7, .7, .7); ba.roughness_texture = tex("grit.png")
	for m in meshes(b):
		for i in m.mesh.get_surface_count():
			var n: String = m.mesh.surface_get_material(i).resource_name if m.mesh.surface_get_material(i) else ""
			if n.begins_with("floor"): m.set_surface_override_material(i, fl)
			elif n.begins_with("frame"): m.set_surface_override_material(i, fr)
			elif n.begins_with("brass"): m.set_surface_override_material(i, ba)
	board = b
	if spin != "": J.hl = []; J.models = [{"glb": "m/" + spin + ".glb", "pos": [J.cols / 2.0, J.rows / 2.0], "height": 2.0, "foot": J.get("spin_foot", .06), "disc": false}]; board.visible = false; J.erase("backdrop")
	for h in J.hl:
		var hm := StandardMaterial3D.new(); hm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; hm.albedo_color = Color(.30, .72, 1.0) if h.color == "blue" else Color(1.0, .28, .16)
		for q in h.tiles:
			for s in [[0, -.42, .87, .028], [0, .42, .87, .028], [-.42, 0, .028, .84], [.42, 0, .028, .84]]:
				var mi := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size = Vector3(s[2], .024, s[3]); mi.mesh = bm; mi.material_override = hm; mi.position = Vector3(q[0] - J.cols / 2.0 + .5 + s[0], .026, q[1] - J.rows / 2.0 + .5 + s[1]); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi)
	if J.has("backdrop"):
		var q := MeshInstance3D.new(); var qm := QuadMesh.new(); var bt := tex(J.backdrop); var bw: float = J.get("bd_w", 40.0); qm.size = Vector2(bw, bw * bt.get_height() / bt.get_width()); q.mesh = qm; var bm2 := StandardMaterial3D.new(); bm2.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; bm2.albedo_texture = bt; bm2.albedo_color = Color(1, 1, 1) * J.get("bd_emit", .5); bm2.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC; q.material_override = bm2; var ya := deg_to_rad(yaw); q.position = Vector3(-sin(ya) * 15.0, J.get("bd_y", -1.0), -cos(ya) * 15.0); q.rotation.y = ya; add_child(q); bd = q
	var cache := {}
	for p in J.models:
		if FileAccess.file_exists("res://" + p.glb): piece(p, cache)
	cam = Camera3D.new(); cam.fov = 19.2; add_child(cam); place(); t0 = Time.get_ticks_usec()
	if spin != "" and size4 == Vector2i.ZERO: size4 = Vector2i(720, 720)
	if size4 != Vector2i.ZERO:
		sv = SubViewport.new(); sv.size = size4; sv.world_3d = get_viewport().find_world_3d(); sv.msaa_3d = Viewport.MSAA_4X; sv.anisotropic_filtering_level = Viewport.ANISOTROPY_16X; sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(sv); svc = Camera3D.new(); sv.add_child(svc); svc.fov = cam.fov; svc.global_transform = cam.global_transform; svc.current = true
const SWAY := """shader_type spatial; render_mode cull_disabled;
uniform sampler2D a : source_color, filter_linear_mipmap_anisotropic; uniform sampler2D mr : filter_linear_mipmap_anisotropic; uniform vec4 col : source_color = vec4(1.0); uniform float met = 1.0; uniform float rou = 1.0; uniform float amp = 0.0; uniform vec3 c; uniform float h = 1.0; uniform float now = 0.0; uniform float ph = 0.0; uniform float gam = 1.0; uniform float sat = 1.0;
void vertex(){ vec3 d = VERTEX - c; float y = clamp(d.y / h, 0.0, 1.0); float r = length(d.xz) / h; float k = smoothstep(0.10, 0.55, r); float w = now * 1.5 + ph; VERTEX.x += amp * h * (k * sin(w + d.y / h * 5.0 + d.z / h * 4.0) + 0.35 * y * y * sin(w * .6)); VERTEX.z += amp * h * k * cos(w * .83 + d.x / h * 5.0) ; VERTEX.y += amp * h * (.6 * k * sin(w * 1.13 + r * 7.0) + .22 * y * sin(w * 1.2)); }
void fragment(){ vec4 t = texture(a, UV); vec4 m = texture(mr, UV); vec3 q = pow(t.rgb, vec3(gam)); q = max(mix(vec3(dot(q, vec3(.3, .59, .11))), q, sat), vec3(0.0)); ALBEDO = q * col.rgb; METALLIC = m.b * met; ROUGHNESS = m.g * rou; SPECULAR = .4; }"""
var swayers: Array[ShaderMaterial] = []
var placed: Array[Node3D] = []
var players := {}
var pose := -1.0
func piece(p: Dictionary, cache: Dictionary) -> void:
	if not cache.has(p.glb):
		var n := glb(p.glb); var ms := meshes(n); var ab := AABB(); var f := true; var lo: Array[Vector3] = []
		for m in ms:
			var a: AABB = m.transform * m.mesh.get_aabb(); ab = a if f else ab.merge(a); f = false
			for i in m.mesh.get_surface_count():
				var mt: BaseMaterial3D = m.mesh.surface_get_material(i); mt.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC; mt.cull_mode = BaseMaterial3D.CULL_DISABLED; mt.metallic_specular = .4
		for m in ms:
			for v in m.mesh.get_faces(): if v.y < ab.position.y + ab.size.y * p.get("foot", .08): lo.append(v)
		var a0 := lo[0]; var a1 := lo[0]
		for v in lo: a0 = a0.min(v); a1 = a1.max(v)
		cache[p.glb] = [n, ab, (a0 + a1) / 2.0, maxf(a1.x - a0.x, a1.z - a0.z)]
	var c: Array = cache[p.glb]; var g := Node3D.new(); var k: float = p.height / c[1].size.y; var q: Node3D = c[0].duplicate(); var disc: bool = p.get("disc", true); var inner := Node3D.new(); inner.add_child(q); q.position = Vector3(-c[2].x, -c[1].position.y, -c[2].z); inner.scale = Vector3.ONE * k; inner.rotation_degrees.y = p.get("turn", 0.0); inner.position.y = (.10 if disc else 0.0) - p.get("sink", 0.0); var sh: Array = p.get("shift", [0, 0]); inner.position.x = sh[0]; inner.position.z = sh[1]; g.add_child(inner)
	g.position = Vector3(p.pos[0] - J.cols / 2.0, 0, p.pos[1] - J.rows / 2.0); add_child(g); spinner = g; placed.append(g)
	for ap in g.find_children("*", "AnimationPlayer", true, false):
		players[placed.size() - 1] = ap; ap.play(ap.get_animation_list()[0]); ap.pause(); ap.seek(maxf(pose, 0.0), true)
	if true:
		var ab: AABB = c[1]
		for m in meshes(q):
			for i in m.mesh.get_surface_count():
				var o: BaseMaterial3D = m.mesh.surface_get_material(i)
				if o.albedo_texture == null: continue
				var sm := ShaderMaterial.new(); var sw := Shader.new(); sw.code = SWAY; sm.shader = sw; sm.set_shader_parameter("a", o.albedo_texture); sm.set_shader_parameter("mr", o.roughness_texture); sm.set_shader_parameter("col", Color(o.albedo_color.r * p.get("gain", 1.0), o.albedo_color.g * p.get("gain", 1.0), o.albedo_color.b * p.get("gain", 1.0))); sm.set_shader_parameter("met", o.metallic); sm.set_shader_parameter("rou", o.roughness); sm.set_shader_parameter("amp", p.get("sway", 0.0) if J.get("sway", true) else 0.0); sm.set_shader_parameter("gam", p.get("gam", J.get("gam", 1.22))); sm.set_shader_parameter("sat", p.get("sat", J.get("psat", 1.25))); sm.set_shader_parameter("c", Vector3(c[2].x, ab.position.y, c[2].z)); sm.set_shader_parameter("h", ab.size.y); sm.set_shader_parameter("ph", p.pos[0] * 1.7); m.set_surface_override_material(i, sm); swayers.append(sm)
	if disc:
		var r: float = p.get("radius", clampf(c[3] * k / 2.0 * 1.08, .34, .95)); var d := MeshInstance3D.new(); var cy := CylinderMesh.new(); cy.top_radius = r - .015; cy.bottom_radius = r;  cy.height = .085; cy.radial_segments = 96; d.mesh = cy; d.position.y = .06; var m := StandardMaterial3D.new(); m.albedo_color = Color(.02, .02, .022); m.roughness = .3; d.material_override = m; g.add_child(d)
		var rg := MeshInstance3D.new(); var to := TorusMesh.new(); to.inner_radius = r - .012; to.outer_radius = r + .016; to.rings = 96; to.ring_segments = 12; rg.mesh = to; rg.position.y = .045; var rm := StandardMaterial3D.new(); var rr: Array = p.get("ring", [.5, .33, .14]); rm.albedo_color = Color(rr[0], rr[1], rr[2]); rm.metallic = 1; rm.roughness = .32; rg.material_override = rm; g.add_child(rg)
func place() -> void:
	var a := deg_to_rad(yaw); var e := deg_to_rad(pit); cam.position = look + Vector3(sin(a) * cos(e), sin(e), cos(a) * cos(e)) * dist; cam.look_at(look)
	if bd: bd.position = Vector3(-sin(a) * 15.0, lerpf(1.6, J.get("bd_y", -5.2), clampf((pit - 8.0) / 25.0, 0, 1.6)), -cos(a) * 15.0); bd.rotation.y = a
func _input(ev: InputEvent) -> void:
	if ev is InputEventMouseMotion and ev.button_mask: yaw -= ev.relative.x * .25; pit = clampf(pit + ev.relative.y * .2, 4, 80); place()
	if ev is InputEventMouseButton and ev.pressed:
		if ev.button_index == MOUSE_BUTTON_WHEEL_UP: dist *= .95; place()
		if ev.button_index == MOUSE_BUTTON_WHEEL_DOWN: dist *= 1.05; place()
	if ev is InputEventKey and ev.pressed:
		match ev.keycode:
			KEY_1: yaw = -11; pit = 33; dist = 18.8; place()
			KEY_2: yaw = -8; pit = 12; dist = 15; place()
			KEY_3: yaw = 0; pit = 55; dist = 20; place()
			KEY_SPACE: for ap in players.values(): ap.stop(); ap.play(ap.get_animation_list()[0])
			KEY_ESCAPE: get_tree().quit()
func _process(dt: float) -> void:
	if not (mode == "film" and busy): t += dt
	frames += 1
	for w in swayers: w.set_shader_parameter("now", t)
	if mode == "film" and frames == 20 and not busy: busy = true; film()
	if mode == "bench":
		yaw = sin(t) * 30; place()
		if t > 2.0 and not began: began = true; frames = 0; t0 = Time.get_ticks_usec()
		if t > 7.0: print("bench: %.1f frames a second at %s, %d triangles" % [frames / ((Time.get_ticks_usec() - t0) / 1e6), get_viewport().size, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)]); get_tree().quit()
	if spin != "" and frames == 20 and not busy: busy = true; turn_all()
	if shot != "" and frames == 30 and sv: sv.get_texture().get_image().save_png(rel("shot_" + shot + ".png")); print("shot ", sv.size); get_tree().quit(); return
	if shot != "" and frames == 30: get_viewport().get_texture().get_image().save_png(rel("shot_" + shot + ".png")); print("shot ", get_viewport().size); get_tree().quit()

func turn_all() -> void:
	var box := AABB(); var first := true
	for m in meshes(spinner):
		var a: AABB = m.global_transform * m.mesh.get_aabb(); box = a if first else box.merge(a); first = false
	var r := 0.0
	for x in [box.position.x, box.end.x]:
		for z in [box.position.z, box.end.z]: r = maxf(r, Vector2(x, z).length())
	var half := maxf(box.size.y * .5 * cos(deg_to_rad(16)) + r * .28, r * .98); svc.fov = 16; var d := half * 1.06 / tan(deg_to_rad(8)); var L := Vector3(0, box.get_center().y, 0)
	svc.position = L + Vector3(0, sin(deg_to_rad(16)), cos(deg_to_rad(16))) * d; svc.look_at(L)
	for i in 24:
		spinner.rotation.y = i * TAU / 24.0
		await get_tree().process_frame
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		sv.get_texture().get_image().save_png(rel("spin/%s_%02d.png" % [spin, i]))
	print("spun ", spin); get_tree().quit()

func film() -> void:
	var K: Array = J.film; var end: float = K[-1][0]; var n := int(end * 30)
	for f in n:
		t = f / 30.0; var i := 0
		while i < K.size() - 2 and t >= K[i + 1][0]: i += 1
		var u := smoothstep(0.0, 1.0, (t - K[i][0]) / (K[i + 1][0] - K[i][0])); var v := []
		for q in range(1, 7): v.append(lerpf(K[i][q], K[i + 1][q], u))
		yaw = v[0]; pit = v[1]; dist = v[2]; look = Vector3(v[3], v[4], v[5]); place(); svc.global_transform = cam.global_transform
		for w in swayers: w.set_shader_parameter("now", t)
		var here := {}; var turned := {}
		for q in J.get("anim", []): if players.has(int(q[0])) and t >= q[1]: players[int(q[0])].seek(minf(t - q[1], 1.9), true)
		for a in J.get("acts", []):
			var k := int(a.i); var u2 := clampf((t - a.t) / a.d, 0, 1); var e := smoothstep(0.0, 1.0, u2); var n0: Node3D = placed[k]
			if not here.has(k): here[k] = Vector2(J.models[k].pos[0], J.models[k].pos[1]); turned[k] = 0.0
			var from: Vector2 = here[k]; var to := Vector2(a.to[0], a.to[1]) if a.has("to") else from; var p2 := from.lerp(to, e); here[k] = p2 if u2 < 1.0 else to; turned[k] += a.get("turn", 0.0) * e
			if u2 > 0.0 or not n0.has_meta("m"): n0.set_meta("m", 1); n0.position = Vector3(p2.x - J.cols / 2.0, sin(PI * u2) * a.get("hop", 0.0), p2.y - J.rows / 2.0)
			n0.rotation.y = deg_to_rad(turned[k]); n0.rotation.x = -sin(PI * u2) * .12 * a.get("hop", 0.0) / .35
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		sv.get_texture().get_image().save_jpg(rel("film/%s_%04d.jpg" % [J.get("name", "x"), f]), .94)
	print("filmed ", n); get_tree().quit()
