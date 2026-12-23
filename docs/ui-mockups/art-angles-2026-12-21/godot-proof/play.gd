extends "res://main.gd"
## One and a half rounds with the real HUD: side-on first, then the same fight from above with the movement grid.
var J: Dictionary
var ui: CanvasLayer
var root: Control
var serif: FontFile
var sans: FontFile
var ph: Label
var hp := {}
var cards: Array[Sprite2D] = []
var tray: Array[TextureRect] = []
var brd: TextureRect
var brdc: TextureRect
var row: TextureRect
var badge: Control
var nums := {}
var tray_y := 698.0
var vals := {foe = {hp = 70, max = 70, deck = 66, hand = 4, disc = 0, en = 20}, me = {hp = 40, max = 40, deck = 29, hand = 5, disc = 6, en = 25}}

func rect(n: String) -> TextureRect:
	var r := TextureRect.new(); r.texture = tex("hud_" + n); r.position = Vector2(J[n][0], J[n][1]); r.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(r); return r
func lab(s: String, c: Vector2, size: int, f: FontFile, col := Color("fff3e0"), center := true, shadow := true, par: Node = null) -> Label:
	var l := Label.new(); l.text = s; l.add_theme_font_override("font", f); l.add_theme_font_size_override("font_size", size); l.add_theme_color_override("font_color", col)
	if shadow: l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.9)); l.add_theme_constant_override("shadow_offset_y", 2); l.add_theme_constant_override("shadow_outline_size", 7)
	l.size = Vector2(700, 80); l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER if center else HORIZONTAL_ALIGNMENT_LEFT; l.position = c - Vector2(350 if center else 0, 40); (par if par else root).add_child(l); return l
func side(k: String) -> void:
	rect(k); var r: Array = J[k + "_hp"]; var s := ColorRect.new(); s.position = Vector2(r[0], r[1]); s.size = Vector2(r[2], r[3]); var m := ShaderMaterial.new(); m.shader = load("res://strip.gdshader"); m.set_shader_parameter("paint", tex("strip_paint")); m.set_shader_parameter("bone", tex("strip_bare")); m.set_shader_parameter("nz", noise_tex); s.material = m; root.add_child(s); hp[k] = m
	var y := 174.0 if k == "foe" else 1017.0; var px := [1524, 1620, 1724, 1844] if k == "foe" else [1524, 1623, 1731, 1853]; var i := 0
	for q in ["deck", "hand", "disc", "gone"]: nums[k + q] = lab("", Vector2(px[i], y), 18, sans, Color("f1e5cc"), false, false); i += 1
	nums[k + "hp"] = lab("", Vector2(r[0] + r[2] / 2.0, r[1] + r[3] / 2.0), 25, serif); nums[k + "en"] = lab("", Vector2(1841, 75 if k == "foe" else 918), 25, serif, Color("fff3e0"), true, false); refresh(k)
func refresh(k: String) -> void:
	var v: Dictionary = vals[k]; nums[k + "hp"].text = "%d / %d" % [v.hp, v.max]; nums[k + "deck"].text = str(v.deck); nums[k + "hand"].text = str(v.hand); nums[k + "disc"].text = str(v.disc); nums[k + "gone"].text = str(v.max - v.hp); nums[k + "en"].text = str(v.en)
func lose(k: String, n: int) -> void:
	var a: float = vals[k].hp; vals[k].hp -= n; var d: int = mini(n, vals[k].disc); vals[k].disc -= d; vals[k].deck -= n - d; refresh(k); var m: ShaderMaterial = hp[k]; var mx: float = vals[k].max
	create_tween().set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC).tween_method(func(q: float): m.set_shader_parameter("frac", q / mx), a, float(vals[k].hp), 0.8)
	var p := cam.unproject_position(pieces["cairn" if k == "foe" else "smith"].g.position + Vector3(0, 3.0 if k == "foe" else 2.2, 0)); var l := lab(str(n), p, 92, serif, Color("fff0dc")); l.pivot_offset = l.size / 2; l.scale = Vector2.ONE * 0.4; var tw := create_tween(); tw.tween_property(l, "scale", Vector2.ONE, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT); tw.tween_interval(0.55); tw.tween_property(l, "modulate:a", 0.0, 0.35); tw.parallel().tween_property(l, "position:y", l.position.y - 40, 0.35); tw.tween_callback(l.queue_free)
func place(i: int, n: int) -> Array:
	var tt := i - (n - 1) / 2.0; var h := 310.8; var bottom := 1080 + 128 + tt * tt * 9; var o := Vector2(960 + tt * 150, bottom - h + 1.3 * h); var c := Vector2(960 + tt * 150, bottom - h / 2); var a := deg_to_rad(tt * 4); return [o + (c - o).rotated(a), a]
func fan(d := 0.3) -> void:
	for i in cards.size():
		var q := place(i, cards.size()); var tw := create_tween().set_parallel().set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC); tw.tween_property(cards[i], "position", q[0], d); tw.tween_property(cards[i], "rotation", q[1], d); cards[i].z_index = i
