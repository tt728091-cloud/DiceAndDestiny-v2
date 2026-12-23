extends RefCounted
## The angled view of the drawn grid (kit README: field of view 24, looking
## down 44 degrees, 21.8 units away). One square is one unit, the board's
## middle is the origin, x runs to the right and z towards the viewer. This is
## plain arithmetic on the battle screen's 1920 × 1080 design space, so picking
## and labels work the same with and without a 3D view. Dragging shifts the
## finished picture and zooming scales it, like a lens shift: the perspective
## never changes.

const FOV := 24.0
const TILT := 44.0
const DISTANCE := 21.8
const LOOK_AT := Vector3(0, 0, 0.22)
## The board size the kit's camera was set up for, and its picture's height.
const BASE_GRID := Vector2(12, 9)
const BASE_HEIGHT := 670.0

var grid := Vector2i(12, 9)
var zoom := 1.0
## Where the picture's middle is on the screen (free area's middle plus pan).
var middle := Vector2(972, 396)
var eye := Vector3.ZERO
var right := Vector3.RIGHT
var up := Vector3.UP
var back := Vector3.BACK
var _focal := 1.0

func setup(size: Vector2i, at: Vector2, scale: float) -> void:
	grid = size; middle = at; zoom = scale
	var tilt := deg_to_rad(TILT)
	up = Vector3(0, cos(tilt), -sin(tilt)); back = Vector3(0, sin(tilt), cos(tilt))
	eye = LOOK_AT + back * DISTANCE * maxf(grid.x / BASE_GRID.x, grid.y / BASE_GRID.y)
	_focal = BASE_HEIGHT * 0.5 / tan(deg_to_rad(FOV * 0.5)) * zoom

## A square's middle on the floor; fractions are places between squares.
func at(square: Vector2) -> Vector3:
	return Vector3(square.x - grid.x * 0.5 + 0.5, 0, square.y - grid.y * 0.5 + 0.5)

## Where a point of the scene is on the screen.
func project(point: Vector3) -> Vector2:
	var rel := point - eye
	return middle + Vector2(rel.x, -rel.dot(up)) * _focal / maxf(0.01, -rel.dot(back))

## Pixels per unit at a point.
func scale_at(point: Vector3) -> float:
	return _focal / maxf(0.01, -(point - eye).dot(back))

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

## A square's four corners on the screen, clockwise from the back left.
func corners(square: Vector2) -> PackedVector2Array:
	var m := at(square)
	return PackedVector2Array([project(m + Vector3(-0.5, 0, -0.5)), project(m + Vector3(0.5, 0, -0.5)), project(m + Vector3(0.5, 0, 0.5)), project(m + Vector3(-0.5, 0, 0.5))])

static func bounds(points: PackedVector2Array) -> Rect2:
	var out := Rect2(points[0], Vector2.ZERO)
	for point in points: out = out.expand(point)
	return out

## The board's floor on the screen.
func floor_rect() -> Rect2:
	var a := Vector2(grid) * 0.5
	return bounds(PackedVector2Array([project(Vector3(-a.x, 0, -a.y)), project(Vector3(a.x, 0, -a.y)), project(Vector3(a.x, 0, a.y)), project(Vector3(-a.x, 0, a.y))]))

## Everything the 3D view may draw: the board, its cliff and the air above it.
func scene_rect() -> Rect2:
	var a := Vector2(grid) * 0.5 + Vector2(1.2, 1.0)
	var points := PackedVector2Array()
	for corner in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		points.append(project(Vector3(a.x * corner.x, 2.8 if corner.y < 0 else 0.0, a.y * corner.y)))
		points.append(project(Vector3(a.x * corner.x, -1.4, a.y * corner.y)))
	return bounds(points)

## Points the camera so that `rect` of the screen is exactly its picture.
func aim(camera: Camera3D, rect: Rect2) -> void:
	const NEAR := 1.0
	camera.transform = Transform3D(Basis(right, up, back), eye)
	var shift := (rect.get_center() - middle) / _focal * NEAR
	camera.set_frustum(rect.size.y / _focal * NEAR, Vector2(shift.x, -shift.y), NEAR, eye.length() + 40.0)
