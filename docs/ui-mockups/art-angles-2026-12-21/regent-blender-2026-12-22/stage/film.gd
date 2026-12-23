extends Node
## Plays the scene frame by frame. film=<name> from=<s> to=<s>: several copies can each film a part.
var B: Node3D; var S: Node3D
# time, yaw, pitch, distance, look x y z, fov
const CAM := [
	[0.0, -3, 5, 9.8, .35, .75, -1.6, 27], [2.4, -4, 8, 9.2, .4, .85, -1.7, 27], [4.6, -7, 5, 8.0, .5, 1.75, -1.9, 26], [5.8, -4, 4, 6.8, .5, 2.05, -1.8, 26],
	[7.4, -14, 0, 3.7, .5, 2.44, -1.45, 21], [9.9, -24, -3, 2.55, .5, 2.42, -1.35, 21],
	[12.0, -9, 34, 16.2, .1, .7, .1, 24], [15.9, -12, 32, 15.4, .1, .8, .2, 24],
	[17.6, -30, 5, 8.3, .55, 1.62, .55, 27], [20.4, -36, 5, 7.9, .55, 1.62, .55, 27],
	[22.2, -47, 6, 7.4, .55, 1.62, .35, 27], [24.6, -44, 7, 7.0, .5, 1.45, .35, 27], [29.0, -34, 13, 6.2, .5, .55, .6, 27]]
const ANIM := [[.7, "rise", 0.0], [5.75, "idle", .35], [11.9, "walk", .35], [15.45, "idle", .45], [17.9, "attack", .12], [20.65, "idle", .3], [21.95, "hit", .05], [22.95, "idle", .3], [24.0, "death", .10]]
const RINGS := [[.2, .4], [.9, .5], [1.4, .6], [2.8, .8], [3.3, .9], [3.9, .8], [4.4, 1.0], [18.86, .8], [25.35, .8], [26.6, .7], [27.2, .9], [28.0, .8]]
const SLAM := [[62, 0.0], [205, .16], [-8, .30], [118, .40], [28, .52], [238, .22], [172, .62], [-52, .46]]
func ks(t: float, L: Array) -> float:
	if t <= L[0][0]: return L[0][1]
	for i in range(1, L.size()):
		if t < L[i][0]: return lerpf(L[i - 1][1], L[i][1], smoothstep(L[i - 1][0], L[i][0], t))
	return L[-1][1]
func campos(t: float) -> void:
	var i := 0
	while i < CAM.size() - 2 and t >= CAM[i + 1][0]: i += 1
	var v := []
	for c in range(1, 8):  # smooth curve through the keys
		var p0: float = CAM[maxi(i - 1, 0)][c]; var p1: float = CAM[i][c]; var p2: float = CAM[i + 1][c]; var p3: float = CAM[mini(i + 2, CAM.size() - 1)][c]; var t0: float = CAM[maxi(i - 1, 0)][0]; var t1: float = CAM[i][0]; var t2: float = CAM[i + 1][0]; var t3: float = CAM[mini(i + 2, CAM.size() - 1)][0]; var h := t2 - t1; var u := clampf((t - t1) / h, 0, 1); var m1 := (p2 - p0) / maxf(t2 - t0, .01) * h * .8; var m2 := (p3 - p1) / maxf(t3 - t1, .01) * h * .8
		if i == 0: m1 = 0.0
		if i + 2 >= CAM.size(): m2 = 0.0
		v.append((2*u*u*u - 3*u*u + 1) * p1 + (u*u*u - 2*u*u + u) * m1 + (-2*u*u*u + 3*u*u) * p2 + (u*u*u - u*u) * m2)
	S.yaw = v[0] + float(S.arg("yo", 0.0)); S.pit = v[1]; S.dist = v[2]; S.look = Vector3(v[3], v[4], v[5]); S.fov = v[6]; var sh := ks(t, [[18.75, 0], [18.86, 1], [19.5, 0]]) + .5 * ks(t, [[25.3, 0], [25.4, 1], [25.9, 0]]) + .45 * ks(t, [[2.05, 0], [2.18, 1], [2.45, .8], [2.9, 0]]) + .3 * ks(t, [[4.2, 0], [4.35, 1], [4.7, 0]]); S.look += Vector3(sin(t * 61.0), sin(t * 73.0 + 1.0), 0) * .035 * sh; S.place()