func play_card(i: int, cost: int) -> void:
	var c := cards[i]; cards.remove_at(i); c.z_index = 50; var tw := create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT); tw.tween_property(c, "position", Vector2(c.position.x, 850), 0.22); tw.parallel().tween_property(c, "rotation", 0.0, 0.2)
	tw.tween_property(c, "position", Vector2(960, 560), 0.3); tw.parallel().tween_property(c, "scale", Vector2.ONE * 0.86, 0.3); tw.tween_interval(0.7)
	tw.tween_callback(func(): vals.me.en -= cost; vals.me.hand -= 1; vals.me.disc += 1; refresh("me")); tw.tween_method(func(q: float): c.material.set_shader_parameter("k", q), 0.0, 1.05, 0.55).set_trans(Tween.TRANS_LINEAR); tw.tween_callback(c.queue_free); create_tween().tween_callback(fan).set_delay(0.35)
func face(b: RigidBody3D) -> int:
	var best := 0; var bd := -2.0; var ax := [Vector3.DOWN, Vector3.FORWARD, Vector3.RIGHT, Vector3.LEFT, Vector3.BACK, Vector3.UP]
	for i in 6:
		var d: float = (b.global_basis * (ax[i] as Vector3)).y
		if d > bd: bd = d; best = i + 1
	return 0 if best <= 3 else 1 if best <= 5 else 2
func fill_tray(pop := true) -> void:
	var s := ["die_sword", "die_shield", "die_star"]; var line := []
	for i in dice.size():
		var f := face(dice[i]); line.append(f); tray[i].texture = tex("hud_" + s[f]); tray[i].visible = true; tray[i].position = Vector2(44 + i * 66, tray_y); tray[i].pivot_offset = Vector2(39, 39)
		if pop: tray[i].scale = Vector2.ZERO; create_tween().tween_property(tray[i], "scale", Vector2.ONE, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).set_delay(i * 0.07)
	print("dice ", line)
func light_row(on: bool) -> void:
	if on: row.visible = true; row.modulate.a = 0
	create_tween().tween_property(row, "modulate:a", 1.0 if on else 0.0, 0.2)
func phase(s: String) -> void:
	var tw := create_tween(); tw.tween_property(ph, "modulate:a", 0.0, 0.15); tw.tween_callback(func(): ph.text = s); tw.tween_property(ph, "modulate:a", 1.0, 0.2)
func drop_dice() -> void:
	for b in dice: b.freeze = true; var tw := create_tween(); tw.tween_property(b.get_child(0), "scale", Vector3.ONE * 0.01, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN); tw.tween_callback(b.queue_free)
	dice.clear()
	for q in tray: create_tween().tween_property(q, "scale", Vector2.ZERO, 0.2)

func _ready() -> void:
	super._ready(); J = JSON.parse_string(FileAccess.get_file_as_string("res://a/hud.json")); ui = CanvasLayer.new(); add_child(ui); root = Control.new(); root.set_anchors_preset(Control.PRESET_FULL_RECT); ui.add_child(root)
	serif = FontFile.new(); serif.load_dynamic_font("/System/Library/Fonts/Supplemental/Baskerville.ttc"); sans = FontFile.new(); sans.load_dynamic_font("/System/Library/Fonts/HelveticaNeue.ttc")
	var g := TextureRect.new(); var gt := GradientTexture2D.new(); var gr := Gradient.new(); gr.set_color(0, Color(0, 0, 0, 0)); gr.set_color(1, Color(0, 0, 0, 0.72)); gt.gradient = gr; gt.fill_from = Vector2(0, 0); gt.fill_to = Vector2(0, 1); g.texture = gt; g.position = Vector2(0, 720); g.size = Vector2(1920, 360); root.add_child(g)
	side("foe"); side("me"); brd = rect("brd"); brdc = rect("brdc"); brdc.modulate.a = 0; row = rect("row"); row.visible = false; rect("ph"); ph = lab("Round 2  ·  Offense", Vector2(960, 51), 30, serif, Color("2a1c16"), true, false)
	for i in 5: var q := TextureRect.new(); q.visible = false; root.add_child(q); tray.append(q)
	badge = Control.new(); root.add_child(badge); var bi := TextureRect.new(); bi.texture = tex("hud_intent"); bi.position = Vector2(J.intent[0] - 960, J.intent[1] - 381); badge.add_child(bi); lab("11", Vector2(24, 0), 36, serif, Color("ffeeda"), true, false, badge); lab("Bone Cleaver", Vector2(0, 47), 23, serif, Color("f1e5cc"), true, true, badge)
	for i in 5:
		var c := Sprite2D.new(); c.texture = tex("card%d" % i); c.scale = Vector2.ONE * 0.4625; var m := ShaderMaterial.new(); m.shader = load("res://burn.gdshader"); m.set_shader_parameter("nz", noise_tex); c.material = m; root.add_child(c); cards.append(c); var q := place(i, 5); c.position = q[0] + Vector2(0, 260); c.rotation = q[1]
	root.modulate.a = 0; view(0)
