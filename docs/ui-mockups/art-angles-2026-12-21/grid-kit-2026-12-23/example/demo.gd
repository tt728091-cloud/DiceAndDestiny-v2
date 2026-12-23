extends Node3D
## A made-up fight on the Pillar Hall, filmed. Everything runs on one clock, so every frame can be made again.
## args: size=1920x1080 ss= fps= from= to= stills=<t,t,..> shot= out=film white=1 dry=1 (only writes film/events.json)
const HALL := ["............", "..#....#....", "......#.....", "...#......#.", "............", ".....#..#...", "..#.........", "........#...", "....#......."]
const BLUE := Color("4fa3ff"); const RED := Color("e0533f")
const END := 37.0; const TO_COLOUR := 12.2
var A := {}; var cam: Camera3D; var sv: SubViewport; var b: InkBoard; var fx: InkFx; var who := {}; var now := 0.0; var todo: Array = []; var said: Array = []; var see := {}; var paths: Array = []
class Fighter:
	var id := ""; var body: InkCreature; var ring: Node3D; var pts: Array = []; var v := 1.0; var gone := 0.0; var long := 0.0; var yaw := 0.0; var want := 0.0; var out := false; var fade := 1.0
	func at_path(s: float) -> Vector3:
		for i in range(1, pts.size()):
			var l: float = (pts[i - 1] as Vector3).distance_to(pts[i])
			if s <= l: return (pts[i - 1] as Vector3).lerp(pts[i], s / l)
			s -= l
		return pts[-1]
	func go(p: Array, speed: float, how: String) -> void:
		pts = [body.position] + p; v = speed; gone = 0.0; long = 0.0
		for i in range(1, pts.size()): long += (pts[i - 1] as Vector3).distance_to(pts[i])
		body.play(how, .18, body.stride(how, speed))
	func look(p: Vector3) -> void: var d := p - body.position; if d.length() > .05: want = body.yaw_to(d)
	func tick(dt: float) -> void:
		if not pts.is_empty():
			gone += dt * v; var p := at_path(minf(gone, long)); look(at_path(minf(gone + .25, long)) if gone + .25 < long else p + (pts[-1] - pts[-2]).normalized() * .3); body.position = p
			if gone >= long: pts = []; body.play("idle", .25)
		elif not body.ap.is_playing() and not out: body.play("idle", .3)
		yaw = lerp_angle(yaw, want, 1.0 - exp(-9.0 * dt)); body.rotation.y = yaw; body.tick(dt); ring.position = body.position; ring.visible = not out
func arg(k: String, v: Variant) -> Variant: return A.get(k, v)
func sq(x: float, y: float) -> Vector3: return b.at(x, y)
func say(n: String, t := -1.0) -> void: said.append([n, snappedf(now if t < 0.0 else t, .001)])
func when(t: float, f: Callable) -> void: todo.append([t, f])
func add(n: String, x: int, y: int, look: Vector2, tone: Color) -> void:
	var f := Fighter.new(); f.id = n; f.body = InkCreature.new(n if FileAccess.file_exists("res://kit/c/%s/body.glb" % n) else "brine-mask", str(arg("tex", "_half"))); sv.add_child(f.body); f.body.position = sq(x, y); f.body.scale = Vector3.ONE * f.body.size; f.body.on_board(); f.ring = b.ring(tone); f.look(f.body.position + Vector3(look.x, 0, look.y)); f.yaw = f.want; f.body.play("idle", 0.0); f.body.t = who.size() * 1.3; f.body.ap.seek(who.size() * 1.3, true); who[n] = f
func act(n: String, m: String, at_ := "", blend := .15) -> void:
	var f: Fighter = who[n]; if at_ != "": f.look((who[at_] as Fighter).body.position)
	f.pts = []; f.body.play(m, blend); say(n + "/" + m); if m == "death": f.out = true