func run() -> void:
	var name_ := str(S.A.film); var t0 := float(S.arg("from", 0.0)); var t1 := float(S.arg("to", 29.0)); var fps := int(S.arg("fps", 60)); var dt := 1.0 / fps; var rg: Regent = B.rg; var ai := 0; var ri := 0; var p0: Vector3 = B.at(5, 1); var p1: Vector3 = B.at(5, 3); var h: Node3D = B.units["wanderer-s"]; var hb: Vector3 = B.at(5, 5); var ha: Vector3 = B.at(3, 5); var w: Node3D = B.units["ashwidow-s"]; var wa := w.position; rg.ap.play("rise"); rg.ap.pause(); rg.ap.seek(0, true); rg.position = p0
	B.tiles([[5, 2], [5, 3], [4, 2], [4, 1], [6, 1], [6, 2], [4, 3], [6, 3], [5, 0]], Color(.10, .55, .60)); var blue: Array = B.hl.get_children(); B.tiles([[5, 4], [5, 5], [4, 4], [6, 4], [4, 5], [6, 5]], Color(1.0, .20, .08)); var red: Array = B.hl.get_children().slice(blue.size())
	var n := int(round(t1 * fps)); var prev := -1.0; var warm := maxf(0.0, t0 - 1.7); if warm > 0.0: S.sv.render_target_update_mode = SubViewport.UPDATE_DISABLED
	var ex: float = S.env.tonemap_exposure
	for f in n:
		var t := f * dt
		while ai < ANIM.size() and t >= ANIM[ai][0]: rg.ap.play(ANIM[ai][1], ANIM[ai][2]); ai += 1
		var pos := p0.lerp(p1, clampf((t - 12.05) / 3.53, 0, 1)); rg.position = pos
		while ri < RINGS.size() and t >= RINGS[ri][0]: B.ring(pos + (Vector3(0, 0, 2.4) if absf(RINGS[ri][0] - 18.86) < .01 else Vector3.ZERO), RINGS[ri][1]); ri += 1
		for q in SLAM:
			var ts: float = 2.13 + q[1] * .55
			if t >= ts and prev < ts: B.ring(pos + Vector3(cos(deg_to_rad(q[0])), 0, sin(deg_to_rad(q[0]))) * 1.66, .75); B.splash(pos + Vector3(cos(deg_to_rad(q[0])), .02, sin(deg_to_rad(q[0]))) * 1.66)
		if t > 12.0 and t < 15.5 and int((t - 12.0) / .6) != int((prev - 12.0) / .6): B.ring(pos + Vector3(.25 * (1 if int(t / .6) % 2 else -1), 0, .3), .35)
		B.pool(pos, ks(t, [[0, 0.0], [.7, 1.20], [3.8, 1.38], [4.5, 1.2], [5.5, 0.0], [25.9, 0.0], [26.7, 1.25], [28.6, 1.1], [29.4, 0.0]]), ks(t, [[0, .6], [1.5, 1.0], [3.6, .8], [4.6, 0], [26.6, 0], [27.2, .25], [28.2, 0]]))
		rg.glow(ks(t, [[0, .55], [4.75, .5], [4.98, 1.7], [5.8, 1.0], [18.4, .8], [18.75, 2.0], [19.4, 1.7], [20.4, 1.0], [21.95, 1.0], [22.02, .25], [22.5, 1.0], [24.0, 1.0], [24.1, 1.9], [24.9, .55], [25.3, .8], [26.3, .16], [27.4, .03]]))
		rg.setall("dry", ks(t, [[0, 1.0], [5.0, .9], [10.0, .25], [30.0, .15]])); B.drips.position = pos + Vector3(0, 1.7, 0); B.drips.emitting = t > 2.6 and t < 9.5
		for s in [2.95, 4.05, 18.86, 26.9]: if t >= s and prev < s: B.burst(pos + (Vector3(0, .05, 2.4) if s == 18.86 else Vector3(0, .05, 0)))
		var kb := ks(t, [[10.6, 0], [11.4, 0], [16.6, 0], [16.61, 0]]); var a := ks(t, [[10.0, 0], [10.6, 1], [15.2, 1], [15.7, 0]]); var r := ks(t, [[16.8, 0], [17.3, 1], [19.2, 1], [19.7, 0]])
		for m in blue: m.material_override.set_shader_parameter("k", a)
		for m in red: m.material_override.set_shader_parameter("k", r)
		# the old models only slide, hop and tip: they have no bones
		var u := smoothstep(16.0, 16.7, t); h.position = ha.lerp(hb, u) + Vector3(0, sin(PI * u) * .3, 0); h.rotation_degrees.y = lerpf(160, 180, u); var hitk := ks(t, [[18.80, 0], [18.92, 1], [19.7, .55], [20.8, 0]]); h.position += Vector3(.0, 0, .42 * hitk); h.rotation_degrees.x = 0.0; h.rotation = Vector3(0, h.rotation.y, 0); h.rotate_object_local(Vector3.RIGHT, .34 * hitk); var lg := ks(t, [[21.5, 0], [21.72, -.25], [21.93, 1.0], [22.7, 0]]); h.position += Vector3(0, .25 * maxf(0, lg), -.75 * lg)
		var lg2 := ks(t, [[23.5, 0], [23.72, -.25], [23.98, 1.0], [24.8, 0]]); w.position = wa + Vector3(-.55 * lg2, .3 * maxf(0, lg2), -1.0 * lg2)
		S.env.tonemap_exposure = ex * ks(t, [[9.9, 1.0], [11.8, 1.55], [15.8, 1.55], [17.4, 1.12], [30.0, 1.12]]); B.tick(dt); campos(t); prev = t
		if t >= t0:
			await get_tree().process_frame
			RenderingServer.force_draw(false, dt)
			S.sv.get_texture().get_image().save_jpg(ProjectSettings.globalize_path("res://film/%s_%05d.jpg" % [name_, f]), .93)
		elif t >= warm: S.sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS; await get_tree().process_frame
		elif f % 60 == 0: await get_tree().process_frame
	print("filmed ", name_, " ", t0, "-", t1); get_tree().quit()
