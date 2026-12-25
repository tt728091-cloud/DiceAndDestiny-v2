extends SceneTree
## Tactics Sandbox by pointer (real native authority, docs/game-design/
## tactics-sandbox-plan.md §11). The sandbox plays on the battle screen with the
## grid in the battlefield's place: the menu tab and setup; the battle's own
## HUD (dice, ability rail, hand, stats, enemy stats at the upper right,
## utilities); Sprint; every movement intention by clicking (a square, an enemy
## → Pursue or Flee, Hold); a card and energy committed, with each card's Move;
## lock in; the revealed paths during defense and the playback after the
## commit; targets chosen in range on the grid; running with only Evade on
## offer; dragging and zooming the grid; resuming a saved battle; a won and a
## lost battle's end; a defense card choosing between two attack badges; and
## tokens, enemy stats and popups inside the viewport for 1–4 enemies.
##
## Every part is played on both looks of the grid, the drawn 2.5D one (its
## geometry and picking work without a display) and the flat one, and the
## drawn grid has parts of its own: picking through the angled view, a body in
## front of a square, zoom and drag, turning the board with the right button
## and the keys and playing from every side, the camera's angle by zoom, by
## hand and by its sliders, the creatures' sizes, the colour switch, the switch to the flat grid,
## every model and stand-in, blows landing with their numbers, a sharp picture
## on every kind of screen, pillars turning to glass before whoever they hide,
## and the walls of a hall turning to glass while the camera stands behind them.
##
## Without arguments the parts run side by side, each in a process and a state
## folder of its own. One part alone:
##   ./scripts/godot.sh --headless --script res://tests/presentation/verify_tactics_sandbox.gd -- part=ink look=drawn

const BOOTSTRAP := preload("res://app/boot/battle_bootstrap.tscn")
const SETUP := preload("res://app/screens/tactics/tactics_setup.gd")
const BATTLE_SCREEN := preload("res://app/screens/battle/battle_screen.tscn")
const BATTLE_SCREEN_SCRIPT := preload("res://app/screens/battle/battle_screen.gd")
const TACTICS := preload("res://app/screens/battle/battle_tactics.gd")
const INK_ACTOR := preload("res://presentation/battle/ink_grid/ink_actor.gd")
const INK_ROUND := preload("res://presentation/battle/ink_grid/ink_round.gd")
const INK_SOUNDS := preload("res://presentation/battle/ink_grid/ink_sounds.gd")
const SOUND := preload("res://presentation/sound/sound.gd")
const INK_BATTLEFIELD := preload("res://presentation/battle/ink_grid/ink_battlefield.gd")
## The parts on both looks of the grid, and those only the drawn one has.
const PARTS := ["battle", "end", "area", "card", "limit", "small", "large"]
const INK_PARTS := ["ink", "ink_turn", "ink_angle", "ink_sides", "ink_small", "ink_large", "ink_screens", "ink_space", "ink_glass", "ink_walls", "ink_sizes", "ink_look", "ink_models", "ink_round", "ink_harm", "ink_sea", "ink_sound"]
const SEED := 11
const ME := "blade"
var failed := false
var runtime: Node

func _initialize() -> void: call_deferred("_run")

func _run() -> void:
	var args := {}
	for text in OS.get_cmdline_user_args(): args[text.get_slice("=", 0)] = text.get_slice("=", 1)
	if not args.has("part"): await _run_side_by_side(); return
	root.gui_embed_subwindows = true
	root.size = Vector2i(1280, 720)
	runtime = root.get_node("LearnedBattleRuntime")
	TACTICS.draw_without_display = args.get("look", "drawn") == "drawn"
	match str(args.part):
		"battle": await _battle_by_pointer()
		"end": await _win_and_lose()
		"area": await _area_aim()
		"card": await _card_picks_its_attack()
		"limit": await _hand_limit()
		"small": await _layout(Vector2i(1280, 720))
		"large": await _layout(Vector2i(1920, 1080))
		"ink": await _ink_picking()
		"ink_turn": await _ink_turn()
		"ink_angle": await _ink_angle()
		"ink_sides": await _ink_sides()
		"ink_small": await _ink_room(Vector2i(1280, 720))
		"ink_large": await _ink_room(Vector2i(1920, 1080))
		"ink_screens": await _ink_screens()
		"ink_space": await _ink_space()
		"ink_glass": await _ink_glass()
		"ink_walls": await _ink_walls()
		"ink_sizes": await _ink_sizes()
		"ink_look": await _ink_look()
		"ink_models": await _ink_models()
		"ink_round": await _ink_round()
		"ink_harm": await _ink_harm()
		"ink_sea": await _ink_sea()
		"ink_sound": await _ink_sound()
		_: _expect(false, "no part is called %s" % args.part)
	print("PART %s %s: %s" % [args.part, args.get("look", "drawn"), "FAILED" if failed else "PASSED"]); quit(1 if failed else 0)

func _battle_by_pointer() -> void:
	var screen = await _setup_by_pointer()
	if screen == null: return
	await _battle_hud(screen)
	await _sprint_and_intentions(screen)
	screen = _current_screen()
	await _attack_in_range(screen)
	screen = _current_screen()
	await _running_with_evade(screen)
	screen = _current_screen()
	await _drag_and_zoom(screen)
	screen = _current_screen()
	await _resume(screen)

## Every part in a process of its own, at most half the cores at a time. The
## launcher gives each its own saves; a part that never reports is a failure.
func _run_side_by_side() -> void:
	var waiting: Array = []
	for part in PARTS:
		for look in ["drawn", "flat"]: waiting.append([part, look])
	for part in INK_PARTS: waiting.append([part, "drawn"])
	var launcher := ProjectSettings.globalize_path("res://").path_join("../scripts/godot.sh").simplify_path()
	var most := clampi(OS.get_processor_count() / 2, 1, 8)
	var running: Array = []
	while not waiting.is_empty() or not running.is_empty():
		while running.size() < most and not waiting.is_empty():
			var job: Array = waiting.pop_front()
			var out := OS.get_user_data_dir().path_join("tactics-%s-%s-%d.txt" % [job[0], job[1], OS.get_process_id()])
			var line := "exec '%s' --headless --script res://tests/presentation/verify_tactics_sandbox.gd -- part=%s look=%s > '%s' 2>&1" % [launcher, job[0], job[1], out]
			running.append({"name": "%s (%s)" % job, "pid": OS.create_process("/bin/bash", ["-c", line]), "out": out, "since": Time.get_ticks_msec()})
		for job in running.duplicate():
			var late: bool = Time.get_ticks_msec() - job.since > 300000
			if late: OS.kill(job.pid)
			elif OS.is_process_running(job.pid): continue
			running.erase(job)
			var text := FileAccess.get_file_as_string(job.out)
			DirAccess.remove_absolute(job.out)
			var good := not late and "PASSED" in text and not "FAILED" in text and not "SCRIPT ERROR" in text
			if not good: failed = true
			print("--- %s: %s after %d s%s\n%s" % [job.name, "PASSED" if good else "FAILED", (Time.get_ticks_msec() - job.since) / 1000, " (stopped, too slow)" if late else "", text])
		await create_timer(0.1).timeout
	print("TACTICS SANDBOX: " + ("FAILED" if failed else "PASSED")); quit(1 if failed else 0)

# --- Helpers ------------------------------------------------------------------

func _expect(ok: bool, message: String) -> void:
	if not ok: failed = true; push_error(message)
	else: print("  ok: " + message)

func _frames(n: int = 4) -> void:
	for i in n: await process_frame

func _current_screen():
	for node in root.get_children():
		if node.get_script() == BATTLE_SCREEN_SCRIPT and node.tactics_mode and not node.is_queued_for_deletion(): return node
	return null

func _open(gateway: TacticsGateway, view: Dictionary):
	var screen = BATTLE_SCREEN.instantiate()
	screen.initial_result = view; screen.viewer_actor_id = ME; screen.gateway = gateway
	screen.active_store = TacticsGateway.active_store(); screen.tactics_mode = true
	root.add_child(screen)
	await _frames(10)
	return screen

func _find(node: Node, id: String) -> Control:
	for control in node.find_children("*", "Control", true, false):
		if control.get_meta("inspection_id", "") == id and not control.is_queued_for_deletion() and control.is_visible_in_tree(): return control
	return null

func _click_at(point: Vector2) -> void:
	var move := InputEventMouseMotion.new(); move.position = point; root.push_input(move, true); await process_frame
	for pressed in [true, false]:
		var event := InputEventMouseButton.new(); event.position = point; event.button_index = MOUSE_BUTTON_LEFT; event.pressed = pressed
		root.push_input(event, true); await process_frame
	await _frames(3)

func _click(control: Control) -> void:
	await _click_at(control.get_global_rect().get_center())

## Clicks a registered control once it is visible and enabled (the battle
## screen holds buttons through its review times); false if it never is.
func _press(node: Node, id: String, wait_ms: int = 6000) -> bool:
	var deadline := Time.get_ticks_msec() + wait_ms
	while Time.get_ticks_msec() < deadline:
		var control := _find(node, id)
		if control != null and not (control is BaseButton and control.disabled):
			await _click(control)
			return true
		await process_frame
	return false

func _square(screen, x: int, y: int) -> void:
	var mark := _find(screen, "battle.tactics.square.%d.%d" % [x, y])
	if mark != null: await _click(mark)

## Opens the hand as hovering does, then clicks the card itself.
func _click_hand(screen, id: String) -> void:
	var hand = screen._hand_dock
	hand.keep_visible = true; hand.reveal = 1; hand._layout()
	var index := -1
	for i in hand.cards.size():
		if hand.cards[i].instance_id == id: index = i
	if index < 0: return
	var point: Vector2 = hand.get_global_transform_with_canvas() * (hand.base_transforms[index] * Vector2(45, 40))
	await _click_at(point)

func _tv(screen) -> Dictionary: return screen._tactics.tv()

func _plan(screen) -> Dictionary:
	var plan = _tv(screen).get("plan")
	return plan if plan is Dictionary else {}

func _step(screen) -> String: return "movement" if screen._tactics.in_movement() else screen._simultaneous_step()

func _over(screen) -> bool: return screen._view.is_complete()

## Lets submissions, rolls and presentation beats finish before the next check.
func _settle(screen) -> void:
	await _frames(4)
	var deadline := Time.get_ticks_msec() + 5000
	while Time.get_ticks_msec() < deadline and (screen._submitting or screen._director.has_beats() or screen._player_roll_active()):
		if screen._director.has_beats(): screen._advance_beat()
		await process_frame
	screen._flow_until = 0
	for item in screen._timed_buttons: item.until = 0
	screen._render()
	await _frames(3)

func _has_status(screen, actor: String, id: String) -> bool:
	for status in screen._view.actor(actor).get("statuses", []):
		if str(status.definition_id) == id: return true
	return false

func _hand(screen) -> Array: return screen._view.hand_cards().map(func(entry): return str(entry.instance_id))

# --- Setup ----------------------------------------------------------------------

func _setup_by_pointer():
	var menu = BOOTSTRAP.instantiate(); root.add_child(menu)
	await _frames(6)
	var entry := _find(menu, "battle.setup.tactics")
	_expect(entry != null and not entry.disabled, "the main menu shows the Tactics Sandbox tab")
	if entry == null: return null
	await _click(entry)
	await _frames(6)
	var setup = null
	for node in root.get_children():
		if node.get_script() == SETUP: setup = node
	_expect(setup != null, "the tab opens the sandbox setup")
	if setup == null: return null
	_expect(setup.catalog.heroes.size() == 2 and setup.catalog.enemies.size() == 4 and setup.catalog.arenas.size() == 4, "the setup offers both heroes, four enemies and four arenas")
	_select(setup._hero, "starter_movement")
	_select(setup._enemies[0], "tactics_ribbon_eel")
	_select(setup._arena, "open_field")
	setup._seed.text = str(SEED)
	await _press(setup, "tactics.setup.start")
	await _frames(10)
	var screen = _current_screen()
	_expect(screen != null, "Start opens the battle screen with the grid")
	if screen == null: return null
	var active: Dictionary = TacticsGateway.active_store().load_active()
	_expect(str(active.get("battle_id", "")) == screen._view.battle_id, "the sandbox keeps its own resume pointer")
	_expect(_step(screen) == "offense_before" and _tv(screen).get("arena", {}).get("id") == "open_field", "round 1 opens on the secret Offense Before step on Open Field")
	_expect(_find(screen, "battle.tactics.creature.%s" % ME) != null and _find(screen, "battle.tactics.creature.enemy-1") != null, "the hero and the eel stand on the grid")
	return screen

func _select(option: OptionButton, id: String) -> void:
	for i in option.item_count:
		if str(option.get_item_metadata(i)) == id: option.select(i); option.item_selected.emit(i)

# --- The battle screen's own HUD ---------------------------------------------------------

func _battle_hud(screen) -> void:
	var away := InputEventMouseMotion.new(); away.position = Vector2(root.size) * Vector2(0.5, 0.2); root.push_input(away, true)
	await _settle(screen)
	await _frames(30)
	var root_rect: Rect2 = screen._root.get_global_rect()
	var design := func(control: Control) -> Rect2: return screen._root.get_global_transform_with_canvas().affine_inverse() * control.get_global_rect()
	_expect(screen.get_node_or_null("CinematicBattle/BattleScenery") != null, "the battle's scenery is the backdrop")
	_expect(screen._root.get_node_or_null("TacticsBattlefield") != null, "the grid takes the battlefield's place")
	_expect(_find(screen, "battle.command.planning_roll") != null and _find(screen, "battle.command.planning_pass") != null, "Roll and the skip control sit in the battle's roll dock")
	var sprint := _find(screen, "battle.command.planning_pass")
	_expect(sprint != null and sprint.get_node_or_null("CompactCaption") != null and sprint.get_node("CompactCaption").text == "Sprint", "skipping offense reads Sprint")
	for ability in ["adventurer_strike", "magic_missile", "fireball", "charge"]:
		_expect(_find(screen, "battle.ability.%s.%s" % [ME, ability]) != null, "the ability rail lists %s" % ability)
	var hand_cards: Array = screen._hand_dock.cards
	_expect(hand_cards.size() == _hand(screen).size() and hand_cards.size() > 0, "the hand is the battle's fanned hand (%d cards)" % hand_cards.size())
	_expect(screen._hand_dock.reveal < 0.5, "the hand starts lowered")
	var card_rect: Rect2 = design.call(hand_cards[0])
	# Hover the lowered cards' visible top edge, as a player does.
	var dock: Control = screen._hand_dock
	var hover := InputEventMouseMotion.new(); hover.position = dock.get_global_transform_with_canvas() * (dock.size * Vector2(0.5, 0.7)); root.push_input(hover, true)
	await _frames(40)
	_expect(screen._hand_dock.reveal > 0.5, "hovering the hand pulls it up")
	var mouse := InputEventMouseMotion.new(); mouse.position = Vector2(root.size) * Vector2(0.5, 0.3); root.push_input(mouse, true); await _frames(30)
	_expect(card_rect.size.x > 150, "cards keep the battle's size (%d wide)" % int(card_rect.size.x))
	var player: Rect2 = design.call(screen._player_profile_dock)
	_expect(player.position.x > 1400 and player.end.y > 900, "your stats stay at the lower right")
	var enemy = screen._actor_profiles.get("enemy-1")
	var enemy_rect: Rect2 = design.call(enemy) if enemy != null else Rect2()
	_expect(enemy != null and enemy_rect.position.x > 1500 and enemy_rect.position.y < 300, "the enemy's stats stand at the upper right: %s" % enemy_rect)
	for utility in ["enemy", "log", "timeline", "inspect", "settings"]:
		_expect(_find(screen, "battle.utility.%s" % utility) != null, "the %s utility is in the top bar" % utility)
	_expect(root_rect.size.x > 0, "the battle root is laid out")

# --- Sprint and every intention ------------------------------------------------------

