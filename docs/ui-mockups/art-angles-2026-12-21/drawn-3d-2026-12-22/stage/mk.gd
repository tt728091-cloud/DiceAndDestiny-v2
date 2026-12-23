extends SceneTree
## mk.gd -- name top(4096|2048) : joins the near / middle / far drawings into one texture whose smaller copies are REDRAWN, not shrunk; squeezes to BC7
func lvl(p: String, n: int) -> Image: var im := Image.load_from_file(ProjectSettings.globalize_path("res://m/src/%s_ink_%d.png" % [p, n])); im.convert(Image.FORMAT_RGBA8); return im
func _init() -> void:
	var a := OS.get_cmdline_user_args(); var n := a[0]; var top := int(a[1]); var t0 := Time.get_ticks_msec()
	var big := lvl(n, 4096); var src := {4096: big}; var mid := big.duplicate() as Image; mid.resize(2048, 2048, Image.INTERPOLATE_BILINEAR); src[2048] = mid
	for k: int in [1024, 512, 256]: src[k] = lvl(n, k)
	var data := PackedByteArray(); var s := top; var last: Image
	while s >= 1:
		if src.has(s): last = src[s]
		else: last = last.duplicate() as Image; last.resize(s, s, Image.INTERPOLATE_BILINEAR)
		data.append_array(last.get_data()); s /= 2
	var ink := Image.create_from_data(top, top, true, Image.FORMAT_RGBA8, data)
	var m := Image.load_from_file(ProjectSettings.globalize_path("res://m/src/%s_map.png" % n)); m.convert(Image.FORMAT_RGBA8); var mt := mini(top / 2, 2048); m.resize(mt, mt, Image.INTERPOLATE_BILINEAR); m.generate_mipmaps()
	for q: Array in [["ink", ink], ["map", m]]:
		var im: Image = q[1]; var e := im.compress(Image.COMPRESS_BPTC, Image.COMPRESS_SOURCE_GENERIC); var tx := ImageTexture.create_from_image(im); var p := "res://m/%s_%s_%d.res" % [n, q[0], top]; var r := ResourceSaver.save(tx, p, ResourceSaver.FLAG_COMPRESS); print(p, " ", e, r, " format ", im.get_format(), " memory %.1f MB  file %.1f MB" % [im.get_data().size() / 1e6, FileAccess.get_file_as_bytes(p).size() / 1e6], " %.0fs" % ((Time.get_ticks_msec() - t0) / 1000.0))
	quit()
