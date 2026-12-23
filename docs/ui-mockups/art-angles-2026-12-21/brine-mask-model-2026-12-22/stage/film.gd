extends "res://stage.gd"
## the film: every frame can be asked for on its own
const END := 71.0
var draw: TextureRect; var clip: Control; var edge: ColorRect
const C0 := [.022778, 1.021667, 0.0]
# from, to, move, move starts at, colour, camera path (t, yaw, pitch, dist, x, y, z)
const SHOTS := [
	[0.0, 8.6, "rest", 0.0, 0.0, [[0, 0, 0, 9, .022778, 1.021667, 0], [8.6, 0, 0, 9, .022778, 1.021667, 0]]],
	[8.6, 19.4, "idle", 8.6, 0.0, [[8.6, 0, 0, 9, .022778, 1.021667, 0], [11.0, 50, 5, 8.7, .02, 1.02, 0], [13.6, 140, 8, 8.7, .02, 1.02, 0], [16.4, 250, 6, 8.7, .02, 1.02, 0], [19.4, 360, 2, 8.9, .02, 1.02, 0]]],
	[19.4, 26.6, "walk", 19.4, 0.0, [[19.4, 14, 5, 12.5, -.1, .98, 0], [26.6, 4, 6, 12.0, -.25, .98, 0]]],
	[26.6, 29.8, "hurt", 27.2, 0.0, [[26.6, -20, 4, 9.0, .05, 1.1, 0], [29.8, -14, 4, 8.8, .05, 1.1, 0]]],
	[29.8, 34.0, "attack", 30.0, 0.0, [[29.8, 4, 3, 8.6, -.35, 1.2, 0], [34.0, -4, 3, 8.4, -.35, 1.2, 0]]],
	[34.0, 38.6, "idle", 34.0, 1.0, [[34.0, 0, 0, 9, .022778, 1.021667, 0], [38.6, 0, 0, 9, .022778, 1.021667, 0]]],
	[38.6, 42.2, "idle", 38.6, 1.0, [[38.6, -44, 4, 4.0, -.1, 1.58, .2], [42.2, -6, 3, 3.7, -.12, 1.56, .2]]],
	[42.2, 45.2, "idle", 42.2, 1.0, [[42.2, 24, -4, 3.3, .02, 1.25, .1], [45.2, 8, -2, 3.0, -.02, 1.30, .1]]],
	[45.2, 49.0, "attack", 45.4, 1.0, [[45.2, 2, 3, 7.6, -.42, 1.3, 0], [49.0, -3, 3, 7.4, -.42, 1.3, 0]]],
	[49.0, 52.4, "attack", 48.6, 1.0, [[49.0, -66, 7, 7.0, -.35, 1.35, .3], [52.4, -72, 6, 6.8, -.35, 1.35, .3]]],
	[52.4, 56.2, "walk", 52.4, 1.0, [[52.4, -30, 6, 10.5, -.15, .98, .1], [56.2, -38, 7, 10.2, -.2, .98, .15]]],
	[56.2, 58.4, "hurt", 56.6, 1.0, [[56.2, 10, 3, 7.6, .0, 1.25, 0], [58.4, 6, 3, 7.5, .0, 1.25, 0]]],
	[58.4, 64.6, "death", 58.9, 1.0, [[58.4, 8, 5, 9.6, -.02, 1.0, 0], [60.2, 6, 6, 9.4, -.05, .95, 0], [61.8, -4, 11, 8.6, -.2, .5, .1], [64.6, -12, 14, 7.4, -.3, .32, .2]]],
	[64.6, 71.0, "idle", 64.6, 1.0, [[64.6, 0, 0, 9, .022778, 1.021667, 0], [71.0, 0, 0, 9, .022778, 1.021667, 0]]]]
func path(L: Array, t: float) -> Array:
	var i := 0
	while i < L.size() - 2 and t >= L[i + 1][0]: i += 1
	var v := []
	for c in range(1, 7):
		var p0: float = L[maxi(i - 1, 0)][c]; var p1: float = L[i][c]; var p2: float = L[i + 1][c]; var p3: float = L[mini(i + 2, L.size() - 1)][c]; var t0: float = L[maxi(i - 1, 0)][0]; var t1: float = L[i][0]; var t2: float = L[i + 1][0]; var t3: float = L[mini(i + 2, L.size() - 1)][0]; var h := t2 - t1; var u := clampf((t - t1) / h, 0, 1); var m1 := (p2 - p0) / maxf(t2 - t0, .01) * h; var m2 := (p3 - p1) / maxf(t3 - t1, .01) * h
		if i == 0: m1 = 0.0
		if i + 2 >= L.size(): m2 = 0.0
		v.append((2*u*u*u - 3*u*u + 1) * p1 + (u*u*u - 2*u*u + u) * m1 + (-2*u*u*u + 3*u*u) * p2 + (u*u*u - u*u) * m2)
	return v
