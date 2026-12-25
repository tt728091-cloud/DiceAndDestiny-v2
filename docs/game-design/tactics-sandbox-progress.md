# Tactics Sandbox: progress log

Implementation log for `tactics-sandbox-plan.md` (the plan is the source of truth). Branch: `t3/tactics-sandbox-poc`.

## Status

| Milestone | State |
|---|---|
| M0 · Read and scaffold | done |
| M1 · `internal/battle/tactics` (pure) | done |
| M2 · Authority | done |
| M3 · Enemy behaviour | done |
| M4 · Client | done |
| M5 · Verify and document | done |
| M6 · On the battle screen (user feedback) | done |
| M7 · Replay the whole battle (user request) | done |

## M0 · Content pack and schema

- `content/tactics_v1/` (only tactics battles load it):
  - `rules.yaml`: every number of the plan (§7.4), the terrain table, the tiebreak order, the default delivery and the AI tuning. Strict loader: `tactics.LoadPack` / `LoadRules` (unknown keys and out-of-range values are refused). `tactics.ApplyOverrides` merges the setup screen's per-battle overrides by key and re-validates.
  - `arenas/`: Open Field, Doorway, Pillar Hall, Swamp Crossing, all 12 × 9, each with a player start and four enemy starts (used in order).
  - `pack.yaml`: the ability copies, the heroes and the enemies the setup screen offers.
  - `abilities/`: Magic Missile, Fireball, Charge, Evade (new); Brine Slap and Crown Strike (backup melee, new); copies of Brine Lash (range 4), Tide Crown (area 3×3, range 5) and Slip the Current (on the move).
  - `statuses/running.yaml`: Running (`on_the_move_defenses_only`), expires at the next round's Ongoing Effects like Protect.
  - `combatants/`: Starter Movement, Adventurer Movement, and the sandbox Ribbon Eel, Bell Diver, Brine Mask and Drowned Regent (same names, decks, dice and defenses as the shipped ones; a `tactics` block with base speed and role).
- Schema (`internal/content`): optional `delivery` and `on_the_move` on abilities, `tactics` on combatants and the `on_the_move_defenses_only` status modifier. All are omitted from JSON when unset, so every shipped catalog serializes byte-for-byte as before (`TestShippedCatalogJSONIgnoresTacticsFields`). Validation is strict: area needs `area`, a charge needs `type: direct`, ranges ≥ 1, `on_the_move` only on defenses, `delivery` only on attacks.
- **Copies keep their shipped IDs.** `ApplyTacticsPack` replaces `brine_lash`, `tide_crown` and `slip_the_current` with the pack's copies in a tactics battle's catalog only; the shipped files and every other catalog are untouched. A tactics ability whose ID already exists must be listed in `pack.yaml` `ability_copies` (and vice versa), so an accidental clash is refused. Same IDs were needed because ability names must be unique in a catalog and the plan keeps the names.
- A scripted (single-ability) combatant with a `tactics` block may have two attacks (its backup melee); every other one still needs exactly one.

## M1 · The pure package `internal/battle/tactics`

No engine imports. Files: `config.go` (rules, arenas, loaders), `frac.go` (exact times), `grid.go` (terrain, costs, distance, corner rule), `los.go` (supercover line of sight), `path.go` (re-pathing cost field), `sim.go` (the simulation), `budget.go` (Move budgets and Running).

How the simulation works (`tactics.Simulate`):

