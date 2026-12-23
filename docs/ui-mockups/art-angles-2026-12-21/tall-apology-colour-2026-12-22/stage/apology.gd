class_name Apology extends Node3D
## The Tall Apology: body, hair, stone and cane, with the drawing on them.
var ap: AnimationPlayer; var skel: Skeleton3D; var mats: Array[ShaderMaterial] = []; var strand: ShaderMaterial; var stone: Node3D; var still: ShaderMaterial; var cur := ""; var t := 0.0
static func tex(n: String) -> Texture2D:
	if ResourceLoader.exists("res://m/%s.res" % n): return load("res://m/%s.res" % n)
	var im := Image.load_from_file(ProjectSettings.globalize_path("res://m/%s.png" % n)); im.generate_mipmaps(); return ImageTexture.create_from_image(im)
func mat(sh: String, p := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://%s.gdshader" % sh); for k: String in p: m.set_shader_parameter(k, p[k])
	mats.append(m); return m
func _find(n: Node, c: String) -> Node: return n.find_children("*", c, true, false)[0]
func _init(q := "") -> void:
	var a := (load("res://m/apology.glb") as PackedScene).instantiate(); add_child(a); ap = _find(a, "AnimationPlayer"); skel = _find(a, "Skeleton3D"); var b: MeshInstance3D = _find(a, "MeshInstance3D"); b.extra_cull_margin = 1.0; b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var body := mat("skin", {"ink": tex("body" + q), "tint": tex("body_c" + q)}); body.next_pass = mat("line"); var sh := mat("skin", {"ink": tex("shell" + q), "tint": tex("shell_c" + q), "hair": true}); strand = mat("strand"); b.set_surface_override_material(0, body); b.set_surface_override_material(1, sh); b.set_surface_override_material(2, strand); var hm := mat("skin", {"ink": tex("bits" + q), "tint": tex("bits_c" + q)}); hm.next_pass = mat("line", {"part": true, "width": 1.3}); b.set_surface_override_material(3, hm)
	stone = (load("res://m/stone.glb") as PackedScene).instantiate(); add_child(stone); var s: MeshInstance3D = _find(stone, "MeshInstance3D"); s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; s.set_surface_override_material(0, mat("skin", {"ink": tex("top" + q), "tint": tex("top_c" + q)})); s.set_surface_override_material(1, mat("skin", {"ink": tex("bits" + q), "tint": tex("bits_c" + q), "shade": 1.0})); s.set_surface_override_material(3, mat("cane", {"ink": tex("bits" + q), "tint": tex("bits_c" + q)})); still = mat("strand", {"wind": 0.0}); s.set_surface_override_material(2, still)
	for n: String in ap.get_animation_list(): ap.get_animation(n).loop_mode = Animation.LOOP_LINEAR if n == "idle" else Animation.LOOP_NONE
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
func setp(k: String, v: Variant) -> void:
	for m in mats: if not (k == "wind" and m == still): m.set_shader_parameter(k, v)
## 0 = the black and white drawing, 1 = full colour
func colour(v: float) -> void: setp("col", v)
func gore(v: float) -> void: setp("gore", v)
func play(n: String, blend := .25) -> void: cur = n; ap.play(n, blend); ap.seek(0.0, true)
func tick(dt: float) -> void: t += dt; ap.advance(dt); setp("now", t)
func seek(n: String, x: float, now: float) -> void: cur = n; ap.play(n, 0.0); ap.seek(x, true); ap.advance(0.0); t = now; setp("now", now)
