class_name Film extends RefCounted
## Everything the film shows at second t. Any frame can be asked for on its own.
const END := 70.0; const TB := 19.0; const TC := 34.4; const TD := 40.5
const COL_A := ["gilded", "tide", "drowned", "bruise", "carnival", "ember", "reef", "altar", "night"]; const COL_B := ["gilded", "tide", "drowned", "bruise", "carnival", "reef", "ember"]
var S: Node3D; var solo: Node3D; var table: Node3D; var W: World; var one := {}; var slab: Board; var bur: Array = []
# t, yaw, pitch, dist, x,y,z, fov
const CA := [[0, 0, 7, 8.6, 0, 1.28, 0, 26], [6, 0, 9, 8.2, 0, 1.30, 0, 26], [13.2, 0, 8, 8.6, 0, 1.30, 0, 26], [16.4, 0, 8, 8.2, 0, 1.35, 0, 26], [18.6, -6, 4, 3.0, .02, 2.05, .1, 24], [19.0, -6, 4, 2.9, .02, 2.05, .1, 24]]
const CB := [[19, 0, 8, 7.6, 0, 1.02, 0, 26], [22.5, 0, 9, 7.2, 0, 1.02, 0, 26], [25.0, 0, 6, 6.2, .2, 1.2, 0, 26], [27.0, 0, 3, 3.3, .22, 2.50, .35, 24], [28.9, 0, 1, 2.7, .22, 2.56, .35, 24], [30.2, 0, 8, 7.6, 0, 1.05, 0, 26], [34.4, 0, 9, 7.6, 0, 1.02, 0, 26]]
const CC := [[34.4, 0, 6, 5.6, 0, 1.02, 0, 26], [36.6, 0, 7, 5.2, 0, 1.05, 0, 26], [38.0, 0, 6, 5.4, .1, .98, 0, 26], [39.0, 0, 4, 5.0, .35, .95, 0, 26], [40.5, 0, 4, 5.0, .35, .95, 0, 26]]
const CD := [[40.5, -10, 48, 24.0, .2, .5, .1, 24], [43.6, -2, 36, 21.0, .2, .8, .3, 24], [45.0, 4, 28, 18.0, .0, 1.35, .6, 24], [46.9, 8, 25, 16.4, .8, 1.5, .8, 24], [48.3, 12, 16, 13.8, 1.2, 1.75, 1.2, 25], [50.0, 10, 14, 13.4, 1.0, 1.7, 1.2, 25]]
const CD2 := [[50.3, -24, 15, 12.2, -.4, 1.6, -2.5, 25], [53.0, -18, 13, 11.4, -.3, 1.65, -2.5, 25], [56.4, -8, 16, 12.4, -.4, 1.55, -2.4, 25]]
const CD3 := [[56.7, 26, 9, 12.4, 1.4, 1.75, 1.3, 25], [58.9, 22, 10, 11.6, 1.5, 1.6, 1.3, 25], [61.2, 16, 14, 11.8, 1.4, 1.1, 1.3, 25], [63.2, 6, 26, 18.0, .3, .6, .6, 24], [65.0, -2, 36, 21.0, .2, .7, .3, 24], [70.0, -10, 40, 22.0, .2, .6, .2, 24]]
func path(L: Array, t: float) -> Array:
	var i := 0
	while i < L.size() - 2 and t >= L[i + 1][0]: i += 1
	var v := []
	for c in range(1, 8):
		var p0: float = L[maxi(i - 1, 0)][c]; var p1: float = L[i][c]; var p2: float = L[i + 1][c]; var p3: float = L[mini(i + 2, L.size() - 1)][c]; var t0: float = L[maxi(i - 1, 0)][0]; var t1: float = L[i][0]; var t2: float = L[i + 1][0]; var t3: float = L[mini(i + 2, L.size() - 1)][0]; var h := t2 - t1; var u := clampf((t - t1) / h, 0, 1); var m1 := (p2 - p0) / maxf(t2 - t0, .01) * h * .8; var m2 := (p3 - p1) / maxf(t3 - t1, .01) * h * .8
		if i == 0: m1 = 0.0
		if i + 2 >= L.size(): m2 = 0.0
		v.append((2*u*u*u - 3*u*u + 1) * p1 + (u*u*u - 2*u*u + u) * m1 + (-2*u*u*u + 3*u*u) * p2 + (u*u*u - u*u) * m2)
	return v
func ks(t: float, L: Array) -> float:
	if t <= L[0][0]: return L[0][1]
	for i in range(1, L.size()):
		if t < L[i][0]: return lerpf(L[i - 1][1], L[i][1], smoothstep(L[i - 1][0], L[i][0], t))
	return L[-1][1]
