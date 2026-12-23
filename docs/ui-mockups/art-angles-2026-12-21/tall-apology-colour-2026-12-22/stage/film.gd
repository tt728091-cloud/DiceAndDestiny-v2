extends "res://stage.gd"
## the film: every frame can be asked for on its own
const END := 48.0
var draw: TextureRect; var clip: Control; var edge: ColorRect
# t, yaw, pitch, dist, x, y, z
const SPIN := [[0, 0, 2.5, 9, 0, .9565, 0], [8.4, 0, 2.5, 9, 0, .9565, 0], [11.4, 60, 6, 8.6, 0, .96, 0], [14.6, 150, 8, 8.6, 0, .96, 0], [18.0, 262, 7, 8.6, 0, .96, 0], [21.4, 360, 3, 8.8, 0, .9565, 0]]
const MOVE := [[21.4, 0, 3, 8.8, 0, .9565, 0], [22.6, -26, 7, 7.9, 0, 1.0, .1], [26.2, -34, 8, 7.6, -.05, 1.0, .1], [28.2, 4, 5, 7.9, 0, .92, 0], [31.2, 14, 8, 7.8, 0, .92, 0], [32.2, 34, 22, 8.4, 0, .9, 0], [34.6, 44, 30, 8.8, 0, .85, 0]]
const NEAR1 := [[34.6, -8, 4, 3.6, .02, .98, .3], [37.1, 14, 5, 3.3, .02, .95, .3]]
const NEAR2 := [[37.1, -52, 8, 4.0, -.3, 1.32, .2], [39.6, -30, 10, 3.7, -.3, 1.30, .2]]
const NEAR3 := [[39.6, 168, 14, 4.2, .1, 1.5, 0], [42.2, 196, 10, 4.0, .05, 1.48, 0]]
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
	var L: Array = SPIN if t < 21.4 else MOVE if t < 34.6 else NEAR1 if t < 37.1 else NEAR2 if t < 39.6 else NEAR3
	var c := path(L, t); var sh := 0.0; var live := smoothstep(7.4, 9.0, t); var a := "idle"; var x := fposmod(maxf(t - 8.4, 0.0), 5.0)
	if t >= 21.6 and t < 26.0: a = "reach"; x = t - 21.6
	elif t >= 26.6 and t < 31.6: a = "bow"; x = t - 26.6
	elif t >= 32.0 and t < 34.2: a = "flinch"; x = t - 32.0
	elif t >= 21.4 and t < 34.6: x = 0.0
	if t >= 42.2: sh = .42; c = FRONT; live = 1.0 - smoothstep(43.5, 45.0, t) * .0; x = fposmod(t - 42.2, 5.0)
	d.setp("wind", live if t < 42.2 else 1.0); d.seek(a, x, maxf(t - 7.4, 0.0))
	if t < 8.4: d.skel.reset_bone_poses()
	view(c, sh); lay(back, w, sh); back.modulate.a = 1.0 - smoothstep(8.4, 9.6, t) if t < 42.2 else 1.0
	lay(draw, w, -.42 if t >= 42.2 else 0.0); var dx := draw.position.x; var wx := w.x if t < 0 else dx + draw.size.x * smoothstep(3.4, 7.0, t) if t < 42.2 else dx
	clip.visible = t < 7.0 or t >= 42.2; clip.position = Vector2(wx, 0); clip.size = Vector2(maxf(dx + draw.size.x - wx, 0.0), w.y); draw.position = Vector2(dx - wx, 0); edge.visible = t > 3.4 and t < 7.0; edge.position = Vector2(wx - 1, 0); edge.size = Vector2(3, w.y)
func _ready() -> void:
	for a in OS.get_cmdline_user_args(): var q := a.split("=", true, 1); A[q[0]] = q[1] if q.size() > 1 else true
	var z := str(arg("size", "1920x1080")).split("x"); var sz := Vector2i(int(z[0]), int(z[1])); setup(sz, false); d = Apology.new(str(arg("tex", ""))); add_child(d); var l := CanvasLayer.new(); l.layer = 5; sv.add_child(l); clip = Control.new(); clip.clip_contents = true; l.add_child(clip); draw = sheet_("drawing"); clip.add_child(draw); edge = ColorRect.new(); edge.color = Color(.95, .93, .86); l.add_child(edge)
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
