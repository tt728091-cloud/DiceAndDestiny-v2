extends "res://film.gd"
## the colour film: the drawing, the paint going on, all the way round, moves, close-ups, colour on and off
const END2 := 44.0
const TURN := [[6.4, 0, 2.5, 9, 0, .9565, 0], [9.4, 60, 7, 8.2, 0, .95, 0], [12.4, 150, 9, 8.2, 0, .95, 0], [15.8, 262, 8, 8.2, 0, .95, 0], [19.0, 346, 6, 8.0, 0, .95, 0]]
const ACT := [[19.0, -14, 6, 8.0, 0, .95, 0], [21.0, -28, 8, 7.4, 0, .98, .1], [23.4, -20, 8, 7.4, 0, .95, 0], [26.0, 12, 7, 7.4, 0, .90, 0], [28.4, 24, 10, 7.6, 0, .90, 0]]
const N1 := [[28.4, 10, 6, 3.4, .02, .86, .35], [31.2, -6, 8, 3.1, .02, .82, .35]]
const N2 := [[31.2, -4, 18, 3.7, -.28, .30, .4], [34.0, -30, 14, 3.4, -.30, .34, .4]]
const N3 := [[34.0, 34, 9, 3.4, .42, .32, .05], [36.6, 12, 7, 3.2, .42, .36, .05]]
func state(t: float, w: Vector2) -> void:
	var c: Array = FRONT; var a := "idle"; var x := fposmod(maxf(t - 6.4, 0.0), 5.0); var cut := -1.0; var bg := 1.0; var pw := w.y * .8; var x0 := (w.x - pw) * .5
	if t >= 6.4 and t < 36.6: c = path(TURN if t < 19.0 else ACT if t < 28.4 else N1 if t < 31.2 else N2 if t < 34.0 else N3, t); bg = 1.0 - smoothstep(6.4, 7.6, t)
	if t >= 19.0 and t < 23.4: a = "reach"; x = t - 19.0
	elif t >= 23.4 and t < 28.4: a = "bow"; x = t - 23.4
	elif t >= 28.4 and t < 36.6: x = fposmod(t - 28.4, 5.0)
	elif t >= 36.6: x = fposmod(t - 36.6, 5.0)
	if t < 6.0: cut = (x0 + pw * smoothstep(1.8, 5.8, t)) / w.x
	elif t >= 37.4: var s := smoothstep(37.4, 39.4, t) - smoothstep(39.9, 41.9, t); cut = (x0 + pw * (1.0 - .93 * s)) / w.x
	d.colour(1.0); d.setp("cut", cut); d.setp("wind", smoothstep(5.4, 7.0, t)); d.seek(a, x, maxf(t - 5.4, 0.0))
	if t < 6.4: d.skel.reset_bone_poses()
	view(c); lay(back, w); back.modulate.a = bg; clip.visible = false
	var ln := (t > 1.8 and t < 5.8) or (t > 37.4 and t < 41.9); edge.visible = ln; edge.position = Vector2(cut * w.x - 1, 0); edge.size = Vector2(3, w.y)