func state(t: float, w: Vector2) -> void:
	var s: Array = SHOTS[-1]
	for q: Array in SHOTS: if t >= q[0] and t < q[1]: s = q; break
	var c := path(s[5], t); var a: String = s[2]; var x := maxf(t - float(s[3]), 0.0); var sh := 0.0; var cut := -1.0; var col: float = s[4]; d.position = Vector3.ZERO; d.still = a == "rest"
	if a == "rest": d.seek("idle", 0, 0); d.rest()
	else:
		if a in ["hurt", "attack", "death"]:
			var L: float = d.ap.get_animation(a).length
			if t < float(s[3]): x = 0.0
			if x > L and a != "death": x = L
		else: x = fposmod(x, d.ap.get_animation(a).length)
		if a == "walk": d.position = Creature.v3(d.info.step) * (t - (float(s[0]) + float(s[1])) * .5)
		d.seek(a, x, t)
	var x0 := (w.x - w.y) * .5
	if t >= 34.0 and t < 38.6: cut = (x0 + w.y * smoothstep(34.8, 37.8, t)) / w.x
	if t >= 64.6: sh = .44; var k := smoothstep(66.6, 67.4, t) - smoothstep(68.4, 69.2, t); col = 1.0 - k
	if A.has("white"): col = 0.0
	d.colour(col); d.setp("cut", cut); view(c, sh); lay(back, w, sh); back.modulate.a = 0.0
	lay(draw, w, -.44 if t >= 64.6 else 0.0); var dx := draw.position.x; var wx := dx + draw.size.x * smoothstep(3.4, 7.0, t) if t < 60.0 else dx
	clip.visible = t < 7.0 or t >= 64.6; clip.position = Vector2(wx, 0); clip.size = Vector2(maxf(dx + draw.size.x - wx, 0.0), w.y); draw.position = Vector2(dx - wx, 0); var ln := (t > 3.4 and t < 7.0) or (t > 34.8 and t < 37.8); edge.visible = ln; edge.position = Vector2((wx if t < 20.0 else cut * w.x) - 1, 0); edge.size = Vector2(3, w.y)
func _ready() -> void:
	for a in OS.get_cmdline_user_args(): var q := a.split("=", true, 1); A[q[0]] = q[1] if q.size() > 1 else true
	var z := str(arg("size", "1920x1080")).split("x"); var sz := Vector2i(int(z[0]), int(z[1])); setup(sz, false); d = Creature.new(str(arg("tex", ""))); add_child(d); var l := CanvasLayer.new(); l.layer = 5; sv.add_child(l); clip = Control.new(); clip.clip_contents = true; l.add_child(clip); draw = sheet_("drawing"); clip.add_child(draw); edge = ColorRect.new(); edge.color = Color(.95, .93, .86); l.add_child(edge)
	var w := Vector2(sz)
	if A.has("stills"):
		var L := nums(str(A.stills)); var cols := int(arg("cols", 4)); var out := Image.create(sz.x * cols, sz.y * int(ceil(L.size() / float(cols))), false, Image.FORMAT_RGB8); var i := 0
		for t: float in L: state(t, w); await get_tree().process_frame; var im: Image = await grab(); im.convert(Image.FORMAT_RGB8); out.blit_rect(im, Rect2i(Vector2i.ZERO, sz), Vector2i((i % cols) * sz.x, (i / cols) * sz.y)); i += 1
		out.save_png(ProjectSettings.globalize_path("res://shot/%s.png" % str(arg("shot", "film"))))
	else:
		var fps := int(arg("fps", 60)); var f0 := int(round(float(arg("from", 0.0)) * fps)); var f1 := int(round(float(arg("to", END)) * fps)); state(f0 / float(fps), w); await get_tree().process_frame; await get_tree().process_frame
		for f in range(f0, f1): state(f / float(fps), w); var im: Image = await grab(); im.save_jpg(ProjectSettings.globalize_path("res://%s/f_%05d.jpg" % [str(arg("out", "film")), f]), .94)
		print("filmed ", f0, "-", f1)
	get_tree().quit()