func _sprint_and_intentions(screen) -> void:
	await _settle(screen)
	await _press(screen, "battle.command.planning_pass")
	await _frames(6)
	var dialog = screen.get_node_or_null("SkipUnrolledOffense")
	_expect(dialog != null and dialog.title == "Sprint this round?" and "Sprint" in dialog.get_ok_button().text, "Sprint asks before giving up the attack")
	# The dialog is an embedded window: its buttons sit at the window's offset.
	if dialog != null: await _click_at(Vector2(dialog.position) + dialog.get_ok_button().get_global_rect().get_center())
	await _settle(screen)
	_expect(_step(screen) == "movement", "after the offense reveal the movement step opens")
	_expect(_plan(screen).get("sprint", false) and _plan(screen).intention.kind == "hold", "the plan starts as Hold and knows it sprints")
	_expect(_find(screen, "battle.tactics.plan") != null and _find(screen, "battle.command.tactics_movement_plan") != null, "the movement plan sits in the ability rail with Lock in the roll dock")
	await _square(screen, 4, 4)
	_expect(_plan(screen).intention.kind == "move_to" and int(_plan(screen).intention.square.x) == 4, "clicking a square plans Move to")
	_expect(int(_plan(screen).budget.total) == 2 and _plan(screen).budget.running, "a sprint doubles the base speed and always runs")
	_expect(_plan(screen).get("preview") is Dictionary and _plan(screen).preview.path.size() == 3, "the authority's preview path shows the planned steps")
	_expect(not screen._tactics.board.paths.is_empty(), "the preview path is drawn on the grid")
	for kind in ["pursue", "flee"]:
		await _click(_find(screen, "battle.tactics.creature.enemy-1"))
		_expect(await _press(screen, "battle.tactics.intent.%s" % kind), "clicking the eel offers %s" % kind)
		await _settle(screen)
		_expect(_plan(screen).intention.kind == kind and _plan(screen).intention.target == "enemy-1", "the plan is %s the eel" % kind)
	_expect(await _press(screen, "battle.tactics.hold"), "Hold is a button")
	await _settle(screen)
	_expect(_plan(screen).intention.kind == "hold", "the plan holds")
	await _square(screen, 4, 4)
	await _settle(screen)
	var card: String = _hand(screen)[0]
	var tag: Label = null
	for hand_card in screen._hand_dock.cards:
		if hand_card.instance_id == card: tag = hand_card.get_node_or_null("MoveTag")
	_expect(tag != null and tag.text == "+2 Move", "a hand card shows the Move it adds while sprinting (+2)")
	await _click_hand(screen, card)
	await _settle(screen)
	_expect(card in _plan(screen).get("cards", []), "clicking a hand card commits it")
	_expect(await _press(screen, "battle.tactics.energy.more"), "+5 energy is offered")
	await _settle(screen)
	_expect(int(_plan(screen).get("energy", 0)) == 5 and int(_plan(screen).budget.total) == 2 + 2 + 1, "the budget is base ×2, +2 for the card while sprinting, +1 for 5 energy: %s" % _plan(screen).budget)
	_expect("RUNNING" in screen._tactics.plan_text(), "the Running warning shows")
	var energy := int(screen._view.actor(ME).energy_points)
	_expect(await _press(screen, "battle.command.tactics_movement_plan"), "Lock in")
	# Check the defense view before the empty defense completes on its own.
	var resolved := Time.get_ticks_msec() + 5000
	while Time.get_ticks_msec() < resolved and not (_tv(screen).get("movement") is Dictionary and _step(screen) == "defense_before"): await process_frame
	await _frames(2)
	var movement = _tv(screen).get("movement")
	_expect(movement is Dictionary and int(movement.round) == 1, "the movement resolved")
	_expect(not card in _hand(screen), "the committed card left the hand")
	_expect(int(screen._view.actor(ME).energy_points) == energy - 5, "the committed energy was spent")
	_expect(_has_status(screen, ME, "running"), "Running shows on your stats")
	var board = screen._tactics.board
	_expect(_step(screen) == "defense_before" and not board.ghosts.is_empty() and not board.paths.is_empty(), "during defense tokens stay put with revealed paths and ghosts")
	_expect(board.creatures[ME].square == screen._tactics.square(movement.start[ME]), "during defense your token stays on its starting square")
	await _to_next_round(screen)
	_expect(screen._view.round_number == 2, "round 2 begins")
	_expect(not screen._tactics.playback.is_empty(), "the playback starts after the final commit")
	var final_square: Vector2 = screen._tactics.square(_tv(screen).creatures[ME].position)
	screen._tactics.start_playback(_tv(screen).movement)
	await _frames(12)
	_expect(screen._tactics.board.creatures[ME].square != final_square, "your token moves along its path during the playback")
	var deadline := Time.get_ticks_msec() + 9000
	while Time.get_ticks_msec() < deadline and not screen._tactics.playback.is_empty(): await process_frame
	_expect(screen._tactics.playback.is_empty() and screen._tactics.board.creatures[ME].square == final_square, "the playback ends on the final squares")
	_expect(not _has_status(screen, ME, "running"), "Running expired at the end of the round")
	_expect(await _press(screen, "battle.utility.timeline"), "the Timeline utility opens")
	var timeline := _find(screen, "battle.tactics.timeline") as RichTextLabel
	_expect(timeline != null and "steps" in timeline.text and "%" in timeline.text, "the timeline lists steps with exact times and percentages")
	_expect(await _press(screen, "battle.tactics.replay"), "Replay round")
	_expect(not screen._tactics.playback.is_empty() and not screen._utility_panels.timeline.visible, "the round replays on the open grid")
	var wait := Time.get_ticks_msec() + 9000
	while Time.get_ticks_msec() < wait and not screen._tactics.playback.is_empty(): await process_frame

## Passes defenses until the next round's Offense (or the end).
func _to_next_round(screen) -> void:
	var round: int = screen._view.round_number
	for i in 16:
		if screen._view.round_number > round or _over(screen): return
		if _step(screen).begins_with("defense") or screen._view.stage == "discard_to_hand_limit":
			if screen._view.stage == "discard_to_hand_limit":
				await _discard_to_limit(screen)
			elif not await _press(screen, "battle.command.planning_pass", 2500): await _settle(screen)
		await _settle(screen)

func _discard_to_limit(screen) -> void:
	var need: int = maxi(0, int(screen._view.actor(ME).get("hand_count", 0)) - int(screen._view.actor(ME).get("max_hand_size", 6)))
	for card in _hand(screen).slice(0, need):
		await _click_hand(screen, card)
	await _press(screen, "battle.hand_limit.commit", 2000)

# --- Attacks in range ------------------------------------------------------------------

func _ability_button(screen) -> Control:
	var tiles: Array = []
	for control in screen.find_children("*", "Button", true, false):
		var id := str(control.get_meta("inspection_id", ""))
		if id.begins_with("battle.ability.%s." % ME) and not control.disabled and control.is_visible_in_tree() and not control.is_queued_for_deletion(): tiles.append(control)
	# A tier or option button chooses directly; a plain tile otherwise.
	for control in tiles:
		if str(control.get_meta("inspection_id")).count(".") >= 4: return control
	for control in tiles:
		var ability := str(control.get_meta("inspection_id")).trim_prefix("battle.ability.%s." % ME)
		if BattlePresentationCatalog.inline_tiers(ability, screen._view.actor(ME)).is_empty(): return control
	return null

## Rolls until an attack is legal, checks that the grid offers exactly the
## authority's legal targets, and aims it by clicking one.
func _attack_in_range(screen) -> void:
	var attacked := false
	for round in 8:
		if _over(screen): break
		await _press(screen, "battle.command.planning_roll", 3000)
		await _settle(screen)
		for reroll in 3:
			var button := _ability_button(screen)
			if button != null:
				await _click(button)
				await _settle(screen)
				var legal := {}
				for id in screen._offensive_target_actions(): legal[str(id)] = true
				var squares: Array = screen._tactics.aim_actions()
				var highlighted: Dictionary = screen._tactics.board.clickable_creatures
				if not squares.is_empty():
					_expect(screen._tactics.board.highlights.size() == squares.size(), "an area attack lights exactly its legal squares (%d)" % squares.size())
					var target = squares[0].payload.target_square
					await _square(screen, int(target.x), int(target.y))
				else:
					_expect(not legal.is_empty() and legal.keys().all(func(id): return highlighted.get(id, false)) and highlighted.keys().all(func(id): return legal.has(id)), "aiming highlights exactly the legal targets in range: %s" % [legal.keys()])
					if legal.is_empty(): break
					var target: String = legal.keys()[0]
					_expect(await _press(screen, "battle.offensive_target.%s" % target), "the target is clicked on its token")
				await _settle(screen)
				var mine := false
				for attack in _tv(screen).get("attacks", []):
					if str(attack.attacker) == ME: mine = true
				_expect(mine, "your attack is revealed with its delivery")
				attacked = true
				break
			if not await _press(screen, "battle.command.planning_reroll", 1500): break
			await _settle(screen)
		if _step(screen) == "offense_rolling": await _press(screen, "battle.command.planning_pass", 2000); await _settle(screen)
		if _step(screen) == "movement":
			await _click(_find(screen, "battle.tactics.creature.enemy-1"))
			await _press(screen, "battle.tactics.intent.pursue", 1500)
			await _settle(screen)
			await _press(screen, "battle.command.tactics_movement_plan")
			await _settle(screen)
		await _to_next_round(screen)
		if attacked: break
	_expect(attacked, "an attack was aimed at a target in range")

# --- Running: only on-the-move defenses ---------------------------------------------------

func _running_with_evade(screen) -> void:
	var checked := false
	for round in 14:
		if _over(screen): break
		if _step(screen) == "offense_before": await _press(screen, "battle.command.planning_roll", 3000); await _settle(screen)
		if _step(screen) == "offense_rolling":
			await _press(screen, "battle.command.planning_pass", 2000)
			await _settle(screen)
		if _step(screen) != "movement": await _to_next_round(screen); continue
		var incoming := false
		for attack in _tv(screen).get("attacks", []):
			if str(attack.get("target", "")) == ME and str(attack.delivery) == "direct": incoming = true
		await _click(_find(screen, "battle.tactics.creature.enemy-1"))
		# Run away from a direct attack: it still lands, and you ran.
		await _press(screen, "battle.tactics.intent.flee" if incoming else "battle.tactics.intent.pursue", 1500)
		await _settle(screen)
		if incoming: await _press(screen, "battle.tactics.energy.more", 1500); await _settle(screen)
		await _press(screen, "battle.command.tactics_movement_plan")
		await _settle(screen)
		if incoming and _step(screen) == "defense_before" and _has_status(screen, ME, "running"):
			var source := ""
			for candidate in screen._view.damage_sources:
				if str(candidate.target_actor_id) == ME: source = str(candidate.id)
			_expect(not source.is_empty() and screen._incoming_attack_rows.has(source), "the direct attack is in Incoming Attacks")
			screen._select_attack_intent(source)
			await _frames(4)
			var guard := _find(screen, "battle.ability.%s.adventurer_guard" % ME) as Button
			var evade := _find(screen, "battle.ability.%s.evade" % ME) as Button
			_expect(guard == null or guard.disabled, "while running Guard cannot defend")
			_expect(guard == null or "Running" in guard.tooltip_text, "Guard's hover says why")
			_expect(evade != null and not evade.disabled, "while running Evade is on offer")
			_expect(_tv(screen).get("disabled_defenses", {}).has("adventurer_guard"), "the authority lists Guard as disabled")
			if evade != null:
				await _click(evade)
				await _settle(screen)
				var used := false
				for id in screen._view.raw_snapshot.get("defense_history", {}):
					if str(screen._view.raw_snapshot.defense_history[id].get("ability_id", "")) == "evade": used = true
				_expect(used, "Evade defended the attack")
			checked = true
		await _to_next_round(screen)
		if checked: break
	_expect(checked, "a round with Running and an incoming attack was defended with Evade")

# --- Drag and zoom ----------------------------------------------------------------------

func _drag_and_zoom(screen) -> void:
	if screen == null or _over(screen): return
	await _settle(screen)
	var cell: float = screen._tactics.board.cell_size()
	var mark := _find(screen, "battle.tactics.square.5.4")
	if mark == null: return
	var start := mark.get_global_rect().get_center()
	var place: Vector2 = screen._tactics.board.square_center(Vector2(5, 4))
	var plan_before := _plan(screen).duplicate(true)
	var move := InputEventMouseMotion.new(); move.position = start; root.push_input(move, true); await process_frame
	var press := InputEventMouseButton.new(); press.position = start; press.button_index = MOUSE_BUTTON_LEFT; press.pressed = true; root.push_input(press, true); await process_frame
	for i in 6:
		var drag := InputEventMouseMotion.new(); drag.position = start + Vector2(15 * (i + 1), 8 * (i + 1)); drag.relative = Vector2(15, 8); drag.button_mask = MOUSE_BUTTON_MASK_LEFT
		root.push_input(drag, true); await process_frame
	var release := InputEventMouseButton.new(); release.position = start + Vector2(90, 48); release.button_index = MOUSE_BUTTON_LEFT; release.pressed = false; root.push_input(release, true)
	await _frames(4)
	var moved: Vector2 = screen._tactics.board.square_center(Vector2(5, 4)) - place
	_expect(moved.distance_to(Vector2(90, 48)) < 12, "dragging the grid moves it with the pointer (%s)" % moved)
	_expect(_plan(screen) == plan_before, "a drag is not a click")
	var zoom: float = screen._tactics.inspection().zoom
	var wheel := InputEventMouseButton.new(); wheel.position = start; wheel.button_index = MOUSE_BUTTON_WHEEL_UP; wheel.pressed = true; root.push_input(wheel, true)
	await _frames(3)
	_expect(screen._tactics.inspection().zoom > zoom, "the wheel zooms the grid")
	place = screen._tactics.board.square_center(Vector2(5, 4))
	screen._render(true); await _frames(3)
	_expect(screen._tactics.board.cell_size() > cell and screen._tactics.board.square_center(Vector2(5, 4)).distance_to(place) < 0.5, "place and zoom survive the screen's rebuild")
	_overview(screen); screen._render(true); await _frames(2)

# --- Resume -------------------------------------------------------------------------------

func _resume(screen) -> void:
	if screen == null: return
	var battle_id: String = screen._view.battle_id
	var round: int = screen._view.round_number
	var positions: Dictionary = _tv(screen).get("creatures", {}).duplicate(true)
	var finished := _over(screen)
	if finished: return
	_expect(await _press(screen, "battle.utility.settings") and await _press(screen, "battle.tactics.menu"), "Settings → Leave to the main menu")
	await _frames(6)
	var menu = null
	for node in root.get_children():
		if node.has_method("_open_tactics") and not node.is_queued_for_deletion(): menu = node
	if menu != null: await _press(menu, "battle.setup.tactics")
	await _frames(6)
	var setup = null
	for node in root.get_children():
		if node.get_script() == SETUP and not node.is_queued_for_deletion(): setup = node
	_expect(setup != null and await _press(setup, "tactics.setup.resume"), "the sandbox tab offers Resume")
	await _frames(10)
	var resumed = _current_screen()
	_expect(resumed != null and resumed._view.battle_id == battle_id and resumed._view.round_number == round, "the saved battle resumes at the same round on the battle screen")
	if resumed != null:
		var same := true
		for id in positions:
			if _tv(resumed).creatures[id].position != positions[id].position: same = false
		_expect(same, "every creature resumes on the same square")
		resumed.queue_free()
		await _frames(2)

# --- Win and lose ---------------------------------------------------------------------------

func _win_and_lose() -> void:
	var outcomes := {}
	for attempt in 14:
		if outcomes.has("victory") and outcomes.has("defeat"): break
		var enemies := ["tactics_bell_diver"] if not outcomes.has("victory") else ["tactics_ribbon_eel", "tactics_bell_diver", "tactics_brine_mask", "tactics_drowned_regent"]
		var gateway := TacticsGateway.new(runtime)
		var view := gateway.start("tactics-end-%d" % attempt, {"hero": "adventurer_movement", "enemies": enemies, "arena": "open_field", "seed": 500 + attempt})
		_expect(view.get("accepted") == true, "a proxy battle starts: %s" % str(view.get("error", "")))
		if view.get("accepted") != true: return
		view = _play_out(gateway, view)
		var outcome := str(view.get("battle_result", ""))
		if outcome.is_empty() or outcomes.has(outcome): continue
		outcomes[outcome] = true
		TacticsGateway.active_store().save_active(gateway.battle_id, ME)
		var screen = await _open(gateway, view)
		for i in 20:
			if not screen._director.has_beats(): break
			screen._advance_beat(); await _frames(2)
		await _frames(6)
		_expect(screen._view.is_complete() and screen._view.battle_result == outcome, "a %s ends on the battle screen" % outcome)
		_expect(TacticsGateway.active_store().load_active().is_empty(), "a finished battle clears the resume pointer")
		# The last round plays first, with the end panel stepped aside.
		var played := Time.get_ticks_msec() + 15000
		while Time.get_ticks_msec() < played and not screen._tactics.playback.is_empty(): await process_frame
		await _frames(4)
		_expect(_find(screen, "battle.complete.tactics_replay_all") != null and _find(screen, "battle.complete.tactics_replay") != null and _find(screen, "battle.complete.tactics_menu") != null, "after the last round plays, the end offers Replay whole battle, Replay last round and Main menu")
		await _whole_replay(screen, gateway)
		_expect(await _press(screen, "battle.complete.tactics_new"), "New sandbox battle from the end")
		await _frames(6)
		var setup = null
		for node in root.get_children():
			if node.get_script() == SETUP and not node.is_queued_for_deletion(): setup = node
		_expect(setup != null, "it returns to the sandbox setup")
		if setup != null: setup.queue_free()
		await _frames(2)
	_expect(outcomes.has("victory") and outcomes.has("defeat"), "both a won and a lost battle were played: %s" % str(outcomes.keys()))

## Replay whole battle plays every resolved round in order on a clear grid,
## then the end of battle comes back; Stop ends it at once.
func _whole_replay(screen, gateway: TacticsGateway) -> void:
	var deadline := Time.get_ticks_msec() + 15000
	while Time.get_ticks_msec() < deadline and not screen._tactics.playback.is_empty(): await process_frame
	var rounds: Array = gateway.history().get("rounds", [])
	_expect(rounds.size() == screen._view.round_number and rounds.size() > 1, "the authority kept every round of the battle (%d)" % rounds.size())
	_expect(await _press(screen, "battle.complete.tactics_replay_all"), "Replay whole battle")
	await _frames(3)
	_expect(screen._tactics._rounds_total == rounds.size() and int(screen._tactics.playback.movement.round) == 1, "the replay starts from round 1 of %d" % rounds.size())
	_expect(not screen._center_scroll.visible and _find(screen, "battle.tactics.stop_replay") != null, "the end panel steps aside and Stop replay shows")
	_expect(screen._tactics.board.banner.begins_with("Round 1 · 1 of %d" % rounds.size()), "the grid shows the round: %s" % screen._tactics.board.banner)
	screen._tactics.speed = 4.0
	var seen: Array = []
	deadline = Time.get_ticks_msec() + 4000 * rounds.size()
	while Time.get_ticks_msec() < deadline and not screen._tactics.playback.is_empty():
		var round := int(screen._tactics.playback.movement.round)
		if seen.is_empty() or seen[-1] != round: seen.append(round)
		await process_frame
	_expect(seen == range(1, rounds.size() + 1), "every round played in order: %s" % [seen])
	await _frames(4)
	_expect(screen._tactics.playback.is_empty() and _find(screen, "battle.complete.tactics_new") != null and screen._center_scroll.visible, "the end of battle comes back after the replay")
	_expect(await _press(screen, "battle.complete.tactics_replay_all"), "Replay whole battle again")
	await _frames(3)
	_expect(await _press(screen, "battle.tactics.stop_replay"), "Stop replay")
	await _frames(4)
	_expect(screen._tactics.playback.is_empty() and _find(screen, "battle.complete.tactics_new") != null, "Stop ends the replay and shows the end of battle")
	screen._tactics.speed = 1.0

## A plain proxy through the authority's legal actions: roll, the first attack,
## pursue the nearest enemy, the first defense, then pass.
func _play_out(gateway: TacticsGateway, view: Dictionary) -> Dictionary:
	for i in 900:
		if view.get("accepted") != true or not str(view.get("battle_result", "")).is_empty(): return view
		var actions: Array = view.get("legal_actions", [])
		if actions.is_empty(): return view
		view = gateway.submit(_proxy_choice(view, actions))
	return view

