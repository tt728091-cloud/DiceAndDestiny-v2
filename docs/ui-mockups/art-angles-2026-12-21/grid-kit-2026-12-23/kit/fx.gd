class_name InkFx extends Node3D
## Drawn effects for the grid. Add one to the board's scene, call the functions below, and call tick(delta) every frame.
## Every function returns the seconds until the blow lands, so that the caller can start the "hurt" move (or a number) then.
## All positions are in the scene's own units (one square = 1). Everything removes itself.
const EMBER := [Color(.54, .19, .08), Color(.93, .72, .45)]     # fire: dull orange with a pale heart
const COLD := [Color(.36, .50, .60), Color(.90, .93, .92)]      # magic missile: cold bone light
const STEEL := [Color(.66, .65, .60), Color(.95, .93, .87)]     # blade and blunt hits: chalk
const WATER := [Color(.22, .40, .36), Color(.70, .84, .76)]     # brine, bell water
var col := 0.0; var now := 0.0; var live: Array = []; var cam: Camera3D
func _init(camera: Camera3D) -> void: cam = camera
func colour(v: float) -> void: col = v
func _quad(kind: int, size: Vector2, tones: Array, flat := false) -> MeshInstance3D:
	var n := MeshInstance3D.new(); var q: PrimitiveMesh
	if flat: q = PlaneMesh.new(); (q as PlaneMesh).size = size
	else: q = QuadMesh.new(); (q as QuadMesh).size = size
	n.mesh = q; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; var m := ShaderMaterial.new(); var here := (get_script() as Script).resource_path.get_base_dir(); m.shader = load(here + "/fx.gdshader"); n.material_override = m
	if kind == 1 or kind == 6: m.set_shader_parameter("fire", load(here + "/b/fire.res"))
	m.set_shader_parameter("kind", kind); m.set_shader_parameter("tone_a", tones[0]); m.set_shader_parameter("tone_b", tones[1]); m.set_shader_parameter("seed", randf() * 40.0); m.set_shader_parameter("col", col); m.render_priority = 4 if not flat else 2; n.visible = false; add_child(n)
	if kind == 4: m.set_shader_parameter("dense", clampf(size.x * .5, .8, 2.4))
	return n
## run f(u, node) for u from 0 to 1, starting after `wait` seconds and lasting `long` seconds
func _run(n: MeshInstance3D, wait: float, long: float, f: Callable) -> void: live.append({"n": n, "t": -wait, "long": long, "f": f})
func _age(n: MeshInstance3D, u: float) -> void: (n.material_override as ShaderMaterial).set_shader_parameter("age", u)
func _face_cam(n: MeshInstance3D, p: Vector3, roll := 0.0) -> void: n.transform = Transform3D(cam.global_basis * Basis(Vector3.BACK, roll), p)
func _along(n: MeshInstance3D, p: Vector3, d: Vector3) -> void:
	var x := d.normalized(); var z := (cam.global_position - p).normalized(); var y := z.cross(x).normalized(); n.transform = Transform3D(Basis(x, y, x.cross(y)), p)
func tick(dt: float) -> void:
	now += dt
	for e: Dictionary in live.duplicate():
		e.t += dt; var n: MeshInstance3D = e.n; var u: float = e.t / e.long
		if u >= 1.0: live.erase(e); n.queue_free(); continue
		n.visible = u >= 0.0
		if n.visible: (n.material_override as ShaderMaterial).set_shader_parameter("now", now); (n.material_override as ShaderMaterial).set_shader_parameter("col", col); (e.f as Callable).call(u, n)
func busy() -> bool: return not live.is_empty()
## strokes flying from a hit, plus a thin ring on the floor when `floor_y` is given
func hit(at: Vector3, strong := 1.0, tones := STEEL, wait := 0.0) -> float:
	var n := _quad(2, Vector2.ONE * 1.5 * strong, tones); (n.material_override as ShaderMaterial).set_shader_parameter("dense", roundf(38.0 * clampf(strong, 1.0, 2.4)) / 38.0); _run(n, wait, .42, func(u: float, q: MeshInstance3D) -> void: _face_cam(q, at + (cam.global_position - at).normalized() * .45); _age(q, u)); return wait
## the blade's way through the air. `side` 1 = from the right shoulder down to the left (the hero's attack), -1 mirrored
func slash(at: Vector3, size := 1.5, side := 1.0, tones := STEEL, wait := 0.0) -> float:
	var n := _quad(3, Vector2.ONE * 2.0 * size, tones); _run(n, wait, .34, func(u: float, q: MeshInstance3D) -> void: _face_cam(q, at + (cam.global_position - at).normalized() * .6, .5 * side); q.scale = Vector3(side, .72, 1); _age(q, u)); return wait + .10
