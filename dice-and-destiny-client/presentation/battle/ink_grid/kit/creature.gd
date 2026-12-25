class_name InkCreature extends Node3D
## One light body with its drawing on it, its moves, and the drawn effects named in its info.json.
## Loads any creature of the kit: InkCreature.new("bell-diver"), optional "_half" for the small pictures.
## The front of every model looks along its `forward` (info.json, flat direction); face_towards() uses it.
static var HERE: String = (InkCreature as Script).resource_path.get_base_dir()   # the kit may live in any folder
static var DIR: String = HERE + "/c/"
var id := ""; var ap: AnimationPlayer; var skel: Skeleton3D; var body: MeshInstance3D; var mats: Array[ShaderMaterial] = []; var cur := ""; var t := 0.0; var info: Dictionary; var fx: Array = []; var still := false
var pivot := Node3D.new()   # everything hangs here, moved so that the feet are at the creature's own origin
var forward := Vector3(0, 0, 1); var beam: MeshInstance3D; var burst: MeshInstance3D
const LOOPS := ["idle", "walk", "run", "guard"]
static var _tex := {}
static func tex(who: String, n: String) -> Texture2D:
	var p := DIR + who + "/" + n
	if not _tex.has(p):
		if ResourceLoader.exists(p + ".res"): _tex[p] = load(p + ".res")
		else: var im := Image.load_from_file(ProjectSettings.globalize_path(p + ".png")); im.generate_mipmaps(); _tex[p] = ImageTexture.create_from_image(im)
	return _tex[p]
