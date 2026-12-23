extends "res://stage.gd"
## the film: every frame can be asked for on its own
static var F_: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://m/film.json")); static var END: float = F_.end; static var SHOTS: Array = F_.shots; static var W0: Array = F_.wipe
var draw: TextureRect; var clip: Control; var edge: ColorRect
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
		if a in ["hurt", "attack", "death", "cast"]:
			var L: float = d.ap.get_animation(a).length
			if t < float(s[3]): x = 0.0
			if x > L and a != "death": x = L
		else: x = fposmod(x, d.ap.get_animation(a).length)
		if a == "walk" or a == "run": d.position = Creature.v3(d.info.step if a == "walk" else d.info.step_run) * (t - (float(s[0]) + float(s[1])) * .5)
		d.seek(a, x, t)
	var x0 := (w.x - w.y) * .5
	if t >= W0[0] and t < W0[3]: cut = (x0 + w.y * smoothstep(W0[1], W0[2], t)) / w.x
	if t >= W0[4]: sh = .44; var k := smoothstep(W0[4] + 2.0, W0[4] + 2.8, t) - smoothstep(W0[4] + 3.8, W0[4] + 4.6, t); col = 1.0 - k
	if A.has("white"): col = 0.0
	var z := .87 if t >= W0[4] else 1.0 # both a little smaller at the end, so neither covers the other
	d.colour(col); d.setp("cut", cut); view(c, sh, rad_to_deg(2.0 * atan(tan(deg_to_rad(FOV) * .5) / z))); lay(back, w, sh); back.modulate.a = 0.0
	lay(draw, w, -.44 if t >= W0[4] else 0.0); var gap := draw.size * (1.0 - z) * .5; draw.position += gap; draw.size *= z; var dx := draw.position.x; var wx := dx + draw.size.x * smoothstep(3.4, 7.0, t) if t < W0[4] else dx
	clip.visible = t < 7.0 or t >= W0[4]; clip.position = Vector2(wx, 0); clip.size = Vector2(maxf(dx + draw.size.x - wx, 0.0), w.y); draw.position = Vector2(dx - wx, gap.y); var ln: bool = (t > 3.4 and t < 7.0) or (t > W0[1] and t < W0[2]); edge.visible = ln; edge.position = Vector2((wx if t < 20.0 else cut * w.x) - 1, 0); edge.size = Vector2(3, w.y)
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
