class_name InkStandee extends Node3D
## Stand-in for a fighter without a 3D model: its flat picture on the board, with the same calls as Creature, so that the grid need not care which one it holds.
const LOOPS := ["idle", "walk", "run", "guard"]
const LONG := {"idle": 6.0, "walk": 1.0, "run": .7, "guard": 4.0, "attack": 1.6, "cast": 1.6, "hurt": 1.0, "death": 2.4}
var id := ""; var cur := "idle"; var t := 0.0; var x := 0.0; var size := 1.0; var info := {"hit": {"attack": .7, "cast": .7}}; var card := MeshInstance3D.new(); var m := ShaderMaterial.new(); var tall := 2.0; var forward := Vector3(0, 0, 1); var faces_left := true; var tilt := .35; var off := 0.0; var flipped := false
func _init(who: String, picture: Texture2D, height := 2.0, picture_faces_left := true) -> void:
	id = who; tall = height; faces_left = picture_faces_left; var q := QuadMesh.new(); q.size = Vector2(height * picture.get_width() / picture.get_height(), height); card.mesh = q; m.shader = load((get_script() as Script).resource_path.get_base_dir() + "/standee.gdshader"); m.set_shader_parameter("pic", picture); card.material_override = m; add_child(card); off = _middle(picture) * q.size.x; _pose()
## how far the figure's weight is from the picture's middle, -.5 to .5: that point stands on the square's middle
static func _middle(p: Texture2D) -> float:
	var im := p.get_image(); if im == null: return 0.0
	im = im.duplicate(); if im.is_compressed(): im.decompress()
	im.clear_mipmaps(); im.resize(48, 48, Image.INTERPOLATE_BILINEAR); var a := 0.0; var b := 0.0
	for y in 48:
		for i in 48: var w := im.get_pixel(i, y).a; a += w * (i + .5) / 48.0; b += w
	return a / b - .5 if b > 0.0 else 0.0
func setp(k: String, v: Variant) -> void: m.set_shader_parameter(k, v)
func colour(v: float) -> void: setp("col", v)
func on_board() -> void: pass
func has_move(n: String) -> bool: return LONG.has(n)
func hit_time(n: String) -> float: return float(info.hit.get(n, .7))
func stride(_n: String, _v: float) -> float: return 1.0
func named(n: String) -> String: return n if LONG.has(n) else "idle"
func yaw_to(_d: Vector3) -> float: return 0.0
func length(n: String) -> float: return LONG.get(n, 1.0)
func play(n: String, _blend := .25, _speed := 1.0) -> void: cur = n; x = 0.0
## the card always looks at the camera; only the picture is mirrored
func face_towards(d: Vector3) -> void: flipped = (d.x > 0.0) == faces_left; setp("flip", 1.0 if flipped else 0.0); forward = Vector3(signf(d.x), 0, 0)
func seek(n: String, at: float, now: float) -> void: cur = n; x = at; t = now; _pose()
func tick(dt: float) -> void: t += dt; x += dt; _pose()
func _pose() -> void:
	var u := clampf(x / LONG[cur], 0.0, 1.0); var p := Vector3(0, 0, .22); var roll := .015 * sin(t * TAU / 3.0); var lean := -tilt; var f := forward.x
	if cur == "walk" or cur == "run": var s := absf(sin(x * TAU / LONG[cur])); p.y = .10 * s; roll = .07 * sin(x * TAU / LONG[cur])
	elif cur == "attack" or cur == "cast": var a := sin(PI * clampf((u - .30) / .35, 0.0, 1.0)); p.x = f * (.45 * a - .12 * sin(PI * clampf(u / .35, 0.0, 1.0))); roll = -f * (.22 * a)
	elif cur == "hurt": var e := exp(-u * 5.0); p.x = -f * .22 * e + .03 * sin(x * 60.0) * e; roll = f * .16 * e
	elif cur == "death": roll = f * .10 * u; lean = lerpf(-tilt, -PI * .5 + .04, u * u); p.y = .02
	card.transform = Transform3D(Basis(Vector3.RIGHT, lean) * Basis(Vector3.BACK, roll), p) * Transform3D(Basis(), Vector3(-off * (-1.0 if flipped else 1.0), tall * .5 - .04 * tall, 0)) if cur != "death" else Transform3D(Basis(Vector3.RIGHT, lean) * Basis(Vector3.BACK, roll), p) * Transform3D(Basis(), Vector3(-off * (-1.0 if flipped else 1.0), tall * .5, 0))