func go(n: String, p: Array, v: float, how: String) -> void: (who[n] as Fighter).go(p.map(func(q: Vector2) -> Vector3: return sq(q.x, q.y)), v, how); say("%s/%s*%.2f" % [n, how, (who[n] as Fighter).long / v])
func chest(n: String, h := .95) -> Vector3: return (who[n] as Fighter).body.position + Vector3(0, h, 0)
func story() -> void:
	var H := "blade-warden"; var M := "brine-mask"; var B := "bell-diver"; var E := "ribbon-eel"
	when(2.4, func() -> void: b.mark([Vector2i(0, 3), Vector2i(1, 3), Vector2i(2, 3), Vector2i(0, 4), Vector2i(1, 4), Vector2i(2, 4), Vector2i(3, 4), Vector2i(4, 4), Vector2i(1, 5), Vector2i(2, 5), Vector2i(3, 5), Vector2i(1, 2), Vector2i(2, 2), Vector2i(0, 5), Vector2i(1, 6)], Color(BLUE, .7)); say("tick"))
	when(3.2, func() -> void: paths.append(b.path([Vector2(1, 4), Vector2(2, 4), Vector2(3, 4), Vector2(4, 4)], BLUE)); say("tick"))
	when(4.0, func() -> void: paths.append(b.path([Vector2(10, 1), Vector2(9, 1), Vector2(8, 2), Vector2(7, 3)], RED, true)); paths.append(b.path([Vector2(10, 4), Vector2(9, 4), Vector2(8, 4)], RED, true)); paths.append(b.path([Vector2(10, 7), Vector2(9, 6), Vector2(8, 6), Vector2(7, 6)], RED, true)); say("tick"))
	when(5.4, func() -> void:
		b.clear_marks()
		for p: Node3D in paths: p.queue_free()
		paths.clear(); go(H, [Vector2(2, 4), Vector2(3, 4), Vector2(4, 4)], 1.7, "run"); go(M, [Vector2(9, 1), Vector2(8, 2), Vector2(7, 3)], 1.25, "walk"); go(B, [Vector2(9, 4), Vector2(8, 4)], .75, "walk"); go(E, [Vector2(9, 6), Vector2(8, 6), Vector2(7, 6)], 1.25, "walk"))
	when(7.4, func() -> void: (who[H] as Fighter).look(sq(7, 3)))
	when(8.7, func() -> void: act(M, "attack", H); (who[M] as Fighter).body.aim_at = chest(H, 1.0))
	when(10.05, func() -> void: act(H, "hurt", "", .06); fx.hit(chest(H, 1.0), 1.0, InkFx.WATER); fx.splash(sq(4, 4)))
	when(13.2, func() -> void: act(H, "cast", B))
	when(14.17, func() -> void:
		var L: Array = []
		for y in [4, 5, 6]:
			for x in [6, 7, 8]: if not (x == 8 and y == 5): L.append(sq(x, y))
		var w := fx.fireball(chest(H, 1.25), sq(7, 5), L); say("fire"); say("boom", now + w); when(now + w + .04, func() -> void: act(B, "hurt", "", .06)); when(now + w + .10, func() -> void: act(E, "hurt", "", .06)))
	when(17.2, func() -> void: go(H, [Vector2(5, 4), Vector2(6, 3)], 1.9, "run"))
	when(18.45, func() -> void: act(H, "attack", M))
	when(19.25, func() -> void: fx.slash(chest(M, .95), 1.35))
	when(19.36, func() -> void: fx.hit(chest(M, .95), 1.1); act(M, "death", "", .06))
	when(20.3, func() -> void: go(B, [Vector2(7, 4)], .8, "walk"))
	when(21.5, func() -> void: act(B, "attack", H))
	when(21.7, func() -> void: act(H, "guard", B))
	when(22.5, func() -> void: fx.hit(chest(H, 1.05) + (chest(B) - chest(H)) * .35, 1.1); fx.pulse(sq(6, 3)))
	when(24.0, func() -> void: act(H, "idle", E, .3))
	when(24.7, func() -> void: act(H, "cast", E))
	when(25.67, func() -> void: var w := fx.missiles(chest(H, 1.3), chest(E, .9)); say("missiles"); when(now + w, func() -> void: act(E, "death", "", .08)))
	when(27.5, func() -> void: act(H, "attack", B))
	when(28.3, func() -> void: fx.slash(chest(B, 1.0), 1.25))
	when(28.41, func() -> void: fx.hit(chest(B, 1.0), 1.3); act(B, "death", "", .06))
	when(31.0, func() -> void: (who[H] as Fighter).look(sq(4, 6)))
	todo.sort_custom(func(p: Array, q: Array) -> bool: return p[0] < q[0])
## t, looked-at x, z, distance, tilt, turn
const CAMS := [[0.0, -3.4, -.1, 9.0, 34.0, -16.0], [2.2, 0.0, .22, 21.8, 44.0, 0.0], [8.3, 0.0, .22, 21.8, 44.0, 0.0], [9.6, .2, -.3, 13.0, 40.0, 6.0], [11.6, -.4, -.2, 12.6, 40.0, 4.0], [12.9, 0.0, .22, 21.8, 44.0, 0.0], [16.8, .3, .22, 20.6, 44.0, 0.0], [18.2, .9, -.6, 11.2, 36.0, -9.0], [20.6, 1.0, -.5, 11.0, 36.0, -5.0], [23.4, .9, -.3, 11.4, 38.0, 8.0], [25.0, .6, .3, 15.5, 42.0, 3.0], [27.2, .8, .2, 14.0, 41.0, 0.0], [28.4, 1.0, -.4, 10.4, 35.0, -10.0], [30.8, .9, -.4, 10.6, 36.0, -14.0], [33.5, 0.0, .22, 21.8, 44.0, 0.0], [37.0, 0.0, .22, 21.8, 44.0, 0.0]]
func aim(t: float) -> void:
	var i := 0
	while i < CAMS.size() - 2 and t >= CAMS[i + 1][0]: i += 1
	var u := clampf((t - CAMS[i][0]) / (CAMS[i + 1][0] - CAMS[i][0]), 0, 1); u = u * u * u * (u * (u * 6.0 - 15.0) + 10.0); var c := []
	for k in range(1, 6): c.append(lerpf(CAMS[i][k], CAMS[i + 1][k], u))
	var tl := deg_to_rad(c[3]); var y := deg_to_rad(c[4]); var g := Vector3(c[0], .35 * clampf((21.8 - c[2]) / 10.0, 0, 1), c[1]); cam.position = g + Vector3(sin(y) * cos(tl), sin(tl), cos(y) * cos(tl)) * c[2]; cam.look_at(g)
