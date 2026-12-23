extends SceneTree
func _init() -> void:
	for n: String in ["regent", "apology", "pilgrim"]:
		var g: Node = load("res://m/%s.glb" % n).instantiate(); var ap: AnimationPlayer = g.find_children("*", "AnimationPlayer", true, false)[0]; var m: MeshInstance3D = g.find_children("*", "MeshInstance3D", true, false)[0]; var t := 0
		for i in m.mesh.get_surface_count(): t += m.mesh.surface_get_array_index_len(i) / 3
		var o := ""
		for a in ap.get_animation_list(): o += "%s %.2f  " % [a, ap.get_animation(a).length]
		print(n, " tris ", t, " size ", m.mesh.get_aabb(), " | ", o); g.free()
	quit()
