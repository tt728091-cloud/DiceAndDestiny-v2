extends Node3D
## args: sheet=<anim> n=12 cam=yaw,pitch,dist,y[,x,z] size=WxH out=name plain | shot=... | film=... | bench
var A := {}; var cam: Camera3D; var sv: SubViewport; var rg: Regent; var env: Environment; var yaw := -14.0; var pit := 12.0; var dist := 9.0; var look := Vector3(0, 1.3, 0); var fov := 24.0; var battle: Node; var lights: Array = []; var dof := false; var pm: PanoramaSkyMaterial
func tex(p: String) -> Texture2D: return load("res://" + p)
func arg(k: String, d: Variant) -> Variant: return A.get(k, d)
func spot(pos: Vector3, at: Vector3, e: float, c: Color, ang: float, sh: bool, size := .25, fog := 1.0) -> SpotLight3D:
	var l := SpotLight3D.new(); add_child(l); l.position = pos; l.light_color = c; l.light_energy = e; l.spot_range = 34; l.spot_angle = ang; l.spot_attenuation = .7; l.spot_angle_attenuation = .8; l.shadow_enabled = sh; l.light_size = size; l.shadow_bias = .025; l.shadow_normal_bias = .7; l.light_volumetric_fog_energy = fog; l.look_at(at); l.light_energy *= float(arg("l%d" % lights.size(), 1.0)); lights.append(l); return l
func place() -> void:
	var a := deg_to_rad(yaw); var e := deg_to_rad(pit); cam.fov = fov; cam.position = look + Vector3(sin(a) * cos(e), sin(e), cos(a) * cos(e)) * dist; cam.look_at(look)
	if dof:  # close shots blur what is far behind, like a lens
		if cam.attributes == null: cam.attributes = CameraAttributesPractical.new()
		var ca: CameraAttributesPractical = cam.attributes; var near_ := clampf((13.0 - dist) / 8.0, 0.0, 1.0); ca.dof_blur_far_enabled = near_ > .02; ca.dof_blur_far_distance = dist + 3.0 + dist * .25; ca.dof_blur_far_transition = 9.0; ca.dof_blur_amount = .11 * near_
func _ready() -> void:
	RenderingServer.camera_attributes_set_dof_blur_quality(RenderingServer.DOF_BLUR_QUALITY_HIGH, true); RenderingServer.camera_attributes_set_dof_blur_bokeh_shape(RenderingServer.DOF_BOKEH_CIRCLE)
	for a in OS.get_cmdline_user_args(): var q := a.split("="); A[q[0]] = q[1] if q.size() > 1 else true
	if A.is_empty(): A = {"battle": true, "play": true, "live": true}  # started plainly: look at him yourself
	var sz := Vector2i(int(str(arg("size", "1920x1080")).split("x")[0]), int(str(arg("size", "1920x1080")).split("x")[1]))
	env = Environment.new(); var sky := Sky.new(); pm = PanoramaSkyMaterial.new(); pm.panorama = tex("r/mood.hdr"); pm.energy_multiplier = .6; sky.sky_material = pm; sky.radiance_size = Sky.RADIANCE_SIZE_512; env.sky = sky; env.sky_rotation = Vector3(0, deg_to_rad(float(arg("sky", 60))), 0); env.background_mode = Environment.BG_COLOR; env.background_color = Color(.004, .007, .009)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY; env.ambient_light_energy = .06; env.ambient_light_sky_contribution = 1.0; env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY; env.tonemap_mode = Environment.TONE_MAPPER_AGX; env.tonemap_exposure = 1.0; env.ssao_enabled = true; env.ssao_radius = .35; env.ssao_intensity = 2.4; env.ssao_power = 1.6; env.ssil_enabled = false; env.glow_enabled = true; env.glow_intensity = .40; env.glow_bloom = .0; env.glow_hdr_threshold = 1.6; env.glow_blend_mode = Environment.GLOW_BLEND_MODE_SCREEN; env.adjustment_enabled = true; env.adjustment_contrast = 1.22; env.adjustment_saturation = 1.10
	var we := WorldEnvironment.new(); we.environment = env; add_child(we); cam = Camera3D.new()
	var vp: Node = self
	if not A.has("live"): sv = SubViewport.new(); sv.size = sz; sv.msaa_3d = Viewport.MSAA_4X; sv.anisotropic_filtering_level = Viewport.ANISOTROPY_16X; sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS; sv.world_3d = get_viewport().find_world_3d(); sv.mesh_lod_threshold = 0.0; sv.positional_shadow_atlas_size = 8192; add_child(sv); vp = sv
	vp.add_child(cam); cam.current = true
	if A.has("cam"): var c := str(A.cam).split(","); yaw = float(c[0]); pit = float(c[1]); dist = float(c[2]); look.y = float(c[3]); look.x = float(c[4]) if c.size() > 4 else 0.0; look.z = float(c[5]) if c.size() > 5 else 0.0; fov = float(c[6]) if c.size() > 6 else fov
	if A.has("battle"): battle = load("res://battle.gd").new(); battle.S = self; add_child(battle); return
	spot(Vector3(-4.5, 7, 5), Vector3(0, 1.2, 0), 7, Color(1, .76, .52), 24, true); spot(Vector3(4.2, 4.6, -4.4), Vector3(0, 1.4, 0), 7, Color(.20, .80, .74), 34, true); spot(Vector3(-4.4, 3.4, -4.0), Vector3(0, 1.3, 0), 2.2, Color(.40, .60, 1.0), 34, false); spot(Vector3(2.6, 1.4, 5.5), Vector3(0, 1.2, 0), .5, Color(.55, .85, .8), 40, false, 1.0)
	var f := MeshInstance3D.new(); var pl := PlaneMesh.new(); pl.size = Vector2(60, 60); f.mesh = pl; var fm := StandardMaterial3D.new(); fm.albedo_color = Color(.030, .034, .036); fm.roughness = .7; fm.metallic_specular = .25; f.material_override = fm; add_child(f)
	rg = Regent.new(); add_child(rg); place(); tweak()
	if A.has("vs"): vs()
	elif A.has("sheet"): sheet()
	elif A.has("shot"): shot()
	elif A.has("bench"): bench()
