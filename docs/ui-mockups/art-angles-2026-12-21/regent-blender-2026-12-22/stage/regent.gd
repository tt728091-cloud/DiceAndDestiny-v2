class_name Regent
extends Node3D
## The Drowned Regent: loads the Blender model, dresses it and plays its movement.
var ap: AnimationPlayer; var sk: Skeleton3D; var mat := {}; var orb: OmniLight3D; var orb_node: BoneAttachment3D; var power := 1.0; var bowl_node: BoneAttachment3D; var dry := 0.0
const LOOPS := ["idle", "walk"]
func _init() -> void:
	var s: Node = load("res://r/regent.glb").instantiate(); add_child(s); ap = s.find_children("*", "AnimationPlayer", true, false)[0]; sk = s.find_children("*", "Skeleton3D", true, false)[0]
	for a in ap.get_animation_list(): ap.get_animation(a).loop_mode = Animation.LOOP_LINEAR if a in LOOPS else Animation.LOOP_NONE
	for m: MeshInstance3D in s.find_children("*", "MeshInstance3D", true, false):
		var n := String(m.name).to_lower().trim_prefix("regent_"); var sm := ShaderMaterial.new(); m.extra_cull_margin = 3.0; m.lod_bias = 4.0
		if n.begins_with("orb"): sm.shader = load("res://orb.gdshader"); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n = "orb"; m.layers = 4
		elif n.begins_with("hair"): sm.shader = load("res://hair.gdshader"); n = "hair"
		elif n.begins_with("cloth"):
			sm.shader = load("res://cloth.gdshader"); n = "cloth"
			for q in [["col", "cloth_color"], ["orm", "cloth_orm"], ["nrm", "cloth_normal"], ["bur", "burlap"], ["bur_n", "burlap_n"]]: sm.set_shader_parameter(q[0], load("res://r/%s.png" % q[1]))
		elif n.begins_with("water"): sm.shader = load("res://water.gdshader"); m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; n = "water"
		else:
			for k in ["flesh", "gore", "metal", "roots", "cloth", "trim", "orn"]: if n.begins_with(k): n = k; break
			sm.shader = load("res://surface.gdshader"); sm.set_shader_parameter("col", load("res://r/%s_color.png" % n)); sm.set_shader_parameter("orm", load("res://r/%s_orm.png" % n)); sm.set_shader_parameter("nrm", load("res://r/%s_normal.png" % n))
			match n:
				"flesh": sm.set_shader_parameter("sss", .16); sm.set_shader_parameter("nstr", .75); sm.set_shader_parameter("rmin", .36)
				"gore": sm.set_shader_parameter("sss", .06); sm.set_shader_parameter("rmin", .16)
				"metal": sm.set_shader_parameter("rmin", .30)
				"trim": sm.set_shader_parameter("back", .06); sm.set_shader_parameter("kelp", 1.0)
		m.material_override = sm; mat[n] = sm
	var bi := -1
	for i in sk.get_bone_count(): if sk.get_bone_name(i).begins_with("orb"): bi = i
	assert(bi >= 0); orb_node = BoneAttachment3D.new(); sk.add_child(orb_node); orb_node.bone_name = sk.get_bone_name(bi); orb = OmniLight3D.new(); orb_node.add_child(orb); orb.position = Vector3(0, .085, .0); orb.light_color = Color(.36, 1.0, .42); orb.omni_range = 1.7; orb.omni_attenuation = .45; orb.light_specular = .35; orb.shadow_enabled = true; orb.shadow_bias = .03; orb.shadow_normal_bias = 1.5; orb.omni_shadow_mode = OmniLight3D.SHADOW_CUBE; orb.light_size = .05; orb.light_cull_mask = 0xFFFFF & ~4; glow(1.0)
	ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; ap.play("idle")
func glow(p: float) -> void:
	power = p; orb.light_energy = .55 * p; mat["orb"].set_shader_parameter("power", p); mat["water"].set_shader_parameter("power", p)
func setall(k: String, v: Variant) -> void:
	for n in mat: if n != "orb" and n != "water": mat[n].set_shader_parameter(k, v)