func step(dt: float) -> void:
	now += dt
	while todo.size() and todo[0][0] <= now:
		var e: Array = todo.pop_front(); (e[1] as Callable).call(); todo.sort_custom(func(p: Array, q: Array) -> bool: return p[0] < q[0])
	for f: Fighter in who.values(): f.tick(dt)
	fx.tick(dt); b.tick(dt)
	var col := smoothstep(TO_COLOUR, TO_COLOUR + .8, now) * (1.0 - smoothstep(34.2, 35.0, now)); if A.has("white"): col = 0.0
	if A.has("col"): col = float(A.col)
	b.colour(col); fx.colour(col)
	for f: Fighter in who.values(): f.body.colour(col)
	aim(now)
	# a pillar thins out while somebody stands behind it
	for c: Vector2i in b.props:
		var hide := 1.0
		for f: Fighter in who.values(): var d := f.body.position - b.at(c.x, c.y); if absf(d.x) < .75 and d.z < -.3 and d.z > -1.7: hide = .42
		see[c] = move_toward(see.get(c, 1.0), hide, dt * 2.5); b.see_through(c, see[c])
func _ready() -> void:
	for a in OS.get_cmdline_user_args(): var q := a.split("=", true, 1); A[q[0]] = q[1] if q.size() > 1 else true
	seed(5); var z := str(arg("size", "1920x1080")).split("x"); sv = SubViewport.new(); sv.own_world_3d = true; sv.size = Vector2i(int(z[0]), int(z[1])); sv.scaling_3d_scale = float(arg("ss", 1.5)); sv.msaa_3d = Viewport.MSAA_4X; sv.anisotropic_filtering_level = Viewport.ANISOTROPY_16X; sv.render_target_update_mode = SubViewport.UPDATE_DISABLED; sv.positional_shadow_atlas_size = 0; add_child(sv)
	var env := Environment.new(); env.background_mode = Environment.BG_COLOR; env.background_color = Color("050506"); env.tonemap_mode = Environment.TONE_MAPPER_LINEAR; env.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED; var we := WorldEnvironment.new(); we.environment = env; sv.add_child(we); cam = Camera3D.new(); cam.fov = 24; sv.add_child(cam); cam.current = true
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-50, -38, 0); sun.shadow_enabled = true; sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL; sun.directional_shadow_max_distance = 40; sun.shadow_blur = .5; sv.add_child(sun)
	b = InkBoard.new(HALL.map(func(s: String) -> Array: return Array(s.split("")).map(func(c: String) -> String: return "wall" if c == "#" else "floor"))); sv.add_child(b); fx = InkFx.new(cam); sv.add_child(fx)
	add("blade-warden", 1, 4, Vector2(1, .3), BLUE); add("brine-mask", 10, 1, Vector2(-1, .4), RED); add("bell-diver", 10, 4, Vector2(-1, .3), RED); add("ribbon-eel", 10, 7, Vector2(-1, .2), RED); story(); step(0.0)
	var fps := int(arg("fps", 60)); var dt := 1.0 / fps; var L: Array = Array(str(arg("stills", "")).split(",", false)).map(func(s: String) -> int: return int(round(float(s) * fps))); var f0 := int(round(float(arg("from", 0.0)) * fps)); var f1 := int(round(float(arg("to", END)) * fps)); var pics: Array = []; var last: int = L.max() + 1 if L.size() else f1
	for f in last:
		if (L.size() and L.has(f)) or (L.is_empty() and f >= f0 and not A.has("dry")):
			sv.render_target_update_mode = SubViewport.UPDATE_ONCE; await get_tree().process_frame; RenderingServer.force_draw(false, .016); var im := sv.get_texture().get_image(); im.convert(Image.FORMAT_RGB8)
			if L.size(): pics.append(im)
			else: im.save_jpg(ProjectSettings.globalize_path("res://%s/f_%05d.jpg" % [str(arg("out", "film")), f]), .94)
		step(dt)
	if L.size():
		var cols := int(arg("cols", 3)); var o := Image.create(sv.size.x * cols, sv.size.y * int(ceil(pics.size() / float(cols))), false, Image.FORMAT_RGB8)
		for i in pics.size(): o.blit_rect(pics[i], Rect2i(Vector2i.ZERO, sv.size), Vector2i((i % cols) * sv.size.x, (i / cols) * sv.size.y))
		o.save_png(ProjectSettings.globalize_path("res://shot/%s.png" % str(arg("shot", "demo"))))
	FileAccess.open("res://film/events%s.json" % ("" if f0 == 0 else "_part"), FileAccess.WRITE).store_string(JSON.stringify(said)); print("filmed ", f0, "-", last)
	for i in 3: await get_tree().process_frame
	get_tree().quit()