func _proxy_choice(view: Dictionary, actions: Array) -> Dictionary:
	var by_type := {}
	for action in actions:
		var type := str(action.type)
		if not by_type.has(type): by_type[type] = []
		by_type[type].append(action)
	if by_type.has("planning_roll"): return by_type.planning_roll[0]
	var step := str(view.snapshot.get("simultaneous_step", ""))
	if by_type.has("planning_select_ability") and step != "defense_before":
		return by_type.planning_select_ability[0]
	if by_type.has("tactics_movement_plan"):
		var tactics: Dictionary = view.snapshot.tactics
		var me: Dictionary = tactics.creatures[ME]
		var best := ""; var best_d := 999
		for id in tactics.creatures:
			if id == ME or tactics.creatures[id].get("defeated", false): continue
			var d: int = maxi(absi(int(tactics.creatures[id].position.x) - int(me.position.x)), absi(int(tactics.creatures[id].position.y) - int(me.position.y)))
			if d < best_d: best = id; best_d = d
		for action in by_type.tactics_movement_plan:
			var p: Dictionary = action.payload
			if not p.get("lock_in", false) and p.intention.kind == "pursue" and str(p.intention.get("target", "")) == best and p.get("card_ids", []).is_empty() and int(p.get("energy", 0)) == 0 and str(tactics.plan.intention.get("target", "")) != best:
				return action
		for action in by_type.tactics_movement_plan:
			if action.payload.get("lock_in", false): return action
	if by_type.has("planning_select_ability"): return by_type.planning_select_ability[0]
	if by_type.has("planning_reroll"): return by_type.planning_reroll[-1]
	for action in by_type.get("planning_pass", []):
		if str(action.payload.get("source_id", "")).is_empty(): return action
	if by_type.has("commit_interaction") and str(view.snapshot.get("stage", "")) == "discard_to_hand_limit": return by_type.commit_interaction[0]
	return actions[0]

# --- An area attack aims at a square ------------------------------------------------

## Fireball is legal and can be centred on an enemy's own square.
func _fireball_ready(view: Dictionary) -> bool:
	var enemy: Dictionary = view.snapshot.tactics.creatures.get("enemy-1", {})
	return enemy.has("position") and view.get("legal_actions", []).any(func(a): return a.type == "planning_select_ability" and str(a.payload.get("ability_id", "")) == "fireball" and a.payload.get("target_square") is Dictionary and int(a.payload.target_square.x) == int(enemy.position.x) and int(a.payload.target_square.y) == int(enemy.position.y))

## Plays a seeded battle through the authority until Fireball is legal, then
## aims it on the battle screen: the legal squares light up and a click on one
## reveals the attack on that square.
func _area_aim() -> void:
	var found := {}
	for attempt in 10:
		var gateway := TacticsGateway.new(runtime)
		var view := gateway.start("tactics-area-%d" % attempt, {"hero": "adventurer_movement", "enemies": ["tactics_bell_diver"], "arena": "open_field", "seed": 300 + attempt})
		for i in 400:
			if view.get("accepted") != true or not str(view.get("battle_result", "")).is_empty(): break
			if _fireball_ready(view): found = {"gateway": gateway, "view": view}; break
			var reroll: Array = view.legal_actions.filter(func(a): return a.type == "planning_reroll")
			if not reroll.is_empty():
				reroll.sort_custom(func(a, b): return a.payload.reroll_indices.size() > b.payload.reroll_indices.size())
				view = gateway.submit(reroll[0]); continue
			var skip: Array = view.legal_actions.filter(func(a): return a.type == "planning_pass" and str(view.snapshot.get("simultaneous_step", "")) == "offense_rolling")
			view = gateway.submit(skip[0] if not skip.is_empty() else _proxy_choice(view, view.legal_actions))
		if not found.is_empty(): break
	_expect(not found.is_empty(), "a seeded battle reaches a Fireball that can be centred on the enemy")
	if found.is_empty(): return
	TacticsGateway.active_store().save_active(found.gateway.battle_id, ME)
	var screen = await _open(found.gateway, found.view)
	await _settle(screen)
	# Opening mid-battle first plays back the previous round.
	var played := Time.get_ticks_msec() + 15000
	while Time.get_ticks_msec() < played and not screen._tactics.playback.is_empty(): await process_frame
	_expect(await _press(screen, "battle.ability.%s.fireball" % ME), "Fireball is chosen on the ability rail")
	await _settle(screen)
	var squares: Array = screen._tactics.aim_actions()
	_expect(not squares.is_empty() and screen._tactics.board.highlights.size() == squares.size(), "the grid lights exactly Fireball's legal squares (%d)" % squares.size())
	_expect(_find(screen, "battle.tactics.cancel_aim") != null, "the rail offers Choose a square · Cancel")
	if squares.is_empty(): screen.queue_free(); return
	# The enemy's token stands on a lit square: clicking it aims Fireball
	# there rather than opening the enemy's stats.
	var target = _tv(screen).creatures["enemy-1"].position
	_expect(screen._tactics.board.highlights.has(Vector2i(int(target.x), int(target.y))), "the enemy's own square is lit")
	await _click(_find(screen, "battle.tactics.creature.enemy-1"))
	await _settle(screen)
	var aimed := false
	for attack in _tv(screen).get("attacks", []):
		if str(attack.attacker) == ME and str(attack.ability_id) == "fireball" and attack.get("square") is Dictionary and int(attack.square.x) == int(target.x) and int(attack.square.y) == int(target.y): aimed = true
	_expect(aimed, "clicking the enemy on a lit square centres Fireball on it")
	_expect(not screen._tactics.board.areas.is_empty(), "its 3 × 3 area is drawn on the grid")
	screen.queue_free()
	await _frames(2)

## Every enemy attack badge and the cards hanging under it cover no creature,
## no ghost and no other badge (in the grid's coordinates).
func _badges_clear(screen) -> String:
	var board = screen._tactics.board
	var to_board: Transform2D = board.get_global_transform_with_canvas().affine_inverse()
	var creatures: Array = []
	for id in board.creatures:
		if not board.creatures[id].get("defeated", false): creatures.append(board.creature_rect(id).grow(-3))
	for id in board.ghosts: creatures.append(board.ghost_rect(id).grow(-3))
	var placed: Array = []
	for id in screen._attack_intents:
		var panel = screen._attack_intents[id]
		if not is_instance_valid(panel.intent) or not panel.intent.is_visible_in_tree(): continue
		var parts: Array = [to_board * panel.intent.get_global_rect()]
		var cards = screen._damage_stack_docks.get("attack:" + str(id))
		if is_instance_valid(cards) and cards.is_visible_in_tree(): parts.append(to_board * cards.get_global_rect())
		for part in parts:
			for other in creatures + placed:
				if other.intersects(part.grow(-1)): return "%s at %s covers %s" % [id, part, other]
		placed.append_array(parts)
	return ""

# --- A defense card with two attacks to choose from targets their badges ---------------

## The card's start actions, one per incoming attack it can be played on.
func _card_sources(view: Dictionary, card: String) -> Dictionary:
	var by_source := {}
	for action in view.get("legal_actions", []):
		var payload: Dictionary = action.get("payload", {})
		var commitment: Dictionary = payload.get("commitment", {}) if payload.get("commitment") is Dictionary else {}
		var choice = JSON.parse_string(str(commitment.get("choice_id", ""))) if str(commitment.get("choice_id", "")).begins_with("{") else {}
		if commitment.get("card_ids", []) != [card] or not choice is Dictionary or str(choice.get("source", "")).is_empty(): continue
		by_source[str(choice.source)] = action
	return by_source if by_source.size() > 1 else {}

func _source(screen, id: String) -> Dictionary:
	for source in screen._view.damage_sources:
		if str(source.id) == id: return source
	return {}

func _card_picks_its_attack() -> void:
	var found := {}
	for attempt in 12:
		var gateway := TacticsGateway.new(runtime)
		var view := gateway.start("tactics-card-target-%d" % attempt, {"hero": "starter_movement", "enemies": ["tactics_brine_mask", "tactics_drowned_regent"], "arena": "open_field", "seed": 900 + attempt})
		for i in 600:
			if view.get("accepted") != true or not str(view.get("battle_result", "")).is_empty() or view.get("legal_actions", []).is_empty(): break
			if str(view.snapshot.get("simultaneous_step", "")) == "defense_before":
				for card in view.snapshot.actors[ME].get("hand", []):
					if not _card_sources(view, str(card)).is_empty(): found = {"gateway": gateway, "view": view, "card": str(card)}; break
			if not found.is_empty(): break
			view = gateway.submit(_proxy_choice(view, view.legal_actions))
		if not found.is_empty(): break
	_expect(not found.is_empty(), "a defense step offered a card on two incoming attacks")
	if found.is_empty(): return
	TacticsGateway.active_store().save_active(found.gateway.battle_id, ME)
	var screen = await _open(found.gateway, found.view)
	await _settle(screen)
	var sources := _card_sources(found.view, found.card)
	_expect(sources.keys().all(func(id): return screen._attack_intents.has(id)), "both incoming attacks have their badge on the grid")
	await _frames(4)
	var clash := _badges_clear(screen)
	_expect(clash.is_empty(), "each attack badge and its threatened cards sit beside the attacker, covering no creature or other badge %s" % clash)
	for id in sources:
		var panel = screen._attack_intents[id]
		var name := str(BattlePresentationCatalog.ability(str(_source(screen, id).get("source_content_id", ""))).name)
		await _hover(panel.intent.get_global_rect().get_center())
		var tip: Control = root.gui_get_hovered_control()
		_expect(tip != null and name in tip.tooltip_text and screen.get_viewport_rect().encloses(tip.get_global_rect()), "hovering %s's badge on the grid shows its rules" % name)
		await _hover(_find(screen, "battle.tactics.creature.%s" % _source(screen, id).source_actor_id).get_global_rect().get_center())
		tip = root.gui_get_hovered_control()
		_expect(tip != null and not tip.tooltip_text.is_empty(), "so does hovering the attacker: %s" % tip.tooltip_text.get_slice("\n", 0))
	await _click_hand(screen, found.card)
	await _frames(4)
	_expect(screen._selected_card.get("source_targeting", false), "clicking the card makes the attack badges its targets")
	var remaining := func(source_id: String) -> int:
		for source in screen._view.damage_sources:
			if str(source.id) == source_id: return int(source.get("final_amount", 0))
		return -1
	var chosen: String = sources.keys()[0]
	var other: String = sources.keys()[1]
	var before := {chosen: remaining.call(chosen), other: remaining.call(other)}
	screen._play_source_card(chosen)
	await _settle(screen)
	_expect(not found.card in _hand(screen), "the card was played")
	_expect(remaining.call(chosen) < int(before[chosen]) and remaining.call(other) == int(before[other]), "it prevented damage on the chosen attack only: %s" % before)
	screen.queue_free()
	await _frames(2)

# --- The hand limit's button lies over the grid ----------------------------------------

func _hand_limit() -> void:
	var gateway := TacticsGateway.new(runtime)
	var view := gateway.start("tactics-limit", {"hero": "starter_movement", "enemies": ["tactics_bell_diver"], "arena": "open_field", "seed": 41})
	for i in 400:
		if str(view.snapshot.get("stage", "")) == "discard_to_hand_limit" or view.get("legal_actions", []).is_empty(): break
		var pass_on: Array = view.legal_actions.filter(func(action): return action.type == "planning_pass")
		view = gateway.submit(pass_on[0] if not pass_on.is_empty() else _proxy_choice(view, view.legal_actions))
	_expect(str(view.snapshot.get("stage", "")) == "discard_to_hand_limit", "a battle without card plays reaches the hand limit")
	TacticsGateway.active_store().save_active(gateway.battle_id, ME)
	var screen = await _open(gateway, view)
	await _settle(screen)
	while not screen._tactics.playback.is_empty(): await process_frame
	var card: String = _hand(screen)[0]
	await _click_hand(screen, card)
	_expect(screen._hand_limit_selection == [card], "a card is chosen to discard")
	var commit := _find(screen, "battle.hand_limit.commit")
	await _hover(commit.get_global_rect().get_center())
	_expect(root.gui_get_hovered_control() == commit, "the pointer reaches the discard button over the grid: %s" % root.gui_get_hovered_control())
	await _press(screen, "battle.hand_limit.commit")
	await _settle(screen)
	_expect(screen._view.stage != "discard_to_hand_limit" and not card in _hand(screen), "a click on it discards the card")
	screen.queue_free()
	await _frames(2)

# --- Layout: 1–4 enemies, popups inside the viewport ------------------------------

func _layout(size: Vector2i) -> void:
	root.size = size
	await _frames(4)
	var mixes := [["tactics_ribbon_eel"], ["tactics_ribbon_eel", "tactics_brine_mask"], ["tactics_bell_diver", "tactics_brine_mask", "tactics_drowned_regent"], ["tactics_ribbon_eel", "tactics_bell_diver", "tactics_brine_mask", "tactics_drowned_regent"]]
	for i in mixes.size():
		var gateway := TacticsGateway.new(runtime)
		var view := gateway.start("tactics-layout-%d-%d" % [size.x, i], {"hero": "starter_movement", "enemies": mixes[i], "arena": "pillar_hall", "seed": 77 + i})
		if view.get("accepted") != true: _expect(false, "layout battle starts"); continue
		# Sprint, so the movement step opens with every enemy's attack revealed.
		for action in view.legal_actions:
			if action.type == "planning_pass": view = gateway.submit(action); break
		var screen = await _open(gateway, view)
		var viewport: Rect2 = screen.get_viewport_rect()
		var inside := true
		for control in screen.find_children("*", "Control", true, false):
			var id := str(control.get_meta("inspection_id", ""))
			if (id.begins_with("battle.tactics.creature.") or id.begins_with("battle.tactics.badge.") or id.begins_with("battle.enemy.select.")) and control.is_visible_in_tree() and not viewport.encloses(control.get_global_rect()):
				inside = false
				print("    outside: %s %s" % [id, control.get_global_rect()])
		_expect(inside, "%d enemies at %dx%d: every token, label and enemy name is inside the viewport" % [mixes[i].size(), size.x, size.y])
		var clash := _badges_clear(screen)
		_expect(clash.is_empty(), "%d enemies at %dx%d: attack badges cover no creature or other badge %s" % [mixes[i].size(), size.x, size.y, clash])
		var docks: Array = screen._enemy_ids().map(func(id): return screen._actor_profiles[id].get_parent().get_global_rect())
		var apart := true
		for a in docks.size():
			for b in range(a + 1, docks.size()):
				if docks[a].intersects(docks[b]): apart = false
		_expect(apart and docks.all(func(rect): return viewport.encloses(rect)), "%d enemies at %dx%d: the enemies' stats stack at the upper right without overlapping" % [mixes[i].size(), size.x, size.y])
		var tokens: Array = []
		for control in screen.find_children("*", "Control", true, false):
			if str(control.get_meta("inspection_id", "")).begins_with("battle.tactics.creature.enemy"): tokens.append(control)
		tokens.sort_custom(func(a, b): return a.global_position.x < b.global_position.x)
		for token in [tokens[0], tokens[-1]] if not tokens.is_empty() else []:
			if not screen._tactics.in_movement(): break
			await _click(token)
			var popup: Control = screen._tactics._popup
			_expect(is_instance_valid(popup) and viewport.encloses(popup.get_global_rect()), "the Pursue/Flee popup stays inside the viewport at x=%d" % int(token.global_position.x))
			screen._tactics.hide_popup()
		for edge in [Rect2(Vector2(2, 2), Vector2(4, 4)), Rect2(viewport.size - Vector2(6, 6), Vector2(4, 4))]:
			screen._tactics.show_popup("Edge check", [{"text": "Pursue", "id": "edge.pursue", "call": func(): pass}, {"text": "Flee from", "id": "edge.flee", "call": func(): pass}], edge)
			await _frames(2)
			_expect(viewport.encloses(screen._tactics._popup.get_global_rect()), "a popup opened at %s stays inside the viewport" % str(edge.position))
			screen._tactics.hide_popup()
		for control in screen.find_children("*", "Button", true, false):
			if not str(control.get_meta("inspection_id", "")).begins_with("battle.tactics.creature.") or control.tooltip_text.is_empty(): continue
			var tip = control._make_custom_tooltip(control.tooltip_text)
			_expect(tip != null and tip.custom_minimum_size.x <= viewport.size.x - 32, "the %s hover wraps inside the viewport" % str(control.get_meta("inspection_id")))
			if tip != null: tip.free()
			break
		screen.queue_free()
		await _frames(2)
	root.size = Vector2i(1280, 720)

# --- The drawn grid ---------------------------------------------------------------

## A battle on the drawn grid at its movement step.
func _ink_battle(enemies: Array, name: String, arena := "pillar_hall", hero := "starter_movement"):
	var gateway := TacticsGateway.new(runtime)
	var view := gateway.start("tactics-ink-" + name, {"hero": hero, "enemies": enemies, "arena": arena, "seed": 77})
	_expect(view.get("accepted") == true, "a battle for the drawn grid starts %s" % str(view.get("error", "")))
	for action in view.get("legal_actions", []):
		if action.type == "planning_pass": view = gateway.submit(action); break
	var screen = await _open(gateway, view)
	await _settle(screen)
	_expect(screen._tactics.board is INK_BATTLEFIELD and screen._tactics.in_movement(), "the movement step opens on the drawn grid")
	return screen

## Both looks of the grid as they are at the start of a battle.
func _overview(screen) -> void:
	var tactics = screen._tactics
	tactics.pan = Vector2.ZERO; tactics.zoom = 1.0
	tactics.camera.zoom = 1.0; tactics.camera.focus = tactics.INK_CAMERA.HOME; tactics.camera.turn = 0.0
	tactics.board.layout()

## A place on the grid in the window's coordinates.
func _on_screen(board: Control, point: Vector2) -> Vector2: return board.get_global_transform() * point

func _hover(point: Vector2) -> void:
	var move := InputEventMouseMotion.new(); move.position = point; root.push_input(move, true); await _frames(2)

