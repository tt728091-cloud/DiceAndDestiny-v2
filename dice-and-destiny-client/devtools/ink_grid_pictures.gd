extends SceneTree
## Pictures of the Tactics Sandbox's drawn grid in the real battle screen, for
## comparing it with the kit's own pictures (docs/ui-mockups/
## art-angles-2026-12-21/grid-kit-2026-12-23). It opens a window, never touches
## the mouse, plays made-up rounds on a hand-moved clock and quits:
##
##   ./scripts/godot.sh --resolution 1920x1080 --script res://devtools/ink_grid_pictures.gd -- \
##     out=/abs/folder arena=pillar_hall enemies=tactics_brine_mask,tactics_bell_diver what=idle,plan col=0,1
##
## camera=<degrees> walks the camera round the board (what=turned:<degrees>,… for several);
## far=, near= and lens= set its angles and lens, square=4x4 what it looks at, panel=camera opens its sliders.
## sizes=bell-diver:80,blade-warden:120 resizes creatures (per cent of the game's own), panel=sizes opens their sliders.
## screen=5120x1440 plays on a pretend screen of that size, larger than the real one if need be; the
## picture is then the whole screen, with its black bars.
## what=speed prints frames per second and picture memory instead of a picture.
## what: idle, plan, aim (only the marks), turn:<degrees>,…, look=flat, zoom=2.4 at=1290x380, or play:<round>:<t,t,…>
## with a round below and seconds from the start of movement.

const BATTLE_SCREEN := preload("res://app/screens/battle/battle_screen.tscn")
const ME := "blade"
var args := {}
var screen
var host: Viewport
var glass := Vector2i.ZERO   # the pretend screen

func _initialize() -> void: call_deferred("_run")

func _run() -> void:
	for text in OS.get_cmdline_user_args():
		var pair := text.split("=", true, 1); args[pair[0]] = pair[1] if pair.size() > 1 else "1"
	DirAccess.make_dir_recursive_absolute(str(args.get("out", "/tmp")))
	var gateway := TacticsGateway.new(root.get_node("LearnedBattleRuntime"))
	var view := gateway.start("tactics-ink-pictures", {"hero": args.get("hero", "starter_movement"), "enemies": Array(str(args.get("enemies", "tactics_brine_mask,tactics_bell_diver,tactics_ribbon_eel")).split(",")), "arena": args.get("arena", "pillar_hall"), "seed": int(args.get("seed", 77))})
	if str(args.get("what", "idle")).contains("plan"):
		for action in view.legal_actions:
			if action.type == "planning_pass": view = gateway.submit(action); break
	screen = BATTLE_SCREEN.instantiate()
	screen.initial_result = view; screen.viewer_actor_id = ME; screen.gateway = gateway; screen.active_store = TacticsGateway.active_store(); screen.tactics_mode = true
	host = root
	if args.has("screen"):
		# The game's own area on such a screen: 16:9, as large as fits, enlarged as a window enlarges it.
		glass = Vector2i(int(str(args.screen).get_slice("x", 0)), int(str(args.screen).get_slice("x", 1)))
		var design := Vector2(ProjectSettings.get_setting("display/window/size/viewport_width"), ProjectSettings.get_setting("display/window/size/viewport_height"))
		host = SubViewport.new(); host.size = Vector2i((design * minf(glass.x / design.x, glass.y / design.y)).round())
		host.size_2d_override = Vector2i(design); host.size_2d_override_stretch = true
		host.render_target_update_mode = SubViewport.UPDATE_ALWAYS; root.add_child(host)
	host.add_child(screen)
	if args.has("zoom"):
		var at := str(args.get("at", "972x396")).split("x")
		screen._tactics.board.zoom_at(Vector2(float(at[0]), float(at[1])), float(args.zoom))
	if args.has("camera"): screen._tactics.board.turn_to(deg_to_rad(float(args.camera)))
	for key in ["far", "near", "lens"]:
		if args.has(key): screen._tactics.camera.set(key, float(args[key]))
	if args.has("square"): screen._tactics.camera.focus = screen._tactics.board._eyes.at(Vector2(float(args.square.get_slice("x", 0)), float(args.square.get_slice("x", 1))))
	if args.has("sizes"):
		var kinds: Dictionary = screen._tactics._stage.kinds()
		for entry in str(args.sizes).split(","): screen._tactics._stage.resize(entry.get_slice(":", 0), kinds[entry.get_slice(":", 0)].own * float(entry.get_slice(":", 1)) / 100.0)
	if args.has("panel"): screen._tactics.show_panel(screen._root, str(args.panel))
	if screen._tactics.ink_look(): screen._tactics.board.layout()
	if args.has("look"): screen._tactics.drawn = args.look != "flat"; screen._render(true)
	await _frames(30)
	for col in str(args.get("col", "1")).split(","):
		screen._tactics.set_coloured(col == "1")
		if is_instance_valid(screen._tactics._stage): screen._tactics._stage.set_colour(col == "1", true)
		for what in str(args.get("what", "idle")).split(";"): await _picture(what, "colour" if col == "1" else "ink")
	quit()

