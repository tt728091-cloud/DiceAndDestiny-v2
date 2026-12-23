extends Node3D
## test pictures of the drawn board: arena= size= col= shot= tilt= dist= sc= far= marks=1 at=<seconds of now>
const ARENAS := {
	"open": ["............", "............", "............", "............", "............", "............", "............", "............", "............"],
	"door": [".....#......", ".....#......", ".....#......", ".....#......", "............", ".....#......", ".....#......", ".....#......", ".....#......"],
	"pillars": ["............", "..#....#....", "......#.....", "...#......#.", "............", ".....#..#...", "..#.........", "........#...", "....#......."],
	"swamp": ["....~~~~....", "....~~~~....", "....~~~~....", "....~~~~....", "....~~~~....", "....~~~~....", "....~~~~....", "....~~~~....", "....~~~~...."]}
const BLUE := Color("4fa3ff"); const RED := Color("e0533f"); const GOLD := Color("e8c069")
var A := {}; var cam: Camera3D; var sv: SubViewport
func arg(k: String, v: Variant) -> Variant: return A.get(k, v)
func _ready() -> void:
	for a in OS.get_cmdline_user_args(): var q := a.split("=", true, 1); A[q[0]] = q[1] if q.size() > 1 else true
	var z := str(arg("size", "1040x600")).split("x"); sv = SubViewport.new(); sv.own_world_3d = true; sv.size = Vector2i(int(z[0]), int(z[1])); sv.scaling_3d_scale = float(arg("ss", 1)); sv.msaa_3d = Viewport.MSAA_4X; sv.anisotropic_filtering_level = Viewport.ANISOTROPY_16X; sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS; sv.positional_shadow_atlas_size = 0; add_child(sv)
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color("050506"); env.tonemap_mode = Environment.TONE_MAPPER_LINEAR; env.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED; var we := WorldEnvironment.new(); we.environment = env; sv.add_child(we); cam = Camera3D.new(); sv.add_child(cam); cam.current = true
	var tilt := deg_to_rad(float(arg("tilt", 44))); cam.fov = float(arg("fov", 24)); var d := float(arg("dist", 21.8)); var tgt := Vector3(float(arg("x", 0)), 0, float(arg("z", .22))); cam.position = tgt + Vector3(0, sin(tilt), cos(tilt)) * d; cam.look_at(tgt)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-50, -38, 0); sun.shadow_enabled = true; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; sun.directional_shadow_max_distance = 40; sun.shadow_blur = .5; sv.add_child(sun)
	var col := float(arg("col", 0)); var rows: Array = (ARENAS[str(arg("arena", "pillars"))] as Array).map(func(s: String) -> Array: return Array(s.split("")).map(func(c: String) -> String: return {".": "floor", "#": "wall", "~": "swamp"}[c]))
	var b := InkBoard.new(rows); sv.add_child(b); b.colour(col); b.tick(float(arg("at", 3.0)))
	var who := [["blade-warden", 1, 4, 1], ["bell-diver", 9, 4, -1], ["brine-mask", 9, 1, -1], ["ribbon-eel", 8, 6, -1]]
	if A.has("line"): who = [["brine-mask", 7, 5, -1], ["bell-diver", 9, 5, -1], ["ribbon-eel", 5, 5, -1], ["blade-warden", 3, 5, 1]]
	if A.has("regent"): who.append([str(arg("regent", "")), 6, 4, -1])
	if A.has("hero"): who[0] = [str(arg("hero", "")), 1, 4, 1]
	for i in who.size():
		var c: Array = who[i]
		if str(c[0]).begins_with("/"):
			var im := Image.load_from_file(c[0]); im.generate_mipmaps(); var st := InkStandee.new("regent", ImageTexture.create_from_image(im), 2.1); sv.add_child(st); st.position = b.at(c[1], c[2]); st.colour(col); st.face_towards(Vector3(c[3], 0, .3)); st.seek(str(arg("move", "idle")), float(arg("mt", 1.0)), 1.0); var r2 := b.ring(RED); r2.position = st.position
			continue
		if not FileAccess.file_exists("res://kit/c/%s/body.glb" % c[0]): continue
		var m := InkCreature.new(c[0], str(arg("tex", "_half"))); sv.add_child(m); m.position = b.at(c[1], c[2]); m.scale = Vector3.ONE * float(arg("sc", 1.0)) * m.size; m.colour(col); m.on_board(); m.face_towards(Vector3(c[3], 0, .30)); m.seek("idle", 1.0 + i, 1.0 + i); var r := b.ring(BLUE if i == 0 else RED); r.position = m.position
	if A.has("marks"):
		b.mark([Vector2i(0, 3), Vector2i(1, 3), Vector2i(2, 3), Vector2i(0, 4), Vector2i(2, 4), Vector2i(3, 4), Vector2i(4, 4), Vector2i(1, 5), Vector2i(2, 5), Vector2i(3, 5), Vector2i(1, 2), Vector2i(0, 5)], Color(BLUE, .7)); b.mark([Vector2i(8, 3), Vector2i(9, 3), Vector2i(10, 4), Vector2i(8, 4), Vector2i(9, 4), Vector2i(9, 5)], Color(RED, .8)); b.path([Vector2(1, 4), Vector2(2, 4), Vector2(3, 4), Vector2(4, 4)], BLUE); b.path([Vector2(9, 1), Vector2(8, 2), Vector2(7, 3)], RED, true)
	if A.has("fx"):
		var fx := InkFx.new(cam); sv.add_child(fx); fx.colour(col); fx.missiles(b.at(1, 6) + Vector3(0, 1.2, 0), b.at(6, 7) + Vector3(0, .9, 0)); fx.slash(b.at(2, 2) + Vector3(0, 1.0, 0)); fx.hit(b.at(4, 3) + Vector3(0, .9, 0)); var sq: Array = []
		for y in 3:
			for x in 3: sq.append(b.at(7 + x, 3 + y))
		fx.fireball(b.at(1, 4) + Vector3(0, 1.3, 0), b.at(8, 4), sq); fx.splash(b.at(5, 6)); var steps := int(float(arg("fx", .3)) * 60.0)
		for i in steps: fx.tick(1.0 / 60.0)
	for w in 3: await get_tree().process_frame
	RenderingServer.force_draw(false, .016); sv.get_texture().get_image().save_png(ProjectSettings.globalize_path("res://shot/%s.png" % str(arg("shot", "a")))); get_tree().quit()
