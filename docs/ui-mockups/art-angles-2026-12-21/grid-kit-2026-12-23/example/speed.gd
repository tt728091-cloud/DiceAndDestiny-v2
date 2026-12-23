extends SceneTree
## how fast the whole board runs: 1 hero, 4 enemies, walking, in a window. args: size=1920x1080 ss=1.5 tex=_half col=1
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var A := {}
	for a in OS.get_cmdline_user_args(): var q := a.split("="); A[q[0]] = q[1]
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0
	var z := str(A.get("size", "1920x1080")).split("x"); var sv := SubViewport.new(); sv.own_world_3d = true; sv.size = Vector2i(int(z[0]), int(z[1])); sv.scaling_3d_scale = float(A.get("ss", 1.5)); sv.msaa_3d = Viewport.MSAA_4X; sv.anisotropic_filtering_level = Viewport.ANISOTROPY_16X; sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS; root.add_child(sv)
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color("050506"); env.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED; var we := WorldEnvironment.new(); we.environment = env; sv.add_child(we); var cam := Camera3D.new(); cam.fov = 24; sv.add_child(cam); cam.position = Vector3(0, 0, .22) + Vector3(0, sin(deg_to_rad(44)), cos(deg_to_rad(44))) * 21.8; cam.look_at(Vector3(0, 0, .22))
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-50, -38, 0); sun.shadow_enabled = true; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; sun.directional_shadow_max_distance = 40; sv.add_child(sun); var show := TextureRect.new(); show.texture = sv.get_texture(); root.add_child(show)
	var rows: Array = ["............", "..#....#....", "......#.....", "...#......#.", "............", ".....#..#...", "..#.........", "........#...", "....#......."].map(func(s: String) -> Array: return Array(s.split("")).map(func(c: String) -> String: return "wall" if c == "#" else "floor"))
	var b := InkBoard.new(rows); sv.add_child(b); var L: Array[InkCreature] = []; var col := float(A.get("col", 1)); b.colour(col)
	for w: Array in [["blade-warden", 1, 4], ["bell-diver", 9, 4], ["brine-mask", 9, 1], ["ribbon-eel", 8, 6], ["bell-diver", 6, 7]]: var m := InkCreature.new(w[0], str(A.get("tex", "_half"))); sv.add_child(m); m.position = b.at(w[1], w[2]); m.scale = Vector3.ONE * m.size; m.on_board(); m.colour(col); m.play("walk"); b.ring(Color.RED).position = m.position; L.append(m)
	for i in 60: await process_frame
	var t0 := Time.get_ticks_usec(); var n := 0; var last := t0; var worst := 0
	while Time.get_ticks_usec() - t0 < 6000000:
		await process_frame; n += 1; var t := Time.get_ticks_usec(); worst = maxi(worst, t - last); var dt := (t - last) / 1e6; last = t; b.tick(dt)
		for m in L: (m.tick(dt) if m.ap.is_playing() else m.play("walk"))
	print("frames a second %.0f, slowest frame %.1f ms, pictures in memory %.0f MB, all video memory %.0f MB, triangles %d, draw calls %d" % [n / 6.0, worst / 1000.0, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1e6, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1e6, sv.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME), sv.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)]); quit()
