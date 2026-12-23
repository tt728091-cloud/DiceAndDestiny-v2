class_name InkBoard extends Node3D
## The drawn grid. One square = 1 unit, the board's middle is the origin, x to the right, z towards the viewer.
## InkBoard.new(terrain) takes the arena's rows of "floor" / "swamp" / "wall"; everything else follows from that and the seed, so the same arena always looks the same.
## A wall square on its own becomes a pillar; wall squares in a row become masonry with a gate post at each open end.
static var HERE: String = (InkBoard as Script).resource_path.get_base_dir()   # the kit may live in any folder
static var B: String = HERE + "/b/"
var rows: Array; var nx := 0; var ny := 0; var mats: Array[ShaderMaterial] = []; var img: Image; var marks: ImageTexture; var props := {}   # square -> the pillar or wall standing there
var rng := RandomNumberGenerator.new(); var now := 0.0
static var _tex := {}
static func tex(n: String) -> Texture2D:
	if not _tex.has(n):
		if ResourceLoader.exists(B + n + ".res"): _tex[n] = load(B + n + ".res")
		else: var im := Image.load_from_file(ProjectSettings.globalize_path(B + n + ".png")); im.generate_mipmaps(); _tex[n] = ImageTexture.create_from_image(im)
	return _tex[n]
func mat(sh: String, p := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load(HERE + "/%s.gdshader" % sh)
	for k: String in p: m.set_shader_parameter(k, p[k])
	mats.append(m); return m
func at(x: float, y: float) -> Vector3: return Vector3(x - nx * .5 + .5, 0, y - ny * .5 + .5)
func square_of(p: Vector3) -> Vector2i: return Vector2i(floori(p.x + nx * .5), floori(p.z + ny * .5))
func kind(x: int, y: int) -> String: return str(rows[y][x]) if x >= 0 and y >= 0 and x < nx and y < ny else ""
func _init(terrain: Array, seed_ := 7) -> void:
	rows = terrain; ny = rows.size(); nx = rows[0].size(); rng.seed = seed_; img = Image.create(nx, ny, false, Image.FORMAT_RGBA8); marks = ImageTexture.create_from_image(img)
	_floor(); _water(); _cliff(); _walls()
# --- drawing tools
var st: SurfaceTool
func _v(p: Vector3, n: Vector3, uv: Vector2, uv2: Vector2, c: Color) -> void: st.set_normal(n); st.set_uv(uv); st.set_uv2(uv2); st.set_color(c); st.add_vertex(p)
func _quad(p: Array, n: Vector3, uv: Array, uv2: Array, c: Array) -> void:
	for i: int in [0, 1, 2, 0, 2, 3]: _v(p[i], n, uv[i], uv2[i], c[i])
func _mesh(m: ShaderMaterial, shadow := true) -> MeshInstance3D: var r := MeshInstance3D.new(); r.mesh = st.commit(); r.material_override = m; r.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(r); return r
static func _turn(u: Vector2, k: int) -> Vector2:
	for i in k: u = Vector2(1.0 - u.y, u.x)
	return u
## one stone: a slightly crooked box with worn edges. c = middle of its top, s = size (x, height, z)
func _stone(c: Vector3, s: Vector3, yaw: float, bevel: float, jit: float, k: int, tone: float, cell := Vector2(-1, -1)) -> void:
	var tn := rng.randi() % 4
	var b := Basis(Vector3.UP, yaw)
	var outer: Array[Vector3] = []; var inner: Array[Vector3] = []; var low: Array[Vector3] = []
	var tip := Vector2(rng.randf_range(-.6, .6), rng.randf_range(-.6, .6)) * jit
	for u: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]:
		var f := u - Vector2(.5, .5)
		var x := f.x * s.x + rng.randf_range(-jit, jit); var z := f.y * s.z + rng.randf_range(-jit, jit)
		var h := (f.x * tip.x + f.y * tip.y) * 2.0
		var big := bevel * (2.4 if rng.randf() < .16 else 1.0)   # now and then a corner has broken off
		outer.append(c + b * Vector3(x, h - bevel * .75, z)); inner.append(c + b * Vector3(x - signf(f.x) * big, h, z - signf(f.y) * big))
		low.append(c + b * Vector3(f.x * s.x * 1.01, -s.y, f.y * s.z * 1.01))
	var ku := k / 16.0; var top := Color(ku, tone, 0, 1); var rim := Color(ku, tone, 1, 1); var rim_in := Color(ku, tone, .15, 1); var side := Color(ku, tone, 0, 0); var side_up := Color(ku, tone, .8, 0)
	var uv_o: Array = []; var uv_i: Array = []; var at_o: Array = []; var at_i: Array = []; var none := Vector2(-1, -1)
	for i in 4:
		uv_o.append(_face(outer[i], c, b, s, tn)); uv_i.append(_face(inner[i], c, b, s, tn))
		at_o.append(_spot(outer[i]) if cell.x >= 0 else none); at_i.append(_spot(inner[i]) if cell.x >= 0 else none)
	_quad(inner, Vector3.UP, uv_i, at_i, [top, top, top, top])
	for e in 4:
		var g := (e + 1) % 4
		var out: Vector3 = b * [Vector3(0, 0, -1), Vector3(1, 0, 0), Vector3(0, 0, 1), Vector3(-1, 0, 0)][e]
		_quad([outer[e], outer[g], inner[g], inner[e]], (out + Vector3.UP * 1.1).normalized(), [uv_o[e], uv_o[g], uv_i[g], uv_i[e]], [at_o[e], at_o[g], at_i[g], at_i[e]], [rim, rim, rim_in, rim_in])
		_quad([low[e], low[g], outer[g], outer[e]], out, [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)], [none, none, none, none], [side, side, side_up, side_up])