func _wheel(point: Vector2, up: bool, times := 1) -> void:
	for i in times:
		for pressed in [true, false]:
			var wheel := InputEventMouseButton.new(); wheel.position = point; wheel.button_index = MOUSE_BUTTON_WHEEL_UP if up else MOUSE_BUTTON_WHEEL_DOWN; wheel.pressed = pressed
			root.push_input(wheel, true)
		await process_frame

func _drag(from: Vector2, by: Vector2, button := MOUSE_BUTTON_LEFT, halfway := Callable()) -> void:
	await _hover(from)
	var press := InputEventMouseButton.new(); press.position = from; press.button_index = button; press.pressed = true; root.push_input(press, true); await process_frame
	for i in 6:
		var move := InputEventMouseMotion.new(); move.position = from + by * (i + 1) / 6.0; move.relative = by / 6.0; move.button_mask = (1 << (button - 1)) as MouseButtonMask
		root.push_input(move, true); await process_frame
		if i == 2 and halfway.is_valid(): halfway.call(); await _frames(2)
	var release := InputEventMouseButton.new(); release.position = from + by; release.button_index = button; release.pressed = false; root.push_input(release, true)
	await _frames(4)

func _key(code: Key) -> void:
	for pressed in [true, false]:
		var key := InputEventKey.new(); key.keycode = code; key.pressed = pressed; root.push_input(key)
	await process_frame

func _planned(screen) -> Vector2i:
	var goal = _plan(screen).get("intention", {}).get("square")
	return Vector2i(int(goal.x), int(goal.y)) if goal is Dictionary else Vector2i(-1, -1)

func _may_move_to(screen, at: Vector2i) -> bool: return not screen._tactics.plan_with({"kind": "move_to", "square": {"x": at.x, "y": at.y}}).is_empty()

## Places near a creature where another square's floor is: {"body": on its
## body, "floor": beside it but still in the box round it}, each a point.
func _behind(screen, id: String) -> Dictionary:
	var board = screen._tactics.board
	var rect: Rect2 = board.creature_rect(id)
	var own := Vector2i(Vector2(board.creatures[id].square))
	var found := {}
	for y in range(0, int(rect.size.y), 3):
		for x in range(0, int(rect.size.x), 3):
			var point := rect.position + Vector2(x, y)
			var floor: Vector2i = board.square_at(point)
			if floor.x < 0 or floor == own or not _may_move_to(screen, floor): continue
			if board.tokens.keys().any(func(other): return other != id and board.on_body(other, point)): continue
			var kind := "body" if board.on_body(id, point) else "floor"
			if not found.has(kind): found[kind] = point
	return found

## Is every square picked where it is drawn, with its inspector id there?
func _all_squares_right(screen) -> bool:
	var board = screen._tactics.board
	var size: Vector2i = board.grid_size()
	var right := true
	for y in size.y:
		for x in size.x:
			var square := Vector2(x, y)
			var corners: PackedVector2Array = board._eyes.corners(square)
			var middle: Vector2 = board.square_center(square)
			# The middle and just inside each corner of the drawn square.
			for point in [middle] + Array(corners).map(func(corner): return corner.lerp(middle, 0.08)):
				if board.square_at(point) != Vector2i(x, y): right = false
			var mark := _find(screen, "battle.tactics.square.%d.%d" % [x, y])
			if mark == null or not mark.get_global_rect().has_point(_on_screen(board, middle)): right = false
	return right

func _ink_picking() -> void:
	var screen = await _ink_battle(["tactics_bell_diver"], "picking", "open_field")
	var board = screen._tactics.board
	_expect(_all_squares_right(screen), "every square of the angled board is picked where it is drawn, and its inspector id sits there")
	_expect(board.square_at(board._eyes.corners(Vector2(0, 0))[0] + Vector2(-9, 0)) == Vector2i(-1, -1), "beside the board there is no square")
	for goal in [Vector2i(3, 0), Vector2i(4, 8), Vector2i(1, 6)]:
		var near: Vector2 = board._eyes.corners(Vector2(goal))[2].lerp(board.square_center(Vector2(goal)), 0.25)
		await _click_at(_on_screen(board, near)); await _settle(screen); board = screen._tactics.board
		_expect(_planned(screen) == goal, "a click on the drawn square %s plans to move there" % goal)
	await _hover(_on_screen(board, board.square_center(Vector2(5, 6))))
	_expect(board.pointed == Vector2i(5, 6), "the square under the pointer is marked")

	# A creature is taller than its square and hides floor behind it.
	for id in ["enemy-1", ME]:
		var token := _find(screen, "battle.tactics.creature.%s" % id)
		_expect(token != null and token.get_global_rect().has_point(_on_screen(board, board.square_center(board.creatures[id].square))) and token.size.y > board.square_rect(board.creatures[id].square).size.y, "%s's inspector id covers the figure from its head to its square" % id)
	var spots := _behind(screen, "enemy-1")
	_expect(spots.has("body") and spots.has("floor"), "the Bell Diver covers one part of the floor behind it and leaves another free")
	if spots.has("floor"):
		var goal: Vector2i = board.square_at(spots.floor)
		await _click_at(_on_screen(board, spots.floor)); await _settle(screen); board = screen._tactics.board
		_expect(_planned(screen) == goal and not is_instance_valid(screen._tactics._popup), "a click on the free floor behind it plans to move to that floor %s" % goal)
	spots = _behind(screen, "enemy-1")
	if spots.has("body"):
		var goal: Vector2i = board.square_at(spots.body)
		await _click_at(_on_screen(board, spots.body))
		_expect(_find(screen, "battle.tactics.intent.pursue") != null and _find(screen, "battle.tactics.intent.flee") != null, "a click on its body selects the creature")
		_expect(_find(screen, "battle.tactics.intent.behind") != null, "the hidden square behind it is offered too")
		await _press(screen, "battle.tactics.intent.behind"); await _settle(screen); board = screen._tactics.board
		_expect(_planned(screen) == goal, "and can be chosen: %s" % goal)
	spots = _behind(screen, ME)
	_expect(spots.has("body"), "your own figure hides floor behind it as well")
	if spots.has("body"):
		var goal: Vector2i = board.square_at(spots.body)
		await _click_at(_on_screen(board, spots.body)); await _settle(screen); board = screen._tactics.board
		_expect(_planned(screen) == goal, "a click through your own figure plans the square behind it in one click")

	# Zoom about the pointer, within the limits, and drag from floor and figure.
	var camera = screen._tactics.camera
	for point in [Vector2(700, 300), Vector2(1200, 560), Vector2(972, 250)]:
		var before: Vector3 = board._eyes.floor_at(point)
		await _wheel(_on_screen(board, point), true, 4)
		_expect(camera.zoom > 1.0 and board._eyes.floor_at(point).distance_to(before) < 0.02, "zooming in keeps the floor under the pointer at %s" % point)
		await _wheel(_on_screen(board, point), false, 6)
		_expect(board._eyes.floor_at(point).distance_to(before) < 0.02, "so does zooming out")
		await _wheel(_on_screen(board, point), true, 2)
	var middle: Vector2 = board._eyes.middle
	await _wheel(_on_screen(board, middle), true, 20); _expect(is_equal_approx(camera.zoom, 3.0), "the closest zoom is 3")
	await _wheel(_on_screen(board, middle), false, 40); _expect(is_equal_approx(camera.zoom, 0.6), "the widest zoom is 0.6")
	_overview(screen); await _frames(2)
	board = screen._tactics.board
	var plan := _plan(screen).duplicate(true)
	var place: Vector2 = board.square_center(Vector2(5, 6))
	await _drag(_on_screen(board, place), Vector2(80, 40))
	_expect(screen._tactics.board.square_center(Vector2(5, 6)).distance_to(place + Vector2(80, 40)) < 12 and _plan(screen) == plan, "dragging the floor moves the board with the pointer and chooses nothing")
	board = screen._tactics.board
	place = board.square_center(Vector2(5, 6))
	await _drag(_on_screen(board, board.creature_rect("enemy-1").get_center()), Vector2(-80, -40))
	_expect(screen._tactics.board.square_center(Vector2(5, 6)).distance_to(place) > 50 and not is_instance_valid(screen._tactics._popup) and _plan(screen) == plan, "a drag that starts on a figure moves the board and does not select it")
	board = screen._tactics.board
	await _click_at(_on_screen(board, board.creature_rect("enemy-1").get_center()))
	_expect(_find(screen, "battle.tactics.intent.pursue") != null, "the next click on the figure selects it again")

func _degrees(screen) -> float: return rad_to_deg(screen._tactics.camera.turn)

## Waits for a turn by key to end.
func _turned(screen) -> void:
	var deadline := Time.get_ticks_msec() + 4000
	while screen._tactics.camera.moving() and Time.get_ticks_msec() < deadline: await process_frame
	await _frames(3)

## Holding the right button turns the board; Q, E and F do it by key.
func _ink_turn() -> void:
	var screen = await _ink_battle(["tactics_bell_diver", "tactics_drowned_regent"], "turn", "doorway")
	var tactics = screen._tactics
	var plan := _plan(screen).duplicate(true)
	var middle: Vector2 = tactics.board._eyes.middle
	var there: Vector3 = tactics.board._eyes.floor_at(middle)
	var near: Vector2 = tactics.board.square_center(Vector2(6, 8))
	var across := Vector2(160, 0)
	await _drag(_on_screen(tactics.board, near), across, MOUSE_BUTTON_RIGHT)
	_expect(absf(_degrees(screen) + 41.0) < 6.0, "dragging with the right button turns the board: %.0f degrees" % _degrees(screen))
	_expect(tactics.board.square_center(Vector2(6, 8)).x > near.x + 60, "its near edge goes with the pointer")
	_expect(_plan(screen) == plan and not is_instance_valid(tactics._popup), "and nothing is chosen")
	_expect(tactics.board._eyes.floor_at(tactics.board._eyes.middle).distance_to(there) < 0.01 and absf(tactics.board._eyes.middle.x - middle.x) < 0.01, "it turns about the middle of the board")
	var turned: float = tactics.camera.turn
	await _hover(_on_screen(tactics.board, Vector2(700, 200))); await _hover(_on_screen(tactics.board, Vector2(900, 200)))
	_expect(tactics.camera.turn == turned, "after the button is let go the pointer turns nothing")
	await _drag(_on_screen(tactics.board, tactics.board.creature_rect("enemy-1").get_center()), across, MOUSE_BUTTON_RIGHT)
	_expect(_degrees(screen) < rad_to_deg(turned) - 30 and not is_instance_valid(tactics._popup), "a turn can start on a creature and does not select it")
	turned = tactics.camera.turn
	await _drag(_on_screen(tactics.board, Vector2(1480, 660)), -across, MOUSE_BUTTON_RIGHT)
	_expect(tactics.camera.turn > turned + 0.5, "or beside the board")
	turned = tactics.camera.turn
	var card: Control = screen._hand_dock.find_children("*", "BattleCard", true, false)[0]
	await _drag(card.get_global_rect().get_center().min(screen.get_viewport_rect().size - Vector2(4, 4)), across, MOUSE_BUTTON_RIGHT)
	_expect(tactics.camera.turn == turned, "but not on a card in the hand")
	await _drag(_on_screen(tactics.board, middle), across * 2.0, MOUSE_BUTTON_RIGHT, func(): screen._render(true))
	_expect(tactics.camera.turn < turned - 1.3 and not tactics.camera.moving(), "a turn goes on when the screen is rebuilt under it: %.0f degrees" % _degrees(screen))
	for i in 8: await _drag(_on_screen(tactics.board, middle), across, MOUSE_BUTTON_RIGHT)
	_expect(absf(tactics.camera.turn) <= PI + 0.001 and tactics.board._eyes.floor_at(tactics.board._eyes.middle).distance_to(there) < 0.02, "the board turns all the way round and stays in place")

	# By key: the next side, twice quickly, and the front again.
	await _key(KEY_F); await _turned(screen)
	_expect(tactics.camera.turn == 0.0 and tactics.board._eyes.floor_at(middle).distance_to(there) < 0.01, "F brings back the front exactly: %.3f" % tactics.camera.turn)
	await _key(KEY_E); await _turned(screen)
	_expect(is_equal_approx(tactics.camera.turn, PI * 0.5), "E turns it a quarter: %.0f degrees" % _degrees(screen))
	await _key(KEY_Q); await _key(KEY_Q); await _turned(screen)
	_expect(is_equal_approx(tactics.camera.turn, -PI * 0.5), "Q twice turns it half round the other way: %.0f degrees" % _degrees(screen))
	await _key(KEY_Q); await _turned(screen)
	_expect(is_equal_approx(absf(tactics.camera.turn), PI), "and once more shows it from behind")
	_expect(tactics.inspection().camera.turn in [180, -180], "the inspector reports the turn")

	# What was drawn for the front is right from behind too.
	var stage = tactics._stage
	await _frames(3)
	_expect(stage.board.props[Vector2i(5, 3)].node.position.y < -0.7 and stage.board.props[Vector2i(5, 5)].node.position.y > -0.05, "from behind the wall is broken down on this side of the way through")
	for id in ["enemy-1", "enemy-2"]:
		var body = stage.actors[id].body
		_expect(absf(angle_difference(body.rotation.y, body.yaw_to(stage.actors[ME].place - stage.actors[id].place))) < 0.05, "%s faces its foe, wherever the viewer is" % id)
	var stranger := INK_ACTOR.new("stranger", "somebody_new")
	stranger.turn = tactics.camera.turn; stranger.tick(0.1, Vector3.ZERO, false, Vector3.RIGHT)
	_expect(stranger.model.is_empty() and is_equal_approx(stranger.body.rotation.y, tactics.camera.turn), "but a fighter that is still a picture is turned to the viewer")
	stranger.body.free()
	var order: Array = tactics.board.tokens.keys()
	order.sort_custom(func(a, b): return tactics.board.tokens[a].get_index() < tactics.board.tokens[b].get_index())
	var nearness: Array = order.map(func(id): return -float(tactics.board.creatures[id].square.y))
	var sorted := nearness.duplicate(); sorted.sort()
	_expect(nearness == sorted, "whoever stands nearer to the viewer is picked first")
	await _key(KEY_F); await _turned(screen)
	_expect(stage.board.props[Vector2i(5, 5)].node.position.y < -0.7 and stage.board.props[Vector2i(5, 3)].node.position.y > -0.05, "and from the front on the other")

	# The turn is kept for the battle; the flat grid knows none.
	await _key(KEY_E); await _turned(screen)
	tactics.set_drawn(false); await _frames(4)
	var pan: Vector2 = tactics.pan
	await _key(KEY_E); await _drag(_on_screen(tactics.board, tactics.board.square_center(Vector2(6, 6))), Vector2(60, 0), MOUSE_BUTTON_RIGHT)
	_expect(is_equal_approx(tactics.camera.turn, PI * 0.5) and tactics.pan.distance_to(pan) > 20, "on the flat grid the right button still moves the board and no key turns it")
	tactics.set_drawn(true); await _frames(4)
	_expect(is_equal_approx(tactics.board._eyes.turn, PI * 0.5), "the drawn grid comes back as it was turned")

## Drags a slider's knob to a share of its way.
func _slide(slider: HSlider, share: float) -> void:
	var rect := slider.get_global_rect().grow_individual(-8, 0, -8, 0)
	var now := inverse_lerp(slider.min_value, slider.max_value, slider.value)
	await _drag(Vector2(rect.position.x + rect.size.x * now, rect.get_center().y), Vector2(rect.size.x * (share - now), 0))