- Time is an exact fraction (`Frac`, int64 numerator/denominator, compared by cross-multiplying). A mover with Move budget M decides its next square **at a moment t, against the positions at t**, then enters it at t + c/M (c = the square's Move cost). With no waits it enters its k-th square at exactly C/M.
- Every entry due at the same moment is resolved together: an opponent still holding the square blocks it unless it leaves at that same moment (half-open windows); opponents entering the same square at the same moment are separated by the tiebreak chain (`tiebreak_order`: squares moved, Move rate, Move paid, then seeded random); opponents swapping head-on both wait. A mover that fails waits in its square and decides again at once, so its retry comes one step later. A wait with no route retries after 1/M (time, no Move).
- Pathing: shortest path by Move cost over (square, diagonal parity) — the parity only matters for the alternating rule — recomputed at every decision; squares held by opponents at that moment are blocked, allies are passable. Equal-cost routes prefer the step nearest the aim (straight line), then the fixed direction order N, NE, E, SE, S, SW, W, NW.
- Intentions: Move to (stop on arrival), Pursue (head for the nearest free square next to the target's current square; wait while adjacent), Flee (best distance gain among affordable steps; ties: cheaper terrain, then direction order; no gain → wait), Hold.
- Allies may share a square in passing; if two end on one square, the one that entered it first keeps it and the other is limited to the last square of its own path nobody holds at the end, and the round is resolved again (repeated until stable; limits only ever shrink, so it terminates).
- The seeded random tiebreak is a hash of the round's seed, the moment, the square and the creature: resolving the round again gives the same answer, and the engine spends one battle random draw per round on the seed.
- The result is a timeline (steps with exact times, waits with reasons, tiebreaks with the deciding rule, charge contacts, stops), final squares, paths and Move spent.

Tests (`go test ./internal/battle/tactics/`): §11 items 1–7, 10 (rules side) and 14 at the pure level, plus `TestRandomRoundsKeepEveryInvariant`, which resolves 3,000 random arenas and plans (both diagonal rules, corner cutting on and off, terrain modifiers) and checks that opponents never hold a square at the same time, allies never end together, every step is a legal neighbour paid at exactly its cost and rate, nothing passes t = 1 or the budget, and the result is deterministic.

## M2 · Authority

The engine integration lives in `engine/tactics.go` with small hooks in the existing flow; state in `state/tactics.go` (`Settled.Tactics` + `Settled.TacticsRuntime`); the viewer-safe view in `snapshot/tactics.go` (`snapshot.tactics`).

- **Pinning.** `start_battle` takes an optional `tactics` setup (arena, rules with overrides already applied, every seat's start square). The authority refuses it unless unified defense and simultaneous play are both pinned, and only a tactics battle may have five seats (a hero and four enemies). The arena, the rules and every creature's speed and role are pinned in the battle.
- **Offense.** At Offensive entry every creature's square is recorded as the round's start. Legal actions offer only targets in range and in line of sight from those squares: creatures for direct attacks, creatures within reach + 1 for a Charge, squares for an area attack (`target_square` in the ability payload; a wall square is never a target). Skipping the offense (Pass in Offense Before) records a Sprint. An area attack's square stays private to its owner until the offense reveal, like every other planning choice.
- **Movement step.** After the offense reveal the attacks are recorded with their delivery and a new secret simultaneous step, `movement`, opens for everyone at once. A plan is one command, `tactics_movement_plan`: intention (move to a square, pursue or flee a creature, hold), the exact cards discarded for Move, map Move cards played for their amount (with the terrain for a choose-terrain card), and energy; `lock_in` locks it in, otherwise it replaces the draft. The authority validates every plan, prices it (budget, Running) and keeps a preview path assuming everyone else holds; legal actions offer the current plan locked in and every plan one change away (another intention, a card or map card in or out, another energy amount). A fixed Charge (`charge_allows_extra_move: false`) is locked in automatically. Plans, their events and their legal actions are visible only to their owner; the others see a lock-in marker.
- **Resolution.** When everyone is locked in: committed cards go to discard (played map cards to their play destination), energy is spent, one battle random draw seeds the round's tiebreaks, `tactics.Simulate` resolves the movement, plans that ran get Running, and attacks connect: direct always, area against every opponent of the caster standing in its area at t = 1, a charge if the charger touched its target. The attacker's targets become the creatures hit, so an area attack makes one damage source per creature, each with its own reservations and defense. An attack that misses does nothing (`tacticsMissed`). The resolution (timeline, start and final squares, budgets, Running, the revealed plans with other participants' discarded cards shown as a count) is public. Then the usual Defense opens.
- **Running.** Read by its `on_the_move_defenses_only` modifier, never by ID: only `on_the_move` defenses are offered or accepted; `snapshot.tactics.disabled_defenses` lists the others with the reason. Running expires at the next round's Ongoing Effects (a trigger in its content file, like Protect).
- **Refusals.** `mlsim` (environment and both encoders), the learned v1/v2/v3 policies, the session's scripted minions, the look-ahead opponent and every balance-lab player return `mlsim.ErrTacticsBattle` for a tactics battle.
- **Runner and ops** (`internal/battle/tacticsbattle`, dispatched from `learned/runtime.go`): `tactics_catalog` (heroes, enemies, arenas, rules, published map Move cards), `tactics_start`, `tactics_open` (resume) and `tactics_submit`. Battles are stored with the workspace's battle root (`<battles>/tactics/`) beside a small file holding the setup and each enemy seat's pinned scripted behaviour. After every hero command the runner lets each enemy answer from its own viewer-safe view and legal actions until only the hero has a decision. A per-request write-behind cache keeps the checkpoint in memory and writes it once, so a hero command with four enemies answering takes well under a second (it was over two seconds when every enemy view reloaded the checkpoint from disk).

Tests: `engine/tactics_test.go` (legality, connections, one source per creature hit, charge contact, Sprint, map cards with ignore/choose terrain, energy, spent commitments, Hold and Charge limits, Running and the on-the-move filter and expiry, viewer safety, save/reload during movement and defense, determinism, the rule needing the other two), `battle/tactics_authority_test.go`, the refusal tests in `mlsim`, `learned` and `lookahead`, and `tacticsbattle/runner_test.go` (catalog; a whole battle through the ops, then resume).

## M3 · Enemy behaviour

`tacticsbattle/policy.go` (`scriptedPolicy`), reading only the enemy seat's own viewer-safe view and legal actions, with each seat's scripted settings pinned at start:

- **Offense:** the shipped single-ability roll policy (lock in by rolling, keep the target faces, reroll the rest while rolls remain, play the configured card — Brine Surge — once a round on the attack it will use). A ranged or area enemy takes its ranged/area attack when it has a legal target (an area attack only at the player's current square), then its backup melee; otherwise no attack. Enemies never sprint.
- **Movement:** melee enemies Pursue the nearest opponent (the player). Ranged and area enemies Flee when adjacent, Move to the nearest square in range and line of sight when out of range or sight (cheapest in Move, then nearest in a straight line), otherwise Hold. An enemy commits the fewest cards, up to `ai.max_cards_per_round`, that bring it into range by the end of the round if everyone else held (checked with the same preview the player sees), and never its last card in hand. No energy.
- **Defense:** its defense on each incoming attack while it is legal (Running leaves only on-the-move defenses: the sandbox Ribbon Eel keeps Slip the Current), otherwise the main Pass.

Tests: `policy_test.go` (pursuit and the one-card rule, flee / hold / move into range and sight, range before backup melee, area aim, defense or pass) and `battles_test.go`, which plays 20 whole battles through the runner — every arena, both heroes, each enemy alone and in mixes up to all four — with a simple scripted hero: no refused command, no stuck decision, the slowest hero command about 80 ms.

**Finding (for the user):** in those 20 battles enemies used Brine Lash 49 times and Tide Crown 29 times but their backup melee (Brine Slap, Crown Strike) never. A ranged or area attack also reaches adjacent squares, and the backup melee qualifies on exactly the same dice, so "prefer range, then melee" never reaches the melee. See "Questions for the user".

## M4 · Client

`app/screens/tactics/` and `local_client/tactics/tactics_gateway.gd`; the main menu's **Tactics Sandbox (prototype)** button (`battle.setup.tactics`). *M6 replaced the standalone battle screen described below with the battle screen itself; see M6.*

- **Setup** (`tactics_setup.gd`): hero (with its attacks' deliveries), published map Move cards to add, four enemy slots (1–4, any mix), the arena with a preview of its starts, rule overrides (the numbers, the diagonal rule and the switches, plus a free JSON field for anything else) and the seed (blank: random). Everything offered comes from `tactics_catalog`. **Resume sandbox battle** uses the sandbox's own pointer, `active_tactics_battle.json`, never the normal battle's.
- **Board** (`tactics_board.gd`): a top-down 2D grid with terrain colours from the rules, one clickable button per square (hover: coordinates, terrain, cost), creature tokens (team colour, initials, health bar, a `»` while Running; hover: health, energy, speed, last and planned Move, every attack's delivery text and every status with its rules), area squares, dashed preview paths, revealed paths with ghosts, and attack badges anchored to their target (attacks on you hang below your token) whose hover is the shared attack tooltip plus the delivery and whether it connected.
- **Screen** (`tactics_screen.gd`): renders the authority's result and submits only listed legal actions. Offense: Roll (lock in) / Sprint (skip attack), dice keep-and-reroll with the shared dice tray, ability tiles (disabled with "no target in range and line of sight" when that is why), a tier chooser, then aiming: legal creatures and squares are highlighted on the board and a click submits. Movement: click a square (Move to), click a creature (Pursue / Flee popup), Hold, click hand cards to commit them (a map Move card plays for its amount; shift-click discards it for +1; Know the Land asks for the terrain), ±5 energy, the authority's budget breakdown with the Running warning and the preview's end square and arrival time, Lock in. Defense: each incoming attack with its threatened cards, its legal defenses, disabled defenses with the reason, and No defense; prevention and other cards play from the hand (cards whose choices need a pick open a chooser). The main Pass completes on its own when it is the only action left.
- **Playback**: when a round's damage has committed, the round plays back along the resolved timeline (tokens move in time order, direct hits at t = 0, charge hits at contact, area hits at t = 1, each with its damage and what the defense saved, lethal hits fall at their final square), with a speed control and **Replay round**. During defense the tokens stay on their starting squares with each creature's revealed path and a ghost at its final square.
- **Debug timeline**: a toggle lists the resolved movement: each budget, every step with its time as a fraction and a percentage, waits with reasons, tiebreaks with the deciding rule, charge contacts, stops, and each attack's outcome and hits.
- Godot's JSON writes integers as floats (`1.0`); the runner rewrites whole numbers before parsing a hero command. The round's movement record now also keeps its attacks (with the revealed tier, for the hover contract) and, at the damage commit, each hit's base and final damage, cards removed, defense and whether it was lethal.

Pointer test: `tests/presentation/verify_tactics_sandbox.gd` (about 25 s): the menu tab and setup; Sprint; every intention by clicking (square, creature → Pursue, creature → Flee, Hold); a card and 5 energy committed with the budget and Running warning; lock in; the revealed paths and ghosts during defense; the playback (tokens move, end on their final squares), Replay and the timeline; aiming an attack whose highlighted targets are exactly the legal ones; a round where the hero runs from a direct attack and only Evade is offered (Guard disabled with the reason); resuming a saved battle from the tab on the same squares; a won and a lost battle's end screens (played out through the authority, then clicked); and 1–4 enemies at 1280×720 and 1920×1080 with every token and badge, the Pursue/Flee popup at both screen edges and the hover text inside the viewport.

## M5 · Verify, playtest and document

### Playtests

Eleven battles in the running game (`DICE_AND_DESTINY_INSPECTOR=1 ./scripts/godot.sh`), every arena with both heroes. "By hand" means I chose every action from the screen and clicked it; "autopilot" means a throwaway script drove the same screen controls (buttons through the inspector, board squares and creatures with pointer clicks) with simple play: roll, keep swords, coins or straights, take the best attack in reach, step out of an area attack, otherwise Hold, defend with the best defense. The autopilot plays no cards except hand-limit discards.

| # | Arena | Hero | Enemies | Map cards | Played | Result |
|---|---|---|---|---|---|---|
| 1 | Doorway | Starter | Ribbon Eel, Brine Mask | — | by hand | defeat, round 11 (Eel dead, Mask 8/16) |
| 2 | Pillar Hall | Adventurer | Drowned Regent, Bell Diver | — | by hand to round 9, then autopilot | defeat, round 11 (Regent 12/18, Diver 13/18) |
| 3 | Open Field | Adventurer | Ribbon Eel, Brine Mask | — | by hand to round 4, then autopilot | draw, round 10 (Eel dead in round 4) |
| 4 | Pillar Hall | Starter | Brine Mask, Ribbon Eel | — | autopilot | defeat, round 6 (Mask 13/16, Eel 8/15) |
| 5 | Swamp Crossing | Starter | Ribbon Eel, Bell Diver | Forced March, Know the Land | by hand to round 8, then autopilot | defeat, round 12 (Eel dead in round 6, Diver 5/18) |
| 6 | Doorway | Adventurer | Ribbon Eel, Bell Diver | — | autopilot | draw, round 13 |
| 7 | Open Field | Starter | Ribbon Eel | — | autopilot | victory, round 6 (hero 4/12) |
| 8 | Swamp Crossing | Adventurer | Drowned Regent | Know the Land, Forced March, Trailblaze | by hand to round 2, then autopilot | victory, round 11 (hero 2/15) |
| 9 | Pillar Hall | Starter | Drowned Regent | — | autopilot | draw, round 10 |
| 10 | Doorway | Starter | Brine Mask | — | autopilot | defeat, round 7 (Mask 2/16) |
| 11 | Pillar Hall | Adventurer | Drowned Regent, Bell Diver | — | autopilot | defeat, round 10 (Regent dead, Diver 18/18) |

Screenshots: `tactics-sandbox-playtest/` (setup; the Ribbon Eel plugging the Doorway; a dodge plan against Tide Crown; the debug timeline; the per-card Move tags; Forced March and Know the Land across the swamp; a Charge taking the square the Bell Diver paid to enter; the incoming-attack panel; stacked badges; the end screen; a Steady Guard choosing between two attack badges).

What worked as intended:

- **Choke points and cover.** In the Doorway the Ribbon Eel plugged the gap and blocked the Brine Mask's line of sight for four rounds; Pillar Hall pillars broke sight and permissive corners let shots past a single pillar.
- **Dodging area attacks.** Leaving Tide Crown's 3 × 3 cost a card or 5–10 energy and Running (Guard lost), and was usually worth it; standing in swamp made the same dodge cost twice as much.
- **Charge.** It closes and strikes in one action, and since it does not run, Guard stays. It was the hero's main damage in both wins.
- **Map cards.** Forced March crossed four swamp squares at cost 1 each (arrival t = 2/5); Know the Land asked for a terrain and made swamp cost 1; the printed 5 energy was paid; the sprint bonus counted the map card (Move 7 = base 2 + map 4 + sprint 1).
- **Simultaneous reveal.** Secret plans, the movement preview, contested squares and the timeline all read correctly; I never saw an enemy react to a plan it could not have seen.

### Findings for the user

1. **Two enemies beat the hero.** The heroes have 12 health (more with map cards) against 15–18 per enemy, and the enemies' defenses absorb a lot. Of seven one-against-two battles I lost five and drew two; one against one went two wins, one draw, one loss. The setup screen decides the difficulty, so this is a note rather than a bug.
2. **Draws are common.** Three of eleven battles ended with both sides at 0 in the same final commit. That follows from simultaneous damage; I did not compare the rate with normal battles.
3. **Energy piles up.** The hero finished battles with 50–74 unspent energy. Moving makes you run (losing Guard), so Hold is usually right and energy-for-Move is rarely worth buying. Lower energy income or a softer Running would change that.
4. **Running follows the plan, not the walk.** The Bell Diver discarded a card to step into a square my Charge reached first. It never moved, yet it ran and could not Guard. This is the plan's rule (a budget above base speed runs), but it felt harsh. Running could instead require actually moving more than base speed.
5. **Speed-1 melee enemies stall at swamp.** Swamp costs 2 and a speed-1 enemy only spends a card when that card brings it into range this round, so the Bell Diver waited at the swamp's edge for five rounds while I shot it. Options: let the AI spend a card whenever its base speed cannot enter the next square, or carry unspent Move between rounds.
6. **Only area attacks can be dodged.** Direct attacks always land, so moving away from melee or a ranged attacker never helps your defense; Hold and Guard is nearly always right against them. Movement mostly matters against Tide Crown and Fireball and for getting into range.
7. **Hand-limit discards most rounds.** Income draws a card a round and holding commits none, so the hero discarded to the hand limit almost every round. The choice is to waste those cards or spend them on Move and lose Guard (Running).
8. **The defense view keeps tokens where they started** (default 5). A faint ghost marks the final square; I misread a Brine Mask's position once because its solid token was still on its old square. A stronger ghost, or showing the final square solid with a faded trail, would be clearer.
9. **Small UI note, not changed:** Know the Land also offers "Make Floor cost 1", which does nothing on these arenas.

### Fixes made while playtesting

- **Per-card Move during movement** (plan §9.3, missed in M4): every hand card shows "+1 Move" (a map card: "Play +4 · discard +1 Move"; more while sprinting). The authority prices it in the viewer's own view (`snapshot.tactics.hand_move`, `tactics.CardMove` / `MapCardMove`); another viewer never sees it.
- **Badges no longer overlap.** They stack per drawn square and side, an area aimed at your square hangs below your token with the other attacks on you, and any badge that would still touch another (one below you and one above the creature diagonally below you) steps away.
- **Defense cards target attack badges** (`AGENTS.md`, card targeting): an attack on you lists its threatened cards beneath its badge; a card that can be played on exactly one attack plays at once; with several, each eligible badge lights up and is the card's only target (Cancel spends nothing). Program cards offer a plain start beside their pre-targeted starts; when targets are on offer only the targets are shown, so the ability chooser no longer lists "Play Strong Swing" beside the abilities. The fallback chooser names attacks ("On Brine Mask's Brine Lash") instead of their ids.
- **Incoming attacks** read "7 damage → 4 left" after a defense instead of the remaining damage alone next to "prevented 3".
- The end panel is compact and sits high, so **Replay last round** plays on a visible board; playback floaters are wider and stay inside the board.
- Inspector ids for hand-limit discards and card-choice options; the inspection state also reports the arena, kept dice, legal aim squares and creatures, and the view.

Tests added: hand Move values in `TestSprintMapCardsEnergyAndSpentCommitments` and `TestCardMoveValues`; the pointer test checks the "+2 Move" tag while sprinting, that six badges on three neighbouring creatures never overlap (it fails on the old stacking), and a seeded defense with two attacks on the hero: threatened lists under both badges, a Steady Guard click lighting both badges, Cancel spending nothing, and a badge click preventing damage on that attack only.

### Verification (final run)

- `go test ./...` passes.
- Godot: `verify_battle_authority.gd`, `verify_tactics_sandbox.gd`, `verify_simultaneous_play.gd`, `verify_expedition_statuses.gd`, `verify_brine_mask.gd`, `verify_adventurer_battle.gd` and `verify_character_creation.gd` pass (earlier in the work also `verify_brine_pair.gd` and `verify_drowned_oracle_minions.gd`).
- Two Godot scripts fail **on `main` too**, with the same assertions (checked in a clean checkout of the plan's base commit): `verify_expedition_map.gd` ("Take Stock offers its map play at its printed 5 energy", which shows 3) and `tests/phase3/verify_learned_battle.gd` ("character selector is missing"). This branch does not touch either area.

## M6 · On the battle screen (user feedback)

After M5 the user asked for the sandbox to keep everything from the battle screen — the player's stats, the dice and buttons in their places, the cards at their size, lowered and raised on hover — with only the grid new in the middle, enemy stats shown at the upper right (there is no enemy picture), and a battle map that can be moved around. The standalone screen (`tactics_screen.gd`, `tactics_board.gd`) is gone; the sandbox now plays on `app/screens/battle/battle_screen.tscn` with `tactics_mode` set.

- **Everything is the battle's own:** the round banner and the top utilities (Enemies, Log, Inspect, ⚙, plus Timeline), the dice tray with Roll and Skip (Sprint in Offense Before), the ability rail and inline tiers, the fanned hand, your stats at the lower right, the Defense dock with Incoming Attacks and Pass, attack intents with the cards they threaten, the damage stacks, defense cards aimed through attack badges, hand-limit discards, wound review and the end of battle.
- **The grid** (`presentation/battle/tactics_battlefield.gd`) takes the place of the scenery's fighters, over the same backdrop. Each token is its creature's fighter: attack intents hang above it, offensive targets sit on it and the aim line reaches it. Drag the grid to move it, scroll to zoom; both survive the screen's rebuilds. Only the grid takes the pointer, so the HUD behaves as in battle.
- **Enemy stats** (the battle's stat block: name, energy, health, piles, statuses) stack at the upper right in seat order. Clicking a name, or the enemy's token, focuses that enemy and shows its dice beside its stats, as clicking a name does in battle. The cards your attack threatens hang beneath the target's stats; the next enemy's stats move down to make room.
- **Tactics-only parts** (`app/screens/battle/battle_tactics.gd`, called from small hooks in the battle screen): the movement plan in the ability rail (intention, Move breakdown, Running warning, preview; Hold, −5✦, +5✦) with **Lock** where Roll sits; each card's Move on the card during movement; area attacks aimed on lit squares (Choose a square · Cancel); the Pursue/Flee and terrain choosers; the reach of each attack and Running's reason in the ability hovers; a missed attack (dodged, out of reach) shown only on the grid, with no intent or incoming attack; the playback after the commit; the **Timeline** utility (speed, Replay round, debug timeline); Settings → Leave to the main menu (the battle stays saved); at the end, Replay last round, New sandbox battle and Main menu.
- **Seat alias:** the `tactics_*` ops present the hero seat under the battle screen's human alias (`blade`), as learned battles do, and map commands back (`learned/runtime.go`). The runner and its tests keep the `hero` seat.

Tests: `TestTacticsOpsAliasTheHeroForTheBattleScreen`; the pointer test is rewritten for the battle screen: the battle's HUD (scenery, roll dock with Sprint, the ability rail, the fanned hand lowered and raised by hover at the battle's card size, your stats, the enemy's stats at the upper right, the utilities); Sprint's confirmation; every intention by clicking; a card's Move tag and commitment; energy; lock in; the defense view with paths and ghosts; the playback, Timeline and Replay; targets in range on the grid; Running with only Evade (Guard's hover gives the reason); dragging and zooming the grid; leaving and resuming; won and lost endings; a seeded Fireball aimed on lit squares; a Steady Guard choosing between two attack badges; and 1–4 enemies at 1280 × 720 and 1920 × 1080 with tokens, labels, names, stacked enemy stats, popups and hovers inside the viewport (161 checks).

Verified after M6: `go test` for `tactics`, `snapshot`, `engine`, `tacticsbattle` and `learned` passes; Godot `verify_battle_authority.gd`, `verify_tactics_sandbox.gd`, `verify_simultaneous_play.gd`, `verify_adventurer_battle.gd`, `verify_brine_mask.gd`, `verify_brine_pair.gd`, `verify_drowned_oracle_minions.gd` and `verify_expedition_statuses.gd` pass (the battle screen's own flows are unchanged outside `tactics_mode`). Live checks in the running game: Open Field, Pillar Hall and Swamp Crossing with one and four enemies — the movement step, square and token clicks, card commitments, Lock, a dodged Tide Crown, Magic Missile aimed on the grid, the defense view with an attack's threatened cards under its badge and threat ribbons in the hand, the Timeline, map cards and Know the Land's terrain chooser, and resuming. Screenshots 13–17 in `tactics-sandbox-playtest/`.

## M7 · Replay the whole battle (user request)

- **The authority keeps every round.** When a round's movement resolves, the previous round joins `TacticsRuntime.History` (oldest first) and the new one becomes `Movement`. Each round also records every creature's health when its movement resolved (`health_before`) and after its damage committed (`health_after`). It is battle state, so it survives saving and resuming. Battles started before this change keep only the rounds resolved since.
- **`tactics_history`** (`tacticsbattle.History`, served by `learned/runtime.go`) returns every resolved round as the hero may see it, built by the same viewer-safe view as the last round (`snapshot.TacticsHistory`): other participants' discarded cards stay a count, and the hero seat is aliased like the other ops.
- **The battle screen** replays the battle so far round by round: each round's start squares, health bars from its recorded health (dropping as each hit lands), its area attacks, strikes with their defense results and falls, with creatures that fell earlier off the grid and a "Round 3 · 3 of 11" banner on the grid. The end-of-battle panel steps aside during any replay, and **Stop replay** ends it at once. It is offered as **Replay whole battle** at the end and **Replay battle so far** in the Timeline utility; speed cycles 1×, 2×, 4×, ½×. The final round now plays automatically before the end panel returns, and a creature killed in the replayed round is shown moving until it falls (the one-round replay used to hide it). Hit texts that land together stack instead of covering each other. With one enemy the end panel now reads "You 0/12 · Ribbon Eel 11/15" rather than the classic battle's "Blade · Goblin".
- The HUD (your stats, enemy stats, hand) keeps showing the battle as it stands during a replay; only the grid replays.
- **Fix (user report):** an enemy's attack badge and the threatened-card row under it no longer land on creatures. On the grid the badge goes beside its attacker on the first clear spot (above, beside, below, then a ring further out) that covers no token, ghost or other badge, stays on the battlefield and clear of the enemy stats; badges settle in a fixed order so they never swap. The card row's height is no longer capped by the attacker's stats (they sit at the upper right in the sandbox). The pointer test checks every badge and its cards against all creatures, ghosts and other badges (it fails with the old placement).
- **Fix (user report):** aiming an area attack, a click on a creature's token now aims at the square it stands on (an enemy can be the centre of a Fireball); it used to open the enemy's stats instead. The pointer test centres Fireball on the enemy by clicking it.

Tests: `TestRunnerPlaysASandboxBattleToTheEnd` checks the history holds every round in order with health before and after, and that the last round shows the loser at 0; `TestTacticsOpsAliasTheHeroForTheBattleScreen` covers the new op. The pointer test plays a won and a lost battle to the end and replays each whole: the round count matches the authority's history, the end panel steps aside with Stop replay and the banner, every round plays in order, the end comes back, and Stop ends a replay at once (181 checks). `go test ./...`, `verify_battle_authority.gd` and `verify_simultaneous_play.gd` pass.

## M8 · The drawn 2.5D grid (user request, 2026-12-23)

The grid is now an angled, drawn board with 3D creatures (the kit in `docs/ui-mockups/art-angles-2026-12-21/grid-kit-2026-12-23/`), in the same place on the same battle screen. No rule, op, view or content file changed. Pictures: `docs/ui-mockups/tactics-ink-grid-2026-12-23/`.

**Where it lives.** Everything 3D is in `presentation/battle/ink_grid/`, so other branches that change the grid merge easily:

- `kit/` — the kit as delivered (scripts, shaders, board, four models), with the half-size ink pictures only (50 MB) and without the sounds, because the game plays no sound yet. The half-size pictures look the same as the full ones even at the closest zoom (3×, checked at 3456 pixels wide). When a model is replaced, take its `body.glb` and its skins together and run the import (`./scripts/godot.sh --headless --editor --import --quit`); the launcher does not notice a changed model by itself.
- `ink_view.gd` — the camera as plain arithmetic: square ↔ screen, from any side, with or without a display.
- `ink_camera.gd` — where the camera stands, kept for the battle: the place it looks at, zoom, turn, its two angles and its lens. `ink_camera_panel.gd` — the sliders for them. `ink_size_panel.gd` — the sliders for the creatures' sizes. Both are built from `ink_panel.gd`.
- `ink_board.gd` — the kit's board made to be seen from every side (the rock edge at the back, walls broken down for either view) and its glass pillars; the kit's own script stays as delivered. Three of the kit's shaders differ from the delivery: `skin.gdshader` and `skin_heart.gdshader` have `wide`, and `statue.gdshader` shares `statue.gdshaderinc` with `ghost.gdshader` and no longer tears itself into strokes.
- `ink_battlefield.gd` — extends `tactics_battlefield.gd`: the same data, signals and inspector ids with its own geometry, labels and picking.
- `ink_stage.gd` — the small 3D view. The battle screen rebuilds its controls after every step, so the screen keeps this node and hands it to the new grid.
- `ink_walls.gd` and `walls/` — the walls of a hall round the board.
- `ink_actor.gd` — one fighter: model or stand-in picture, ring, walking, turning, and the test whether a point is on its body.
- `ink_round.gd` — which move, effect, flinch, guard and fall belongs to which moment of a played-back round.

`tactics_battlefield.gd` (the flat grid) only gained a few small functions the drawn grid overrides, and `chosen`, `choices` and `clicked_floor`. `battle_tactics.gd` picks the look.

**Picking.** A click goes from the pointer to the floor. A creature is taller than its square, so:

- a click on its **drawn body** (tested against the posed model, nearest creature first) means the creature; a click beside the body means the floor there, even inside the box round the creature;
- when the body hides another square, the Pursue / Flee popup also offers **Move to (x, y) behind**; clicking through your **own** figure plans that square at once;
- aiming an area attack, a click on a body aims at the square it stands on, or at the lit floor behind it if its own square is not lit;
- a drag that starts on a body moves the board and selects nothing. The zoom keeps the floor under the pointer in place, and so does the drag; a trackpad's pinch and two-finger scroll zoom too.

**Turning the board** (user request, 2026-12-23). Holding the **right mouse button** and dragging turns the board freely, all the way round; **Q** and **E** turn it to the next side, **F** brings back the front. The left button still moves it. The flat grid does not turn, and there the right button still moves it.

- The turn is only for the look: squares keep their names, and nothing is sent to the authority. `battle_tactics.gd` keeps the `camera` for the battle; the inspector reports it. `pan` and `zoom` there belong to the flat grid.
- The board turns about the place the camera looks at. It always fills the free part of the screen, so a side that needs more height than the front is drawn smaller (see "The board fills the screen").
- The right button is taken in `_input`, before the controls: a turn may start on a creature, a badge or beside the board, never on a card or a panel, and goes on when the screen is rebuilt.
- The kit was drawn for one camera. Its front edge is hung at the back too; the wall blocks beside a way through sink on the side the camera is on (`seen_from`); pillars and walls turn to glass for whoever stands behind them **as seen from the camera**, and for a square there that is pointed at or planned (see "Glass pillars"). A fighter that is still a picture is turned to the viewer.
- Anything new on the grid must ask `ink_view.gd` for `front`, `right`, `nearness` and `foot`, never take x for sideways or y for near.

**The camera's angle** (user request, 2026-12-23: zooming in only enlarged the picture, with the overview's steep angle). Zooming now walks the camera closer **and lower**: from the overview's angle (30°, the user's choice of 2026-12-23; the kit's is 44°) down to 18° at the closest zoom (3×), just above and behind whoever stands in front, and it looks up from the floor to chest height so that heads stay on the screen. Most of the way down comes first (21° at 1.75×).

- To find the best angle while playing: hold the **right mouse button and drag up or down** (the way a drag starts decides between turning and tilting, never both), or open **Camera** at the upper left for sliders (they open over the enemy stats, so that the whole board is seen): angle (10–80°), zoom, and depth (the lens, 12–45°; the kit's is 24°). An angle set zoomed in counts for zoomed in, one set zoomed out for zoomed out; in between it blends.
- The angles and the depth are saved in `battle_preferences.cfg` (`tactics` / `camera`); *Start values* forgets them. The start angle they were chosen against is saved with them: when the overview's start angle in the code changes, it shows once in place of an older saved one. The game's own values are `START` in `ink_camera.gd`: when the user has settled on numbers, put them there.
- Lower angles hide more floor behind pillars and walls, so these turn to glass over a longer stretch; a fighter that is still a picture leans back with the camera's angle.

**The Drowned Regent's model** (user request, 2026-12-24, after asking why it alone faced the camera and not its target). It was the last fighter that stood as a flat picture, and a picture has to be turned to the viewer, or it would be seen as a thin line. It now stands as `kit/c/drowned-oracle`, the 3D model of the Drowned Oracle drawing (the Regent's battle picture is that painting with a gilded crown and blue cloth), so it turns to its foe, glides, throws the water from its bowl, reels and falls like the others.

- It was put in at size 1.12, as tall as its picture was (`board.as_picture`); since the user's choice of sizes below it stands at 0.896, which is 1.4 squares. Its front (`forward`) is where the bowl points, a little to the left of the drawing's front, and the thrown water goes that way.
- Tide Crown and Crown Strike both use its one attack; the water leaves the bowl 1.35 seconds into it. Crown Strike's hit is drawn as water now, not as steel.
- Its battle portrait outside the grid is unchanged.
- **Its light falls on its own body** (2026-12-24). The orb under its hood glowed, but lit nothing, and its cloth hid it completely from the side and from behind. Now it shines on the arms, the bowl and the cloth that face it, and comes softly through the veil, so its glow can be seen from every side; the drawn folds stay dark. It is a small light at rest, grows while it strikes and goes out when it dies. Without colour it is a little chalk. It is one entry, `light`, in `info.json` (`kit/lamp.gdshaderinc`, `_lamp` in `kit/creature.gd`); `through` 0 keeps the light inside the hood, `power` makes all of it weaker or stronger. It costs nothing for creatures without that entry.

**The creatures' sizes** (user request, 2026-12-23: change them in the game, to find out which sizes suit). **Sizes**, under *Camera*, opens a slider with − and + for each kind of creature in the battle, the hero included, and one − and + for everyone. It opens over the enemy stats like the camera's sliders, and one closes the other. It changes the board at once, at any moment of a battle.

- 100% is the game's own size: `board.size` in the model's `info.json` (1 for a stand-in picture). The range is 50–200% (`SIZES` in `ink_actor.gd`), one press is 5%. The second number is the height in squares, for comparing creatures.
- Saved in `battle_preferences.cfg` (`tactics` / `sizes`) as kind → size on the board, only where it differs from the game's own: `{"bell-diver": 0.736}`. A kind is the model, or the character for a stand-in (when a stand-in gets its model, the share chosen for it carries over); equal creatures and both heroes share one. *Start values* forgets the sizes of everyone in this battle. A saved size that equals the game's own is forgotten.
- **The sizes the user settled on** (2026-12-24) are the game's own now, for creatures that take one square:

  | Creature | `board.size` | Height in squares |
  | --- | --- | --- |
  | Blade Warden (both heroes) | 0.912 | 1.8 |
  | Bell Diver | 0.828 | 1.7 |
  | The Drowned Regent | 0.896 | 1.4 |
  | Ribbon Eel | 0.69 | 1.3 |
  | Brine Mask | 0.60 | 1.2 |

  A new creature of one square fits between them: 1.2 squares for a small one, 1.8 at most. Creatures that take several squares come later and need rules first. The height counts from the floor to the top of the head at rest, also for a body whose lowest coils hang below its own floor (`lift`, the Ribbon Eel; it read 0.3 squares too tall before).
- Only the look changes. A creature still takes one square, its ring stays one square wide, and the overview keeps its size, so that a slider moves nothing but the creature. Its steps, reach, outline for clicks, badge place and contrast follow its size (`resize()`), and the picture gets the room above the board it needs (`scene_rect(grown)`).
- Sharpness is no limit: a model is as sharp at any size, and only at 160% **and** the closest zoom are its pen lines slightly softer. Space is: from about 130% the head leaves the picture at the closest zoom, and the body hides more squares behind it. A fighter that is still a flat picture softens when it is made larger.

**Sharp on every screen** (user report, 2026-12-23: the models looked hazy and blurry on the board). There were two causes: the 3D picture was always made for a 1920 × 1080 window and then stretched (1.8 times on the user's MacBook), and small figures were lifted towards grey.

- The 3D picture now has **a dot for every dot of the screen** (`real_dots()` in `ink_battlefield.gd`), in steps of 64 whole screen dots, so nothing is stretched. `CanvasItem.get_screen_transform()` leaves out the window's own stretch; ask `get_viewport().get_final_transform()`.
- Where there is room it is drawn 1.5 times as large and shrunk, for clean pen lines; a picture that fills a dense screen is drawn at its own size with 4-sample edges (`larger()`, `MOST` in `ink_stage.gd`). Never use a scale in between: 1.125 or 1.25 blurs the lines. Above 4K it is drawn smaller than shown, to spare the graphics card.
- **Zoomed out**, pen lines are thinner than one dot and would average to grey. Figures below 300 dots tall, and fully below 170, get more contrast over wider shapes instead of a rim light (`BOLDER` in `ink_actor.gd`, `wide` in the skins; half as strong in black and white), so black parts stay black. These settings go to the creature's skin only: the Brine Mask's beam has a `wide` of its own. The chalk cracks in the floor are fainter there (`CRACKS`).
- **Shape of the screen:** `window/stretch/aspect` is pinned to `keep`. The game keeps 16:9 and other screens get black bars: left and right on a 49 or 57 inch ultrawide, a little above and below on a MacBook. It is never stretched.
- To see any screen without owning it: `devtools/ink_grid_pictures.gd screen=5120x1440` (bars included).

**The board fills the screen** (user request, 2026-12-23: the grid took up only a small part of the screen, and the round's banner at the top kept it small). On the grid the battle screen now differs from the ordinary battle in this:

- The round stands as a plaque in the upper left corner, with *Camera*, *Colour* and *Sizes* under it: the board is narrower at the back, so that corner is free. A replay's label and *Stop replay* hang below. The utilities are a little wider, so their words fit.
- `FREE_AREA` (`tactics_battlefield.gd`) is everything above the dice panel and beside the enemy stats. `ink_view.gd` enlarges the overview until heads, sides or names reach its end (`_filling`), at any angle, from any side and for any board size. The front edge is 1,208 pixels wide at 44° and 1,341 at 38° (it was 1,025); at the start angle of 30° it takes the whole 1,524.
- Closer up the picture goes back to the kit's own lens, so the closest zoom looks as before.
- Fighters pass behind the enemy stats when zoomed in, so these have a dark ground of their own.
- What limits the board now is the dice panel at the lower left: its top is at 704, and the squares above it must stay clear. With the hand lowered there is an empty strip in the middle, below the board.

**Glass pillars** (user report, 2026-12-23: pillars "shredding" while the camera moves and sometimes when still). That was the old way of thinning them out: torn strokes fixed to the screen, which crawled over the stone with every movement. A pillar now fades smoothly to 22%, as a whole and without its back showing through; its foot and its shadow stay. It only fades as far as it really covers somebody (`covered()` in `ink_view.gd`), so one that merely stands near stays solid, and turning the camera changes it by at most 0.07 per degree.

**The walls of a hall** (user request, 2026-12-24: walls round the battlefield, "like we're in some sort of old building/ dungeon", and see-through while the camera looks from behind one). `ink_walls.gd` puts four walls round the board: hewn blocks with a barred gate, niches with chains, a hole, cracks full of dead roots, and roped piers between them.

- **Which arenas:** `HALLS` in `ink_stage.gd`: Pillar Hall and Doorway. Open Field and Swamp Crossing lie outdoors and have ruins (below). In the Doorway the wall across the middle runs on into the walls round it.
- **Only for the look.** The walls take no square and no rule knows them. They stand 0.42 squares off the board, so that nobody on an outermost square reaches into them; between is a strip of narrow paving, darker than the squares.
- **See-through:** `left_of()` says how much of a wall is left, from the camera's place alone. A wall is solid from inside, is glass before it hides any square, and never more than two are glass at once. In between it fades over about 4.5 degrees of turning. Its lowest course stays and shows where it stands. Of the rest only the pen lines are left, very faint: a see-through grey would lie over the whole board like fog. Walls are drawn last, over the glass pillars (`LAST`).
- **The drawings** are eight pieces on one sheet, `walls/walls.res` (15 MB in memory), 3 squares wide and 4.125 high each; `walls/walls.json` has the outlines of the openings, which are cut out and set back 0.34 squares. The drawings, the prompts and the script that cuts them out are kept outside Git in `~/games/drawing-to-3d-tools/grid/walls/` (`w1.py`, `bake.py`, `tidy.py`). To change a wall, change `ORDER` (`-` mirrors a piece).
- The walls are darker than the board and lose their light towards the top (`dim` in `walls/wall.gdshaderinc`), so that the creatures stay the brightest thing. They cast no shadow, or the board would lie in the dark. In colour: sand-coloured stone, moss at the foot, rust on iron and where water ran down; without colour they are pen drawings.
- The free space of the board has not changed: the far wall fills what was empty above it.

**Ruins round the open places** (user request, 2026-12-24: walls for the Open Field and the Swamp Crossing too). The Open Field is the court of a fallen keep: broken walls, one tall window, a doorway, dead grass. In the Swamp Crossing the swamp runs in and out under two arches hung with roots, past sunken walls and a dead tree.

- `ink_ruins.gd` extends `ink_walls.gd`, so everything above holds for them too: off the squares, no rule, the same glass before the camera, the same shader. `RUINS` in `ink_stage.gd` lists the arenas, `PLACES` in `ink_ruins.gd` says which piece stands where, how far it has sunk and which way round. To change a ruin, change that list.
- **Their outline is broken**, so the dark outside shows over and through them. Each drawing on `walls/ruins.res` (14 MB in memory, only in these two arenas; the dungeon's sheet is not loaded there) comes with the shape of its stone in `walls/ruins.json`: triangles for the front and the edge round it. The game gives it a back and a thickness; the edge shows the stones beside it, mirrored, and is lighter where it looks up. Grass, roots and twigs are too thin for that and are a flat cut-out before the stone (`wall_cut.gdshader`, channel b of the sheet).
- **Without a roof** light reaches the top (`sky` in `walls/wall.gdshaderinc`), and in the swamp the moss climbs higher (`wet`).
- **The swamp runs on** to the edge of the rock wherever swamp squares reach the edge of the board (`_outlets()` in `ink_board.gd`); the lowest course and the paving leave it room. That strip has no chalk lines, because it is no square.
- They keep the sounds of the field and of the swamp (`_surroundings()`), not of a hall.
- About 8,500 triangles each, built in 0.04 seconds; as fast as the Pillar Hall on the user's Mac (145 frames a second in a small window).
- The drawings, their prompts and the script that cuts them out are kept outside Git in `~/games/drawing-to-3d-tools/grid/ruins/` (`r1.py`, `pieces.py`, `bake.py <folder>`).

**The fireball** (user request, 2026-12-24: the old one was "way too cartoony, way too colorful"; then "more realistic to heat and the colors that indicate it"; approved the same day). It gathers in the hand while the hall darkens, flies in a straight line, everything is drawn into it for a moment, and it bursts. Black smoke, cracked and burning squares, embers and ash stay for about six seconds; whoever was hit catches fire, and the room keeps the burn (both below).

- **Where:** `ink_fireball.gd` (one fireball; everything it shows follows from its `clock`, seconds from the burst) and the shaders and drawings in `fireball/`. `ink_round.gd` gives the cue `kindle`, `ink_stage.gd` runs it.
- **Colour is heat.** Everything that burns has a temperature in thousands of kelvin and looks its colour up in one table, `HEAT`: black, deep red, orange, yellow, white, blue. Without colour the same table gives only the brightness. To change the fire's colours, change that table and never a single effect. The coal is hottest at its nose, where it meets fresh air; the flames cool behind it; the burst cools from its heart outwards and over time (`cooled()`: the hotter, the faster). The light on walls and floor has the colour of whatever burns at that moment.
- White and blue-white are hotter than a real fire gets; the blue of a real flame is gas that burns clean. The full range was chosen because it looks more dangerous.
- **The drawings and the scripts that bake them** are kept outside Git in `~/games/drawing-to-3d-tools/grid/fire/` (`bake.py`, `bakehead.py`).
- **Cost** (MacBook, limit off, 1280 × 720 window): 158-168 frames per second in a busy round with a fireball, slowest frame 18-19 ms, 1,264 MB of video memory. The drawings are loaded with the board, or casting would stutter. The first run after a change of its shaders can have one slower frame (99 ms once).

**Burning bodies and the marks that stay** (user request, 2026-12-24: the effect of a hit on any creature "without having to work on each individual model"; then: what is left must be "a portion of their body", so that different abilities can leave "different kind of marring and scarring"; approved the same day). Whoever a fire strikes burns for about eight seconds, writhes, and keeps burnt places: charred skin, soot round it, a singed edge. The rest of the body keeps its colours. Further hits add their own places, until after many of them somebody is burnt from head to toe.

- **Where:** `ink_harm.gd` (who burns, the flames, the marks) and `harm/`. Every skin includes `harm/harm.gdshaderinc` and passes its colour through `harmed()`; a new creature gets the effect by that line alone. The flat stand-in picture of a creature without a model has it too.
- **A mark** is a place on the body at rest and how far it reaches, so it moves with the body. One hit leaves a large one on a broad part of the side the fire came from, away from older ones, and three splashes. `COVERS` says how much of the body they cover: 7% plus 40% of the share of health the hit took, at most 40%. The reach is measured on the body itself, so that it holds for a thin eel and a round crab. A skin shows up to 12 marks (`MARKS`); beyond that the smallest give way.
- **A hit that was prevented entirely** burns nobody.
- **Marks belong to a round.** A replay shows only those of the rounds before it and the ones it makes itself. When a battle is opened again, `remember()` puts them back from the authority's record of all rounds (`tactics_history`). For that, their places follow from the record alone (`_blows()` in `ink_stage.gd`), never from how somebody happened to move. The rules know nothing of marks.
- **Drawing order** on the grid (`ink_board.gd`): glass pillars behind a fire from 10, everything that burns from 50 (`FIRE`), glass pillars before it from 60, glass walls from 116.
- **The drawings and the script that bakes them** are kept outside Git in `~/games/drawing-to-3d-tools/grid/harm/`.
- **Cost** (MacBook, limit off, 1280 × 720 window, colour): 172, 170 and 166 frames per second standing, turning and in a busy round (before: 197, 189 and 168); slowest frame 14, 16 and 39 ms.
- **Open:** other kinds of marks (frost, poison, salt).

**Sword cuts** (user request, 2026-12-24, the second kind of mark). A blow of the hero's sword leaves a gash that opens along the blade's way, throws off drops, runs down and dries within nine seconds, and stays. Flesh is cut red; bone, brass and cloth are only scored black, for they have no blood. A heavier blow cuts longer and wider, and from 22% of somebody's health on it leaves a shallow second cut beside the first.

- **Which blows:** `LEAVES` in `ink_round.gd` says which drawn effect leaves which kind of mark: `slash` (Strike, Guarded Strike, Measured Strike, Decisive Blow, Charge) a cut, `fireball` a burn. A new sword ability gets cuts by having the `slash` effect.
- **A cut** is the line where the plane of the swing meets the body at rest (`_slashed()` in `ink_harm.gd`, `harm/gash.gdshaderinc`), so it runs over the folds and limbs of any body, a new creature's too. It is laid where it crosses as much of the outermost surface as it can, away from older marks, and never over the creature's own light. What is flesh is told from the painted colours: light means bone, brass or cloth. The models' own surface directions point the wrong way in places, so the shader works them out itself.
- **Where it can be seen:** the swing carries round the body towards the side the battle opens on (`CARRIES`), else whoever struck would stand before the cut. Seen small, a cut keeps the width of a pen line.
- **Marks are worked out when a round begins** (about 5 ms for each blow) and shown when the blow lands; a battle that is opened again works out the same ones. A body shows up to 10 cuts (`GASHES`) beside its 12 burns.
- **Cost** (MacBook, 3456 × 2160, limit off): with ten cuts on each of four creatures 145 frames per second, and close up 115 (without: 134 and 126), so less than 1 ms per frame.

**Marks belong to wounds** (user request, 2026-12-24: when the wound that made a mark is fully healed, the mark goes). Every cut and burn on somebody names the wound its blow made in the authority's ledger. As cards come back out of that wound its marks close: a cut from its ends, with a thin pale seam behind it, a burn towards its middle. Healed in full they are gone, and those of other wounds stay as they are. It is a picture of the wounds, not a condition: no rule reads it.

- **The link** is the hit's own ID: `TacticsHitResult.SourceID` is the `SourceID` of the `state.Wound` it made, for the hero and enemies alike. `battle_tactics.gd` tells the stage at every redraw how many cards each open wound still holds (`_open_wounds()`), and `heal()` in `ink_harm.gd` has every mark follow its own. A new kind of mark, a new creature or a new way to heal needs nothing of its own.
- **The record of a round** keeps how much of every wound was open when its damage committed (`TacticsMovement.Wounds`, new), so that a replay shows the marks as they were then, and a battle that is opened again lays new cuts where healed ones had left room. In older records it is null; their marks show whole in a replay and follow the ledger afterwards.
- **Secret heals:** Revive and Rebirth are secret plays, but the ledger in the others' snapshot shrank before the reveal. During a secret step everybody else's wounds now stay as the step began (`SimultaneousPublic.Wounds`, `woundsForViewer()`), in every battle and not only on the grid.
- **Burns on the room** are nobody's wound and stay.
- **What can heal:** no deck of the sandbox holds a healing card so far; Revive and Rebirth are in the Reclaim tree of the General cards.
- **Checked** in the part `ink_harm` (half and full healing, other wounds untouched, replays, opening again, and a real battle whose marks name wounds of the ledger), `TestASecretHealShowsOnlyAtTheReveal`, and the tactics test of the round's record.
- **Cost** (MacBook, 3456 × 2160, limit off): with ten cuts on each of four creatures 136 frames per second, and close up 106.

**Marks of the sea** (user request, 2026-12-24: wet, salt-crusted wounds from the sea creatures, "and also … the brine mask laser attack having some marks being left"). Four more kinds of mark, so that every blow known today leaves its own (`ROUND.leaves()` in `ink_round.gd`; Magic Missile leaves none, on purpose):

- **Sear** — Brine Lash and its splash, the mask's green light: a narrow burnt groove along the beam's way. It glows green-white for a few seconds, cools, and leaves bleached, cracked skin.
- **Crush** — Sunken Toll, Salt Crown and Brine Slap: a burst bruise with cracks like rays, soaked at first.
- **Coil** — Coiling Snare: slanting welts round the body with prints of scales and strips of torn skin.
- **Tide** — Tide Crown and Crown Strike: tide lines of salt with drips and small sores.
- **They dry:** wet and dark at first, then salt crystals grow from the edge inwards (`BRINE` in `ink_harm.gd`, a course of about 11 seconds). Water flies off at the blow; the sear throws none.
- **Where:** `harm/brine.gdshaderinc` and `harm/salt.res` (a seamless sheet of salt crystals). A body shows 8 of them besides its cuts and burns. All the rules of the other marks hold: partial, adding up, carried round the body so that they don't pile up, belonging to a wound and closing when it heals, back in replays and reopened battles.
- **A new ability** gets its mark from its effect (`LEAVES`), or by a third entry in its line of `ABILITIES`.
- **Checked** in the part `ink_sea`; `ink_models` fails when an ability of the catalog has no mark.
- **Cost** (MacBook, limit off, four creatures and the hero with eight sea marks each): 194 frames per second at 1920 × 1080 (221 without marks) and 166 at 3456 × 2160.

**What a spot is made of** (user request, 2026-12-24: pale skin was taken for bone, so cuts did not bleed; "fix this and create some effects for it"). Paint alone cannot tell pale skin from bone. Each model now has a small map, `kit/c/<name>/stuff.res` (512 pixels, 0.3 MB: flesh, metal, cloth; the rest is bone, shell and horn). `made_of()` in `harm/harm.gdshaderinc` reads it for the shaders and `_stuff()` in `ink_actor.gd` for the drops.

- **Pale flesh** bleeds, flushes round the cut and turns livid. **Cloth** is slit, with frayed threads and a ragged stain. **Bone** splinters, shows fresh white and throws chips. **Metal** gets a bright narrow gouge, throws sparks and never bleeds.
- **A creature without a map** is judged by its paint as before, so a new model works without one; the map makes it right. It is made with `grid/stuff/stuff.py` of the modelling tools (see `drawing-to-3d-model.md`, step 11).

**What fires leave on the room** (user request, 2026-12-24: do the walls and pillars take part too?). A fireball leaves a burnt, cracked splash on the floor, soot on the sides of pillars and walls that faced it, thicker towards the ground and streaking upwards, and cracks that glow for about six seconds and then stay dark. Whoever stood between the blast and a wall keeps a patch of it cleaner. Burns add up, so that late in a battle one sees where it was fought.

- **Where:** `ink_scars.gd` (which burns there are, how hot) and `harm/scars.gdshaderinc` (how they look). Every stone surface passes its colour through `scarred()` with its place in the room and its direction: floor, pillars, fallen stones, reeds, walls, and the see-through versions of pillars and walls. A new surface gets the burns by that line alone; `ink_board.gd` hands the values to all of them, also to those made later (`keep()`). The water of the swamp keeps nothing.
- **A burn** is where the fire burst, how far it reaches (`REACH`, 3.4 squares), the direction it came from, and up to 6 shades (`SHADES`): pillars and creatures that stood in between. The room shows 12 (`SCARS`); after that the oldest gives way.
- **Burns belong to a round**, like the marks on bodies: a replay shows those of the rounds before it, and a battle that is opened again gets them back from the record (`_scars_of()` in `ink_stage.gd`). A fire that hurt nobody still burns the room. The rules know nothing of it, and the coloured squares are drawn above the burns.
- **Checked** in the part `ink_harm`: every surface knows of a burn, shades, adding up, replays, and the same burns after opening a battle again.
- **Cost** (MacBook, 3456 × 2234, limit off): 12 burns take 0.6 to 1.4 ms per frame; 145 frames per second standing and turning, 167 in a busy round, slowest frame 9, 13 and 11 ms.

**Sounds** (user request, 2026-12-24: "create sound for everything we have so far"). Every fighter has a voice of its own for attacking, being hurt, dying, guarding, stepping and standing; blows sound like what they go through; fire, wounds, cards, dice, energy, statuses, rounds and the three places are heard as well. 84 sounds, 188 files, 4.1 MB, made from public-domain recordings. How it works, how to change one and the list of sources: `sound.md`. In the settings: on or off (key **M**), loudness, surroundings. *Leave to the main menu* now stands above the camera's explanation, so that it stays in sight with the new line.

- A blow's sound is started ahead of it, so that both fall on the moment the number shows; checked within 0.12 s at 1× and 2× in the part `ink_sound`.
- A sound follows what the viewer's own screen shows: secret plays, plans and defenses make none.

**Playback.** Blows land when the number shows: at the start of movement (direct), at contact (Charge) or when movement ends (area). The attacker starts early by its model's hit time, so a round with a blow at t = 0 has a run-up of about a second before the clock starts, and a round where somebody falls stays up 1.4 s longer. Effects per ability are the table in `ink_round.gd` (kit README); an ability without an entry plays a plain attack and hit. A defender goes on guard 0.4 s before the blow, with the ward ring or, for Slip the Current, a splash. Every model has a guard and a run of its own (user request, 2026-12-24): the Bell Diver charges bell first and hides its window behind its arms, the Brine Mask gallops on its ribbons and draws them up over its heart, the Ribbon Eel darts and coils behind its ribbons, the Drowned Oracle rushes with everything streaming behind and winds itself in its own arms. They were added to the finished models with `line/addmoves.py` (see `drawing-to-3d-model.md`); a model without them walks faster and defends without a pose.

**Settings.** ⚙ has *Drawn grid (2.5D)* and *Colour on the drawn grid*; the colour also has a button under the round and the **C** key. Both are kept in `battle_preferences.cfg`. Without a display that shows 3D the flat grid is used by itself.

**Cost** (M3 Max Mac, Pillar Hall, 1 hero and 4 enemies, `devtools/ink_grid_pictures.gd what=speed`). Every line ran at 120 frames per second, the screen's limit, standing, while turning and in a busy round:

| Screen | Slowest frame while turning | Video memory |
| --- | --- | --- |
| 1920 × 1080 | 11 ms | 665–709 MB (as before the sharper picture) |
| MacBook, 3456 × 2234 | 16 ms | 1,030–1,070 MB (was about 930 MB) |
| MacBook, close up (2.1×) | 17 ms | 1,220–1,260 MB |
| 3840 × 2160 | 16 ms | 1,010–1,120 MB |
| Flat grid, 1920 × 1080 | | 483 MB |

The first second after opening can have a slower frame (up to 39 ms). With the walls (2026-12-24, MacBook, limit off): 144 frames per second standing, turning and in a busy round, slowest frame 8, 27 and 14 ms, 1,090–1,215 MB.

**Defaults chosen**

1. Drawn grid and colour are on by default.
2. The scenery behind the drawn grid is dimmed almost to black, as in the kit's pictures.
3. Only the chosen square and the one under the pointer are marked while planning a move: every square is a legal goal, so marking all of them would say nothing.
4. The board is as large as the free space allows, not the size of the kit's pictures.
5. A fallen creature's body fades after its fall and does not stay on the board.
6. The camera's angles 30° (chosen by the user) and 18°, depth 24°, closest zoom 3×.
7. The creatures' sizes are the user's choice (2026-12-24, the table under *The creatures' sizes*); the Ribbon Eel's 0.69 was picked between 75% and 90% of the kit's size.
8. 640 pixels of dragging turn the board half round, and its near edge goes with the pointer. A new battle opens from the front.

**Not done**

- A new fighter without a 3D model stands as its battle picture, turned to the viewer.
- Both heroes use the Blade Warden's model.
- Nobody has listened to the sounds on real loudspeakers yet except the user; they were judged by measurement and a listening model.
- Measured on one Mac only, not on a weaker computer. The large screens were pretend screens of the right size, not real monitors.

**Tests.** `verify_tactics_sandbox.gd` plays its parts on both looks, plus parts of its own for the drawn grid (picking through the angled view, a body in front of a square, zoom and drag; turning with the button and the keys; the angle by zoom, by hand and by the sliders; playing from other sides; 1 and 4 enemies seen from eight sides at two window sizes; the colour switch and the flat grid; every model and stand-in in every arena; every kind of blow landing with its number; the picture dot for dot and the game's shape kept on nine screens from 1280 × 720 to 8K, both ultrawides included; a pillar turning to glass smoothly and back; the walls of a hall against every square from seven camera places all the way round; the creatures' sizes by slider and step, remembered, picked right and not cut off; at five angles and from all sides no square, head or name under a panel, and the space filled). Without arguments the parts run side by side, about a minute in all; `-- part=ink look=drawn` runs one. Nearby screen tests (attack intents, tooltips, offensive targeting, unified defense, simultaneous play and others, 18 in all) pass. Also played in a window with the inspector's pointer to a lost battle, without errors.

## Defaults to confirm (plan §13)

All live in `content/tactics_v1/rules.yaml` or the combatant files and can be overridden per battle from the setup screen.

1. Charge does not count as running (`charge_counts_as_running: false`) and cannot add cards or energy (`charge_allows_extra_move: false`).
2. On-the-move defenses are usable whether or not you ran (Evade, sandbox Slip the Current).
3. Area attacks don't hit the caster's allies (`area_hits_allies: false`).
4. Creatures block line of sight (`los_blocked_by_creatures: true`); corners are permissive (both squares must block).
5. During defense, tokens stay put with path and ghost previews; full playback after the commit.
6. Arenas 12 × 9; enemy speeds (Ribbon Eel 2, others 1) and backup melee (Brine Slap 1 per Brine; Crown Strike = Tide Crown −2, minimum 1); Evade (2 dice: 4–5 prevent 1, 6 prevents 2; once per defensive segment, like Guard; saved cards to discard).
7. Enemy AI commits at most 1 card per round (`ai.max_cards_per_round: 1`).
8. Map Move cards give their full map amount (`map_card_move_multiplier: 1`).
9. Diagonals: Chebyshev (`diagonal_rule`), no corner cutting (`corner_cutting: false`).

## Interpretations to confirm

Small gaps the plan does not settle; each is the most natural reading and is listed so it can be changed.

- **Alternating diagonals** apply to every grid distance (range, flee distance) and to movement cost (every second diagonal step costs double, times the terrain cost), not only to movement.
- **Corner cutting** is about walls (impassable terrain) only; creatures never stop a diagonal step past them.
- **Charge already adjacent** at the start of movement connects at t = 0.
- **Hold never runs**, even while sprinting: a Hold plan commits nothing and does not move, so it has no Move budget.
- **Area targets** must be a square you could see: in range, in line of sight, and not a wall. The caster may aim at its own square; it is never hit by its own area attack.
- **An attack that does not connect** (dodged, out of reach) has no effect at all; any energy it cost stays spent.
- **Last card:** an enemy "never commits its last card" read as its last card in hand.
- **Defeated creatures** leave the grid: they no longer block movement or line of sight.
- **Map Move cards** may be played for their amount (paying their printed energy cost) or discarded like any card for +1 Move. Their map-only extra energy cost (`energy_cost`) is not charged in battle.
- **Running** has negative polarity, so a status-removal card could remove it; no sandbox deck holds one today.

## Questions for the user

1. **Backup melee is never used.** Ranged and area attacks also reach adjacent squares and the backup melee qualifies on the same dice, so the §8 preference never picks it. Options: a minimum range for ranged/area attacks (e.g. 2), or the AI preferring its backup melee when adjacent, or dropping the backup melee.