func tweak() -> void:  # e.<environment property>=value, m.<material>.<uniform>=value
	for k: String in A:
		if k.begins_with("e."): env.set(k.substr(2), float(A[k]))
		elif k.begins_with("m."): var q := k.split("."); rg.mat[q[1]].set_shader_parameter(q[2], float(A[k]))
func grab() -> Image:
	await get_tree().process_frame
	RenderingServer.force_draw(false, .016)
	return sv.get_texture().get_image()
func sheet() -> void:
	var a: String = A.sheet; var n := int(arg("n", 12)); var cols := int(arg("cols", 6)); rg.ap.play(a); var L := rg.ap.get_animation(a).length; var t0 := float(arg("t0", 0.0)); var t1 := float(arg("t1", L)); var out: Image
	for i in 12: await get_tree().process_frame
	for i in n:
		rg.ap.seek(t0 + (t1 - t0) * i / maxf(n - 1, 1), true)
		await get_tree().process_frame
		var im: Image = await grab()
		if out == null: out = Image.create(sv.size.x * cols, sv.size.y * int(ceil(n / float(cols))), false, im.get_format())
		out.blit_rect(im, Rect2i(Vector2i.ZERO, sv.size), Vector2i((i % cols) * sv.size.x, (i / cols) * sv.size.y))
	out.save_png(ProjectSettings.globalize_path("res://shot/" + str(arg("out", a)) + ".png")); print("sheet ", a, " ", L); get_tree().quit()
func shot() -> void:
	rg.ap.play(str(arg("anim", "idle"))); rg.ap.seek(float(arg("at", 0.0)), true)
	for i in 24: await get_tree().process_frame
	var im: Image = await grab(); im.save_png(ProjectSettings.globalize_path("res://shot/" + str(A.shot) + ".png")); print("shot ", im.get_size()); get_tree().quit()
func bench(b: Node = null) -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	for i in 60: await get_tree().process_frame
	var t := Time.get_ticks_usec(); var n := 0
	while Time.get_ticks_usec() - t < 4000000:
		if b: b.tick(.008)
		else: rg.ap.advance(.008)
		n += 1; await get_tree().process_frame
	print("bench %.0f fps, %d triangles drawn" % [n / 4.0, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)]); get_tree().quit()

func vs() -> void:  # the old AI-made model and the new one, same light, turning side by side
	var old := Node3D.new(); add_child(old); var q: Node3D = load("res://old/mregent-768o.glb").instantiate(); var ab := AABB(); var f := true
	for m: MeshInstance3D in q.find_children("*", "MeshInstance3D", true, false): var a: AABB = m.transform * m.mesh.get_aabb(); ab = a if f else ab.merge(a); f = false
	var k := 2.75 / ab.size.y; old.add_child(q); q.scale = Vector3.ONE * k; q.position = -Vector3(ab.get_center().x, ab.position.y, ab.get_center().z) * k
	for l: Light3D in find_children("*", "Light3D", true, false): l.light_specular = float(arg("ls", .22))  # no glare on the eyes
	old.position = Vector3(-1.75, 0, 0); rg.position = Vector3(1.75, 0, 0); rg.scale = Vector3.ONE * float(arg("rs", 1.08)); var fps := 60; var t0 := float(arg("from", 0.0)); var t1 := float(arg("to", 9.0)); rg.ap.play("idle")
	for i in int(t1 * fps):
		var t := i / float(fps); var y := 360.0 * smoothstep(0.0, 1.0, clampf((t - .8) / 7.4, 0, 1)) ; old.rotation_degrees.y = y + float(arg("oy", 0)); rg.rotation_degrees.y = y; rg.ap.advance(1.0 / fps)
		if t >= t0:
			await get_tree().process_frame
			RenderingServer.force_draw(false, .016)
			sv.get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://film/%s_%05d.jpg" % [str(A.vs), i]), .93)
	print("filmed vs"); get_tree().quit()
