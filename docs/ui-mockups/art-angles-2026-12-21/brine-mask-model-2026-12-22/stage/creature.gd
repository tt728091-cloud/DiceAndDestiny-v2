class_name Creature extends Node3D
## The Brine Mask: one light body with the drawing on it, the light in its heart, and the beam from its eye.
const LEN := 6.0
# time -> strength, for each move
const HEART := {"attack": [[0, 0], [.12, 0], [.78, 1.0], [.98, 1.15], [1.24, -.85], [2.2, -.95], [3.45, 0]], "hurt": [[0, 0], [.07, -.85], [.18, .45], [.30, -.6], [.44, .25], [.60, -.25], [.9, 0]], "death": [[0, 0], [.22, .75], [.42, -.2], [.58, .35], [.80, -.55], [.92, -.15], [1.25, -1], [9, -1]]}
const PALE := {"attack": [[0, 0], [.82, 0], [1.06, 1], [1.24, 1], [2.3, .6], [3.2, 0]]}
const EYE := {"attack": [[0, 0], [.98, 0], [1.22, .75], [1.30, 1], [2.12, 1], [2.36, 0]], "death": [[0, 0], [.2, .3], [.45, 0], [.58, .18], [.75, 0]]}
const BEAM := {"attack": [[0, 0], [1.24, 0], [1.31, 1.12], [1.42, .92], [2.05, 1.0], [2.24, .25], [2.32, 0]]}
var ap: AnimationPlayer; var skel: Skeleton3D; var mats: Array[ShaderMaterial] = []; var cur := ""; var t := 0.0; var beam: MeshInstance3D; var burst: MeshInstance3D; var face := -1; var info: Dictionary
static func tex(n: String) -> Texture2D:
	if ResourceLoader.exists("res://m/%s.res" % n): return load("res://m/%s.res" % n)
	var im := Image.load_from_file(ProjectSettings.globalize_path("res://m/%s.png" % n)); im.generate_mipmaps(); return ImageTexture.create_from_image(im)
func mat(sh: String, p := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://%s.gdshader" % sh); for k: String in p: m.set_shader_parameter(k, p[k])
	mats.append(m); return m
func _find(n: Node, c: String) -> Node: var l := n.find_children("*", c, true, false); return l[0] if l.size() else null
static func v3(a: Array) -> Vector3: return Vector3(a[0], a[1], a[2])
func _init(q := "") -> void:
	var a := (load("res://m/mask.glb") as PackedScene).instantiate(); add_child(a); ap = _find(a, "AnimationPlayer"); skel = _find(a, "Skeleton3D"); var b: MeshInstance3D = _find(a, "MeshInstance3D"); b.extra_cull_margin = 4.0; b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	b.set_surface_override_material(0, mat("skin", {"ink": tex("skin" + q), "tint": tex("skin_c" + q)})); info = JSON.parse_string(FileAccess.get_file_as_string("res://m/info.json"))
	var pm := PlaneMesh.new(); pm.size = Vector2(1, 1); pm.subdivide_width = 40; beam = MeshInstance3D.new(); beam.mesh = pm; beam.material_override = mat("beam", {"len": LEN}); beam.custom_aabb = AABB(Vector3(-1, -1, -1), Vector3(2, 2, LEN + 2)); add_child(beam)
	burst = MeshInstance3D.new(); burst.mesh = PlaneMesh.new(); burst.material_override = mat("burst"); burst.custom_aabb = AABB(Vector3(-1, -1, -1), Vector3(2, 2, 2)); add_child(burst); face = skel.find_bone(str(info.face)); beam.visible = false; burst.visible = false
	if ap:
		for n: String in ap.get_animation_list(): ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR if n in ["idle", "walk"] else Animation.LOOP_NONE
		ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
func setp(k: String, v: Variant) -> void:
	for m in mats: m.set_shader_parameter(k, v)
static func at(d: Dictionary, n: String, x: float) -> float:
	if not d.has(n): return 0.0
	var l: Array = d[n]
	for i in range(1, l.size()):
		if x <= l[i][0]: var u := clampf((x - l[i - 1][0]) / maxf(l[i][0] - l[i - 1][0], .001), 0, 1); return lerpf(l[i - 1][1], l[i][1], u * u * (3.0 - 2.0 * u))
	return l[-1][1]
## heart, light behind the mask and beam follow the move that is playing
func lights(x: float) -> void:
	var hb := at(HEART, cur, x); if cur in ["idle", "walk"] or hb == 0.0: hb += .07 * (.5 + .5 * sin(t * TAU / 1.6)) * (0.0 if still else 1.0)
	setp("heart", hb); setp("pale", at(PALE, cur, x)); var e := at(EYE, cur, x); setp("eye", e); var on := at(BEAM, cur, x); beam.visible = on > .01; burst.visible = e > .02 and cur == "attack"
	if not (beam.visible or burst.visible): return
	var g := skel.get_bone_global_pose(face); var r := g * skel.get_bone_global_rest(face).affine_inverse(); var p: Vector3 = r * v3(info.eye); var d: Vector3 = (r.basis * v3(info.dir)).normalized(); var bs := Basis.looking_at(-d); beam.transform = Transform3D(bs, p - d * .05); burst.transform = Transform3D(Basis(), p)
	var bm: ShaderMaterial = beam.material_override; bm.set_shader_parameter("on", on); bm.set_shader_parameter("head", clampf((x - 1.24) / .13, 0, 1)); bm.set_shader_parameter("tail", 0.0); bm.set_shader_parameter("now", t); var um: ShaderMaterial = burst.material_override; um.set_shader_parameter("on", clampf(e * .55 + on * .6, 0, 1.15)); um.set_shader_parameter("now", t)
var still := false
## 0 = the black and white drawing, 1 = full colour
func colour(v: float) -> void: setp("col", v)
func play(n: String, blend := .25) -> void: cur = n; ap.play(n, blend); ap.seek(0.0, true)
func tick(dt: float) -> void: t += dt; ap.advance(dt); lights(ap.current_animation_position if ap.is_playing() else ap.get_animation(cur).length)
func seek(n: String, x: float, now: float) -> void: cur = n; t = now; ap.play(n, 0.0); ap.seek(x, true); ap.advance(0.0); lights(x)
func rest() -> void: skel.reset_bone_poses(); setp("heart", 0.0); setp("pale", 0.0); setp("eye", 0.0); beam.visible = false; burst.visible = false
