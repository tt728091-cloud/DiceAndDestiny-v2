extends "res://map.gd"
## The Repainter walks. Every place he passes is painted over in wet black, and what stood there gets up as his.
func _ready() -> void:
	here = Vector2i(0, 1); super._ready()
	for c in tiles:
		if gap(c, Vector2i(2, -1)) <= 6: rise(c, 0, true); paint(c, c, 0, true)
	for c in FOES:
		var n: String = FOES[c][0]
		if FileAccess.file_exists("res://a/%s_o.png" % n): var m: ShaderMaterial = tiles[c].ps[-1].material_override; m.set_shader_parameter("over", tex(n + "_o")); m.set_shader_parameter("has_over", 1.0)
	summon(Vector2i(7, -4)); free_cam = false; t = 0.0; fall(0.35); key.light_energy = 17.0; rimd.light_energy = 1.1
func _process(dt: float) -> void:
	t += dt; frames += 1; var bp := boss.position; var hp := hero.position; var k := ez(1.0, 4.5, t); var k2 := ez(11.6, 16.0, t); var k3 := ez(16.6, 20.5, t)
	var l := (Vector3(3.2, 0.3, -1.2)).lerp(bp + Vector3(-0.8, 0.9, 0.6), k).lerp((hp + bp) * 0.5 + Vector3(0.2, 0.6, 0), k2).lerp(hp.lerp(bp, 0.5) + Vector3(0, 0.8, 0), k3); look = look.lerp(l, 1.0 if t < 0.1 else 1.0 - exp(-3.0 * dt))
	yaw = lerpf(lerpf(lerpf(-18, 8, k), -6, k2), 4, k3); pit = lerpf(lerpf(lerpf(52, 30, k), 47, k2), 25, k3); dist = lerpf(lerpf(lerpf(27, 14.5, k), 22, k2), 12.0, k3)
	var a := deg_to_rad(yaw); var e := deg_to_rad(pit); cam.position = look + Vector3(sin(a) * cos(e), sin(e), cos(a) * cos(e)) * dist; cam.look_at(look); cam.attributes.dof_blur_far_distance = dist + 3.5; cam.attributes.dof_blur_near_distance = maxf(0.5, dist - 5.0); cam.attributes.dof_blur_far_transition = 9.0; cam.attributes.dof_blur_near_transition = 4.0
	key.position = look + Vector3(-9.5, 13.5, 8.5); key.look_at(look + Vector3(0.6, 0, -0.6)); fillo.position = hp + Vector3(0.2, 1.9, 1.0)
	if once("s0", 1.6): stalk(Vector2i(6, -4), 1)
	if once("s1", 4.4): stalk(Vector2i(5, -3), 1)
	if once("s2", 7.0): stalk(Vector2i(4, -2), 1)
	if once("s3", 9.4): stalk(Vector2i(3, -1), 1)
	if once("s4", 11.8): stalk(Vector2i(3, 0), 2)
	if once("s5", 14.2): stalk(Vector2i(2, 0), 1)
	if once("s6", 17.2): stalk(Vector2i(1, 0), 0)
	if once("turn", 17.0): hmesh.visible = true; hero.get_child(1).visible = false
	if mode.begins_with("shot") and t >= float(mode.substr(4)): get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://shot_t%s.png" % mode.substr(4))); get_tree().quit()
	if mode == "film" and t > 21.5: get_tree().quit()
	if mode == "play" and t > 24: get_tree().reload_current_scene()
func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventKey and e.pressed and e.keycode == KEY_ESCAPE: get_tree().quit()
	if e is InputEventKey and e.pressed and e.keycode == KEY_SPACE: get_tree().reload_current_scene()
