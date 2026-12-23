extends "res://stage.gd"
var now := 0.0; var F: Film
func _ready() -> void:
	for a in OS.get_cmdline_user_args(): var q := a.split("=", true, 1); A[q[0]] = q[1] if q.size() > 1 else true
	var z := str(arg("size", "1920x1080")).split("x"); var sz := Vector2i(int(z[0]), int(z[1])); setup(sz, false); F = Film.new(self)
	if A.has("stills"):
		var L := nums(str(A.stills)); var cols := int(arg("cols", 4)); var out := Image.create(sz.x * cols, sz.y * int(ceil(L.size() / float(cols))), false, Image.FORMAT_RGB8); var i := 0
		for t: float in L: F.state(t); await get_tree().process_frame; F.state(t); var im: Image = await grab(); im.convert(Image.FORMAT_RGB8); out.blit_rect(im, Rect2i(Vector2i.ZERO, sz), Vector2i((i % cols) * sz.x, (i / cols) * sz.y)); i += 1
		out.save_png(ProjectSettings.globalize_path("res://shot/%s.png" % str(arg("shot", "film"))))
	else:
		var fps := int(arg("fps", 60)); var f0 := int(round(float(arg("from", 0.0)) * fps)); var f1 := int(round(float(arg("to", Film.END)) * fps)); F.state(f0 / float(fps)); await get_tree().process_frame; await get_tree().process_frame
		for f in range(f0, f1): F.state(f / float(fps)); var im: Image = await grab(); im.save_jpg(ProjectSettings.globalize_path("res://film/f_%05d.jpg" % f), .94)
		print("filmed ", f0, "-", f1)
	get_tree().quit()