func _frames(n: int) -> void:
	for i in n: await process_frame

func _save(name: String) -> void:
	# A covered window is not drawn by itself: draw it now.
	RenderingServer.force_draw(); await process_frame; RenderingServer.force_draw()
	var image := host.get_texture().get_image()
	if host != root and image.get_size() != glass:
		var whole := Image.create(glass.x, glass.y, false, image.get_format())
		whole.fill(Color.BLACK); whole.blit_rect(image, Rect2i(Vector2i.ZERO, image.get_size()), (glass - image.get_size()) / 2); image = whole
	if args.has("crop"):
		var c := str(args.crop).split("x"); image = image.get_region(Rect2i(int(c[0]), int(c[1]), int(c[2]), int(c[3])))
	image.save_png("%s/%s.png" % [args.get("out", "/tmp"), name]); print("saved ", name)

func _picture(what: String, look: String) -> void:
	var name := "%s-%s-%s" % [args.get("name", args.get("arena", "pillar_hall")), what.replace(":", "-").replace(",", "_"), look]
	if what == "speed": await _speed(look); return
	if what == "cost": await _cost(name); return
	if what == "plan":
		var plan: Dictionary = screen._tactics.plan_with({"kind": "move_to", "square": {"x": int(args.get("x", 4)), "y": int(args.get("y", 4))}})
		if not plan.is_empty(): screen._send(JSON.stringify(plan))
		await _frames(40)
	elif what == "aim":
		for y in 5:
			for x in 6: screen._tactics.board.highlights[Vector2i(2 + x, 2 + y)] = Color("ffd75e")
		screen._tactics.board.areas = [{"squares": [Vector2i(8, 3), Vector2i(9, 3), Vector2i(8, 4), Vector2i(9, 4)], "color": Color(0.9, 0.35, 0.15, 0.34)}]
		await _frames(10)
	elif what.begins_with("play:"):
		var parts := what.split(":")
		await _play(str(parts[1]), Array(parts[2].split(",")).map(func(v): return float(v)), name)
		return
	elif what.begins_with("turned:"):
		for degrees in what.get_slice(":", 1).split(","):
			screen._tactics.board.turn_to(deg_to_rad(float(degrees)))
			await _frames(40); await _save("%s-%s" % [name.get_slice("-turned", 0) + "-" + look, degrees])
		return
	elif what.begins_with("turn:"):
		# turn:<degrees>,… turns everybody on the spot, to look at every side.
		for degrees in what.get_slice(":", 1).split(","):
			screen._tactics._stage.set_process(false)
			for actor in screen._tactics._stage.actors.values():
				if not actor.model.is_empty(): actor.body.rotation.y = actor.body.yaw_to(Vector3.BACK) + deg_to_rad(float(degrees))
			await _frames(3); await _save("%s-%s" % [name, degrees])
		screen._tactics._stage.set_process(true)
		return
	await _save(name)