## Zooming in brings the camera down behind the fighters; the player can set
## the angle by hand and with the sliders, and it is remembered.
func _ink_angle() -> void:
	var enemies := ["tactics_bell_diver", "tactics_drowned_regent"]
	var screen = await _ink_battle(enemies, "angle", "pillar_hall")
	var tactics = screen._tactics
	var camera = tactics.camera
	var start: Dictionary = tactics.INK_CAMERA.START
	var middle: Vector2 = tactics.board._eyes.middle
	_expect(is_equal_approx(tactics.board._eyes.angle, start.far), "the overview looks down %.0f degrees" % start.far)
	var seen: Array = [tactics.board._eyes.angle]
	for i in 11: await _wheel(_on_screen(tactics.board, middle), true); seen.append(tactics.board._eyes.angle)
	var falling := range(1, seen.size()).all(func(i): return seen[i] <= seen[i - 1])
	_expect(falling and is_equal_approx(seen[-1], start.near) and start.near < start.far - 10, "zooming in brings it down step by step to %.0f degrees: %s" % [start.near, seen.map(func(v): return roundi(v))])
	var head: Vector2 = tactics.board._eyes.project(camera.focus + Vector3.UP * 2.0)
	_expect(head.y > 20 and head.y < middle.y, "at the closest zoom a fighter in the middle keeps its head on the screen")

	# By hand: up and down tilts, sideways turns, never both at once.
	var plan := _plan(screen).duplicate(true)
	await _drag(_on_screen(tactics.board, middle), Vector2(18, 90), MOUSE_BUTTON_RIGHT)
	_expect(camera.angle() > start.near + 8 and camera.turn == 0.0 and _plan(screen) == plan, "dragging down with the right button looks more from above and does not turn: %.0f degrees" % camera.angle())
	_expect(is_equal_approx(camera.far, start.far), "the overview keeps its own angle")
	var close: float = camera.near
	await _drag(_on_screen(tactics.board, middle), Vector2(120, 30), MOUSE_BUTTON_RIGHT)
	_expect(is_equal_approx(camera.near, close) and camera.turn < -0.3, "dragging sideways turns and keeps the angle")
	_expect(_all_squares_right(screen), "and every square is picked where it is drawn")

	# With the sliders, over the running battle.
	_overview(screen)
	_expect(await _press(screen, "battle.tactics.camera"), "the camera's button is on the screen")
	await _frames(3)
	var panel: Control = tactics._panel
	var viewport: Rect2 = screen.get_viewport_rect()
	_expect(is_instance_valid(panel) and viewport.encloses(panel.get_global_rect()) and _squares_under(tactics.board, [panel]).is_empty() and panel.get_global_rect().end.y < 700, "its sliders stand beside the board, clear of the dice: %s" % (panel.get_global_rect() if is_instance_valid(panel) else "none"))
	await _slide(_find(screen, "battle.tactics.camera.angle"), 0.5)
	_expect(absf(camera.far - 45.0) < 3.0 and is_equal_approx(camera.near, close) and is_equal_approx(tactics.board._eyes.angle, camera.far), "the angle's slider moves the camera at once: %.1f" % camera.far)
	await _slide(_find(screen, "battle.tactics.camera.zoom"), 1.0)
	_expect(is_equal_approx(camera.zoom, 3.0) and is_equal_approx(tactics.board._eyes.angle, close), "so does the zoom's")
	await _slide(_find(screen, "battle.tactics.camera.lens"), 0.6)
	_expect(camera.lens > 28 and _all_squares_right(screen), "and the depth's, and squares are still picked right: %.0f" % camera.lens)
	await _wheel(_on_screen(tactics.board, middle), false, 5)
	_expect(absf(_find(screen, "battle.tactics.camera.zoom").value - camera.zoom) < 0.02 and absf(_find(screen, "battle.tactics.camera.angle").value - camera.angle()) < 0.5, "the sliders follow the wheel")
	screen._render(true); await _frames(4)
	_expect(is_instance_valid(tactics._panel) and tactics._panel.is_visible_in_tree(), "they stay open when the screen is rebuilt")
	var turned: float = camera.turn
	await _drag(tactics._panel.get_global_rect().get_center() + Vector2(0, 60), Vector2(80, 0), MOUSE_BUTTON_RIGHT)
	_expect(camera.turn == turned, "the board is not turned through them")
	var numbers: Dictionary = camera.numbers()
	screen.queue_free(); await _frames(3)
	screen = await _ink_battle(enemies, "angle-again", "pillar_hall"); tactics = screen._tactics
	_expect(tactics.camera.numbers() == numbers, "the next battle remembers the angles: %s" % [tactics.camera.numbers()])
	# An overview angle saved before the game's own one changed gives way to it, once.
	var older := ConfigFile.new(); older.load(WorkspacePaths.persistent_file("battle_preferences.cfg"))
	older.set_value("tactics", "camera", {"far": 37.7, "near": 17.3, "lens": 26.0}); older.save(WorkspacePaths.persistent_file("battle_preferences.cfg"))
	screen.queue_free(); await _frames(3)
	screen = await _ink_battle(enemies, "angle-older", "pillar_hall"); tactics = screen._tactics
	_expect(is_equal_approx(tactics.camera.far, start.far) and is_equal_approx(tactics.camera.near, 17.3) and is_equal_approx(tactics.camera.lens, 26.0), "a new start angle shows in spite of an older saved one, and the rest stays: %s" % [tactics.camera.numbers()])
	await _press(screen, "battle.tactics.camera"); await _press(screen, "battle.tactics.camera.reset"); await _frames(3)
	var saved := ConfigFile.new(); saved.load(WorkspacePaths.persistent_file("battle_preferences.cfg"))
	_expect(tactics.camera.numbers() == start and not saved.has_section_key("tactics", "camera"), "Start values brings back the game's own")
	await _press(screen, "battle.tactics.camera.close"); await _frames(3)
	_expect(tactics.panel_open.is_empty() and _find(screen, "battle.tactics.camera.angle") == null, "and Close puts them away")

## The game works from every side: squares, figures, zoom, moving the board.
func _ink_sides() -> void:
	var screen = await _ink_battle(["tactics_bell_diver"], "sides", "open_field")
	for degrees in [90, 200, 315, 45]:
		var tactics = screen._tactics
		_overview(screen)
		tactics.board.turn_to(deg_to_rad(degrees)); await _frames(3)
		var board = tactics.board
		_expect(_all_squares_right(screen), "seen from %d degrees every square is picked where it is drawn, and its inspector id sits there" % degrees)
		var goal := Vector2i(3, 2) if _planned(screen) != Vector2i(3, 2) else Vector2i(4, 7)
		await _click_at(_on_screen(board, board.square_center(Vector2(goal)))); await _settle(screen); board = screen._tactics.board
		_expect(_planned(screen) == goal and is_equal_approx(screen._tactics.board._eyes.turn, tactics.camera.turn), "a click plans to move to %s, and the board stays turned" % goal)
		await _click_at(_on_screen(board, board.creature_rect("enemy-1").get_center()))
		_expect(_find(screen, "battle.tactics.intent.pursue") != null, "a click on the Bell Diver selects it")
		tactics.hide_popup()
		var spots := _behind(screen, "enemy-1")
		_expect(spots.has("body"), "it hides floor behind it from here too")
		if spots.has("body"):
			goal = board.square_at(spots.body)
			await _click_at(_on_screen(board, spots.body)); await _press(screen, "battle.tactics.intent.behind"); await _settle(screen); board = screen._tactics.board
			_expect(_planned(screen) == goal, "which can be chosen: %s" % goal)
		var point: Vector2 = board._eyes.project(Vector3(1.5, 0, -1.0))
		var before: Vector3 = board._eyes.floor_at(point)
		await _wheel(_on_screen(board, point), true, 4)
		_expect(tactics.camera.zoom > 1.0 and board._eyes.floor_at(point).distance_to(before) < 0.02, "zooming keeps the floor under the pointer")
		await _drag(_on_screen(board, board.square_center(Vector2(6, 4))), Vector2(60, 30))
		_expect(board._eyes.floor_at(point).distance_to(before) > 0.3, "the left button still moves the board")
		_expect(_all_squares_right(screen), "close up, low above the floor, every square is still picked where it is drawn")
		var held: Vector2 = board._eyes.project(tactics.camera.focus)
		board.turn_to(tactics.camera.turn + 0.5)
		var after: Vector2 = board._eyes.project(tactics.camera.focus)
		_expect(absf(held.x - board._eyes.middle.x) < 1 and absf(after.x - board._eyes.middle.x) < 1 and absf(after.y - held.y) < 12, "and the next turn goes about the new middle, %.1f pixels off" % absf(after.y - held.y))

## Every figure, name and badge stays on the screen from every side.
func _ink_room(size: Vector2i) -> void:
	root.size = size
	var all := ["tactics_ribbon_eel", "tactics_bell_diver", "tactics_brine_mask", "tactics_drowned_regent"]
	for arena in ["pillar_hall", "doorway"]:
		for enemies in [all, all.slice(1, 2)]:
			var screen = await _ink_battle(enemies, "sides-%s-%d-%d" % [arena, enemies.size(), size.x], arena)
			var viewport: Rect2 = screen.get_viewport_rect()
			var outside: Array = []
			for degrees in range(0, 360, 45):
				screen._tactics.board.turn_to(deg_to_rad(degrees)); await _frames(4)
				var board = screen._tactics.board
				for control in screen.find_children("*", "Control", true, false):
					var id := str(control.get_meta("inspection_id", ""))
					if (id.begins_with("battle.tactics.creature.") or id.begins_with("battle.tactics.badge.")) and control.is_visible_in_tree() and not viewport.encloses(control.get_global_rect()): outside.append("%s at %d: %s" % [id, degrees, control.get_global_rect()])
				for id in board.creatures:
					var name := Rect2(board.label_spot(board.creatures[id].square) + Vector2(-60, -6), Vector2(120, 34))
					if not Rect2(0, 60, 1920, 1020).encloses(name): outside.append("the name of %s at %d: %s" % [id, degrees, name])
				var clash := _badges_clear(screen)
				if not clash.is_empty(): outside.append("%d: %s" % [degrees, clash])
			_expect(outside.is_empty(), "%s with %d enemies at %d wide: from eight sides every figure, name and badge is on the screen and clear %s" % [arena, enemies.size(), size.x, outside])
			screen.queue_free(); await _frames(3)

## On every screen the game keeps its shape (black bars beside or above it, never
## stretched) and the 3D picture has a dot for every dot of the screen: drawn at
## the design size and blown up, the models look like behind fogged glass.
func _ink_screens() -> void:
	var screen = await _ink_battle(["tactics_ribbon_eel", "tactics_bell_diver", "tactics_brine_mask", "tactics_drowned_regent"], "screens")
	var tactics = screen._tactics
	for look in [["HD", Vector2i(1920, 1080)], ["a small window", Vector2i(1280, 720)], ["1440p", Vector2i(2560, 1440)], ["a MacBook", Vector2i(3456, 2234)], ["4K", Vector2i(3840, 2160)], ["a 49 inch ultrawide", Vector2i(5120, 1440)], ["a 57 inch ultrawide", Vector2i(7680, 2160)], ["an upright screen", Vector2i(1440, 2560)], ["8K", Vector2i(7680, 4320)]]:
		root.size = look[1]
		var grown := minf(look[1].x / 1920.0, look[1].y / 1080.0)
		for zoom in [1.0, 3.0]:
			tactics.camera.zoom = zoom; tactics.board.layout(); await _frames(4)
			var board = tactics.board
			var view: SubViewport = tactics._stage.view
			var scale: Vector2 = root.get_final_transform().get_scale()
			var wanted: Vector2 = board._picture.size * grown
			var corner: Vector2 = board._picture.position * grown
			_expect(root.get_visible_rect().size.is_equal_approx(Vector2(1920, 1080)) and absf(scale.x - grown) < 0.002 and absf(scale.y - grown) < 0.002, "%s at %.0f×: the game keeps its shape, %.2f times as large both ways" % [look[0], zoom, scale.x])
			_expect((Vector2(view.size) - wanted).abs() < Vector2.ONE * 1.5 and (corner - corner.round()).abs() < Vector2.ONE * 0.05, "its picture has a dot for every dot of the screen: %s for %s" % [view.size, wanted.round()])
			var drawn := view.size.x * view.size.y * view.scaling_3d_scale * view.scaling_3d_scale
			_expect(drawn < 9.0e6 and (view.scaling_3d_scale >= 1.0 or look[0] == "8K"), "and %.1f million dots are drawn for it, %.2f a side" % [drawn / 1e6, view.scaling_3d_scale])
		_expect(_all_squares_right(screen), "and every square is picked where it is drawn")

## The squares with a corner or their middle under one of these controls.
func _squares_under(board, controls: Array) -> Array:
	var under: Array = []
	for control in controls:
		var rect: Rect2 = board.get_global_transform_with_canvas().affine_inverse() * control.get_global_rect()
		for key in board._square_marks:
			var points: Array = [board.square_center(Vector2(key))] + Array(board._eyes.corners(Vector2(key)))
			if points.any(func(point): return rect.has_point(point)): under.append([key, str(control.name)])
	return under

## The board fills the space between the panels from every side and at every
## angle, and no square, head or name is ever under one of them.
func _ink_space() -> void:
	var screen = await _ink_battle(["tactics_ribbon_eel", "tactics_bell_diver", "tactics_brine_mask", "tactics_drowned_regent"], "space")
	var tactics = screen._tactics
	var board = tactics.board
	var panels: Array = [screen._root.get_node("PlayerControlsFrame"), screen._root.get_node("PhaseRail"), screen._root.get_node("BattleUtilities"), screen._player_profile_dock]
	panels.append_array(screen._actor_profiles.values())
	for id in ["battle.tactics.camera", "battle.tactics.colour", "battle.tactics.sizes"]: panels.append(_find(screen, id))
	var free: Rect2 = board.FREE_AREA
	for angle in [25.0, 37.7, 44.0, 60.0, 78.0]:
		tactics.camera.far = angle
		var under: Array = []; var outside: Array = []; var widest := 0.0; var tallest := 0.0; var step := 0.0; var last := -1.0
		for degrees in 361:
			board.turn_to(deg_to_rad(degrees))
			if last >= 0.0: step = maxf(step, absf(board.cell_size() / last - 1.0))
			last = board.cell_size()
			if degrees % 5 != 0: continue
			under.append_array(_squares_under(board, panels).map(func(found): return found + [degrees]))
			for corner in [Vector2(0, 0), Vector2(11, 0), Vector2(11, 8), Vector2(0, 8)]:
				var head: float = board._eyes.project(board._eyes.at(corner) + Vector3.UP * 1.9).y
				var name: float = board.label_spot(corner).y + 30
				if head < 0 or name > 782 or (name > 712 and board.label_spot(corner).x < 442): outside.append([degrees, corner, head, name])
			var floor: Rect2 = board.grid_rect()
			if degrees == 0: widest = floor.size.x; tallest = floor.size.y
		_expect(under.is_empty(), "at %.0f° no square is under a panel from any side %s" % [angle, under.slice(0, 4)])
		_expect(outside.is_empty(), "and every head and name has its place %s" % [outside.slice(0, 4)])
		_expect(widest > free.size.x - 4 or tallest > free.size.y - 200, "the board fills the space: %.0f × %.0f" % [widest, tallest])
		_expect(step < 0.03, "its size changes little by little as it turns: %.1f%% a degree at most" % (step * 100))
	tactics.camera.use(tactics.INK_CAMERA.START); board.turn_to(0.0)
	_expect(board.grid_rect().size.x > 1480, "at the start the front edge is %.0f of 1920 wide" % board.grid_rect().size.x)
	# Coming closer grows it steadily, though the lens changes on the way.
	var sizes: Array = []
	for i in 41: tactics.camera.zoom = lerpf(0.6, 3.0, i / 40.0); board.layout(); sizes.append(board.cell_size())
	_expect(range(1, 41).all(func(i): return sizes[i] > sizes[i - 1]), "every step closer makes it larger: %.0f to %.0f" % [sizes[0], sizes[-1]])

## A pillar before somebody turns to glass, all of it smoothly, and is whole
## again when nobody is behind it; its shadow and the square it takes stay.
func _ink_glass() -> void:
	var screen = await _ink_battle(["tactics_bell_diver"], "glass")
	var board = screen._tactics.board
	var stage = screen._tactics._stage
	var pillar := Vector2i(-1, -1)
	for square in stage.board.props:
		if square.y > 1 and stage.board.kind(square.x, square.y - 1) == "floor" and (pillar.x < 0 or absi(square.x - 6) < absi(pillar.x - 6)): pillar = square
	var stone: MeshInstance3D = stage.board.props[pillar].node.find_children("*", "MeshInstance3D", true, false)[0]
	var solid := stone.material_override
	var lowest := func() -> float: return stage._see.get(pillar, 1.0)
	screen._tactics.camera.far = 25.0; screen._tactics.camera.focus = board._eyes.at(Vector2(pillar))
	for id in board.creatures: board.creatures[id].square = Vector2(0, 8)
	board.layout(); await create_timer(0.8).timeout
	_expect(stone.material_override == solid and lowest.call() == 1.0, "a pillar nobody is behind is solid")
	board.creatures[ME].square = Vector2(pillar) + Vector2(0, -1)
	var before := 1.0; var jump := 0.0
	for i in 90:
		await create_timer(0.01).timeout
		jump = maxf(jump, before - lowest.call()); before = lowest.call()
	_expect(before < 0.35 and stone.material_override != solid, "it turns to glass before the hero, %.2f of it are left" % before)
	_expect(stone.material_override.next_pass.render_priority > stone.material_override.render_priority and stone.get_parent().get_children().any(func(node): return node is MeshInstance3D and node.visible and node.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY), "its back does not show through its front, and its shadow stays")
	_expect(jump < 0.35, "and nothing jumps: at most %.2f from one look to the next" % jump)
	# Walking past the pillar with the camera: how much it covers changes little by little.
	var last := -1.0; var step := 0.0
	for i in 361:
		board.turn_to(deg_to_rad(i)); board.layout()
		var covers: float = board._eyes.covered(board._eyes.at(board.creatures[ME].square) + Vector3.UP * 0.4, stage.board.at(pillar.x, pillar.y), 1.25)
		if last >= 0.0: step = maxf(step, absf(covers - last))
		last = covers
	_expect(step > 0.0 and step < 0.15, "all the way round it changes by at most %.2f a degree" % step)
	board.turn_to(0.0); board.creatures[ME].square = Vector2(0, 8); await create_timer(0.8).timeout
	_expect(stone.material_override == solid and lowest.call() == 1.0, "and it is solid again when the hero has left")