func mat(sh: String, p := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load(HERE + "/%s.gdshader" % sh)
	for k: String in p: m.set_shader_parameter(k, p[k])
	mats.append(m); return m
static func _find(n: Node, c: String) -> Node: var l := n.find_children("*", c, true, false); return l[0] if l.size() else null
static func v3(a: Array) -> Vector3: return Vector3(a[0], a[1], a[2])
func _init(who := "bell-diver", q := "") -> void:
	id = who; info = JSON.parse_string(FileAccess.get_file_as_string(DIR + who + "/info.json")); var a := (load(DIR + who + "/body.glb") as PackedScene).instantiate(); add_child(pivot); pivot.add_child(a); var bd: Dictionary = info.get("board", {}); var ft: Array = bd.get("foot", [0, 0]); pivot.position = Vector3(-ft[0], bd.get("lift", 0.0), -ft[1]); size = bd.get("size", 1.0); ap = _find(a, "AnimationPlayer"); skel = _find(a, "Skeleton3D"); body = _find(a, "MeshInstance3D"); body.extra_cull_margin = 4.0
	body.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	var p := {"ink": tex(who, "skin" + q), "tint": tex(who, "skin_c" + q)}
	if info.has("glow_a"): p["glow_a"] = v3(info.glow_a); p["glow_b"] = v3(info.glow_b)
	for k: String in info.get("paint", {}): p[k] = info.paint[k]
	if ResourceLoader.exists(DIR + who + "/stuff.res"): p["stuff"] = tex(who, "stuff"); p["sorted"] = 1.0   # what it is made of (../harm/harm.gdshaderinc)
	body.set_surface_override_material(0, mat("skin_heart" if info.has("beam") else "skin", p))
	if info.has("forward"): forward = v3(info.forward).normalized()
	for f: Dictionary in info.get("fx", []): _fx(f)
	if info.has("beam"): _beam()
	for n: String in ap.get_animation_list(): ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR if n in LOOPS else Animation.LOOP_NONE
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
	n.material_override = m; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n.custom_aabb = AABB(Vector3(-4, -4, -4), Vector3(8, 8, 8)); n.visible = false; pivot.add_child(n); fx.append({"f": f, "n": n, "m": m, "b": skel.find_bone(str(f.bone).replace(".", "_"))})
## the Brine Mask: the heart lights, washes out, and the beam leaves the eye. `reach` = how far, in model units.
func _beam() -> void:
	var pm := PlaneMesh.new(); pm.size = Vector2(1, 1); pm.subdivide_width = 40; beam = MeshInstance3D.new(); beam.mesh = pm; beam.material_override = mat("beam", {"len": 6.0}); beam.custom_aabb = AABB(Vector3(-1, -1, -1), Vector3(2, 2, 14)); beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; pivot.add_child(beam)
	burst = MeshInstance3D.new(); burst.mesh = PlaneMesh.new(); burst.material_override = mat("burst"); burst.custom_aabb = AABB(Vector3(-1, -1, -1), Vector3(2, 2, 2)); burst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; pivot.add_child(burst); beam.visible = false; burst.visible = false
var size := 1.0   # how big it stands on the board (info.json board.size); the board view scales by this
var reach := 6.0; var aim_at := Vector3.INF   # beam length; or a spot in world space the beam must hit
func _beam_lights(x: float) -> void:
	var k: Dictionary = info.beam; var hb := at(k.heart.get(cur, []), x)
	if cur in LOOPS or hb == 0.0: hb += .07 * (.5 + .5 * sin(t * TAU / 1.6)) * (0.0 if still else 1.0)
	setp("heart", hb); setp("pale", at(k.pale.get(cur, []), x)); var e := at(k.eye_light.get(cur, []), x); setp("eye", e); var on := at(k.on.get(cur, []), x); beam.visible = on > .01; burst.visible = e > .02 and cur == "attack"
	if not (beam.visible or burst.visible): return
	var face := skel.find_bone(str(k.face)); var r := skel.get_bone_global_pose(face) * skel.get_bone_global_rest(face).affine_inverse(); var p: Vector3 = r * v3(k.eye); var d: Vector3 = (r.basis * v3(k.dir)).normalized(); var ln := reach
	if aim_at.is_finite(): var g := pivot.global_transform.affine_inverse() * aim_at - p; d = g.normalized(); ln = g.length()
	beam.transform = Transform3D(Basis.looking_at(-d), p - d * .05); burst.transform = Transform3D(Basis(), p); (beam.material_override as ShaderMaterial).set_shader_parameter("len", ln)
	var bm: ShaderMaterial = beam.material_override; bm.set_shader_parameter("on", on); bm.set_shader_parameter("head", clampf((x - 1.24) / .13, 0, 1)); bm.set_shader_parameter("tail", 0.0); bm.set_shader_parameter("now", t); var um: ShaderMaterial = burst.material_override; um.set_shader_parameter("on", clampf(e * .55 + on * .6, 0, 1.15)); um.set_shader_parameter("now", t)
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
	if beam: _beam_lights(x); return
	var g: Dictionary = info.get("glow", {}); var v := at(g.get(cur, []), x)
	if (cur in LOOPS or v == 0.0) and info.has("pulse"): v += float(info.pulse) * (.5 + .5 * sin(t * TAU / 1.9)) * (0.0 if still else 1.0)
	setp("glow", v)
	if info.has("light"): _lamp(info.light, v)
	for e: Dictionary in fx:
		var f: Dictionary = e.f; var m: ShaderMaterial = e.m; var n: GeometryInstance3D = e.n
		if f.type == "puff":
			var here: bool = f.move == cur and x >= float(f.t0) and x <= float(f.t1) + float(f.life) * 1.4; n.visible = here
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
## the light it carries falls on its own body (lamp.gdshaderinc); it grows and goes out with `glow`
func _lamp(l: Dictionary, v: float) -> void:
	if not pivot.is_inside_tree(): return
	var p: Vector3 = pivot.global_transform * spot(skel.find_bone(str(l.bone).replace(".", "_")), v3(l.at)); var on: float = lerpf(float(l.get("rest", .4)), 1.0, maxf(v, 0.0)) * (1.0 + minf(v, 0.0))
	setp("lamp", Vector4(p.x, p.y, p.z, on * float(l.get("power", 1.0)))); setp("lamp_reach", float(l.get("reach", .5)) * size); setp("lamp_through", float(l.get("through", .7)))
## 0 = the black and white drawing, 1 = full colour
## seen small on the board: bolder drawing, a chalk rim, and in colour a little more light, so that it stands out from the stone
func on_board() -> void: setp("far", 1.0); setp("bold", .65); setp("gain", 2.6); setp("wash", .05)
func colour(v: float) -> void: setp("col", v)
func has_move(n: String) -> bool: return ap.has_animation(n)
## a move this creature does not have is replaced by the nearest one it has
const INSTEAD := {"run": "walk", "cast": "attack", "guard": "idle"}
func named(n: String) -> String: return n if ap.has_animation(n) else INSTEAD.get(n, "idle")
## seconds from the start of a move until its blow lands (or the spell leaves the hand)
func hit_time(n: String) -> float: return float((info.get("hit", {}) as Dictionary).get(named(n), length(n) * .4))
func length(n: String) -> float: return ap.get_animation(named(n)).length
func play(n: String, blend := .25, speed := 1.0) -> void: cur = named(n); ap.play(cur, blend, speed); ap.seek(0.0, true)
func tick(dt: float) -> void: t += dt; ap.advance(dt); lights(ap.current_animation_position if ap.is_playing() else ap.get_animation(cur).length)
func seek(n: String, x: float, now: float) -> void: cur = named(n); t = now; ap.play(cur, 0.0); ap.seek(x, true); ap.advance(0.0); lights(x)
## the yaw (radians) that turns the model's own front towards a flat direction on the board
## how fast "walk" or "run" must play so that the feet do not slide at `v` squares a second (kept within what still looks right)
func stride(n: String, v: float) -> float: var s := v3(info.get("step_run" if n == "run" and info.has("step_run") else "step", [0, 0, 1])).length() * size; return clampf(v / maxf(s, .05), .7, 2.4)
func yaw_to(d: Vector3) -> float: return atan2(d.x, d.z) - atan2(forward.x, forward.z)
func face_towards(d: Vector3) -> void: rotation.y = yaw_to(d)
