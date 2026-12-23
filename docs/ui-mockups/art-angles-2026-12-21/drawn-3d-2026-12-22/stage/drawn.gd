class_name Drawn extends Node3D
## One light model that looks like an ink drawing. Colours come from a tiny 32x16 palette picture.
var ap: AnimationPlayer; var body: ShaderMaterial; var sheet: ShaderMaterial; var line: ShaderMaterial; var mesh: MeshInstance3D; var t := 0.0; var fps := 12.0; var cur := ""; var acc := 0.0; var nm: String; var top := 4096
func _init(n: String, tex := 2048) -> void: nm = n; top = tex
func _ready() -> void:
	var g: Node3D = load("res://m/%s.glb" % nm).instantiate(); add_child(g); mesh = g.find_children("*", "MeshInstance3D", true, false)[0]; ap = g.find_children("*", "AnimationPlayer", true, false)[0]
	body = ShaderMaterial.new(); body.shader = load("res://ink.gdshader"); sheet = ShaderMaterial.new(); sheet.shader = load("res://inksheet.gdshader"); line = ShaderMaterial.new(); line.shader = load("res://line.gdshader")
	for m: ShaderMaterial in [body, sheet]: m.set_shader_parameter("ink_tex", load("res://m/%s_ink_%d.res" % [nm, top])); m.set_shader_parameter("map_tex", load("res://m/%s_map_%d.res" % [nm, top]))
	body.next_pass = line; mesh.set_surface_override_material(0, body); mesh.set_surface_override_material(1, sheet); mesh.extra_cull_margin = 2.0; paint("white")
	if nm == "apology": setp("pen", .41); setp("gain", 1.75)
	if nm == "pilgrim": setp("pen", .20); setp("gain", 1.35)
	for a: String in ap.get_animation_list(): ap.get_animation(a).loop_mode = Animation.LOOP_LINEAR if a in ["idle", "walk"] else Animation.LOOP_NONE
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
func setp(k: String, v: Variant) -> void: body.set_shader_parameter(k, v); sheet.set_shader_parameter(k, v)
func paint(scheme: String) -> void:
	var s: Dictionary = Schemes.get_scheme(nm, scheme); setp("palette", s.tex); setp("colour", s.get("colour", 1.0)); setp("blood", s.get("blood", 0.0)); setp("glow", s.get("glow", 0.0)); setp("inverse", s.get("inverse", 0.0))
	for k: String in ["ink_col", "paper", "shade_col", "blood_col", "glow_col"]:
		if s.has(k): setp(k, s[k])
	line.set_shader_parameter("ink_col", s.get("line_col", s.get("ink_col", Color(.012, .010, .012))))
func play(a: String, at := 0.0) -> void: cur = a; ap.play(a); ap.seek(at, true); acc = 0.0
func seek(a: String, at: float) -> void: ap.play(a); ap.seek(at, true)
func tick(d: float) -> void:  # drawings do not glide: hold each pose for a twelfth of a second
	t += d; acc += d; var f := 1.0 / fps
	if acc >= f - .0001: ap.advance(floorf((acc + .0001) / f) * f); acc -= floorf((acc + .0001) / f) * f; setp("t12", floorf(t * fps * .5)); line.set_shader_parameter("t12", floorf(t * fps * .5))
