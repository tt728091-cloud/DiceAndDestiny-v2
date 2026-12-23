class_name Creature extends Node3D
## one light body with the drawing on it, its moves, and the few drawn effects named in m/info.json
var ap: AnimationPlayer; var skel: Skeleton3D; var mats: Array[ShaderMaterial] = []; var cur := ""; var t := 0.0; var info: Dictionary; var fx: Array = []; var still := false
static func tex(n: String) -> Texture2D:
	if ResourceLoader.exists("res://m/%s.res" % n): return load("res://m/%s.res" % n)
	var im := Image.load_from_file(ProjectSettings.globalize_path("res://m/%s.png" % n)); im.generate_mipmaps(); return ImageTexture.create_from_image(im)
func mat(sh: String, p := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://%s.gdshader" % sh); for k: String in p: m.set_shader_parameter(k, p[k])
	mats.append(m); return m
func _find(n: Node, c: String) -> Node: var l := n.find_children("*", c, true, false); return l[0] if l.size() else null
static func v3(a: Array) -> Vector3: return Vector3(a[0], a[1], a[2])
func _init(q := "") -> void:
	info = JSON.parse_string(FileAccess.get_file_as_string("res://m/info.json")); var a := (load("res://m/body.glb") as PackedScene).instantiate(); add_child(a); ap = _find(a, "AnimationPlayer"); skel = _find(a, "Skeleton3D"); var b: MeshInstance3D = _find(a, "MeshInstance3D"); b.extra_cull_margin = 4.0; b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var p := {"ink": tex("skin" + q), "tint": tex("skin_c" + q)}
	if info.has("glow_a"): p["glow_a"] = v3(info.glow_a); p["glow_b"] = v3(info.glow_b)
	for k: String in info.get("paint", {}): p[k] = info.paint[k]
	b.set_surface_override_material(0, mat("skin", p))
	for f: Dictionary in info.get("fx", []): _fx(f)
	if ap:
		for n: String in ap.get_animation_list(): ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR if n in ["idle", "walk", "run", "guard"] else Animation.LOOP_NONE
		ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
func _fx(f: Dictionary) -> void:
	var n: GeometryInstance3D; var m := mat(f.type); m.set_shader_parameter("size", float(f.get("size", .4)))
	if f.has("tone"): m.set_shader_parameter("tone", Color(f.tone[0], f.tone[1], f.tone[2]))
	if f.has("tone_a"): m.set_shader_parameter("tone_a", v3(f.tone_a)); m.set_shader_parameter("tone_b", v3(f.tone_b))
	if f.type == "puff":
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; var qm := QuadMesh.new(); qm.size = Vector2(1, 1); mm.mesh = qm; mm.instance_count = int(f.n); var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; n = mi; m.set_shader_parameter("dots", float(f.get("dots", 0))); m.set_shader_parameter("wet", float(f.get("wet", 0)))
	else:
		var mi := MeshInstance3D.new(); mi.mesh = PlaneMesh.new(); (mi.mesh as PlaneMesh).size = Vector2(1, 1); n = mi
		if f.type == "ring": m.set_shader_parameter("flat_", float(f.get("flat", 0))); m.set_shader_parameter("waves", float(f.get("waves", 3)))
	n.material_override = m; n.custom_aabb = AABB(Vector3(-4, -4, -4), Vector3(8, 8, 8)); n.visible = false; add_child(n); fx.append({"f": f, "n": n, "m": m, "b": skel.find_bone(str(f.bone).replace(".", "_"))})
func setp(k: String, v: Variant) -> void:
	for m in mats: m.set_shader_parameter(k, v)
static func at(l: Array, x: float) -> float:
	for i in range(1, l.size()):
		if x <= l[i][0]: var u := clampf((x - l[i - 1][0]) / maxf(l[i][0] - l[i - 1][0], .001), 0, 1); return lerpf(l[i - 1][1], l[i][1], u * u * (3.0 - 2.0 * u))
	return l[-1][1] if l.size() else 0.0
static func rnd(n: float) -> float: return fposmod(sin(n * 78.233) * 43758.5453, 1.0)
func spot(b: int, p: Vector3) -> Vector3: return skel.get_bone_global_pose(b) * skel.get_bone_global_rest(b).affine_inverse() * p
## the light inside and the drawn effects follow the move that is playing
func lights(x: float) -> void:
	var g: Dictionary = info.get("glow", {}); var v := at(g.get(cur, []), x)
	if (cur in ["idle", "walk"] or v == 0.0) and info.has("pulse"): v += float(info.pulse) * (.5 + .5 * sin(t * TAU / 1.9)) * (0.0 if still else 1.0)
	setp("glow", v)
	for e: Dictionary in fx:
		var f: Dictionary = e.f; var m: ShaderMaterial = e.m; var n: GeometryInstance3D = e.n
		if f.type == "puff":
			var here: bool = f.move == cur; n.visible = here
			if not here: continue
			var mm := (n as MultiMeshInstance3D).multimesh; var N := mm.instance_count
			for i in N:
				var s := float(i) + float(f.get("seed", 0)) * 17.0; var t0: float = lerpf(f.t0, f.t1, (i + rnd(s)) / N); var life: float = float(f.life) * (.7 + .6 * rnd(s + 5.0)); var u := (x - t0) / life; var on := 1.0 if u > 0.0 and u < 1.0 else 0.0; var from: Vector3 = v3(f.at)
				if f.has("ats"): from = v3(f.ats[i % f.ats.size()])
				if e.b >= 0: from = spot(e.b, from)
				var d := v3(f.dir) + Vector3(rnd(s + 1.0) - .5, rnd(s + 2.0) - .5, rnd(s + 3.0) - .5) * 2.0 * float(f.get("spread", .4)); var way := d * float(f.speed) * (1.0 - exp(-2.2 * maxf(u, 0.0) * life)) / 2.2; var y := float(f.get("rise", 0.0)) * maxf(u, 0.0) * maxf(u, 0.0) * life * life; var pos := from + way + Vector3(0, y, 0); pos.y = maxf(pos.y, .03); var sz: float = float(f.get("size", .2)) * (.35 + 1.0 * sqrt(clampf(u, 0, 1))) * (.6 + .8 * rnd(s + 4.0))
				var bs := Basis.from_scale(Vector3.ONE * maxf(sz, .001))
				if f.has("wet"): # thrown water: long drops that point the way they fly
					var vel := d * float(f.speed) * exp(-2.2 * maxf(u, 0.0) * life) + Vector3(0, 2.0 * float(f.get("rise", 0.0)) * maxf(u, 0.0) * life, 0); var wd := float(f.size) * (.17 + .66 * pow(rnd(s + 4.0), 3.0)); bs = Basis(vel.normalized() * maxf(wd * 1.4, wd * (3.0 + 4.4 * vel.length() * rnd(s + 6.0))), Vector3(0, wd, 0), Vector3(0, 0, wd))
				mm.set_instance_transform(i, Transform3D(bs, pos)); mm.set_instance_custom_data(i, Color(clampf(u, 0, 1), rnd(s + 7.0), rnd(s + 8.0) * 6.28 + u * .8, on))
			continue
		var k: Array = f.keys.get(cur, []); var on := at(k, x); n.visible = on > .01
		if not n.visible: continue
		n.position = spot(e.b, v3(f.at)) if e.b >= 0 else v3(f.at); m.set_shader_parameter("on", on); m.set_shader_parameter("now", t)
		if f.type == "ring": m.set_shader_parameter("age", at(f.age.get(cur, []), x))
## 0 = the black and white drawing, 1 = full colour
func colour(v: float) -> void: setp("col", v)
func play(n: String, blend := .25) -> void: cur = n; ap.play(n, blend); ap.seek(0.0, true)
func tick(dt: float) -> void: t += dt; ap.advance(dt); lights(ap.current_animation_position if ap.is_playing() else ap.get_animation(cur).length)
func seek(n: String, x: float, now: float) -> void: cur = n; t = now; ap.play(n, 0.0); ap.seek(x, true); ap.advance(0.0); lights(x)
func rest() -> void:
	skel.reset_bone_poses(); setp("glow", 0.0)
	for e: Dictionary in fx: e.n.visible = false