func _init(s: Node3D) -> void:
	S = s; solo = Node3D.new(); s.add_child(solo); table = Node3D.new(); solo.add_child(table); slab = Board.new(); slab.bare = true; table.add_child(slab); var p := slab.piece("slab", 0.0, 2.6); p.scale = Vector3(1.5, 1, 1.5); slab.look("paper")
	for n: String in ["regent", "apology", "pilgrim"]: var d := Drawn.new(n, 2048); table.add_child(d); one[n] = d
	W = World.new(); s.add_child(W); W.slab.queue_free(); W.reg.position = W.at(6.4, 1.0); W.reg.rotation_degrees.y = -62; W.apo.position = W.at(8.6, 5); W.blocks[1].position = W.at(8, 0); W.blocks[2].position = W.at(10, 2); W.blocks[0].position = W.at(1, 0)
	S.sun.directional_shadow_max_distance = 62.0; S.sun.shadow_bias = .05
	for i in 6: var q := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(1, 1); q.mesh = qm; var m := ShaderMaterial.new(); m.shader = load("res://burst.gdshader"); m.render_priority = 20; q.material_override = m; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; s.add_child(q); q.visible = false; bur.append(q)
func hold(t: float) -> float: return floorf(t * 12.0 + .001) / 12.0
func pose(d: Drawn, a: String, t: float, rate := 1.0) -> void:
	var l := d.ap.get_animation(a).length; var x := hold(maxf(t, 0.0)) * rate; x = fposmod(x, l) if a in ["idle", "walk", "ready"] else minf(x, l - .001); d.ap.play(a); d.ap.seek(x, true); d.setp("t12", floorf(S.now * 6.0)); d.line.set_shader_parameter("t12", floorf(S.now * 6.0))
func seq(d: Drawn, t: float, L: Array) -> void:  # [start, move, rate, offset]
	var i := 0
	while i < L.size() - 1 and t >= L[i + 1][0]: i += 1
	pose(d, L[i][1], t - L[i][0] + (L[i][3] if L[i].size() > 3 else 0.0), L[i][2] if L[i].size() > 2 else 1.0)
func burst(i: int, t: float, t0: float, at: Vector3, s: float, col := Color("c0101c")) -> void:
	var a := hold(t) - hold(t0); var q: MeshInstance3D = bur[i]; q.visible = a >= -.001 and a < .33
	if q.visible: q.position = at; q.scale = Vector3.ONE * s; var m: ShaderMaterial = q.material_override; m.set_shader_parameter("age", (a + .03) / .36); m.set_shader_parameter("seed", 1.0 + i * 2.0 + floorf(a * 12.01)); m.set_shader_parameter("col", col)
