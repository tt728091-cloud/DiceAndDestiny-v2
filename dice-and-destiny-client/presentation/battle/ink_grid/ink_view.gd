extends RefCounted
## The angled view of the drawn grid (kit README: field of view 24, looking
## down 44 degrees, 21.8 units away). One square is one unit, the board's
## middle is the origin, x runs to the right and z towards the viewer. This is
## plain arithmetic on the battle screen's 1920 × 1080 design space, so picking
## and labels work the same with and without a 3D view. Dragging shifts the
## finished picture and zooming scales it, like a lens shift: the perspective
## never changes. Turning walks the camera round the board; a side that needs
## more room than the front is shown a little smaller.

const FOV := 24.0
const TILT := 44.0
const DISTANCE := 21.8
const LOOK_AT := Vector3(0, 0, 0.22)
## The board size the kit's camera was set up for, and its picture's height.
const BASE_GRID := Vector2(12, 9)
const BASE_HEIGHT := 670.0
## How far the scene may reach above and below its middle once it is turned,
## at zoom 1; the front always keeps its own size.
const ROOM := Vector2(350, 385)
## How tall a standing figure is taken for when the picture is fitted.
const TALL := 2.0

var grid := Vector2i(12, 9)
var zoom := 1.0
## How far the camera has walked round the board, in radians: 0 is the front,
## a quarter turn (PI / 2) looks from the board's right side.
var turn := 0.0
## Where the picture's middle is on the screen (free area's middle plus pan).
var middle := Vector2(972, 396)
var eye := Vector3.ZERO
var right := Vector3.RIGHT
var up := Vector3.UP
var back := Vector3.BACK
## Along the floor towards the viewer.
var front := Vector3.BACK
var _focal := 1.0

func setup(size: Vector2i, place: Vector2, scale: float, angle := 0.0) -> void:
	grid = size; middle = place; zoom = scale; turn = angle
	_focal = BASE_HEIGHT * 0.5 / tan(deg_to_rad(FOV * 0.5))
	_stand(0.0)
	var usual := _reach()
	if turn != 0.0:
		_stand(turn)
		var now := _reach()
		_focal *= minf(1.0, minf(maxf(ROOM.x, usual.x) / now.x, maxf(ROOM.y, usual.y) / now.y))
	_focal *= zoom

func _stand(angle: float) -> void:
	var tilt := deg_to_rad(TILT)
	var round_ := Basis(Vector3.UP, angle)
	right = round_ * Vector3.RIGHT; front = round_ * Vector3.BACK
	up = round_ * Vector3(0, cos(tilt), -sin(tilt)); back = round_ * Vector3(0, sin(tilt), cos(tilt))
	eye = round_ * LOOK_AT + back * DISTANCE * maxf(grid.x / BASE_GRID.x, grid.y / BASE_GRID.y)

## How far the scene reaches above and below its middle: from the heads of
## figures on the far squares to the edge under the near corner.
func _reach() -> Vector2:
	var out := Vector2.ZERO
	for corner in _floor_corners():
		out.x = maxf(out.x, middle.y - project(corner * ((corner.length() - 0.7) / corner.length()) + Vector3.UP * TALL).y)
		out.y = maxf(out.y, project(corner + Vector3.DOWN).y - middle.y)
	return out

func _floor_corners() -> Array[Vector3]:
	var a := Vector2(grid) * 0.5
	return [Vector3(-a.x, 0, -a.y), Vector3(a.x, 0, -a.y), Vector3(a.x, 0, a.y), Vector3(-a.x, 0, a.y)]

## A square's middle on the floor; fractions are places between squares.
func at(square: Vector2) -> Vector3:
	return Vector3(square.x - grid.x * 0.5 + 0.5, 0, square.y - grid.y * 0.5 + 0.5)

## Where a point of the scene is on the screen.
func project(point: Vector3) -> Vector2:
	var rel := point - eye
	return middle + Vector2(rel.dot(right), -rel.dot(up)) * _focal / maxf(0.01, -rel.dot(back))

## Pixels per unit at a point.
func scale_at(point: Vector3) -> float:
	return _focal / maxf(0.01, -(point - eye).dot(back))

## How near a floor point is to the viewer; the nearer, the larger.
func nearness(point: Vector3) -> float: return point.dot(front)

## The floor point under a place on the screen.
func floor_at(point: Vector2) -> Vector3:
	var local := (point - middle) / _focal
	var ray := right * local.x - up * local.y - back
	return eye + ray * (eye.y / -ray.y) if ray.y < -0.0001 else Vector3.INF

## The square under a place on the screen; (-1, -1) beside the board.
func square_at(point: Vector2) -> Vector2i:
	var hit := floor_at(point)
	if not hit.is_finite(): return Vector2i(-1, -1)
	var square := Vector2i(floori(hit.x + grid.x * 0.5), floori(hit.z + grid.y * 0.5))
	return square if square.x >= 0 and square.y >= 0 and square.x < grid.x and square.y < grid.y else Vector2i(-1, -1)

## The middle of a square's near edge on the screen, where its label hangs.
func foot(square: Vector2) -> Vector2: return project(at(square) + front * 0.5)

## A square's four corners on the screen, clockwise from the back left (seen
## from the front).
func corners(square: Vector2) -> PackedVector2Array:
	var m := at(square)
	return PackedVector2Array([project(m + Vector3(-0.5, 0, -0.5)), project(m + Vector3(0.5, 0, -0.5)), project(m + Vector3(0.5, 0, 0.5)), project(m + Vector3(-0.5, 0, 0.5))])

static func bounds(points: PackedVector2Array) -> Rect2:
	var out := Rect2(points[0], Vector2.ZERO)
	for point in points: out = out.expand(point)
	return out

## The board's floor on the screen.
func floor_rect() -> Rect2:
	return bounds(PackedVector2Array(_floor_corners().map(project)))

## Everything the 3D view may draw: the board, its cliff and the air above it.
func scene_rect() -> Rect2:
	var a := Vector2(grid) * 0.5 + Vector2(1.2, 1.0)
	var points := PackedVector2Array()
	for corner in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		points.append(project(Vector3(a.x * corner.x, 2.8, a.y * corner.y)))
		points.append(project(Vector3(a.x * corner.x, -1.4, a.y * corner.y)))
	return bounds(points)

## Points the camera so that `rect` of the screen is exactly its picture.
func aim(camera: Camera3D, rect: Rect2) -> void:
	const NEAR := 1.0
	camera.transform = Transform3D(Basis(right, up, back), eye)
	var shift := (rect.get_center() - middle) / _focal * NEAR
	camera.set_frustum(rect.size.y / _focal * NEAR, Vector2(shift.x, -shift.y), NEAR, eye.length() + 40.0)