## A hall has walls on all four sides. Whatever the camera does, none that
## stands between it and a square is more than a breath on glass, all others
## are solid, and none jumps. The open places have ruins, by the same rules.
func _ink_walls() -> void:
	var screen = await _ink_battle(["tactics_bell_diver"], "walls")
	var tactics = screen._tactics
	var board = tactics.board
	var stage = tactics._stage
	var hall = stage.board.walls
	_expect(stage.walled() and hall.walls.size() == 4 and hall.corners.size() == 4, "the Pillar Hall has walls on four sides")
	await create_timer(0.2).timeout
	var left := func() -> Array: return hall.walls.map(func(wall): return snappedf(wall.see, 0.01))
	var solid := func(part: Dictionary) -> bool: return part.body.material_override == part.body.get_meta("stone")
	_expect(left.call() == [1.0, 1.0, 0.0, 1.0] and hall.walls.map(solid) == [true, true, false, true], "from the front the near wall is glass and the others are stone %s" % [left.call()])
	var glass: ShaderMaterial = hall.walls[2].body.material_override
	_expect(glass.next_pass != null and glass.next_pass.render_priority >= glass.render_priority and glass.render_priority > stage.board.GHOSTS + 101, "its far side does not show through its near one, and it is drawn over the glass pillars")
	_expect(board.square_at(board._eyes.project(Vector3(0, 0, -hall.half.y))).x < 0 and _all_squares_right(screen), "the walls take no square and every square is still picked where it is drawn")
	# Every wall against every square, all the way round, near and far, steep and low.
	var thickest := 0.0; var gone := 0; var step := 0.0; var most := 0
	for look in [[1.0, 30.0, Vector2(5.5, 4)], [1.0, 12.0, Vector2(5.5, 4)], [1.0, 60.0, Vector2(5.5, 4)], [0.6, 30.0, Vector2(5.5, 4)], [1.7, 30.0, Vector2(9, 6)], [3.0, 30.0, Vector2(1, 1)], [3.0, 30.0, Vector2(11, 4)]]:
		tactics.camera.zoom = look[0]; tactics.camera.far = look[1]; tactics.camera.focus = board._eyes.at(look[2])
		var last: Array = []
		for degrees in 361:
			tactics.camera.turn = deg_to_rad(degrees); board._aim()
			var eye: Vector3 = board._eyes.eye
			var now: Array = hall.walls.map(func(wall): return hall.left_of(wall.way, board._eyes))
			for i in 4:
				if not last.is_empty(): step = maxf(step, absf(now[i] - last[i]))
				var way: Vector3 = hall.walls[i].way
				var far_off: float = hall.half.x if absf(way.x) > 0.5 else hall.half.y
				var hides := false
				if eye.dot(way) > far_off:
					for y in 9:
						for x in 12:
							var point: Vector3 = board._eyes.at(Vector2(x, y)) + Vector3.UP * 0.4
							var where := eye.lerp(point, (eye.dot(way) - far_off) / (eye.dot(way) - point.dot(way)))
							if where.y < hall.HIGH and absf(where.x) <= hall.half.x + 0.01 and absf(where.z) <= hall.half.y + 0.01: hides = true
				if hides: thickest = maxf(thickest, now[i]); gone += 1
			most = maxi(most, now.filter(func(v): return v < 0.5).size()); last = now
	_expect(gone > 2000 and thickest < 0.2, "a wall before a square is never more than %.2f of itself (%d looks through one)" % [thickest, gone])
	_expect(most == 2, "never more than two walls are glass at a time: %d" % most)
	_expect(step < 0.45, "walking round, a wall changes by at most %.2f a degree" % step)
	_overview(screen); tactics.camera.use(tactics.INK_CAMERA.START); board.layout(); await create_timer(0.6).timeout
	# Turned by key: it fades over some frames and comes back.
	var jump := 0.0; var before: float = hall.walls[1].see
	await _key(KEY_E)
	for i in 160:
		await create_timer(0.01).timeout
		jump = maxf(jump, absf(before - hall.walls[1].see)); before = hall.walls[1].see
	_expect(left.call() == [1.0, 0.0, 1.0, 1.0] and jump < 0.5, "a quarter turn makes the next wall glass and the last one stone again %s, by at most %.2f at once" % [left.call(), jump])
	await _key(KEY_F); await create_timer(1.2).timeout
	_expect(left.call() == [1.0, 1.0, 0.0, 1.0], "and back at the front it is as before")
	tactics.set_coloured(false); await create_timer(0.8).timeout
	_expect(hall.mats.all(func(mat): return is_zero_approx(mat.get_shader_parameter("col"))), "without colour the walls are pen drawings too")
	tactics.set_coloured(true)
	screen.queue_free(); await _frames(4)
	screen = await _ink_battle(["tactics_bell_diver"], "walls-door", "doorway")
	_expect(screen._tactics._stage.walled() and screen._tactics._stage.board.props.has(Vector2i(5, -1)) and screen._tactics._stage.board.props.has(Vector2i(5, 9)), "the Doorway is a hall too, and its middle wall runs on into the walls round it")
	screen.queue_free(); await _frames(4)
	# Under the open sky: what is left of the walls, by the same rules.
	for place in [["open_field", "field", {}], ["swamp_crossing", "swamp", {0: Vector2(-2, 2), 2: Vector2(-2, 2)}]]:
		screen = await _ink_battle(["tactics_bell_diver"], "walls-" + place[1], place[0]); await create_timer(0.2).timeout
		tactics = screen._tactics; board = tactics.board; stage = tactics._stage; hall = stage.board.walls
		left = func() -> Array: return hall.walls.map(func(wall): return snappedf(wall.see, 0.01))
		_expect(stage.walled() and hall.walls.size() == 4 and hall.corners.size() == 4 and tactics._surroundings() == place[1], "%s has ruins on four sides and still sounds like the %s" % [place[0], place[1]])
		_expect(hall._gaps == place[2], "the swamp runs out under them, and only the swamp: %s" % [hall._gaps])
		_expect(left.call() == [1.0, 1.0, 0.0, 1.0] and hall.walls.map(solid) == [true, true, false, true], "the near ruin is glass and the others are stone %s" % [left.call()])
		_expect(hall.walls.all(func(wall): return wall.body.get_child_count() == 1 and (wall.body.get_child(0).material_override == wall.body.get_child(0).get_meta("stone")) == solid.call(wall)), "the grass and the roots go with their stone")
		_expect(hall.tall > 3.0 and hall.tall < 5.0 and _all_squares_right(screen), "they take no square (%.1f squares tall)" % hall.tall)
		await _key(KEY_E); await create_timer(1.4).timeout
		_expect(left.call() == [1.0, 0.0, 1.0, 1.0], "a quarter turn makes the next one glass %s" % [left.call()])
		tactics.set_coloured(false); await create_timer(0.8).timeout
		_expect(hall.mats.all(func(mat): return is_zero_approx(mat.get_shader_parameter("col"))), "and they have no colour without colour")
		tactics.set_coloured(true)
		if place[1] == "field": screen.queue_free(); await _frames(4)

## The creatures' sizes can be changed while playing, by slider and by step, and
## are remembered; only the look changes, and picking follows it.
func _ink_sizes() -> void:
	var enemies := ["tactics_bell_diver", "tactics_bell_diver", "tactics_drowned_regent"]
	var screen = await _ink_battle(enemies, "sizes", "open_field")
	var tactics = screen._tactics
	var stage = tactics._stage
	await _frames(3)
	var own: Dictionary = {}
	for id in stage.actors: own[id] = stage.actors[id].height
	var share := func(on: Node, id: String) -> float: return on.actors[id].height / own[id]
	var plan := _plan(screen).duplicate(true)
	_expect(await _press(screen, "battle.tactics.camera") and await _press(screen, "battle.tactics.sizes"), "the sizes have a button under the round")
	await _frames(3)
	var panel: Control = tactics._panel
	_expect(tactics.panel_open == "sizes" and _find(screen, "battle.tactics.camera.angle") == null, "they take the camera controls' place")
	_expect(screen.get_viewport_rect().encloses(panel.get_global_rect()) and _squares_under(tactics.board, [panel]).is_empty() and panel.get_global_rect().end.y < 700, "beside the board, clear of the dice: %s" % panel.get_global_rect())
	var said := func() -> String: return " | ".join(panel.find_children("*", "Label", true, false).map(func(line): return line.text))
	_expect(said.call().contains("Blade Warden (you)") and said.call().count("Bell Diver") == 1 and said.call().contains("Drowned Regent") and said.call().contains("Bell Diver | 100% · 1.7"), "each kind has one row with its size: %s" % said.call())
	var board = tactics.board
	var before: Rect2 = board.creature_rect("enemy-1")
	await _slide(_find(screen, "battle.tactics.sizes.bell-diver"), 1.0)
	_expect(is_equal_approx(share.call(stage, "enemy-1"), 2.0) and is_equal_approx(share.call(stage, "enemy-2"), 2.0) and share.call(stage, ME) == 1.0 and share.call(stage, "enemy-3") == 1.0, "the slider doubles both Bell Divers and nobody else: %s" % said.call())
	var after: Rect2 = board.creature_rect("enemy-1")
	_expect(is_equal_approx(stage.actors["enemy-1"].body.scale.y, 0.828 * 2.0) and after.size.y > before.size.y * 1.6 and absf(after.end.y - before.end.y) < 2.0, "it stands on its square as before, twice as tall: %s, then %s" % [before, after])
	# The whole of it is on the picture, also in the far row, and is what a click finds.
	for id in board.creatures: board.creatures[id].square = {ME: Vector2(1, 8), "enemy-1": Vector2(5, 0), "enemy-2": Vector2(9, 5), "enemy-3": Vector2(9, 8)}[id]
	board.layout(); await _frames(4)
	var far: Rect2 = board.creature_rect("enemy-1")
	_expect(board._picture.position.y <= maxf(0.0, far.position.y) and board._picture.position.x < far.position.x and board._picture.end.x > far.end.x, "nothing of it is cut off: %s in %s" % [far, board._picture])
	var middle: Vector2 = far.get_center()
	_expect(board.on_body("enemy-1", middle) and range(1, 8).filter(func(i): return board.on_body("enemy-1", Vector2(middle.x, lerpf(far.position.y, far.end.y, 0.2 + i * 0.08)))).size() > 4, "a click finds its larger body")
	_expect(_all_squares_right(screen) and _plan(screen) == plan, "every square is still picked where it is drawn, and the plan is untouched")
	var steps: float = stage.actors["enemy-1"].body.stride("walk", 1.0)
	await _press(screen, "battle.tactics.sizes.bell-diver.less"); await _frames(2)
	_expect(is_equal_approx(share.call(stage, "enemy-1"), 1.95) and stage.actors["enemy-1"].body.stride("walk", 1.0) >= steps, "− makes it 5%% smaller: %s" % said.call())
	await _press(screen, "battle.tactics.sizes.everyone.more"); await _press(screen, "battle.tactics.sizes.everyone.more"); await _frames(2)
	_expect(is_equal_approx(share.call(stage, "enemy-1"), 2.0) and is_equal_approx(share.call(stage, ME), 1.1) and is_equal_approx(share.call(stage, "enemy-3"), 1.1), "+ for everyone makes all larger, up to twice the size: %s" % said.call())
	await _slide(_find(screen, "battle.tactics.sizes.bell-diver"), 0.2)
	screen._render(true); await _frames(4)
	var set_to: float = share.call(stage, "enemy-1")
	_expect(absf(set_to - 0.8) < 0.05 and is_instance_valid(tactics._panel) and tactics._panel.is_visible_in_tree(), "it can be made smaller too, and the controls stay when the screen is rebuilt: %.2f" % set_to)
	screen.queue_free(); await _frames(3)
	screen = await _ink_battle(["tactics_bell_diver"], "sizes-again", "open_field"); tactics = screen._tactics; stage = tactics._stage; await _frames(3)
	_expect(is_equal_approx(share.call(stage, "enemy-1"), set_to) and is_equal_approx(share.call(stage, ME), 1.1), "the next battle remembers them: %s" % [tactics.sizes])
	await _press(screen, "battle.tactics.sizes"); await _press(screen, "battle.tactics.sizes.reset"); await _frames(3)
	var saved := ConfigFile.new(); saved.load(WorkspacePaths.persistent_file("battle_preferences.cfg"))
	_expect(share.call(stage, "enemy-1") == 1.0 and share.call(stage, ME) == 1.0 and saved.get_value("tactics", "sizes", {}).keys() == ["drowned-oracle"], "Start values brings back the game's own for everyone here and keeps those of the absent")
	await _press(screen, "battle.tactics.sizes.close"); await _frames(3)
	_expect(tactics.panel_open.is_empty() and _find(screen, "battle.tactics.sizes.reset") == null, "and Close puts them away")
	# Sized while it was still a picture: its model keeps that share.
	screen.queue_free(); await _frames(3)
	saved.set_value("tactics", "sizes", {"tactics_drowned_regent": 0.6, "bell-diver": 0.828}); saved.save(WorkspacePaths.persistent_file("battle_preferences.cfg"))
	screen = await _ink_battle(["tactics_drowned_regent", "tactics_bell_diver"], "sizes-former", "open_field"); await _frames(3)
	var regent = screen._tactics._stage.actors["enemy-1"]
	_expect(regent.model == "drowned-oracle" and is_equal_approx(regent.body.size, 0.6 * 1.12) and screen._tactics.sizes.keys() == ["drowned-oracle"], "a size chosen for a picture stays when it gets its model, and one that is the game's own by now is forgotten: %s" % [screen._tactics.sizes])
	screen.queue_free(); await _frames(3)
	# The sizes the user settled on; the height counts what lies below the floor.
	screen = await _ink_battle(["tactics_bell_diver", "tactics_brine_mask", "tactics_ribbon_eel", "tactics_drowned_regent"], "sizes-own", "open_field"); await _frames(3)
	stage = screen._tactics._stage; stage.sizes.clear()
	var sizes := {ME: 0.912, "enemy-1": 0.828, "enemy-2": 0.6, "enemy-3": 0.69, "enemy-4": 0.896}
	for id in sizes:
		var actor = stage.actors[id]
		_expect(is_equal_approx(actor.own, sizes[id]), "%s stands %.2f times as large as it was made" % [actor.kind, actor.own])
		var top := 0.0
		for i in actor.spots(): top = maxf(top, (actor.spot(i)[2].y + actor.body.pivot.position.y) * actor.body.size)
		_expect(absf(actor.height - top) < 0.06, "%s is as tall as it says: %.2f, measured %.2f" % [actor.kind, actor.height, top])

## Everything that has a colour has this much of it.
func _tints(screen) -> Array:
	var stage = screen._tactics._stage
	var parts: Array = [stage.board.mats] + stage.actors.values().map(func(actor): return actor.body.mats if not actor.model.is_empty() else [actor.body.m])
	return [stage.tint, stage.fx.col] + parts.map(func(mats): return mats[0].get_shader_parameter("col"))

func _ink_look() -> void:
	var enemies := ["tactics_brine_mask", "tactics_drowned_regent"]
	var screen = await _ink_battle(enemies, "look")
	var tactics = screen._tactics
	_expect(tactics.coloured and tactics._stage.tint == 1.0, "colour is on by default")
	_expect(await _press(screen, "battle.tactics.colour"), "the colour switch is on the screen")
	await create_timer(0.8).timeout
	_expect(not tactics.coloured and _tints(screen).all(func(tint): return tint == 0.0), "it turns the board, the effects and every creature to black and white: %s" % [_tints(screen)])
	var saved := ConfigFile.new(); saved.load(WorkspacePaths.persistent_file("battle_preferences.cfg"))
	_expect(saved.get_value("tactics", "grid_colour", true) == false, "the choice is saved")
	var key := InputEventKey.new(); key.keycode = KEY_C; key.pressed = true; root.push_input(key); await _frames(2)
	await create_timer(0.8).timeout
	_expect(tactics.coloured and _tints(screen).all(func(tint): return tint == 1.0), "the C key brings the colour back")
	await _press(screen, "battle.tactics.colour")
	screen.queue_free(); await _frames(3)
	screen = await _ink_battle(enemies, "look-again"); tactics = screen._tactics
	_expect(not tactics.coloured and tactics._stage.tint == 0.0, "the next battle opens in the remembered look")

	_expect(await _press(screen, "battle.utility.settings") and await _press(screen, "battle.tactics.drawn_grid"), "the settings offer the flat grid")
	await _frames(4)
	_expect(not tactics.board is INK_BATTLEFIELD and not is_instance_valid(tactics._stage), "the flat grid takes the drawn grid's place and the 3D view is gone")
	_expect(_find(screen, "battle.tactics.square.4.4") != null and _find(screen, "battle.tactics.creature.enemy-1") != null and _find(screen, "battle.tactics.colour") == null, "with the same inspector ids and no colour switch")
	if is_instance_valid(screen._utility_panels.get("settings")): screen._utility_panels.settings.hide()
	await _square(screen, 3, 6); await _settle(screen)
	_expect(_planned(screen) == Vector2i(3, 6), "squares are chosen on the flat grid")
	tactics.set_drawn(true); await _frames(4)
	_expect(tactics.board is INK_BATTLEFIELD and tactics._stage.actors.size() == 3, "the drawn grid comes back with everybody on it")
	TACTICS.draw_without_display = false; screen._render(true); await _frames(3)
	_expect(not tactics.board is INK_BATTLEFIELD and tactics.drawn, "without a display that shows 3D the flat grid is used by itself")

func _ink_models() -> void:
	var catalog: Dictionary = TacticsGateway.new(runtime).catalog().get("result", {})
	var offered: Array = (catalog.get("heroes", []) + catalog.get("enemies", [])).map(func(entry): return str(entry.id))
	_expect(offered.size() == 6, "the setup offers six fighters: %s" % [offered])
	for id in offered + ["somebody_new"]:
		var actor := INK_ACTOR.new(id, id)
		var wanted := "" if id == "somebody_new" else str(INK_ACTOR.MODELS.get(id, "?"))
		_expect(actor.model == wanted and actor._samples.size() > 40 and actor.height > 1.0, "%s stands on the grid as %s (%d body points, %.2f squares tall)" % [id, wanted if not wanted.is_empty() else "its picture", actor._samples.size(), actor.height])
		var moves := ["idle", "walk", "attack", "hurt", "death"]
		_expect(moves.all(func(move): return actor.body.has_move(move) and actor.body.length(move) > 0.0), "%s can stand, walk, strike, reel and fall" % id)
		if not wanted.is_empty():
			_expect(["run", "guard"].all(func(move): return actor.body.has_move(move)), "%s can run and stand on guard" % id)
			var pace := func(gait: String) -> float: return actor.body.v3(actor.body.info[gait]).length()
			_expect(pace.call("step_run") > pace.call("step") * 2.0, "%s covers more ground running (%.2f) than walking (%.2f)" % [id, pace.call("step_run"), pace.call("step")])
		actor.body.free()
	for entry in catalog.get("enemies", []) + catalog.get("heroes", []):
		for ability in entry.get("offense", entry.get("abilities", [])):
			var ability_id := str(ability.get("id", ability) if ability is Dictionary else ability)
			if ability_id != "magic_missile" and INK_ROUND.ABILITIES.has(ability_id): _expect(not INK_ROUND.leaves(ability_id).is_empty(), "%s leaves a mark" % ability_id)
	for arena in ["open_field", "doorway", "pillar_hall", "swamp_crossing"]:
		var screen = await _ink_battle(["tactics_ribbon_eel", "tactics_ribbon_eel", "tactics_ribbon_eel", "tactics_drowned_regent"], "models-" + arena, arena)
		var stage = screen._tactics._stage
		_expect(stage.actors.size() == 5 and stage.board != null and not stage.board.mats.is_empty(), "%s is built with a hero and four enemies" % arena)
		var eels := ["enemy-1", "enemy-2", "enemy-3"].map(func(id): return stage.actors[id].body)
		_expect(eels.all(func(eel): return eel.body.mesh == eels[0].body.mesh), "three Ribbon Eels share one mesh")
		var places := {}
		for id in stage.actors: places[stage.actors[id].place.snapped(Vector3.ONE * 0.01)] = true
		_expect(places.size() == 5, "everybody stands on a square of their own")
		if arena == "open_field": _ink_lamp(stage)
		screen.queue_free(); await _frames(3)