func shake(t: float, t0: float, k: float) -> float: return k * exp(-(t - t0) * 7.0) if t >= t0 and t < t0 + .8 else 0.0
func state(t: float) -> void:
	S.now = t; solo.visible = t < TD; W.visible = not solo.visible
	for q in bur: q.visible = false
	for k: String in one: one[k].visible = (k == "regent" and t < TB) or (k == "apology" and t >= TB and t < TC) or (k == "pilgrim" and t >= TC)
	var c: Array; var sh := 0.0; var sun := Vector2(-40, 40)
	if t < TB:
		var d: Drawn = one.regent; table.rotation_degrees.y = -18 + 360.0 * smoothstep(.6, 13.4, t); table.scale = Vector3.ONE; c = path(CA, t); seq(d, t, [[0, "idle"], [8.5, "walk"], [13.3, "attack"], [16.1, "idle"]]); slab.look("paper")
		if t < 6.0: d.paint("white")
		elif t < 8.5: d.paint("thread"); d.setp("blood", .86 * smoothstep(6.0, 8.3, t))
		else: var i := int((t - 8.5) / .9); d.paint(COL_A[i] if i < COL_A.size() else "drowned"); slab.look("night" if i == 8 else "paper")
	elif t < TC:
		var d: Drawn = one.apology; table.rotation_degrees.y = 72 + 8 * sin((t - 19) * .5) - 44 * smoothstep(25.0, 26.8, t) * smoothstep(30.3, 29.3, t) + 360.0 * smoothstep(30.0, 35.2, t); d.position = Vector3(0, 0, .2); c = path(CB, t); seq(d, t, [[TB, "idle"], [25.0, "rise"], [30.2, "walk"]]); slab.look("paper"); d.paint("white")
		if t < 30.2: d.paint("thread"); d.setp("blood", .52 * smoothstep(21.8, 24.8, t))
		else: d.paint(COL_B[mini(int((t - 30.2) / .6), 6)])
	elif t < TD:
		var d: Drawn = one.pilgrim; d.position = Vector3(0, 0, -.1); c = path(CC, t); table.rotation_degrees.y = -28 + 360.0 * smoothstep(34.6, 37.7, t) + 86 * smoothstep(37.2, 38.2, t); seq(d, t, [[TC, "idle"], [37.9, "attack"]]); var P := ["white", "white", "white", "tide", "bruise", "altar", "reef", "gilded", "carnival", "ember", "drowned"]; d.paint(P[mini(int((t - TC) / .42), 10)])
	else:
		c = path(CD if t < 50.15 else CD2 if t < 56.55 else CD3, t); var h := W.h; sun = Vector2(-40, 42); W.bd.clear()
		var cl := func(d: Drawn, at: float, a: String) -> void: d.paint(a if t >= at else "white")
		var e := 66.0; var nn := 0 if t < e else mini(1 + int((t - e) / .8), 5); W.bd.look("white" if t < 41.9 else ["paper", "sea", "gold", "plum", "night", "white"][nn])
		var fin := [["drowned", "bruise", "tide", "altar", "carnival"], ["reef", "tide", "gilded", "ember", "altar"], ["altar", "ember", "drowned", "reef", "bruise"], ["bruise", "carnival", "altar", "drowned", "gilded"], ["night", "night", "night", "night", "night"], ["white", "drenched", "white", "white", "white"]][nn] as Array
		cl.call(W.reg, 42.2, fin[0]); cl.call(W.apo, 42.5, fin[1]); cl.call(h[0], 42.8, fin[2]); cl.call(h[1], 43.0, fin[3]); cl.call(h[2], 43.2, fin[4])
		if t > 44.0 and t < 47.0: W.bd.mark([Vector2i(2,5),Vector2i(3,5),Vector2i(4,5),Vector2i(5,5),Vector2i(3,4),Vector2i(4,4),Vector2i(3,6),Vector2i(4,6),Vector2i(3,3),Vector2i(2,4),Vector2i(5,4),Vector2i(5,6)], World.BLUE, smoothstep(44.0, 44.3, t) * smoothstep(47.0, 46.7, t))
		if t > 47.1 and t < 48.9: W.bd.mark([Vector2i(5,4),Vector2i(5,5),Vector2i(5,6),Vector2i(6,4),Vector2i(6,5),Vector2i(6,6),Vector2i(4,5)], World.RED, smoothstep(47.1, 47.3, t) * smoothstep(48.9, 48.6, t))
		if t > 52.9 and t < 54.3: W.bd.mark([Vector2i(4,1),Vector2i(5,1),Vector2i(4,2),Vector2i(5,2),Vector2i(3,1),Vector2i(3,2),Vector2i(4,0),Vector2i(5,0)], World.RED, smoothstep(52.9, 53.1, t) * smoothstep(54.3, 54.0, t))
		# pilgrim one: walks two squares, is struck, comes back and ends it
		var x := 3.1 + 2.2 * clampf((hold(t) - 44.5) / 2.4, 0, 1); x -= .55 * ks(t, [[48.40, 0], [48.56, 1], [56.6, 1], [56.7, 0]]); h[0].position = W.at(x, 5.1); h[0].rotation_degrees.y = 90; seq(h[0], t, [[40.5, "idle"], [44.5, "walk", 2.1], [46.9, "ready"], [48.40, "hit"], [49.6, "ready"], [57.3, "attack"], [59.9, "idle"]]); if t > 56.7: h[0].position = W.at(5.45, 5.1)
		seq(W.apo, t, [[40.5, "idle"], [47.0, "attack"], [50.2, "idle"], [58.36, "death"]])
		h[1].position = W.at(4.15 - .5 * ks(t, [[54.2, 0], [54.36, 1], [70, 1]]), 1.55); h[1].rotation_degrees.y = 98; seq(h[1], t, [[40.5, "ready"], [50.7, "attack"], [53.3, "ready"], [54.2, "hit"], [55.4, "ready"], [59.0, "idle"]])
		seq(W.reg, t, [[40.5, "idle"], [51.76, "hit"], [52.83, "idle"], [53.2, "attack"], [56.0, "idle"]]); h[2].position = W.at(2.2, 3.4); h[2].rotation_degrees.y = 95; seq(h[2], t, [[40.5, "idle", 1.0, 1.3]])
		burst(0, t, 48.36, W.at(6.75, 5.3) + Vector3(0, .3, .2), 2.6); burst(1, t, 48.42, h[0].position + Vector3(.25, .9, 0), 1.3); burst(2, t, 51.76, W.at(6.0, 1.45) + Vector3(-.1, 1.25, 0), 1.7); burst(3, t, 54.18, W.at(4.35, 1.5) + Vector3(0, .8, .1), 2.3); burst(4, t, 58.36, W.at(7.25, 5.1) + Vector3(-.1, 1.15, 0), 2.0); W.apo.setp("flash", .0)
		sh = shake(t, 48.36, .10) + shake(t, 51.76, .04) + shake(t, 54.18, .10) + shake(t, 58.36, .05) + shake(t, 60.86, .08)
	S.aim([c[0], c[1], c[2], c[3] + sin(t * 91.0) * sh, c[4] + sin(t * 77.0 + 1.0) * sh, c[5]], c[6]); S.sun.rotation_degrees = Vector3(-sun.y, sun.x, 0)
