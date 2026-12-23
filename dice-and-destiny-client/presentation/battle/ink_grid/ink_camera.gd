extends RefCounted
## Where the drawn grid is seen from. The battle screen keeps it for the whole
## battle; ink_view.gd turns it into arithmetic. Zooming in walks the camera
## closer and lower, from the overview's angle down to one just above and
## behind the fighters. The two angles and the lens can be changed while
## playing (battle_tactics.gd saves them); START holds the game's own values.

const ZOOM_OUT := 0.6
const ZOOM_IN := 3.0
## Degrees the camera looks down, zoomed out and at the closest zoom, and how
## wide its lens is: narrow is flat like a drawing, wide is deep.
const START := {"far": 30.0, "near": 18.0, "lens": 24.0}
const ANGLES := Vector2(10, 80)
const LENSES := Vector2(12, 45)
const HOME := Vector3(0, 0, 0.22)
## How high above the floor the closest zoom looks: at a fighter's chest, so
## that its head stays on the screen.
const CHEST := 0.75

## The place on the floor the camera stands before and turns about.
var focus := HOME
var zoom := 1.0
## How far the camera has walked round the board, in radians: 0 is the front,
## a quarter turn (PI / 2) looks from the board's right side.
var turn := 0.0
var far: float = START.far
var near: float = START.near
var lens: float = START.lens

## A drag with the right button: turning (sideways) or tilting (up and down).
enum Hand { NONE, PRESSED, TURNING, TILTING }
var hand := Hand.NONE
var from := Vector2.ZERO
var goal := INF   # where a turn by key ends

func moving() -> bool: return hand > Hand.PRESSED or is_finite(goal)

## 0 for the overview, 1 at the closest zoom. Most of the way down is walked
## first, so that a little zoom already looks along the board.
func closeness(at := zoom) -> float:
	var step := clampf(log(at) / log(ZOOM_IN), 0.0, 1.0)
	return step * (2.0 - step)

func angle(at := zoom) -> float: return lerpf(far, near, closeness(at))

func lift() -> float: return CHEST * closeness()

## Sets the angle at this zoom: what is set zoomed in counts for zoomed in,
## what is set zoomed out for zoomed out, and in between for both.
func set_angle(degrees: float) -> void:
	degrees = clampf(degrees, ANGLES.x, ANGLES.y)
	var share := closeness()
	for i in 2:
		var step := (degrees - angle()) / ((1.0 - share) * (1.0 - share) + share * share)
		far = clampf(far + step * (1.0 - share), ANGLES.x, ANGLES.y)
		near = clampf(near + step * share, ANGLES.x, ANGLES.y)

func numbers() -> Dictionary: return {"far": far, "near": near, "lens": lens}

## What is saved of the player's own numbers, and back. With them goes the
## start value they were chosen against: when the game's own overview changes,
## it is shown once instead of an angle that was set for the one before.
func saved() -> Dictionary: return numbers().merged({"start": START.far})

func restore(values: Dictionary) -> void:
	use(values)
	if not is_equal_approx(float(values.get("start", 0.0)), START.far): far = START.far

func use(values: Dictionary) -> void:
	far = clampf(float(values.get("far", START.far)), ANGLES.x, ANGLES.y)
	near = clampf(float(values.get("near", START.near)), ANGLES.x, ANGLES.y)
	lens = clampf(float(values.get("lens", START.lens)), LENSES.x, LENSES.y)