## The Drowned Oracle's light falls on its own body: a little at rest, more when it strikes, none once it is dead.
func _ink_lamp(stage) -> void:
	stage.set_process(false)
	var oracle = stage.actors["enemy-4"].body
	var shines := func(body, move: String, t: float) -> float:
		body.seek(move, t, t); var lamp = body.body.get_surface_override_material(0).get_shader_parameter("lamp")
		return lamp.w if lamp is Vector4 else 0.0
	var rest: float = shines.call(oracle, "idle", 0.8)
	var strikes: float = shines.call(oracle, "attack", 1.1)
	var lamp: Vector4 = oracle.body.get_surface_override_material(0).get_shader_parameter("lamp")
	var orb: Vector3 = oracle.pivot.global_transform * oracle.spot(oracle.skel.find_bone("orb"), oracle.v3(oracle.info.light.at))
	_expect(rest > 0.1 and strikes > rest * 2.0, "the Oracle's light falls on its body, more when it strikes (%.2f, then %.2f)" % [rest, strikes])
	_expect(Vector3(lamp.x, lamp.y, lamp.z).distance_to(orb) < 0.01, "that light moves with the orb")
	_expect(shines.call(oracle, "death", 4.0) < 0.01, "a dead Oracle's light is out")
	for id in ["blade", "enemy-1"]: _expect(shines.call(stage.actors[id].body, "attack", 0.5) == 0.0, "%s carries no light" % id)
	stage.set_process(true)

## A made-up record of one round, to look at every ability's timing.
func _made_up(screen, ability: String, delivery: String, hit: bool, defense: String, lethal: bool) -> Dictionary:
	var first := {"num": 0, "den": 1}; var last := {"num": 1, "den": 1}
	var start := {ME: {"x": 3, "y": 4}, "enemy-1": {"x": 5, "y": 4}}
	var attack := {"attacker": ME, "ability_id": ability, "delivery": delivery, "target": "enemy-1", "resolved": true, "outcome": "hit" if hit else "miss", "hits": ["enemy-1"] if hit else []}
	if delivery == "area": attack.merge({"square": {"x": 5, "y": 4}, "area": [{"x": 5, "y": 4}, {"x": 5, "y": 5}]})
	if delivery == "charge": attack.contact_at = last
	return {"round": 1, "start": start, "running": [], "health_before": {ME: 12, "enemy-1": 9}, "attacks": [attack],
		"paths": {ME: [{"t": first, "square": start[ME]}, {"t": last, "square": {"x": 4, "y": 4}}]} if delivery == "charge" else {},
		"hits": [{"source_id": "made-up", "attacker": ME, "ability_id": ability, "target": "enemy-1", "base": 6, "final": 4, "defense": defense, "lethal": lethal}] if hit else []}

func _ink_round() -> void:
	var screen = await _ink_battle(["tactics_brine_mask"], "round", "open_field", "adventurer_movement")
	var tactics = screen._tactics
	while not tactics.playback.is_empty(): await process_frame
	tactics.speed = 0.0
	# Drawing a figure for a small size is for its skin alone.
	var brine: Node3D = tactics._stage.actors["enemy-1"].body
	_expect(brine.body.get_surface_override_material(0).get_shader_parameter("wide") != null and brine.beam.material_override.get_shader_parameter("wide") == null, "the Brine Mask's beam keeps its own width, a thin line")
	var seconds: float = TACTICS.PLAYBACK_SECONDS
	var rounds := [["adventurer_strike", "direct", true, "", false], ["charge", "charge", true, "", true], ["magic_missile", "direct", true, "salt_veil", false], ["fireball", "area", true, "", false], ["magic_missile", "direct", false, "", false], ["something_new", "direct", true, "", false]]
	for made in rounds:
		var name := "%s%s" % [made[0], "" if made[2] else " (a miss)"]
		tactics.start_playback(_made_up(screen, made[0], made[1], made[2], made[3], made[4]))
		await _frames(2)
		var stage = tactics._stage
		var lands: float = 0.0 if made[1] == "direct" else seconds
		var lead: float = tactics.playback.lead
		var struck := -INF; var blow := -INF; var hurt := -INF; var fell := -INF; var guarded := -INF
		var clock := 0.0
		while clock < lead + seconds + 2.0 and not tactics.playback.is_empty():
			clock += 1.0 / 30.0; tactics.playback.clock = clock
			await process_frame; await process_frame
			var now := clock - lead
			var me: Dictionary = stage.actors[ME].act
			if blow == -INF and not me.is_empty() and me.lands >= 0.0 and me.x >= me.lands: blow = now
			if struck == -INF and not tactics.board.floaters.is_empty(): struck = now
			if hurt == -INF and str(stage.actors["enemy-1"].act.get("move", "")) == "hurt": hurt = now
			if fell == -INF and stage.actors["enemy-1"].dead: fell = now
			if guarded == -INF and str(stage.actors["enemy-1"].act.get("move", "")) == "guard": guarded = now
		var flies: bool = made[0] in ["magic_missile", "fireball"]
		_expect(blow > -INF and (blow < lands if flies else absf(blow - lands) < 0.12), "%s: the attacker strikes at %.2f s (the blow belongs at %.2f)" % [name, blow, lands])
		if made[2]:
			_expect(absf(struck - lands) < 0.12, "%s: its number shows when it lands (%.2f)" % [name, struck])
			_expect(absf(hurt - lands) < 0.15 or made[4], "%s: the struck creature reels then (%.2f)" % [name, hurt])
		else: _expect(struck == -INF and hurt == -INF, "%s: nobody is hurt and no number shows" % name)
		_expect((guarded < lands and guarded > lands - 1.0) if not str(made[3]).is_empty() else guarded == -INF, "%s: %s" % [name, "the defender is on guard before the blow (%.2f)" % guarded if not str(made[3]).is_empty() else "nobody guards"])
		_expect((fell >= seconds - 0.05) if made[4] else fell == -INF, "%s: %s" % [name, "the creature falls after the movement (%.2f)" % fell if made[4] else "nobody falls"])
	_expect(INK_ROUND.plan({"attacks": [], "hits": []}, seconds, func(_id, _move): return 0.5, func(_id, _t): return Vector2.ZERO).lead == 0.0, "a round without attacks needs no run-up")

## What a fire and a blade leave on whoever they strike.
func _ink_harm() -> void:
	var screen = await _ink_battle(["tactics_brine_mask", "tactics_ribbon_eel"], "harm", "open_field", "adventurer_movement")
	var tactics = screen._tactics
	while not tactics.playback.is_empty(): await process_frame
	tactics.speed = 0.0
	var harm = tactics._stage.harm; var scars = tactics._stage.scars; var struck = tactics._stage.actors["enemy-1"]
	# Its wounds, as the authority keeps them: under the ID of the hit, with the cards lost to it.
	var ledger := {}
	var know := func() -> void: screen._view.raw_snapshot["wounds"] = ledger.keys().map(func(hit: String) -> Dictionary: return {"id": "wound-" + hit, "source_id": hit, "target_actor_id": "enemy-1", "cards": range(ledger[hit]).map(func(i: int) -> Dictionary: return {"card_id": "%s-%d" % [hit, i]})})
	var round_of := func(round_: int, ability: String, final: int) -> Dictionary:
		var made := _made_up(screen, ability, "area" if ability == "fireball" else "direct", true, "", false)
		made.round = round_; made.hits[0].merge({"source_id": "hit-%d" % round_, "final": final, "removed": final}, true)
		if final > 0: ledger["hit-%d" % round_] = final
		made.wounds = {}
		for hit in ledger: if int(hit.trim_prefix("hit-")) <= round_: made.wounds[hit] = ledger[hit]
		know.call(); return made
	var burn := func(round_: int, final: int, on := 7.0) -> void:
		var made: Dictionary = round_of.call(round_, "fireball", final)
		tactics.start_playback(made); await _frames(2)
		tactics.playback.tail = 60.0; var clock := 0.0
		while clock < tactics.playback.lead + TACTICS.PLAYBACK_SECONDS + on:
			clock += 0.1; tactics.playback.clock = clock; await process_frame; await process_frame
	var covered := func() -> float:
		var inside := 0
		for i in struck.spots():
			for mark in harm.marks_of("enemy-1"):
				var way: Vector3 = struck.spot(i)[2] - mark.at; way.y *= 0.66 if way.y > 0.0 else 1.25
				if way.length() < mark.reach: inside += 1; break
		return inside / float(struck.spots())
	await burn.call(1, 0)
	_expect(not harm.burning() and harm.marks_of("enemy-1").is_empty(), "a fire that is kept off entirely burns nobody")
	_expect(scars.shown().size() == 1 and tactics._stage.board.mats.all(func(paint) -> bool: return paint.get_shader_parameter("scars") == 1), "but it leaves its scar on the room, and every surface knows of it")
	_expect(scars.shown()[0].shades.size() == 1, "whoever stood by kept the soot off what lies behind")
	await burn.call(1, 4, 1.0)
	_expect(harm.burning() and harm.marks_of("enemy-1").size() == harm.SPLASHES + 1 and harm.marks_of("enemy-2").is_empty(), "whoever is struck burns, and nobody else")
	await burn.call(1, 4, 9.0)
	var once: Array = harm.marks_of("enemy-1").duplicate(true); var share: float = covered.call()
	_expect(not harm.burning() and share > 0.05 and share < 0.45, "it goes out and leaves part of the body burnt (%d %%)" % roundi(share * 100))
	_expect(once.size() == harm.SPLASHES + 1, "a round played again leaves its marks once")
	_expect(scars.shown().size() == 1, "and its scar once")
	await burn.call(2, 4, 9.0)
	var twice: float = covered.call()
	_expect(harm.marks_of("enemy-1").size() == once.size() * 2 and twice > share, "the next one adds its own (%d %%)" % roundi(twice * 100))
	_expect(scars.shown().size() == 2, "and its own scar")
	await burn.call(1, 4, 1.0)
	_expect(scars.shown().size() == 1 and harm.marks_of("enemy-1").size() == once.size(), "a replay of the first round does not show what came after it")
	tactics.stop_replay(); await _frames(2)
	_expect(scars.shown().size() == 2 and harm.marks_of("enemy-1").size() == once.size() * 2, "and once it is over, everything is there again")
	await burn.call(1, 4, -1.0)
	_expect(scars.shown().is_empty() and harm.marks_of("enemy-1").is_empty(), "before the blow of the first round there is nothing yet")
	tactics.stop_replay(); await _frames(2)
	_expect(scars.shown().size() == 2 and harm.marks_of("enemy-1").size() == once.size() * 2, "a replay that is stopped early takes nothing away")
	# Opened again, the battle knows its marks from the record of its rounds.
	var burnt := func() -> Array: return scars.shown().map(func(scar) -> Array: return [scar.round, scar.by, scar.at, scar.turn, scar.shades])
	var room: Array = burnt.call()
	var places := func() -> Array:
		var list: Array = harm.marks_of("enemy-1").map(func(mark) -> Array: return [mark.round, mark.at.snapped(Vector3.ONE * 0.01), snappedf(mark.reach, 0.01)]); list.sort(); return list
	var before: Array = places.call(); var record: Array = [round_of.call(1, "fireball", 4), round_of.call(2, "fireball", 4)]
	harm.forget("enemy-1"); scars._scars = []; tactics._stage.remember(record)
	_expect(burnt.call() == room, "a battle that is opened again has the scars of its room")
	_expect(not before.is_empty() and places.call() == before, "a battle that is opened again has the marks of its earlier rounds in the same places")
	tactics._stage.remember(record, 2)
	_expect(scars.shown().size() == 1 and harm.marks_of("enemy-1").size() == once.size(), "but not those of the round it is about to play")
	# A blade: a cut that stays, beside the burns and as true to the record.
	var skin: ShaderMaterial = struck.body.body.get_surface_override_material(0)
	var slash := func(round_: int, final: int, on: float) -> void:
		var made: Dictionary = round_of.call(round_, "adventurer_strike", final)
		tactics.start_playback(made); await _frames(2)
		tactics.playback.tail = 60.0; var clock := 0.0
		while clock < tactics.playback.lead + on:
			clock = minf(clock + 0.1, tactics.playback.lead + on); tactics.playback.clock = clock; await process_frame; await process_frame
	var burns: int = harm.marks_of("enemy-1", "fire").size()
	await slash.call(3, 0, 1.0)
	_expect(harm.marks_of("enemy-1", "blade").is_empty() and skin.get_shader_parameter("gashes") == 0, "a blade that is kept off entirely cuts nobody")
	await slash.call(3, 2, -0.2)
	_expect(harm.marks_of("enemy-1", "blade").is_empty(), "before the blade lands there is no cut")
	await slash.call(3, 2, 0.5)
	var cuts: Array = harm.marks_of("enemy-1", "blade")
	_expect(cuts.size() == 1 and skin.get_shader_parameter("gashes") == 1 and harm.marks_of("enemy-2", "blade").is_empty() and not harm.burning(), "a blade leaves its cut on whom it strikes, and sets nobody on fire")
	_expect(harm.marks_of("enemy-1", "fire").size() == burns * 2, "the burns of the rounds before are still there")
	_expect(skin.get_shader_parameter("gash_is")[0].y > 0.9, "the cut is fresh")
	await slash.call(3, 2, 10.0)
	_expect(harm.marks_of("enemy-1", "blade") == cuts and skin.get_shader_parameter("gash_is")[0].x == 1.0 and skin.get_shader_parameter("gash_is")[0].y == 0.0, "played again it is the same cut, once, and it dries")
	var front: Vector3 = struck.body.skel.global_basis.orthonormalized() * cuts[0].out
	_expect(front.z > 0.3, "it can be seen from the side the battle opens on (%.2f)" % front.z)
	await slash.call(4, 8, 0.5)
	_expect(harm.marks_of("enemy-1", "blade").size() == 3 and harm.marks_of("enemy-1", "blade")[1].long > cuts[0].long, "a heavier blow cuts deeper and grazes beside it")
	tactics.stop_replay(); await _frames(2)
	before = places.call(); record.append_array([round_of.call(3, "adventurer_strike", 2), round_of.call(4, "adventurer_strike", 8)])
	harm.forget("enemy-1"); tactics._stage.remember(record)
	_expect(places.call() == before and before.size() == once.size() * 2 + 3, "a battle that is opened again has its cuts and burns in the same places")
	# Healing: a mark is there as long as the wound it belongs to, and closes with it.
	var healed := func(wounds: Dictionary, seconds: float) -> void:
		for hit in wounds: if wounds[hit] > 0: ledger[hit] = wounds[hit] else: ledger.erase(hit)
		know.call(); tactics.render_board()
		if seconds > 0.0: await create_timer(seconds).timeout
		await _frames(2)
	var of := func(round_: int) -> Array: return harm.marks_of("enemy-1").filter(func(mark) -> bool: return mark.round == round_)
	var left := func(round_: int) -> Array: return of.call(round_).map(func(mark) -> float: return snappedf(mark.left, 0.01))
	know.call(); tactics.render_board(); await _frames(2)
	_expect([1, 2, 3, 4].map(func(n: int) -> int: return of.call(n).size()) == [4, 4, 1, 2] and harm._closing.is_empty(), "while its wounds are open every mark stays")
	await healed.call({"hit-4": 4}, 0.4)
	_expect(left.call(4).all(func(share: float) -> bool: return share > 0.5 and share < 1.0), "a wound that heals closes its cut before one's eyes %s" % [left.call(4)])
	await healed.call({}, harm.HEALS)
	_expect(left.call(4) == [0.5, 0.5] and left.call(3) == [1.0] and left.call(1) == [1.0, 1.0, 1.0, 1.0], "half of its cards back, the cut is half closed; the other wounds keep theirs")
	_expect(Array(skin.get_shader_parameter("gash_left")).slice(0, 3).count(0.5) == 2, "and the skin shows it")
	await healed.call({"hit-4": 0, "hit-1": 0}, harm.HEALS + 0.3)
	_expect(of.call(4).is_empty() and of.call(1).is_empty() and of.call(2).size() == 4 and of.call(3).size() == 1, "healed in full, exactly the marks of those wounds are gone, a cut and a burn")
	_expect(skin.get_shader_parameter("gashes") == 1 and Array(skin.get_shader_parameter("harm_set")).count(1.0) == 4, "the skin keeps only the others")
	before = places.call(); harm.forget("enemy-1"); tactics._stage.remember(record)
	_expect(places.call() == before, "a battle that is opened again has only the marks of wounds still open")
	# A replay shows each round as it was, then the battle as it stands.
	tactics.start_playback(record[3]); await _frames(3)
	_expect(of.call(1).size() == 4 and of.call(2).size() == 4 and of.call(4).is_empty(), "a replay of the fourth round shows what was open then")
	tactics.stop_replay(); await create_timer(harm.HEALS + 0.3).timeout; await _frames(2)
	_expect(places.call() == before, "and once it is over, what has healed since is gone again")
	# A new blow finds the healed places free, and opened again the battle agrees.
	await slash.call(5, 3, 0.5); tactics.stop_replay(); await _frames(2)
	_expect(of.call(5).size() >= 1, "a new blow leaves a new cut")
	before = places.call(); var fifth: Dictionary = round_of.call(5, "adventurer_strike", 3); harm.forget("enemy-1"); tactics._stage.remember(record + [fifth])
	_expect(places.call() == before, "in the same place when the battle is opened again")
	# Rounds recorded before wounds were kept in them: their marks stay until the ledger says otherwise.
	var old: Dictionary = record[1].duplicate(true); old.erase("wounds"); tactics.start_playback(old); await _frames(3)
	_expect(not of.call(1).is_empty(), "an old record hides nothing")
	tactics.stop_replay()
	screen.queue_free(); await _frames(2)
	await _harm_opened_again()