func _face(p: Vector3, c: Vector3, b: Basis, s: Vector3, turn: int) -> Vector2:
	var l := b.inverse() * (p - c); return _turn(Vector2(l.x / s.x + .5, l.z / s.z + .5), turn)
func _spot(p: Vector3) -> Vector2: return Vector2(p.x + nx * .5, p.z + ny * .5)
func _floor() -> void:
	st = SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for y in ny:
		for x in nx:
			var t := kind(x, y)
			if t == "swamp": continue
			_stone(at(x, y) + Vector3(0, rng.randf_range(-.022, .012), 0), Vector3(.968, .34, .968), rng.randf_range(-.008, .008), .028, .010, rng.randi() % 16, rng.randf(), Vector2(x, y))
	_mesh(mat("floor", {"slabs": tex("slabs"), "stone": tex("stone"), "hatch": tex("hatch"), "marks": marks, "cells": Vector2(nx, ny)}))
	st = SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var a := Vector2(nx, ny) * .5 - Vector2(.03, .03); var p := [Vector3(-a.x, -.16, -a.y), Vector3(a.x, -.16, -a.y), Vector3(a.x, -.16, a.y), Vector3(-a.x, -.16, a.y)]; var u := [Vector2(0, 0), Vector2(nx, 0), Vector2(nx, ny), Vector2(0, ny)]; var w := [Color(0, 0, 0, 1), Color(0, 0, 0, 1), Color(0, 0, 0, 1), Color(0, 0, 0, 1)]; _quad(p, Vector3.UP, u, u, w)   # the dark between the stones
	var dark := StandardMaterial3D.new(); dark.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; dark.albedo_color = Color("050505"); var r := MeshInstance3D.new(); r.mesh = st.commit(); r.material_override = dark; r.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(r)
func _water() -> void:
	var wet: Array[Vector2i] = []
	for y in ny:
		for x in nx:
			if kind(x, y) == "swamp": wet.append(Vector2i(x, y))
	if wet.is_empty(): return
	st = SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var w := Color(0, 0, 0, 1)
	for c in wet:
		var m := at(c.x, c.y); var p := [m + Vector3(-.5, -.10, -.5), m + Vector3(.5, -.10, -.5), m + Vector3(.5, -.10, .5), m + Vector3(-.5, -.10, .5)]; var u := p.map(func(q: Vector3) -> Vector2: return Vector2(q.x + nx * .5, q.z + ny * .5)); _quad(p, Vector3.UP, u, u, [w, w, w, w])
	_mesh(mat("water", {"swamp": tex("swamp"), "hatch": tex("hatch"), "marks": marks, "cells": Vector2(nx, ny)}), false)
	# reeds stand on the corners of the squares, never in their middle
	for c in wet:
		for k in 2:
			if rng.randf() < .62: var s := Vector2(-.5 if rng.randf() < .5 else .5, -.5 if rng.randf() < .5 else .5); _plant(at(c.x, c.y) + Vector3(s.x * rng.randf_range(.80, .98), -.12, s.y * rng.randf_range(.80, .98)), rng.randi() % 4, rng.randf_range(.42, .72))
