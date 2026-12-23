extends SceneTree
func _init() -> void:
	for n: String in ["tiles", "stone", "hatch", "crackle"]:
		var im := Image.load_from_file(ProjectSettings.globalize_path("res://m/%s.png" % n)); print(n, im.get_size(), im.get_format()); im.convert(Image.FORMAT_RGBA8); im.generate_mipmaps(); im.compress(Image.COMPRESS_BPTC, Image.COMPRESS_SOURCE_GENERIC); ResourceSaver.save(ImageTexture.create_from_image(im), "res://m/%s.res" % n, ResourceSaver.FLAG_COMPRESS); print("  memory %.1f MB" % (im.get_data().size() / 1e6))
	quit()