## A made-up round: {attacks, hits, paths, running}, built from short lines.
func _round(id: String) -> Dictionary:
	var tactics = screen._tactics
	var start := {}
	for actor in tactics.tv().creatures: start[actor] = tactics.tv().creatures[actor].position
	var health := {}
	for actor in start: health[actor] = int(screen._view.actor(actor).current_health)
	var movement := {"round": 1, "start": start.duplicate(true), "paths": {}, "attacks": [], "hits": [], "running": [], "health_before": health}
	var walk := func(actor: String, squares: Array) -> void:
		var path := [{"t": {"num": 0, "den": 1}, "square": start[actor]}]
		for i in squares.size(): path.append({"t": {"num": i + 1, "den": squares.size()}, "square": {"x": squares[i][0], "y": squares[i][1]}})
		movement.paths[actor] = path
	var put := func(actor: String, x: int, y: int) -> void: movement.start[actor] = {"x": x, "y": y}; start[actor] = {"x": x, "y": y}
	var strike := func(from: String, ability: String, to: String, base: int, final: int, defense := "", lethal := false, extra := {}) -> void:
		var attack := {"attacker": from, "ability_id": ability, "delivery": "direct", "target": to, "resolved": true, "outcome": "hit", "hits": [to]}
		attack.merge(extra, true); movement.attacks.append(attack)
		if attack.outcome == "hit": movement.hits.append({"source_id": from + ability + to, "attacker": from, "ability_id": ability, "target": to, "base": base, "final": final, "defense": defense, "lethal": lethal})
	var area := func(x: int, y: int) -> Dictionary:
		var squares := []
		for j in 3:
			for i in 3: squares.append({"x": x - 1 + i, "y": y - 1 + j})
		return {"delivery": "area", "square": {"x": x, "y": y}, "area": squares}
	match id:
		"melee":
			put.call(ME, 5, 4); put.call("enemy-1", 6, 4); strike.call(ME, "adventurer_strike", "enemy-1", 6, 4, "salt_veil"); strike.call("enemy-1", "brine_slap", ME, 3, 3)
		"beam":
			put.call(ME, 3, 4); put.call("enemy-1", 7, 4); strike.call("enemy-1", "brine_lash", ME, 6, 2, "adventurer_guard"); walk.call(ME, [[3, 5], [4, 6]]); movement.running = [ME]
		"missile": put.call("enemy-1", 6, 2); strike.call(ME, "magic_missile", "enemy-1", 5, 5)
		"fireball":
			put.call("enemy-1", 8, 4); put.call("enemy-2", 8, 5); walk.call("enemy-1", [[7, 4]]); strike.call(ME, "fireball", "enemy-1", 7, 7, "", false, area.call(7, 4))
		"charge":
			put.call(ME, 2, 4); put.call("enemy-1", 6, 4); walk.call(ME, [[3, 4], [4, 4], [5, 4]]); strike.call(ME, "charge", "enemy-1", 7, 7, "", true, {"delivery": "charge", "contact_at": {"num": 1, "den": 1}})
		"toll":
			put.call(ME, 5, 4); put.call("enemy-2", 6, 4); strike.call("enemy-2", "sunken_toll", ME, 6, 2, "adventurer_guard")
		"snare":
			put.call(ME, 5, 4); put.call("enemy-3", 6, 5); strike.call("enemy-3", "coiling_snare", ME, 4, 4, "", true); walk.call("enemy-3", [[7, 5], [8, 6]])
		"tide":
			put.call(ME, 5, 4); put.call("enemy-1", 8, 4); strike.call("enemy-1", "tide_crown", ME, 6, 6, "", false, area.call(5, 4))
		"crown":
			put.call(ME, 5, 4); put.call("enemy-1", 6, 4); strike.call("enemy-1", "crown_strike", ME, 4, 4); strike.call(ME, "adventurer_strike", "enemy-1", 6, 4)
		"fall": put.call(ME, 5, 4); put.call("enemy-1", 6, 4); strike.call(ME, "adventurer_strike", "enemy-1", 6, 6, "", true)
		"walk":
			walk.call(ME, [[2, 4], [3, 4], [4, 4], [5, 4]]); movement.running = [ME]
			for actor in start:
				if actor != ME: walk.call(actor, [[start[actor].x - 1, start[actor].y], [start[actor].x - 2, start[actor].y]])
	return movement