func _plant(p: Vector3, k: int, h: float) -> void:
	st = SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var u := Vector2((k % 2) * .5, (k / 2) * .5); var w := Color.WHITE
	for a: float in [rng.randf_range(-.35, .35), rng.randf_range(.9, 1.3)]:
		var d := Vector3(cos(a), 0, sin(a)) * h * .5; var up := Vector3(0, h, 0); var f := -1.0 if rng.randf() < .5 else 1.0; var l := u.x + (.25 - .25 * f); var r := u.x + (.25 + .25 * f)
		_quad([-d + up, d + up, d, -d], Vector3.BACK, [Vector2(l, u.y), Vector2(r, u.y), Vector2(r, u.y + .5), Vector2(l, u.y + .5)], [Vector2(0, 1), Vector2(0, 1), Vector2(0, 0), Vector2(0, 0)], [w, w, w, w])
	var m := _mesh(mat("prop", {"ink": tex("reeds"), "sway": .035, "power": 1.0})); m.position = p
func _cliff() -> void:
	st = SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var a := Vector2(nx, ny) * .5; var ring := [Vector2(-a.x, a.y), Vector2(a.x, a.y), Vector2(a.x, -a.y), Vector2(-a.x, -a.y)]; var run := 0.0; var w := Color.WHITE; var H := 1.24
	for e in 3:
		var p: Vector2 = [ring[0], ring[1], ring[3]][e]; var q: Vector2 = [ring[1], ring[2], ring[0]][e]; var n := int(p.distance_to(q) * 2.0); var out := (q - p).normalized(); out = Vector2(-out.y, out.x) * -1.0
		for i in n:
			var s0 := p.lerp(q, float(i) / n); var s1 := p.lerp(q, float(i + 1) / n); var u0 := (run + p.distance_to(s0)) / 6.4; var u1 := (run + p.distance_to(s1)) / 6.4; var i0 := s0 - out * .5; var i1 := s1 - out * .5
			_quad([Vector3(s0.x, -.03, s0.y), Vector3(s1.x, -.03, s1.y), Vector3(i1.x, -H, i1.y), Vector3(i0.x, -H, i0.y)], Vector3(out.x, 0, out.y), [Vector2(u0, .01), Vector2(u1, .01), Vector2(u1, .99), Vector2(u0, .99)], [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO], [w, w, w, w])
		run += p.distance_to(q) + 1.7
	_mesh(mat("prop", {"ink": tex("cliff"), "tone": Color("b9b4a4"), "power": .62, "fade_down": .8, "earth": .85}), false)
func _walls() -> void:
	var seen := {}
	for y in ny:
		for x in nx:
			if kind(x, y) != "wall" or seen.has(Vector2i(x, y)): continue
			var d := Vector2i(0, 1) if kind(x, y + 1) == "wall" else Vector2i(1, 0); var run: Array[Vector2i] = [Vector2i(x, y)]; seen[run[0]] = true
			while kind(run[-1].x + d.x, run[-1].y + d.y) == "wall" and not seen.has(run[-1] + d): run.append(run[-1] + d); seen[run[-1]] = true
			if run.size() == 1: _pillar(run[0]); continue
			var open := func(c: Vector2i) -> bool: return kind(c.x, c.y) != "" and kind(c.x, c.y) != "wall"
			var a := 0; var b := run.size()
			if ResourceLoader.exists(B + "post.glb"):   # every square is a drawn block; its iron ring shows only at the open ends
				for c in run: _block(c, open.call(c + Vector2i(0, 1)) and (d.y == 1 or c == run[0] or c == run[-1]))
				continue
			if open.call(run[0] - d): _post(run[0]); a = 1
			if open.call(run[-1] + d): _post(run[-1]); b -= 1
			_masonry(run.slice(a, b), d)
