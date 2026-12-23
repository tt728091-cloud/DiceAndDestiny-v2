class_name Board extends Node3D
## the drawn grid: a plate, blocks, a slab, coloured squares
var mats: Array[ShaderMaterial] = []; var sq: Image; var sqt: ImageTexture; var bare := false; var nx := 11; var nz := 8; var lines: Array[ShaderMaterial] = []
func at(c: int, r: int) -> Vector3: return Vector3(c - nx * .5 + .5, 0, r - nz * .5 + .5)
func piece(n: String, grid: float, w := 2.4) -> Node3D:
	var g: Node3D = load("res://m/%s.glb" % n).instantiate(); add_child(g); var m := ShaderMaterial.new(); m.shader = load("res://ground.gdshader"); var l := ShaderMaterial.new(); l.shader = load("res://line.gdshader"); l.set_shader_parameter("width", w); lines.append(l); mats.append(m)
	for k: String in ["tiles", "stone", "hatch", "crackle"]: m.set_shader_parameter(k, load("res://m/%s.res" % k))
	m.set_shader_parameter("grid", grid); m.set_shader_parameter("paving", 1.0 if n == "slab" else 0.0); m.set_shader_parameter("squares", sqt); m.set_shader_parameter("cells", Vector2(nx, nz))
	for q: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		if "hull" in q.name: q.material_override = l; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		else: q.material_override = m
	return g
func _init() -> void: sq = Image.create(nx, nz, false, Image.FORMAT_RGBA8); sqt = ImageTexture.create_from_image(sq)
func _ready() -> void:
	if not bare: piece("board", 1.0, 3.0)
func block(k: int, c: int, r: int, yaw := 0.0) -> Node3D: var b := piece("block%d" % k, 0.0, 2.6); b.position = at(c, r); b.rotation_degrees.y = yaw; return b
func setp(k: String, v: Variant) -> void:
	for m in mats: m.set_shader_parameter(k, v)
func clear() -> void: sq.fill(Color(1, 1, 1, 0)); sqt.update(sq)
func mark(cs: Array, col: Color, a := 1.0) -> void:
	for p: Vector2i in cs:
		if p.x >= 0 and p.y >= 0 and p.x < nx and p.y < nz: sq.set_pixel(p.x, p.y, Color(col, a))
	sqt.update(sq)
const LOOK := {
	"white": {colour = 0.0, red = 0.0}, "paper": {colour = .8, red = 0.0}, "red": {colour = .8, red = 1.0},
	"night": {colour = .5, red = 0.0, paper = "22252e", ink_col = "c8d0dc", shadow_col = "50586c", side_col = "9098a8"},
	"sea": {colour = 1.0, red = 0.0, paper = "dcebe6", stain = "5fb3b0", shadow_col = "6a8aa8"},
	"gold": {colour = 1.0, red = 0.0, paper = "f3e6c4", stain = "e0a040", shadow_col = "a08a98"},
	"plum": {colour = 1.0, red = 1.0, paper = "e6dcea", stain = "a884c8", crack_col = "7a2a9a", shadow_col = "8878b0"}}
func look(n: String) -> void:
	var base := {paper = "edebe2", ink_col = "050405", stain = "d9c0a2", shadow_col = "9a9aa2", side_col = "ccc8c4", crack_col = "a8102a"}
	for k: String in base: setp(k, Color(LOOK[n].get(k, base[k])))
	setp("colour", LOOK[n].colour); setp("red", LOOK[n].red)