## Plays a round on a hand-moved clock and keeps the asked moments.
func _play(id: String, times: Array, name: String) -> void:
	var tactics = screen._tactics
	tactics.speed = 0.0
	tactics.start_playback(_round(id))
	await _frames(2)
	for time in times:
		while tactics.playback.clock - tactics.playback.lead < time - 0.0001:
			tactics.playback.clock += minf(1.0 / 30.0, time - (tactics.playback.clock - tactics.playback.lead)); await process_frame
		await process_frame
		await _save("%s-%.2f" % [name, time])
	tactics.speed = 1.0

## Frames per second without the screen's own limit, standing still, while the
## board is turned and in a busy round, and the picture memory in use.
func _speed(look: String) -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); Engine.max_fps = 0
	await create_timer(1.5).timeout
	for doing in ["standing", "turning", "busy round"]:
		if doing == "busy round": screen._tactics.start_playback(_round("fireball"))
		if doing == "turning" and not screen._tactics.ink_look(): continue
		screen._tactics.camera.hand = 2 if doing == "turning" else 0
		await _frames(5)
		var frames := 0; var worst := 0; var since := Time.get_ticks_usec(); var last := since
		while Time.get_ticks_usec() - since < 5000000:
			if doing == "turning": screen._tactics.board.turn_to((Time.get_ticks_usec() - since) / 5000000.0 * TAU)
			await process_frame
			var now := Time.get_ticks_usec(); worst = maxi(worst, now - last); last = now; frames += 1
		print("SPEED %s %s, window %s: %.0f frames per second, slowest frame %.1f ms, video memory %.0f MB (pictures %.0f MB, meshes and the rest %.0f MB), %d draw calls, screen %.0f Hz" % [
			args.get("look", "drawn " + look), doing, DisplayServer.window_get_size(), frames / 5.0, worst / 1000.0,
			Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0, Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, Performance.get_monitor(Performance.RENDER_BUFFER_MEM_USED) / 1048576.0,
			Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), DisplayServer.screen_get_refresh_rate()])
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED)

## What the 3D view costs at each quality: its own share of a frame and the
## video memory, with a picture of each.
func _cost(name: String) -> void:
	var view: SubViewport = screen._tactics._stage.view
	RenderingServer.viewport_set_measure_render_time(view.get_viewport_rid(), true)
	var own := view.scaling_3d_scale
	for quality in [[own, view.msaa_3d], [1.0, Viewport.MSAA_2X], [1.0, Viewport.MSAA_4X], [1.5, Viewport.MSAA_2X], [1.5, Viewport.MSAA_4X]]:
		view.scaling_3d_scale = quality[0]; view.msaa_3d = quality[1]
		await _frames(60)
		var drawing := 0.0; var working := 0.0
		for i in 120:
			await process_frame
			drawing += RenderingServer.viewport_get_measured_render_time_gpu(view.get_viewport_rid()); working += RenderingServer.viewport_get_measured_render_time_cpu(view.get_viewport_rid())
		print("COST %.1fx, msaa %d, %s dots: graphics card %.2f ms, processor %.2f ms, video memory %.0f MB" % [quality[0], 2 << (quality[1] - 1), view.size, drawing / 120, working / 120, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0])
		await _save("%s-%.1fx-msaa%d" % [name, quality[0], 2 << (quality[1] - 1)])