## What the creatures of the sea leave on the hero, and what everybody is made of.
func _ink_sea() -> void:
	var screen = await _ink_battle(["tactics_brine_mask", "tactics_bell_diver", "tactics_ribbon_eel", "tactics_drowned_regent"], "sea", "open_field", "adventurer_movement")
	var tactics = screen._tactics
	while not tactics.playback.is_empty(): await process_frame
	tactics.speed = 0.0
	var harm = tactics._stage.harm; var me = tactics._stage.actors[ME]; var skin: ShaderMaterial = me.body.body.get_surface_override_material(0); var ledger := {}
	var blows := [["enemy-1", "brine_lash", "sear"], ["enemy-2", "sunken_toll", "crush"], ["enemy-3", "coiling_snare", "coil"], ["enemy-4", "tide_crown", "tide"], ["enemy-1", "brine_slap", "sear"], ["enemy-4", "crown_strike", "crush"]]
	var made := func(n: int, final: int) -> Dictionary:
		var blow: Array = blows[n]; var area: bool = blow[1] == "tide_crown"; var here := {"x": 4, "y": 4}; var start := {ME: here, "enemy-1": {"x": 8, "y": 1}, "enemy-2": {"x": 9, "y": 2}, "enemy-3": {"x": 8, "y": 6}, "enemy-4": {"x": 9, "y": 5}}
		start[blow[0]] = {"x": 5, "y": 4}
		var attack := {"attacker": blow[0], "ability_id": blow[1], "delivery": "area" if area else "direct", "target": ME, "resolved": true, "outcome": "hit", "hits": [ME]}
		if area: attack.merge({"square": here, "area": [here]})
		var hit := "sea-%d" % n
		if final > 0: ledger[hit] = final
		var open := {}
		for one in ledger: if int(one.trim_prefix("sea-")) <= n: open[one] = ledger[one]
		return {"round": n + 1, "start": start, "running": [], "health_before": {ME: 25, "enemy-1": 9, "enemy-2": 9, "enemy-3": 9, "enemy-4": 9}, "attacks": [attack], "paths": {}, "wounds": open,
			"hits": [{"source_id": hit, "attacker": blow[0], "ability_id": blow[1], "target": ME, "base": 4, "final": final, "removed": final, "defense": "", "lethal": false}]}
	var play := func(movement: Dictionary, on: float) -> void:
		tactics.start_playback(movement); await _frames(2); tactics.playback.tail = 60.0; var clock := 0.0; var goal: float = tactics.playback.lead + (TACTICS.PLAYBACK_SECONDS if movement.attacks[0].delivery == "area" else 0.0) + on
		while clock < goal: clock = minf(clock + 0.1, goal); tactics.playback.clock = clock; await process_frame; await process_frame
	await play.call(made.call(0, 0), 1.0)
	_expect(harm.marks_of(ME).is_empty() and skin.get_shader_parameter("brines") == 0, "the light of the brine eye that is kept off entirely marks nobody")
	for n in blows.size():
		var movement: Dictionary = made.call(n, 4)
		await play.call(movement, -0.15)
		_expect(harm.marks_of(ME).size() == n, "%s: nothing yet before it lands" % blows[n][1])
		await play.call(movement, 0.3)
		var mark: Array = harm.marks_of(ME).filter(func(one) -> bool: return one.round == n + 1)
		_expect(mark.size() == 1 and mark[0].kind == blows[n][2] and mark[0].wounds.keys() == ["sea-%d" % n], "%s leaves its own mark (%s) on whom it strikes" % [blows[n][1], blows[n][2]])
		_expect(skin.get_shader_parameter("brines") == n + 1 and tactics._stage.actors.keys().all(func(id: String) -> bool: return id == ME or harm.marks_of(id).is_empty()), "the skin shows it, and nobody else is marked")
		if mark.is_empty(): continue
		var inside := 0
		for i in me.spots():
			var d: Vector3 = me.spot(i)[2] - mark[0].at
			if (absf(d.dot(mark[0].way)) if blows[n][2] in ["coil", "tide"] else d.length()) < mark[0].long: inside += 1
		_expect(inside > 0 and inside < me.spots() * 0.62, "only over a part of the body (%d %%)" % roundi(100.0 * inside / me.spots()))
	var glow := func() -> float: return Array(skin.get_shader_parameter("brine_more")).reduce(func(most: float, one: Vector4) -> float: return maxf(most, one.x), 0.0)
	await play.call(made.call(0, 4), 0.2)
	_expect(glow.call() > 0.8 and skin.get_shader_parameter("brine_is")[0].z < 0.1, "the groove glows while it is fresh, and has no salt yet")
	await play.call(made.call(0, 4), 12.0)
	_expect(glow.call() == 0.0 and skin.get_shader_parameter("brine_is")[0].z == 1.0, "it goes out, and salt has grown on it")
	screen._view.raw_snapshot["wounds"] = ledger.keys().map(func(hit: String) -> Dictionary: return {"id": "wound-" + hit, "source_id": hit, "target_actor_id": ME, "cards": range(ledger[hit]).map(func(i: int) -> Dictionary: return {"card_id": "%s-%d" % [hit, i]})})
	tactics.stop_replay(); tactics.render_board(); await _frames(2)
	var places := func() -> Array:
		var list: Array = harm.marks_of(ME).map(func(one) -> Array: return [one.round, one.kind, one.at.snapped(Vector3.ONE * 0.01), one.way.snapped(Vector3.ONE * 0.01)]); list.sort(); return list
	var before: Array = places.call(); var record: Array = range(blows.size()).map(func(n: int) -> Dictionary: return made.call(n, 4))
	harm.forget(ME); tactics._stage.remember(record)
	_expect(before.size() == blows.size() and places.call() == before, "a battle that is opened again has them in the same places")
	screen._view.raw_snapshot["wounds"] = screen._view.raw_snapshot.wounds.filter(func(wound) -> bool: return wound.source_id != "sea-1")
	tactics.render_board(); await create_timer(harm.HEALS + 0.3).timeout; await _frames(2)
	_expect(places.call() == before.filter(func(one) -> bool: return one[0] != 2), "one whose wound is healed is gone, the others stay")
	# Which of a blade's marks bleed follows from what a body is made of.
	var stuff := func(model: String, which: Callable) -> Vector4:
		var actor := INK_ACTOR.new(model, {"eel": "tactics_ribbon_eel", "diver": "tactics_bell_diver", "hero": "adventurer_movement", "mask": "tactics_brine_mask", "regent": "tactics_drowned_regent"}[model]); var sum := Vector4.ZERO; var count := 0
		for i in actor.spots():
			var bone: String = actor.body.skel.get_bone_name(actor.spot(i)[0])
			if which.call(bone): sum += actor.spot(i)[4]; count += 1
		actor.body.free(); return sum / maxf(1.0, count)
	var fins: Vector4 = stuff.call("eel", func(bone: String) -> bool: return bone.begins_with("R") or bone.begins_with("W"))
	var skull: Vector4 = stuff.call("eel", func(bone: String) -> bool: return bone in ["head", "jaw"])
	_expect(fins.x > 0.8 and skull.w > 0.6, "the Ribbon Eel's pale fins are flesh, its skull is bone")
	_expect(stuff.call("hero", func(bone: String) -> bool: return bone == "sword").y > 0.9, "the hero's sword is metal")
	_expect(stuff.call("mask", func(bone: String) -> bool: return bone.begins_with("mask")).w > 0.8, "the Brine Mask's mask is bone")
	_expect(stuff.call("diver", func(bone: String) -> bool: return bone in ["foA", "haA", "foB", "haB"]).x > 0.8, "the Bell Diver's arms are flesh")
	_expect(stuff.call("regent", func(bone: String) -> bool: return bone.begins_with("v")).z > 0.8, "the Drowned Regent's veil is cloth")
	screen.queue_free(); await _frames(2)

## Every figure, every ability and the table have their sounds, each at the
## moment of what is seen; nothing sounds that is not shown; and the settings.
func _ink_sound() -> void:
	var sound = SOUND.it(); var bank: Dictionary = sound._names()
	_expect(sound == root.get_node("Sound"), "the game's own player is the one that is used")
	for name in bank:
		for i in int(bank[name].n): _expect(ResourceLoader.exists("%s%s_%d.ogg" % [SOUND.BANK, name, i]), "%s %d is there" % [name, i])
	_expect(load(SOUND.BANK + "toll_0.ogg") is AudioStreamOggVorbis and Array(DirAccess.get_files_at(SOUND.BANK)).filter(func(file): return file.ends_with(".ogg")).size() == bank.values().reduce(func(sum, one): return sum + int(one.n), 0), "and there is none that nobody uses")
	for model in INK_ACTOR.MODELS.values():
		for what in ["attack", "hurt", "death", "step", "guard", "idle"]: _expect(bank.has("%s_%s" % [model, what]), "%s has a sound for %s" % [model, what])
	for ability in INK_ROUND.ABILITIES: _expect(INK_SOUNDS.struck(ability).all(func(name): return bank.has(name)), "%s sounds like something that exists" % ability)
	_expect(INK_SOUNDS.struck("adventurer_strike", Vector4(0.1, 0.7, 0.1, 0.1)) == ["cut_metal"] and INK_SOUNDS.struck("adventurer_strike", Vector4(0, 0, 0.2, 0.8)) == ["cut_bone"] and INK_SOUNDS.struck("coiling_snare")[0] == "coil", "a blade sounds like what it goes through")
	var screen = await _ink_battle(["tactics_brine_mask", "tactics_drowned_regent"], "sound", "swamp_crossing", "adventurer_movement"); var tactics = screen._tactics; var stage = tactics._stage
	while not tactics.playback.is_empty(): await process_frame
	var names := func(since := 0) -> Array: return sound.heard.filter(func(one): return one.ms >= since).map(func(one): return one.name)
	_expect("room_swamp" in names.call() and sound._place == "swamp" and "round" in names.call(), "the battle opens with its round and its place: %s" % [names.call()])
	# A round as it is played, at life's pace and twice as fast.
	for made in [["adventurer_strike", "direct", 1.0, "", ["blade-warden_attack", "slash"], "brine-mask_hurt"], ["fireball", "area", 2.0, "", ["blade-warden_cast", "fire_kindle", "fire_fly", "fire_burst", "fire_burn"], "brine-mask_hurt"], ["adventurer_strike", "direct", 2.0, "salt_veil", ["blade-warden_attack", "slash", "brine-mask_guard", "ward"], ""]]:
		var since := Time.get_ticks_msec(); var movement := _made_up(screen, made[0], made[1], true, made[3], false)
		if made[5].is_empty(): for hit in movement.hits: hit.final = 0; hit.removed = 0
		tactics.speed = made[2]; tactics.start_playback(movement); await _frames(2); var lands := 0
		while not tactics.playback.is_empty() and tactics.playback.clock < tactics.playback.lead + TACTICS.PLAYBACK_SECONDS + 0.8:
			await process_frame
			if lands == 0 and not tactics.board.floaters.is_empty(): lands = tactics.board.floaters[0].born_ms
		var now: Array = names.call(since)
		_expect(made[4].all(func(name): return name in now) and (made[5].is_empty() or made[5] in now), "%s at %.0f×: %s" % [made[0], made[2], now])
		_expect(not made[5].is_empty() or not now.any(func(name): return str(name).begins_with("cut_") or str(name).ends_with("_hurt")), "a blow that is kept off cuts nobody")
		for one in sound.heard:
			if one.ms >= since and one.name in ["blade-warden_attack", "slash", "fire_fly", "fire_burst"]: _expect(absi(one.blow - lands) < 120, "%s falls when its number shows (%d ms)" % [one.name, one.blow - lands])
	tactics.speed = 1.0; tactics.stop_replay(); await _frames(3)
	# Somebody who walks is heard, in the swamp with its water.
	var steps := {"round": 9, "start": {ME: {"x": 1, "y": 4}, "enemy-1": {"x": 9, "y": 1}, "enemy-2": {"x": 9, "y": 7}}, "running": [ME], "health_before": {}, "attacks": [], "hits": [], "paths": {ME: range(9).map(func(i): return {"t": {"num": i, "den": 8}, "square": {"x": 1 + i, "y": 4}})}}
	var since := Time.get_ticks_msec(); tactics.start_playback(steps); await create_timer(TACTICS.PLAYBACK_SECONDS + 0.5).timeout
	var walked: Array = names.call(since); var trod: int = walked.count("blade-warden_step")
	_expect(trod >= 4 and trod <= 16 and "water_step" in walked and "splash" in walked, "its steps sound, and the water it wades through: %s" % [walked])
	tactics.stop_replay(); await _frames(3)
	# The table: a die, a card, a button, a refused command.
	since = Time.get_ticks_msec(); screen._show_error("made up"); screen._error_message = ""; await _frames(2)
	_expect("denied" in names.call(since), "a refused command is heard")
	since = Time.get_ticks_msec(); await _press(screen, "battle.utility.settings"); await _frames(3)
	_expect("button" in names.call(since), "a button is heard")
	var panel: Rect2 = screen._utility_panels.settings.get_global_rect()
	_expect(["battle.sound.on", "battle.sound.volume", "battle.sound.surroundings", "battle.tactics.menu"].all(func(id): return panel.encloses(_find(screen, id).get_global_rect())), "the sound's settings and the way out are in sight")
	var shown: int = Time.get_ticks_msec(); screen._render(true); await _frames(3)
	_expect(names.call(shown).filter(func(name): return name in ["round", "card_draw", "energy", "choose", "room_swamp"]).is_empty(), "drawing the board anew is not: %s" % [names.call(shown)])
	# The settings, by pointer and by key, are kept.
	await _slide(_find(screen, "battle.sound.volume"), 0.25); await _slide(_find(screen, "battle.sound.surroundings"), 0.0)
	_expect(absi(sound.volume - 25) < 5 and sound.surroundings < 3 and AudioServer.get_bus_volume_db(0) < -20.0, "the sliders set how loud it is: %d and %d" % [sound.volume, sound.surroundings])
	await _click(_find(screen, "battle.sound.on"))
	_expect(not sound.on and AudioServer.is_bus_mute(0), "the box turns it off")
	_key(KEY_M); await _frames(2)
	_expect(sound.on and not AudioServer.is_bus_mute(0) and _find(screen, "battle.sound.on").button_pressed, "M turns it on again, and the box says so")
	var saved := ConfigFile.new(); saved.load(WorkspacePaths.persistent_file(SOUND.FILE))
	_expect(saved.get_value("sound", "on") == true and saved.get_value("sound", "volume") == sound.volume, "they are saved")
	screen.queue_free(); await _frames(4)
	_expect(sound._place == "", "the place falls silent when the battle is left")

## The same with a real battle: a Fireball of the authority's own that struck.
## The marks its playback leaves are those of the battle opened again.
func _harm_opened_again() -> void:
	var found := {}
	for attempt in 12:
		var gateway := TacticsGateway.new(runtime)
		var view := gateway.start("tactics-harm-%d" % attempt, {"hero": "adventurer_movement", "enemies": ["tactics_bell_diver"], "arena": "open_field", "seed": 300 + attempt})
		for i in 400:
			if view.get("accepted") != true or not str(view.get("battle_result", "")).is_empty(): break
			var movement = view.snapshot.tactics.get("movement")
			if movement is Dictionary and int(view.snapshot.round) > int(movement.round) and movement.get("hits", []).any(func(hit) -> bool: return str(hit.ability_id) == "fireball" and int(hit.final) > 0):
				found = {"gateway": gateway, "view": view}; break
			var aimed: Array = view.legal_actions.filter(func(a) -> bool: return _fireball_ready(view) and a.type == "planning_select_ability" and str(a.payload.get("ability_id", "")) == "fireball" and a.payload.get("target_square") is Dictionary and int(a.payload.target_square.x) == int(view.snapshot.tactics.creatures["enemy-1"].position.x) and int(a.payload.target_square.y) == int(view.snapshot.tactics.creatures["enemy-1"].position.y))
			var reroll: Array = view.legal_actions.filter(func(a) -> bool: return a.type == "planning_reroll")
			reroll.sort_custom(func(a, b) -> bool: return a.payload.reroll_indices.size() > b.payload.reroll_indices.size())
			var skip: Array = view.legal_actions.filter(func(a) -> bool: return a.type == "planning_pass" and str(view.snapshot.get("simultaneous_step", "")) == "offense_rolling")
			var next: Array = aimed + reroll + skip
			view = gateway.submit(next[0] if not next.is_empty() else _proxy_choice(view, view.legal_actions))
		if not found.is_empty(): break
	_expect(not found.is_empty(), "a seeded battle has a Fireball that strikes")
	if found.is_empty(): return
	var seen: Array = []
	for played in [true, false]:
		var screen = await _open(found.gateway, found.view); var tactics = screen._tactics
		_expect(not tactics.playback.is_empty(), "opening it plays its last round back")
		if played:
			tactics.speed = 0.0; tactics.playback.tail = 60.0; var clock := 0.0
			while clock < tactics.playback.lead + TACTICS.PLAYBACK_SECONDS + 1.0:
				clock += 0.1; tactics.playback.clock = clock; await process_frame; await process_frame
		else: tactics.stop_replay(); await _frames(2)
		var harm = tactics._stage.harm; var open: Dictionary = tactics._open_wounds(); var marks: Array = harm.marks_of("enemy-1")
		_expect(not marks.is_empty() and marks.all(func(mark) -> bool: return mark.wounds.size() == 1 and mark.wounds.keys().all(func(hit: String) -> bool: return open.get(hit, 0) == mark.wounds[hit])), "every mark on an enemy names a wound of the authority's ledger, with as many cards (%s)" % [open])
		var record = tactics._recorded_rounds()[-1].get("wounds")
		_expect(record is Dictionary and record.keys().all(func(hit) -> bool: return int(record[hit]) == open.get(hit, -1)) and record.size() == open.size(), "and the record of its round keeps the same wounds (%s)" % [record])
		seen.append(tactics._stage.harm.marks_of("enemy-1").map(func(mark) -> Array: return [mark.round, mark.at.snapped(Vector3.ONE * 0.01), snappedf(mark.reach, 0.01)])); seen[-1].sort()
		seen[-1].append_array(tactics._stage.scars.shown().map(func(scar) -> Array: return [scar.round, scar.at, scar.shades.size()]))
		if not played:
			var hit: String = marks[0].wounds.keys()[0]; var room: int = tactics._stage.scars.shown().size()
			screen._view.raw_snapshot["wounds"] = screen._view.raw_snapshot.wounds.filter(func(wound) -> bool: return wound.get("source_id") != hit)
			tactics.render_board(); await create_timer(harm.HEALS + 0.3).timeout; await _frames(2)
			_expect(harm.marks_of("enemy-1").all(func(mark) -> bool: return not mark.wounds.has(hit)) and tactics._stage.scars.shown().size() == room, "without that wound its marks are gone, and the room keeps its scar")
		screen.queue_free(); await _frames(4)
	_expect(not seen[0].is_empty() and seen[0] == seen[1], "its marks and scars are the same, seen as they were made or opened again (%d)" % seen[0].size())
