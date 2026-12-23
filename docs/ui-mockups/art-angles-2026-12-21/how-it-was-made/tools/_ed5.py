p='gd/main.gd'; s=open(p).read()
if 'var floor_t' not in s:
    s=s.replace('var look_y := 0.75\n','var look_y := 0.75\nvar floor_t := "t19-greystone"\nvar back_t := "b20-moor"\nvar rim_c := Color(1.0, 0.32, 0.26)\n',1)
    s=s.replace('var ftex := tex("t19-greystone")','var ftex := tex(floor_t)').replace('bmm.albedo_texture = tex("b20-moor")','bmm.albedo_texture = tex(back_t)').replace('r.light_color = Color(1.0, 0.32, 0.26); r.light_energy = 4.0','r.light_color = rim_c; r.light_energy = 4.0')
    open(p,'w').write(s)
p='tools/gdassets.py'; s=open(p).read()
s=s.replace("('b20-moor','b4-shore','b12-archive')","('b20-moor','b4-shore','b4-shorec','b12-archive')"); open(p,'w').write(s)
open('gd/salt.tscn','w').write('[gd_scene load_steps=2 format=3]\n[ext_resource type="Script" path="res://salt.gd" id="1"]\n[node name="Main" type="Node3D"]\nscript = ExtResource("1")\n')
open('gd/salt.gd','w').write('''extends "res://main.gd"
## The game's own Salt Marches fight, live: the Drowned Regent, a Bell Diver, two Brine Masks and a Ribbon Eel.
var floaters := {"mask1": 0.0, "mask2": 1.7, "eel": 3.1, "regent": 4.4}
func _init() -> void:
	floor_t = "t3-peatwood"; back_t = "b4-shorec"; rim_c = Color(0.2, 0.85, 0.7)
func _ready() -> void:
	for a in OS.get_cmdline_user_args(): mode = a
	noise = img("noise"); noise.convert(Image.FORMAT_L8); noise_tex = ImageTexture.create_from_image(noise)
	var s := Time.get_ticks_msec(); lights(); board()
	piece("regent", ["mregent"], 5.6, 2.0, 3.7); piece("diver", ["mdiver"], 2.9, 2.5, 2.3); piece("mask1", ["mbrine"], 8.3, 3.1, 1.95); piece("mask2", ["mbrine"], 1.2, 1.4, 1.7); piece("eel", ["mribbon"], 9.2, 1.4, 2.3)
	piece("wanderer", ["wanderer-back", "wanderer-strike"], 3.5, 5.5, 1.8); piece("widow", ["ashwidow-back", "ashwidow-strike"], 7.5, 5.5, 1.75); piece("smith", ["smith-back", "smith-strike"], 5.5, 4.5, 1.85)
	piece("bell", ["bell"], 0.8, 3.7, 1.4, false); piece("barrels", ["p23-barrels"], 9.4, 4.7, 1.1, false)
	var fc := GPUParticlesCollisionBox3D.new(); fc.size = Vector3(C + 1, 1, R + 1); fc.position.y = -0.5; add_child(fc)
	cam = Camera3D.new(); cam.fov = 45; add_child(cam); view(0); print("built in %d ms" % (Time.get_ticks_msec() - s)); t0 = Time.get_ticks_usec(); pit = 27; dist = 17
func view(tt: float) -> void:
	var k := ez(3.4, 6.6, tt); var k2 := ez(16.4, 19.6, tt); var az := lerpf(lerpf(-20, 5, ez(-1.5, 5.0, tt)), -7, k) + lerpf(0, 13, k2) + sin(tt * 0.5) * 0.6
	var el := lerpf(lerpf(6, 29, k), 8, k2); var d := lerpf(lerpf(9.6, 17.4, k), 10.4, k2) - ez(0, 3.4, tt) * 0.9 * (1 - k); var l := Vector3(lerpf(-0.2, 0.15, k), lerpf(lerpf(1.75, 0.75, k), 1.5, k2), 0.0); cam.fov = lerpf(lerpf(46, 31, k), 46, k2)
	var ra := deg_to_rad(az); var re := deg_to_rad(el); cam.position = l + Vector3(sin(ra) * cos(re), sin(re), cos(ra) * cos(re)) * d; cam.look_at(l)
func strike(k: String, foe: String, tx: float, ty: float, at_t: float, amt: float, h: float, col: Color) -> void:
	if once(k + "s%d" % int(at_t * 10), at_t): pose(k, 1); hop(k, tx, ty)
	if once(k + "h%d" % int(at_t * 10), at_t + 0.34): hit(foe, amt, Color(0.4, 0.9, 0.75), col, h)
	if once(k + "b%d" % int(at_t * 10), at_t + 1.0): pose(k, 0); var q: Vector3 = pieces[k].home; hop(k, q.x + C / 2.0, q.z + R / 2.0)
func _process(dt: float) -> void:
	t += dt; frames += 1
	if free_cam: var a := deg_to_rad(yaw); var e := deg_to_rad(pit); var l := Vector3(0.2, look_y, 0.1); cam.fov = lerpf(cam.fov, want_fov, 1.0 - exp(-6.0 * dt)); cam.position = cam.position.lerp(l + Vector3(sin(a) * cos(e), sin(e), cos(a) * cos(e)) * dist, 1.0 - exp(-10.0 * dt)); cam.look_at(l)
	else: view(t)
	for k in floaters:
		for m in pieces[k].ms: m.rotation.z = sin(t * 0.9 + floaters[k]) * 0.022; m.rotation.x = sin(t * 0.7 + floaters[k] * 2.0) * 0.018
	if mode == "bench":
		if t > 1.0 and not done.has("b"): done["b"] = true; frames = 0; t0 = Time.get_ticks_usec()
		if t > 6.0: print("bench: %.1f frames a second at %s on %s" % [frames / ((Time.get_ticks_usec() - t0) / 1e6), get_viewport().get_visible_rect().size, RenderingServer.get_video_adapter_name()]); get_tree().quit()
	if once("r", 6.0): for q in [[3, 4], [2, 5], [4, 5], [2, 4], [4, 4], [3, 6], [1, 5], [3, 3]]: ring(q[0], q[1], Color(0.5, 0.82, 1.0))
	if once("dice", 6.5): throw_dice(5)
	strike("wanderer", "diver", 3.4, 3.7, 8.3, 0.45, 1.4, Color(0.1, 0.3, 0.24))
	if once("undice", 9.6):
		for b in dice: b.freeze = true; create_tween().tween_property(b.get_child(0), "scale", Vector3.ONE * 0.01, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
	strike("widow", "mask1", 7.9, 4.2, 9.7, 1.0, 1.2, Color(0.08, 0.2, 0.16))
	if once("cr", 11.0): clear_rings(); for q in [[4, 3], [5, 3], [6, 3], [4, 4], [5, 4], [6, 4], [3, 4]]: ring(q[0], q[1], Color(1.0, 0.36, 0.24))
	if once("up", 12.0): create_tween().set_trans(Tween.TRANS_SINE).tween_property(pieces["regent"].g, "position", pieces["regent"].home + Vector3(0, 0.7, 0.1), 0.5)
	if once("dn", 12.55): create_tween().set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_IN).tween_property(pieces["regent"].g, "position", pieces["regent"].home + Vector3(-0.1, 0, 0.8), 0.16)
	if once("rh", 12.72): hit("smith", 0.6, Color(0.6, 0.9, 0.85), Color(0.12, 0.2, 0.17), 1.0); hit("wanderer", 0.35, Color(0.6, 0.9, 0.85), Color(0.34, 0.03, 0.05), 1.0)
	if once("bk", 13.5): clear_rings(); create_tween().set_trans(Tween.TRANS_SINE).tween_property(pieces["regent"].g, "position", pieces["regent"].home, 0.6)
	strike("smith", "regent", 5.5, 3.5, 14.4, 0.4, 1.9, Color(0.06, 0.2, 0.2)); strike("wanderer", "regent", 4.6, 3.4, 15.6, 0.3, 1.7, Color(0.06, 0.2, 0.2))
	if mode.begins_with("shot") and t >= float(mode.substr(4)): get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://shot_s%s.png" % mode.substr(4))); get_tree().quit()
	if mode == "film" and t > 21.0: get_tree().quit()
	if mode == "play" and once("again", 24.0): get_tree().reload_current_scene()
''')