func view(tt: float) -> void:
	var k := ez(11.4, 13.8, tt); var az := lerpf(0, -7, k) + sin(tt * 0.45) * 0.7; var el := lerpf(6.5, 29, k); var d := lerpf(17.4, 21.0, k); var l := Vector3(0.2, lerpf(0.72, -0.15, k), lerpf(0.1, 0.9, k)); var ra := deg_to_rad(az); var re := deg_to_rad(el); cam.position = l + Vector3(sin(ra) * cos(re), sin(re), cos(ra) * cos(re)) * d; cam.look_at(l)
	if badge and pieces.has("cairn"): var side_on := cam.unproject_position(pieces["cairn"].home + Vector3(-1.75, 2.55, 0)); var over := cam.unproject_position(pieces["cairn"].home + Vector3(1.7, 2.6, 0)); badge.position = side_on.lerp(over, k)
func _process(dt: float) -> void:
	t += dt; view(t)
	if once("in", 0.1): create_tween().tween_property(root, "modulate:a", 1.0, 0.5); fan(0.6)
	if once("d1", 1.0): throw_dice(int(OS.get_environment("SEED1")) if OS.has_environment("SEED1") else 11, true)
	if once("t1", 3.2): fill_tray()
	if once("c1", 3.9): play_card(0, 2)
	if once("re", 5.5):
		var n := -1
		for i in dice.size():
			if face(dice[i]) != 0: n = i
		if n >= 0: dice[n].linear_velocity = Vector3(-0.6, 4.6, 0.3); dice[n].angular_velocity = Vector3(13, 5, -9); create_tween().tween_property(tray[n], "scale", Vector2.ZERO, 0.15); tray[n].set_meta("re", true)
	if once("t2", 7.1): fill_tray(false); for q in tray: if q.has_meta("re"): q.scale = Vector2.ZERO; create_tween().tween_property(q, "scale", Vector2.ONE, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	if once("row", 7.4): light_row(true)
	if once("a1", 7.9): pose("smith", 1); hop("smith", 4.7, 3.5)
	if once("h1", 8.24): hit("cairn", 11.0 / 70, Color(0.9, 0.35, 0.2), Color(0.3, 0.03, 0.04), 1.9); lose("foe", 11); drop_dice(); light_row(false)
	if once("b1", 9.1): pose("smith", 0); hop("smith", 3.5, 4.5); phase("Round 2  ·  Defense"); create_tween().set_loops(2).tween_property(badge, "scale", Vector2.ONE * 1.14, 0.18).from(Vector2.ONE)
	if once("c2", 9.3): play_card(2, 3)
	if once("a2", 10.75): hop("cairn", 4.9, 3.5)
	if once("h2", 11.09): hit("smith", 0.25, Color(0.8, 0.8, 0.9), Color(0.1, 0.22, 0.18), 1.0); lose("me", 10)
	if once("b2", 11.8): hop("cairn", 6.0, 2.6); phase("Round 3  ·  Movement")
	if once("sw", 12.2): var tw := create_tween(); tw.tween_property(brd, "modulate:a", 0.0, 0.35); tw.parallel().tween_property(brdc, "modulate:a", 1.0, 0.35); tray_y = 912
	if once("bl", 13.7):
		for q in [[2, 4], [1, 4], [2, 3], [2, 5], [3, 5], [3, 6], [4, 5], [4, 4], [3, 3]]: ring(q[0], q[1], Color(0.5, 0.82, 1.0))
	if once("mv", 14.7): hop("smith", 3.5, 5.5); hop("smith", 4.5, 5.5, 0.4)
	if once("cl", 15.6): clear_rings(); phase("Round 3  ·  Offense"); for q in [[4, 3], [5, 3], [6, 3], [5, 4], [6, 4]]: ring(q[0], q[1], Color(1.0, 0.36, 0.24))
	if once("d2", 15.8): throw_dice(int(OS.get_environment("SEED2")) if OS.has_environment("SEED2") else 11, true)
	if once("t3", 17.9): fill_tray()
	if once("a3", 18.6): pose("smith", 1); hop("smith", 5.0, 4.2)
	if once("h3", 18.94): hit("cairn", 15.0 / 70, Color(0.9, 0.35, 0.2), Color(0.3, 0.03, 0.04), 1.7); lose("foe", 15); drop_dice()
	if once("b3", 19.8): pose("smith", 0); hop("smith", 4.5, 5.5)
	if once("fade", 21.3): var f := ColorRect.new(); f.color = Color(0, 0, 0, 0); f.set_anchors_preset(Control.PRESET_FULL_RECT); ui.add_child(f); create_tween().tween_property(f, "color:a", 1.0, 0.6)
	if mode.begins_with("shot") and t >= float(mode.substr(4)): get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path("res://shot_%s.png" % mode.substr(4))); get_tree().quit()
	if t > 22.0: get_tree().quit()