const PILLARS := ["pillar0", "pillar1", "pillar2"]
var turn_of := 0
static var _place: Dictionary = {}   # b/props.json: middle, floor, width and turn of every pillar model
func _model(n: String, c: Vector2i, yaw: float, size := 1.0) -> Node3D:
	if not ResourceLoader.exists(B + n + ".glb"): _masonry([c], Vector2i(1, 0)); return null
	if _place.is_empty(): _place = JSON.parse_string(FileAccess.get_file_as_string(B + "props.json"))
	var q: Dictionary = _place[n]; var g: Node3D = (load(B + n + ".glb") as PackedScene).instantiate(); var m := mat("statue", {"ink": tex(n), "tint": tex(n + "_c"), "hatch": tex("hatch")})
	for i: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false): i.material_override = m
	var foot := Node3D.new(); add_child(foot); foot.add_child(g); foot.position = at(c.x, c.y); foot.rotation.y = yaw if not q.has("quarter") else float(q.quarter) * PI * .5 + wrapf(yaw, -PI * .25, PI * .25);   # some models have a side that must look at the camera
	var s: float = float(q.size) * size; var turn := Basis(Vector3.UP, float(q.turn)); var big := Vector3(s, s * float(q.get("tall", 1.0)), s); g.transform = Transform3D(Basis.from_scale(big) * turn, -(turn * Vector3(q.at[0], q.at[1], q.at[2])) * big); props[c] = {"node": foot, "mats": [m]}; return foot
func _pillar(c: Vector2i) -> void: var have := PILLARS.filter(func(p: String) -> bool: return ResourceLoader.exists(B + p + ".glb")); var k: String = have[turn_of % have.size()] if have.size() else PILLARS[0]; turn_of += 1; _model(k, c, (rng.randi() % 4) * PI * .5 + rng.randf_range(-.10, .10), rng.randf_range(.95, 1.03))
func _post(c: Vector2i) -> void: _model("post", c, 0.0)
## one square of a wall: the drawn block fills the square; turned, mirrored and of uneven height, so that no two look alike
func _block(c: Vector2i, ring_ := false) -> void:
	var f := _model("post", c, 0.0); if f == null: return
	var q: Dictionary = _place["post"]; var g: Node3D = f.get_child(0); var big := Vector3(1.03 / float(q.box[0]), float(q.size) * rng.randf_range(.93, 1.04), 1.03 / float(q.box[1])); var turn := Basis(Vector3.UP, float(q.turn)); g.transform = Transform3D(Basis.from_scale(big) * turn, -(turn * Vector3(q.at[0], q.at[1], q.at[2])) * big)
	f.rotation.y = 0.0 if ring_ else [PI * .5, PI, -PI * .5][rng.randi() % 3]; f.scale = Vector3(-1.0 if rng.randf() < .5 else 1.0, 1, 1)
	# broken down in front of an open square, so that the way through can be seen; rising again further along
	var low := 0.0
	if open_at(c + Vector2i(0, -1)): low = .80
	elif open_at(c + Vector2i(0, -2)): low = .45
	elif not ring_: low = rng.randf_range(.12, .34)
	f.position.y = -low