## magic missile: `count` spears of light on their own curves; returns when the first one lands
func missiles(from: Vector3, to: Vector3, count := 3, tones := COLD, wait := 0.0) -> float:
	var long := clampf(from.distance_to(to) * .085, .22, .60)
	for i in count:
		var n := _quad(0, Vector2(.95, .22), tones); var side := (to - from).cross(Vector3.UP).normalized() * lerpf(-1.0, 1.0, (i + .5) / count) * .9; var up := Vector3.UP * (.55 + .35 * (i % 2)); var w := wait + i * .09
		var mid := (from + to) * .5 + side + up
		_run(n, w, long, func(u: float, q: MeshInstance3D) -> void:
			var e := u * u * (1.6 - .6 * u); var p := from.lerp(mid, e).lerp(mid.lerp(to, e), e); var d := from.lerp(mid, e).direction_to(mid.lerp(to, e)); _along(q, p, d))
		hit(to + Vector3(randf_range(-.12, .12), randf_range(-.12, .12), 0), .75, tones, w + long * .97)
	return wait + long
## a ball of fire that bursts over the given squares (scene positions of their middles)
func fireball(from: Vector3, to: Vector3, squares: Array, tones := EMBER, wait := 0.0) -> float:
	var long := clampf(from.distance_to(to) * .11, .35, .75); var n := _quad(1, Vector2.ONE * 1.35, tones); var top := Vector3.UP * (.7 + .10 * from.distance_to(to))
	_run(n, wait, long, func(u: float, q: MeshInstance3D) -> void: var p := from.lerp(to + Vector3.UP * .25, u) + top * 4.0 * u * (1.0 - u) * .55; _face_cam(q, p); q.scale = Vector3.ONE * (.7 + .5 * u))
	hit(to + Vector3.UP * .5, 2.6, tones, wait + long); var r := _quad(4, Vector2.ONE * 4.4, tones, true); _run(r, wait + long, .55, func(u: float, q: MeshInstance3D) -> void: q.position = to + Vector3(0, .05, 0); _age(q, u))
	for s: Vector3 in squares:
		var w := wait + long + .03 + s.distance_to(to) * .06; var b := _quad(5, Vector2.ONE * 1.22, tones, true); var spin := randf() * TAU
		_run(b, w, 4.5, func(u: float, q: MeshInstance3D) -> void: q.position = s + Vector3(0, .022, 0); q.rotation.y = spin; _age(q, minf(u * 2.0, 1.0)); (q.material_override as ShaderMaterial).set_shader_parameter("power", smoothstep(0.0, .03, u) * smoothstep(1.0, .6, u) * .9))
		for k in 2:
			var f := _quad(6, Vector2(.72, 1.3), tones); var o := Vector3(randf_range(-.22, .22), 0, -.16 + .30 * k); var hi := randf_range(.75, 1.15)
			_run(f, w + randf() * .10, randf_range(.55, .95), func(u: float, q: MeshInstance3D) -> void: var y := Basis(Vector3.UP, atan2(cam.global_position.x - s.x, cam.global_position.z - s.z)); q.transform = Transform3D(y.scaled(Vector3.ONE * hi), s + o + Vector3(0, .64 * hi, 0)); (q.material_override as ShaderMaterial).set_shader_parameter("power", smoothstep(0.0, .2, u) * (1.0 - u * u)))
	return wait + long
## water thrown up round a creature: used when it steps into the swamp and for blows that carry brine
func splash(at: Vector3, strong := 1.0, tones := WATER, wait := 0.0) -> float:
	for i in 2: var r := _quad(4, Vector2.ONE * (1.2 + .5 * i) * strong, tones, true); _run(r, wait + .10 * i, .60, func(u: float, q: MeshInstance3D) -> void: q.position = at + Vector3(0, .02, 0); _age(q, u))
	return wait
## a ring of chalk running outward on the floor: guard, buff, "charge" ending
func pulse(at: Vector3, tones := STEEL, size := 2.0, wait := 0.0) -> float: var r := _quad(4, Vector2.ONE * size, tones, true); _run(r, wait, .55, func(u: float, q: MeshInstance3D) -> void: q.position = at + Vector3(0, .03, 0); _age(q, u)); return wait
