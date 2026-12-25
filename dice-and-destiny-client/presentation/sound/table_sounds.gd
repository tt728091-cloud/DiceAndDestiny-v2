extends RefCounted
## What one hears of the table on the battle screen: the round, the cards, the
## energy, the end. The screen is drawn anew after every step, so this looks at
## what it shows now and what it showed before and lets the difference be heard.
## It only sees what the viewer sees; nothing secret can be heard. Buttons, dice
## and cards that are touched sound by themselves (sound.gd).

const SOUND := preload("res://presentation/sound/sound.gd")
const BETWEEN_CARDS := 0.10
const MOST := 5

var _seen: Dictionary = {}

func watch(screen) -> void:
	var view = screen._view
	# Looking back at an old state is silent, and so is coming back from it.
	if screen._history_review or screen._history_replay or view.battle_id.is_empty(): _seen = {}; return
	var me: Dictionary = view.actor("blade")
	var now := {"battle": view.battle_id, "round": view.round_number, "hand": view.hand_cards().map(func(card): return card.instance_id), "energy": int(me.get("energy_points", 0)),
		"chosen": str(me.get("selected_ability", "")), "over": view.battle_result if view.is_complete() else "", "step": screen._simultaneous_step()}
	var before := _seen; _seen = now
	if before.is_empty() or before.battle != now.battle:
		if now.over.is_empty(): SOUND.hear("round")
		return
	if not now.over.is_empty() and before.over.is_empty():
		SOUND.hear("victory" if now.over == "victory" else "defeat", {"after": 0.6}); return
	if now.round > before.round: SOUND.hear("round", {"after": 0.15})
	# Everybody has locked in, and what was secret is turned over.
	elif before.step.ends_with("_before") and now.step != before.step: SOUND.hear("reveal")
	var drawn: int = now.hand.filter(func(id) -> bool: return not id in before.hand).size()
	for i in mini(drawn, MOST): SOUND.hear("card_draw", {"after": 0.05 + i * BETWEEN_CARDS})
	if now.energy > before.energy: SOUND.hear("energy")
	if now.chosen != before.chosen and not now.chosen.is_empty(): SOUND.hear("choose")

## A command the authority accepted.
func sent(command: Dictionary) -> void:
	var payload: Dictionary = command.get("payload", {}) if command.get("payload") is Dictionary else {}
	# A movement is planned with many clicks and locked in with one.
	if command.get("type") == "tactics_movement_plan": SOUND.hear("lock_in" if payload.get("lock_in", false) else "choose"); return
	var cards = payload.get("card_ids", payload.get("commitment", {}).get("card_ids", []) if payload.get("commitment") is Dictionary else [])
	if cards is Array and not cards.is_empty(): SOUND.hear("card_play")
	elif str(command.get("type", "")) in ["planning_pass", "pass"]: SOUND.hear("lock_in")

## Dice that begin to roll, so many at once.
static func dice(count: int, key := "") -> void:
	if count <= 0: return
	var name := "dice_one" if count == 1 else "dice_few" if count < 4 else "dice_many"
	if key.is_empty(): SOUND.hear(name)
	else: SOUND.once(key, name)

## Cards that are torn from somebody at once, and the blow that did it. On the
## grid the figures strike by themselves.
static func torn(count: int, key: String, after: float, blow: bool) -> void:
	if count <= 0: return
	if blow: SOUND.once(key + ":blow", "blow", {"after": after})
	for i in mini(count, 3): SOUND.once("%s:%d" % [key, i], "card_tear", {"after": after + i * 0.13, "db": -2.0 * i})
