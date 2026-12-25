# Sound

What the game lets one hear, when, and how to change or add a sound. Sounds are presentation only: no rule, save file or catalog knows of them, and nothing is ever heard that the player's own screen does not show (no enemy's secret play, no hidden roll).

## Where things are

| What | Where |
| --- | --- |
| The player: volumes, rooms, voices, settings | `dice-and-destiny-client/presentation/sound/sound.gd`, autoload `Sound` |
| The sounds themselves | `presentation/sound/bank/<name>_<version>.ogg` and `bank.json` |
| Cards, dice, buttons, energy, statuses, rounds, the end | `presentation/sound/table_sounds.gd` (watches the battle screen) |
| Fighters, blows, fire, wounds, steps | `presentation/battle/ink_grid/ink_sounds.gd` (follows the cues of `ink_round.gd`) |
| The settings' line | `presentation/sound/sound_settings.gd` |
| The workshop that makes them | `sound/` in the drawing-to-3D tools folder, outside this repository |

The bank holds 84 sounds in 188 files, 4.1 MB. A sound that is heard often has 3 or 4 versions; the game never plays the same one twice in a row.

## What is heard when

- **Fighters** (`<model>_attack`, `_cast`, `_hurt`, `_death`, `_guard`, `_step`, `_idle`). Each of the five has its own. A figure without one uses `someone_…`. Feet are heard when they touch the ground: `"feet": {"walk": [0.0, 0.5], "run": [0.0, 0.5]}` in the model's `info.json` says at which share of the stride (this is the default). In the swamp every step also splashes.
- **Blows.** The sound of a blow is started early enough for its own hit to fall on the moment the number shows, at every speed. A blade sounds like what it goes through: `cut_flesh`, `cut_cloth`, `cut_bone`, `cut_metal` (the creature's stuff map decides, see `drawing-to-3d-model.md`). Others by effect: `sear` for the Brine Mask's beam, `toll` for the diver's bell, `coil` for the eel, `tide` for the Oracle, and the fireball's `fire_kindle`, `fire_fly`, `fire_burst`, `fire_burn`, `quench`. The table is `STRIKES` in `ink_sounds.gd`; the flat grid uses it too.
- **Wounds.** Blood drips after a cut that bled, salt crackles after the sea's blows, and `mend` is heard when a mark closes because its wound healed.
- **The table.** Cards drawn, picked up, played and torn away by damage; dice thrown (`dice_many`, `dice_few`, `dice_one`), kept and let go; energy, good and bad statuses, blows on the ordinary battlefield, the round's bell, the reveal, locking in, an action that is refused, victory and defeat.
- **The place.** A quiet loop: a dripping hall, the open field's wind, the swamp. The hall also has an echo.

## Settings

⚙ in a battle has one line: *Sound* on or off (key **M**), *Loudness* and *Surroundings*. They are kept in `sound.cfg` next to the other preferences.

## Playing a sound from code

```gdscript
const SOUND := preload("res://presentation/sound/sound.gd")
SOUND.hear("cut_flesh", {"at": place_on_screen})      # once, from that side
SOUND.hear("bell-diver_attack", {"lands": 0.6})        # its own blow falls in 0.6 s
SOUND.once("dice:" + roll_id, "dice_many")             # however often the board is rebuilt
SOUND.keep("burn:" + id, "fire_burn", 0.8)              # as long as this is called every frame
SOUND.place("hall", self); SOUND.leave(self)            # where a screen is
```

A button sounds by itself (`button`). `set_meta("sound", "choose")` gives it another sound and `""` none.

Say it where the thing is shown, not where it is decided. A sound that would tell something the player cannot see yet is a leak, like a picture of it.

## Changing or adding a sound

1. Take or record the raw sound. Only public-domain recordings (CC0) or your own, so that nothing has to be paid or credited later. Add its page to `sound/pages/` and to the list below.
2. Write or change its recipe in `sound/bank.py`: which recordings, cut, pitched and layered how, how many versions, where its blow falls.
3. `env/bin/python bank.py <name>` makes it (without a name: all, about 7 seconds). `look.py out.png <name>` draws it. `proof.py` compares each version with what it should sound like, using a listening model. `board.py soundboard.html` makes a page with a play button for every sound.
4. Copy `game/*.ogg` to `presentation/sound/bank/` and `game/bank.json` to `presentation/sound/`, then let the launcher import them.
5. The part `ink_sound` of `verify_tactics_sandbox.gd` checks that every name the game asks for exists, that blows fall together with their numbers, and that the settings work.

`bank.json` per sound: `n` versions, `bus` (`fight`, `table` or `room`), `p` how far the pitch may wander, `s` length in seconds, `lands` seconds until its own blow.

The rules the sounds follow: real recordings instead of made tones; low, dry, close and heavy; no beeps, chimes of reward or cheerful noises; a wound sounds like what it does to the body.

## Sources

All recordings are in the public domain (CC0). Pages at `https://opengameart.org/content/…`:

- rubberduck: `100-cc0-metal-and-wood-sfx`, `80-cc0-creature-sfx`, `80-cc0-creture-sfx-2`, `40-cc0-water-splash-slime-sfx`, `75-cc0-breaking-falling-hit-sfx`, `80-cc0-rpg-sfx`, `30-cc0-sfx-loops`, `100-cc0-sfx`, `100-cc0-sfx-2`
- Kenney: `54-casino-sound-effects-cards-dice-chips`, `50-rpg-sound-effects`
- Others: `2-dice-roll-29-throws`, `20-rustles-dry-leaves`, `25-cc0-bang-firework-sfx`, `25-cc0-mud-sfx`, `37-hitspunches`, `atmospheric-interaction-sound-pack`, `bell-dingschimes`, `catching-fire`, `chain-winch-sounds`, `evil-creature`, `fantasy-accessory-sfx-library`, `fantasy-weapons-and-apparel-sfx-library`, `fire-crackling`, `fireplace-sound-loop`, `ghost-monster-voice-moaning-growling`, `loopable-dungeon-ambience`, `monster-or-beast-sounds`, `monster-sound-effects-pack`, `monster-sound-pack-volume-1`, `scrapes`, `silent-beast-growls4`, `steam-release-sounds`, `swamp-environment-audio`, `swish-bamboo-stick-weapon-swhoshes`, `swishes-sound-pack`, `wind1`, `windy-ambient-noise`, `wood-and-metal-sound-effects-volume-2`, `wooden-dice-on-wodden-table-roll`
