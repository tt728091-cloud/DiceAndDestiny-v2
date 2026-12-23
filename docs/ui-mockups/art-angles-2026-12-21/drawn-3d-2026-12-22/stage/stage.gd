extends Node3D
## args: name=regent paint=white cam=yaw,pitch,dist,x,y,z anim= at= shot=file size=WxH | sheet=anim n= | bench
var A := {}; var cam: Camera3D; var sv: SubViewport; var d: Drawn; var sun: DirectionalLight3D
func arg(k: String, v: Variant) -> Variant: return A.get(k, v)
func nums(s: String) -> Array: return Array(s.split(",")).map(func(x: String) -> float: return float(x))
func aim(c: Array, fov := 26.0) -> void:
	var y := deg_to_rad(c[0]); var p := deg_to_rad(c[1]); var l := Vector3(c[3], c[4], c[5]); cam.fov = fov; cam.position = l + Vector3(sin(y) * cos(p), sin(p), cos(y) * cos(p)) * c[2]; cam.look_at(l)
func setup(sz: Vector2i, live: bool) -> void:
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color(str(arg("bg", "0a0a0b"))); env.tonemap_mode = Environment.TONE_MAPPER_LINEAR; env.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED; var we := WorldEnvironment.new(); we.environment = env; add_child(we); cam = Camera3D.new(); cam.near = .1; cam.far = 80.0
	if live: add_child(cam); get_viewport().msaa_3d = Viewport.MSAA_4X
	else: sv = SubViewport.new(); sv.size = sz; sv.msaa_3d = Viewport.MSAA_4X; sv.anisotropic_filtering_level = Viewport.ANISOTROPY_16X; sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS; sv.world_3d = get_world_3d(); add_child(sv); sv.add_child(cam)
	cam.current = true; sun = DirectionalLight3D.new(); add_child(sun); var l := nums(str(arg("sun", "-34,36"))); sun.rotation_degrees = Vector3(-l[1], l[0], 0); sun.shadow_enabled = arg("shadow", "1") == "1"; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; sun.directional_shadow_max_distance = 30.0; sun.shadow_bias = .03; sun.shadow_normal_bias = 1.0; sun.shadow_blur = .6
func grab() -> Image:
	await get_tree().process_frame
	RenderingServer.force_draw(false, .016)
	return sv.get_texture().get_image()
func _ready() -> void:
	for a in OS.get_cmdline_user_args(): var q := a.split("=", true, 1); A[q[0]] = q[1] if q.size() > 1 else true
	var z := str(arg("size", "1400x1400")).split("x"); var sz := Vector2i(int(z[0]), int(z[1])); setup(sz, A.has("live"))
	d = Drawn.new(str(arg("name", "regent")), int(arg("tex", 2048))); add_child(d); d.paint(str(arg("paint", "white")).split(",")[0]); d.play(str(arg("anim", "idle")), float(arg("at", 0.0)))
	for k: String in A:
		if k.begins_with("m."): d.setp(k.substr(2), float(A[k]))
		if k.begins_with("l."): d.line.set_shader_parameter(k.substr(2), float(A[k]))
	if A.has("board"): _board()
	if A.has("slab"): bd = Board.new(); bd.bare = true; add_child(bd); var sl := bd.piece("slab", 0.0, 2.6); sl.scale = Vector3(1.28, 1, 1.28); sl.position = Vector3(0, 0, .12); bd.look(str(A.slab))
	var cs := str(arg("cam", "0,8,7.4,0,1.35,0")).split(";"); var out: Image; var i := 0; var cols := int(arg("cols", cs.size())); var paints := str(arg("paint", "white")).split(","); var tot := maxi(cs.size(), paints.size())
	if A.has("sheet"): tot = int(arg("n", 8))
	for q in tot:
		aim(nums(cs[q % cs.size()]), float(arg("fov", 26.0))); d.paint(paints[q % paints.size()])
		if A.has("sheet"): d.seek(str(A.sheet), d.ap.get_animation(str(A.sheet)).length * q / float(tot))
		for w in 3: await get_tree().process_frame
		var im: Image = await grab(); im.convert(Image.FORMAT_RGB8); cols = int(arg("cols", tot))
		if out == null: out = Image.create(sz.x * cols, sz.y * int(ceil(tot / float(cols))), false, Image.FORMAT_RGB8)
		out.blit_rect(im, Rect2i(Vector2i.ZERO, sz), Vector2i((q % cols) * sz.x, (q / cols) * sz.y))
	out.save_png(ProjectSettings.globalize_path("res://shot/%s.png" % str(arg("shot", "a")))); get_tree().quit()

var bd: Board
func _board() -> void:
	bd = Board.new(); add_child(bd); bd.block(0, 1, 1, 8); bd.block(1, 8, 6, -14); bd.block(2, 9, 1, 20); bd.block(3, 2, 6, 4); bd.look(str(A.board)); d.position = bd.at(6, 3); d.scale = Vector3.ONE * float(arg("scale", 1.45)); d.rotation_degrees.y = float(arg("yaw", -35))
	if A.has("sq"): bd.mark([Vector2i(1,3),Vector2i(2,3),Vector2i(3,3),Vector2i(1,4),Vector2i(2,4),Vector2i(3,4),Vector2i(2,5),Vector2i(2,2),Vector2i(1,5),Vector2i(3,5)], Color("5aa0e8")); bd.mark([Vector2i(4,4),Vector2i(4,5),Vector2i(5,4),Vector2i(5,5),Vector2i(5,6),Vector2i(6,5),Vector2i(6,6),Vector2i(4,6)], Color("f05050"))
