extends Node3D
## args: cam=yaw,pitch,dist,x,y,z;... fov= size=WxH anim= at=a,b,c shot= tex= wind= cols=
var A := {}; var cam: Camera3D; var sv: SubViewport; var d: Apology
const FRONT := [0.0, 2.5, 9.0, 0.0, .9565, 0.0]; const FOV := 17.957
func arg(k: String, v: Variant) -> Variant: return A.get(k, v)
func nums(s: String) -> Array: return Array(s.split(",")).map(func(x: String) -> float: return float(x))
func aim(c: Array, fov := FOV) -> void:
	var y := deg_to_rad(c[0]); var p := deg_to_rad(c[1]); var l := Vector3(c[3], c[4], c[5]); cam.fov = fov; cam.position = l + Vector3(sin(y) * cos(p), sin(p), cos(y) * cos(p)) * c[2]; cam.look_at(l)
func setup(sz: Vector2i, live: bool) -> void:
	var env := Environment.new(); env.background_mode = Environment.BG_CANVAS; env.background_canvas_max_layer = -5; env.tonemap_mode = Environment.TONE_MAPPER_LINEAR; env.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED; var we := WorldEnvironment.new(); we.environment = env; add_child(we); cam = Camera3D.new(); cam.near = .2; cam.far = 60.0
	if live: add_child(cam); get_viewport().msaa_3d = Viewport.MSAA_4X
	else: sv = SubViewport.new(); sv.size = sz; sv.msaa_3d = Viewport.MSAA_4X; sv.anisotropic_filtering_level = Viewport.ANISOTROPY_16X; sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS; sv.world_3d = get_world_3d(); add_child(sv); sv.add_child(cam)
	cam.current = true; backdrop(sv if sv else self)
var back: TextureRect; var plain: ColorRect
static func pic(n: String) -> Texture2D: var im := Image.load_from_file(ProjectSettings.globalize_path("res://m/%s.png" % n)); im.generate_mipmaps(); return ImageTexture.create_from_image(im)
static func sheet_(n: String) -> TextureRect: var r := TextureRect.new(); r.texture = pic(n); r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; r.stretch_mode = TextureRect.STRETCH_SCALE; r.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS; return r
func backdrop(host: Node) -> void: var l := CanvasLayer.new(); l.layer = -10; host.add_child(l); plain = ColorRect.new(); plain.color = Color("0a0c0b"); plain.set_anchors_preset(Control.PRESET_FULL_RECT); l.add_child(plain); back = sheet_("paper"); back.modulate.a = 0.0; l.add_child(back)
## shift: how far right of the middle the model stands, in screen heights
func view(c: Array, shift := 0.0, fov := FOV) -> void: aim(c, fov); var h := 2.0 * cam.near * tan(deg_to_rad(fov) * .5); cam.set_frustum(h, Vector2(-shift * h, 0), cam.near, cam.far)
func lay(r: Control, w: Vector2, shift := 0.0) -> void: r.size = Vector2(w.y * .8, w.y); r.position = Vector2(w.x * .5 + shift * w.y - r.size.x * .5, 0)
func grab() -> Image:
	await get_tree().process_frame
	RenderingServer.force_draw(false, .016)
	return sv.get_texture().get_image()
func _ready() -> void:
	for a in OS.get_cmdline_user_args(): var q := a.split("=", true, 1); A[q[0]] = q[1] if q.size() > 1 else true
	var z := str(arg("size", "1024x1280")).split("x"); var sz := Vector2i(int(z[0]), int(z[1])); setup(sz, false); d = Apology.new(str(arg("tex", ""))); add_child(d); d.setp("wind", float(arg("wind", 0.0))); d.colour(float(arg("col", 0.0))); d.gore(float(arg("gore", 1.0))); d.setp("cut", float(arg("cut", -1.0)))
	for k: String in A:
		if k.begins_with("s."): d.strand.set_shader_parameter(k.substr(2), float(A[k]))
	if A.has("nohair"): (d._find(d, "MeshInstance3D") as MeshInstance3D).get_surface_override_material(2).set_shader_parameter("fat", 0.0)
	var cs := str(arg("cam", "0,2.5,9,0,.9565,0")).split(";"); var at := nums(str(arg("at", "0"))); var tot := maxi(cs.size(), at.size()); var cols := int(arg("cols", tot)); var out := Image.create(sz.x * cols, sz.y * int(ceil(tot / float(cols))), false, Image.FORMAT_RGB8)
	for i in tot:
		aim(nums(cs[i % cs.size()]), float(arg("fov", FOV))); d.seek(str(arg("anim", "idle")), at[i % at.size()], at[i % at.size()]); 
		if not A.has("anim"): d.skel.reset_bone_poses()
		for w in 2: await get_tree().process_frame
		var im: Image = await grab(); im.convert(Image.FORMAT_RGB8); out.blit_rect(im, Rect2i(Vector2i.ZERO, sz), Vector2i((i % cols) * sz.x, (i / cols) * sz.y))
	out.save_png(ProjectSettings.globalize_path("res://shot/%s.png" % str(arg("shot", "a")))); get_tree().quit()
