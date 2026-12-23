extends SceneTree
## squeezes the pictures for the graphics card: full size and a half-size set
func _init() -> void:
	for n: String in OS.get_cmdline_user_args():
		for h: int in [0, 1]:
			var im := Image.load_from_file(ProjectSettings.globalize_path("res://m/%s.png" % n)); im.convert(Image.FORMAT_RGBA8)
			if h: im.resize(im.get_width() / 2, im.get_height() / 2, Image.INTERPOLATE_BILINEAR)
			im.generate_mipmaps(); var e := im.compress(Image.COMPRESS_BPTC, Image.COMPRESS_SOURCE_GENERIC); var p := "res://m/%s%s.res" % [n, "_half" if h else ""]; var r := ResourceSaver.save(ImageTexture.create_from_image(im), p, ResourceSaver.FLAG_COMPRESS); print(p, " ", e, r, " %dx%d memory %.1f MB file %.1f MB" % [im.get_width(), im.get_height(), im.get_data().size() / 1e6, FileAccess.get_file_as_bytes(p).size() / 1e6])
	quit()
