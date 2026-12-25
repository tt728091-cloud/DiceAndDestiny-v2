extends RefCounted
## The angled view of the drawn grid. One square is one unit, the board's
## middle is the origin, x runs to the right and z towards the front. This is
## plain arithmetic on the battle screen's 1920 × 1080 design space, so picking
## and labels work the same with and without a 3D view. ink_camera.gd says
## where the camera stands: which place it looks at, from which side, how near
## and how steeply. The overview stands where the kit's own camera does (README:
## field of view 24, looking down 44 degrees, 21.8 units away) and is enlarged
## until the board fills the free part of the screen, from whatever side and
## angle it is seen.

const CAMERA := preload("res://presentation/battle/ink_grid/ink_camera.gd")
const KIT_LENS := 24.0
const DISTANCE := 21.8
## The board size the kit's camera was set up for, and its picture's height.
const BASE_GRID := Vector2(12, 9)
const BASE_HEIGHT := 670.0
## What the names under the front squares need between the board and whatever is
## below it. The dice panel stands higher than the hand, so a corner that comes
## to the middle of the screen may reach further down than one at the left.
const NAMES := 18.0
const DEEPER := 67.0
## How tall a standing figure is taken for when the picture is fitted.
const TALL := 2.0
## Whatever is nearer to the camera than this, or behind it, is drawn far
## below the screen.
const NEAREST := 0.5

var grid := Vector2i(12, 9)
## Radians the camera has walked round the board, and degrees it looks down.
var turn := 0.0
var angle := 44.0
## Where the camera's middle is on the screen, and the floor it looks at.
var middle := Vector2(972, 396)
var focus := CAMERA.HOME
var eye := Vector3.ZERO
var away := DISTANCE   # how far the camera is from the place it looks at
var right := Vector3.RIGHT
var up := Vector3.UP
var back := Vector3.BACK
## Along the floor towards the viewer.
var front := Vector3.BACK
var _focal := 1.0

func setup(size: Vector2i, free: Rect2, camera: CAMERA) -> void:
	grid = size; middle = free.get_center()
	var wide := tan(deg_to_rad(camera.lens * 0.5))
	var overview := DISTANCE * maxf(grid.x / BASE_GRID.x, grid.y / BASE_GRID.y) * tan(deg_to_rad(KIT_LENS * 0.5)) / wide
	_focal = BASE_HEIGHT * 0.5 / wide
	# The overview fills the free space. Closer up nothing has to fit any more, and the
	# picture goes back to the kit's own lens, with its depth.
	_stand(CAMERA.HOME, 0.0, overview, camera.far, camera.turn)
	var fit := _filling(free)
	_focal *= lerpf(fit.x, 1.0, camera.closeness())
	middle.y = lerpf(fit.y, middle.y, camera.closeness())
	_stand(camera.focus, camera.lift(), overview / camera.zoom, camera.angle(), camera.turn)

func _stand(at_floor: Vector3, lift: float, from: float, degrees: float, round_by: float) -> void:
	focus = at_floor; away = from; angle = degrees; turn = round_by
	var tilt := deg_to_rad(degrees)
	var side := Basis(Vector3.UP, round_by)
	right = side * Vector3.RIGHT; front = side * Vector3.BACK
	up = side * Vector3(0, cos(tilt), -sin(tilt)); back = side * Vector3(0, sin(tilt), cos(tilt))
	eye = focus + Vector3.UP * lift + back * away

## How the picture fills the free space: how much larger it may be until the
## heads of figures on the far squares, the board's sides or its near corners
## reach the end of it, and the height its middle then has on the screen.
func _filling(free: Rect2) -> Vector2:
	var above := 0.0
	var beside := 1.0
	var feet: Array[Vector2] = []   # how far down a corner reaches, and how far it may
	for corner in _floor_corners():
		above = maxf(above, middle.y - project(corner * ((corner.length() - 0.7) / corner.length()) + Vector3.UP * TALL).y)
		var foot := project(corner) - middle
		beside = maxf(beside, absf(foot.x))
		feet.append(Vector2(foot.y, free.size.y - NAMES + DEEPER * smoothstep(-0.6, -0.1, corner.dot(right) / corner.length())))
	var larger := free.size.x * 0.5 / beside
	for foot in feet: larger = minf(larger, foot.y / maxf(1.0, above + foot.x))
	# What is left over is shared out above and below.
	var spare := INF
	for foot in feet: spare = minf(spare, foot.y - (above + foot.x) * larger)
	return Vector2(larger, free.position.y + spare * 0.5 + above * larger)

func _floor_corners() -> Array[Vector3]:
	var a := Vector2(grid) * 0.5
	return [Vector3(-a.x, 0, -a.y), Vector3(a.x, 0, -a.y), Vector3(a.x, 0, a.y), Vector3(-a.x, 0, a.y)]

## A square's middle on the floor; fractions are places between squares.
func at(square: Vector2) -> Vector3:
	return Vector3(square.x - grid.x * 0.5 + 0.5, 0, square.y - grid.y * 0.5 + 0.5)

## Where a point of the scene is on the screen.
func project(point: Vector3) -> Vector2:
	var rel := point - eye
	return middle + Vector2(rel.dot(right), -rel.dot(up)) * _focal / maxf(NEAREST, -rel.dot(back))

## Pixels per unit at a point.
func scale_at(point: Vector3) -> float:
	return _focal / maxf(NEAREST, -(point - eye).dot(back))

## How near a floor point is to the viewer; the nearer, the larger.
func nearness(point: Vector3) -> float: return point.dot(front)

## How far something `tall` that stands on the floor at `stands` covers a point
## behind it: 0 not at all, 1 fully, and in between while it slides across.
func covered(point: Vector3, stands: Vector3, tall: float) -> float:
	var way := Vector2(point.x - eye.x, point.z - eye.z)
	var far := way.length()
	way /= far
	var to := Vector2(stands.x - eye.x, stands.z - eye.z)
	var along := to.dot(way)
	var beside := absf(to.cross(way))
	# How high above the floor the camera looks over that place towards the point.
	var over := lerpf(eye.y, point.y, along / far)
	return smoothstep(0.85, 0.6, beside) * smoothstep(tall + 0.1, tall - 0.2, over) * smoothstep(0.2, 0.6, far - along)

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

## Everything the 3D view may draw: the board, its cliff and the air above it,
## with room for figures `grown` times as large as usual and for the walls of a
## hall that reach `wide` beyond the board and stand `tall`.
func scene_rect(grown := 1.0, wide := 0.0, tall := 0.0) -> Rect2:
	var a := Vector2(grid) * 0.5 + (Vector2(1.2, 1.0) * grown).max(Vector2.ONE * wide)
	var points := PackedVector2Array()
	for corner in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		points.append(project(Vector3(a.x * corner.x, maxf(2.8 * grown, tall), a.y * corner.y)))
		points.append(project(Vector3(a.x * corner.x, -1.4, a.y * corner.y)))
	return bounds(points)

## Points the camera so that `rect` of the screen is exactly its picture.
func aim(camera: Camera3D, rect: Rect2) -> void:
	camera.transform = Transform3D(Basis(right, up, back), eye)
	var shift := (rect.get_center() - middle) / _focal * NEAREST
	camera.set_frustum(rect.size.y / _focal * NEAREST, Vector2(shift.x, -shift.y), NEAREST, eye.length() + 40.0)