func open_at(c: Vector2i) -> bool: var k := kind(c.x, c.y); return k != "" and k != "wall"
func _masonry(run: Array, d: Vector2i) -> void:
	if run.is_empty(): return
	st = SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var L := run.size(); var a := at(run[0].x, run[0].y); var al := Vector3(d.x, 0, d.y); var cr := Vector3(d.y, 0, d.x); var y := 0.0
	for k in 4:
		var h: float = [.36, .34, .32, .28][k]; var p := -.5 + (.0 if k % 2 == 0 else -.0)
		while p < L - .5 - .05:
			var ln := minf(rng.randf_range(.52, .82) if p > -.45 or k % 2 == 0 else .34, L - .5 - p); if L - .5 - p - ln < .24: ln = L - .5 - p
			for side in 2:
				var gone: float = [0.0, .0, .24, .72][k]
				if rng.randf() < gone: continue
				var c := a + al * (p + ln * .5) + cr * ((side - .5) * .45); _stone(Vector3(c.x, y + h + rng.randf_range(-.015, .015), c.z), Vector3(.45 if d.y else ln - .012, h, ln - .012 if d.y else .45), rng.randf_range(-.025, .025) * k, .022, .010, rng.randi() % 16, rng.randf())
			p += ln
		y += h
	for i in L * 2: # rubble at the foot
		var c := a + al * rng.randf_range(-.4, L - .6) + cr * (.5 if rng.randf() < .5 else -.5) * rng.randf_range(.98, 1.06); var s := rng.randf_range(.07, .16); _stone(Vector3(c.x, s * .7, c.z), Vector3(s, s, s * 1.2), rng.randf() * 3.0, .02, .02, rng.randi() % 16, rng.randf())
	var m := mat("stone", {"blocks": tex("blocks"), "slabs": tex("slabs"), "stone": tex("stone"), "hatch": tex("hatch")}); var n := _mesh(m)
	for c: Vector2i in run: props[c] = {"node": n, "mats": [m]}
# --- what the game asks for
func setp(k: String, v: Variant) -> void:
	for m in mats: m.set_shader_parameter(k, v)
func colour(v: float) -> void: setp("col", v)
func tick(dt: float) -> void: now += dt; setp("now", now)
func clear_marks() -> void: img.fill(Color(0, 0, 0, 0)); marks.update(img)
func mark(squares: Array, c: Color) -> void:
	for p: Vector2i in squares:
		if p.x >= 0 and p.y >= 0 and p.x < nx and p.y < ny: img.set_pixelv(p, c)
	marks.update(img)
## thin out the pillar or wall on a square, so that what stands behind it shows
func see_through(c: Vector2i, v: float) -> void:
	if props.has(c):
		for m: ShaderMaterial in props[c].mats: m.set_shader_parameter("see", v)
func _chalk(kind_: int, tone: Color, m_: Mesh, extra := {}) -> MeshInstance3D: var p := {"kind": kind_, "tone": tone, "hatch": tex("hatch")}; p.merge(extra); var r := MeshInstance3D.new(); r.mesh = m_; r.material_override = mat("ground_mark", p); r.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(r); return r
## a chalk ring under a creature, plus a dark pool that sets it on the floor
func ring(tone: Color, size := .98) -> Node3D:
	var n := Node3D.new(); add_child(n); var p := PlaneMesh.new(); p.size = Vector2(size, size); var q := PlaneMesh.new(); q.size = Vector2(size, size) * 1.25; var d := _chalk(3, tone, q); d.reparent(n, false); d.position.y = .012; var r := _chalk(0, tone, p); r.reparent(n, false); r.position.y = .018; (d.material_override as ShaderMaterial).render_priority = 0; (r.material_override as ShaderMaterial).render_priority = 1; return n
## a chalk line through squares, with an arrow head at the end
func path(points: Array, tone: Color, dashed := false, width := .13) -> Node3D:
	var n := Node3D.new(); add_child(n); st = SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var run := 0.0; var w := Color.WHITE; var P := points.map(func(q: Variant) -> Vector3: return at(q.x, q.y) + Vector3(0, .03, 0))
	for i in range(1, P.size()):
		var a: Vector3 = P[i - 1]; var b: Vector3 = P[i]; var d := (b - a).normalized()
		if i == P.size() - 1: b -= d * .30
		var s := Vector3(-d.z, 0, d.x) * width * .5; var l := a.distance_to(b); _quad([a - s, b - s, b + s, a + s], Vector3.UP, [Vector2(run, 0), Vector2(run + l, 0), Vector2(run + l, 1), Vector2(run, 1)], [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO, Vector2.ZERO], [w, w, w, w]); run += l
	var ln := _chalk(1, tone, st.commit(), {"dashed": 1.0 if dashed else 0.0}); ln.reparent(n, false)
	var q := PlaneMesh.new(); q.size = Vector2(.40, .38); var h := _chalk(2, tone, q); h.reparent(n, false); var e: Vector3 = P[-1]; var d2: Vector3 = (e - P[-2]).normalized(); h.position = e - d2 * .16 + Vector3(0, .004, 0); h.rotation.y = atan2(-d2.z, d2.x); return n
