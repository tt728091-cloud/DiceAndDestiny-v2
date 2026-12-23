extends Node3D
## how fast: args n=<extra monsters> secs= size= msaa=
var A := {}; var W: World; var L: Array = []; var t := 0.0; var fr := 0; var t0 := 0; var cam: Camera3D; var secs := 6.0; var ft := PackedFloat32Array(); var last := 0; var cpu := 0.0; var gpu := 0.0
func _ready() -> void:
	for a in OS.get_cmdline_user_args(): var q := a.split("=", true, 1); A[q[0]] = q[1] if q.size() > 1 else "1"
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0; var z := str(A.get("size", "1920x1080")).split("x"); var w := get_window(); w.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED; w.size = Vector2i(int(z[0]), int(z[1])); secs = float(A.get("secs", 6.0))
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color("0a0a0b"); env.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED; var we := WorldEnvironment.new(); we.environment = env; add_child(we); get_viewport().msaa_3d = Viewport.MSAA_4X if A.get("msaa", "4") == "4" else Viewport.MSAA_2X if A.msaa == "2" else Viewport.MSAA_DISABLED
	get_viewport().scaling_3d_scale = float(A.get("ss", 1.0))
	cam = Camera3D.new(); add_child(cam); cam.fov = 26; cam.position = Vector3(0, 11.5, 17.5); cam.look_at(Vector3(0, .8, 0)); var sun := DirectionalLight3D.new(); add_child(sun); sun.rotation_degrees = Vector3(-42, -40, 0); sun.shadow_enabled = A.get("shadow", "1") == "1"; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; sun.directional_shadow_max_distance = 40.0
	W = World.new(); add_child(W); W.bd.look("paper"); var p := ["drowned", "bruise", "tide", "altar", "ember", "reef", "carnival"]; var i := 0
	for d: Drawn in W.all(): d.paint(p[i % 7]); i += 1
	L = W.all(); var n := int(A.get("n", 0))
	for k in n: var d := W.who(["regent", "apology", "pilgrim"][k % 3], Vector2(k % 11, (k / 11) * 2 + .5), -30.0 - k * 17, 1.0, p[k % 7]); L.append(d)
	i = 0
	for d: Drawn in L: d.play(["walk", "attack", "idle"][i % 3], .37 * i); i += 1
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
func _process(dt: float) -> void:
	t += dt
	for d: Drawn in L:
		d.tick(dt)
		if not d.ap.is_playing(): d.play("attack")
	if t < 1.5: t0 = Time.get_ticks_usec(); last = t0; return
	var now := Time.get_ticks_usec(); ft.append((now - last) / 1000.0); last = now; fr += 1; var v := get_viewport().get_viewport_rid(); cpu += RenderingServer.viewport_get_measured_render_time_cpu(v); gpu += RenderingServer.viewport_get_measured_render_time_gpu(v)
	if t > 1.5 + secs:
		var tris := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME); var dc := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME); var vm := Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1e6; var tm := Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1e6; ft.sort()
		print("BENCH %s | size %s msaa %s | creatures %d | %.0f fps  slowest1%% %.1f ms | gpu %.2f ms cpu %.2f ms | tris drawn %.2fM calls %d | video mem %.0f MB, textures %.0f MB" % [RenderingServer.get_current_rendering_method(), get_viewport().get_visible_rect().size, A.get("msaa", "4"), L.size(), fr / ((now - t0) / 1e6), ft[int(ft.size() * .99)], gpu / fr, cpu / fr, tris / 1e6, dc, vm, tm])
		if A.has("shot"): get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://shot/%s.png" % A.shot))
		get_tree().quit()
