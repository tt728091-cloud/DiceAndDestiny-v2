class_name World extends Node3D
## The drawn board with both monsters and three pilgrims. Nothing here is simulated: a moment in time can be shown at once.
var bd: Board; var reg: Drawn; var apo: Drawn; var h: Array[Drawn] = []; var slab: Node3D; var blocks: Array = []
const BLUE := Color("4f9be8"); const RED := Color("f04a48")
func who(n: String, c: Vector2, yaw: float, s: float, paint: String) -> Drawn: var d := Drawn.new(n, 2048); add_child(d); d.position = bd.at(0, 0) + Vector3(c.x, 0, c.y); d.rotation_degrees.y = yaw; d.scale = Vector3.ONE * s; d.paint(paint); d.play("idle"); return d
func _ready() -> void:
	bd = Board.new(); add_child(bd); blocks = [bd.block(0, 1, 0, 8), bd.block(1, 5, 0, -14), bd.block(2, 10, 3, 20), bd.block(3, 4, 7, 4)]; bd.look("white")
	slab = bd.piece("slab", 0.0, 2.6); slab.scale = Vector3(1.05, .6, 1.05); slab.position = bd.at(8, 5) + Vector3(-.25, 0, 0)
	apo = who("apology", Vector2(8.1, 5), -90, 1.75, "white"); apo.position.y = slab_y(); reg = who("regent", Vector2(8, 1), -70, 1.35, "white")
	h = [who("pilgrim", Vector2(2, 4), 80, .84, "white"), who("pilgrim", Vector2(3, 2), 70, .84, "white"), who("pilgrim", Vector2(2, 6), 85, .84, "white")]
func slab_y() -> float: return .105
func all() -> Array: return [apo, reg] + h
func at(c: float, r: float) -> Vector3: return bd.at(0, 0) + Vector3(c, 0, r)
