# The grid kit: the battle grid in the drawn 2.5D look (2026-12-23)

Everything the grid battles need to look like the drawings: a stone board, pillars, walls, swamp, chalk marks, effects, the hero and three creatures. It is a small Godot 4.6 project of its own. **It is not wired into the game yet.** All of it can be shown in black and white or in colour with one number.

- `the-pillar-hall.mp4`: a made-up fight on the Pillar Hall, first white, then in colour.
- `01-pillar-hall.png`, `02-doorway.png`, `03-swamp-crossing.png`, `04-open-field.png`: the four arenas at the size of the game's grid area, white above, colour below. `05-moves.png`: moments of the fight.
- `kit/`: the part to copy into the game. It runs from any folder.
- `example/`: `stage.gd` (still pictures), `demo.gd` (the film).

To make pictures or play the film again: `godot --path . --import` once, then `godot --path . res://example/stage.tscn -- shot=a arena=door col=1 ss=2` (arenas `open`, `door`, `pillars`, `swamp`; `marks=1` adds chalk marks, `fx=1.0` the effects). Make the folder `shot` first; the picture lands there.

## What is in `kit/`

| File | What it does |
|---|---|
| `board.gd` (`InkBoard`) | builds the board from the arena's rows of `floor` / `swamp` / `wall`. One wall square alone becomes one of three pillars. Wall squares in a row become a wall of drawn stone blocks, each turned and mirrored differently. The block in front of an opening is broken down low, so that the way through can be seen. |
| `creature.gd` (`InkCreature`) | one creature: body, drawing, moves, its own drawn effects, light inside |
| `standee.gd` (`InkStandee`) | the same calls for a fighter without a 3D model: its flat picture stands on the board and hops, strikes, reels and falls (the Drowned Regent) |
| `fx.gd` (`InkFx`) | sword arc, hit strokes, Magic Missile, Fireball with burning squares, water, a chalk ring |
| `*.gdshader`, `*.gdshaderinc` | the ink look; `weather.gdshaderinc` is the moss, rust and sand on the stone |
| `b/` | drawn stone, water, reeds, cliff, fire, pillars |
| `c/<name>/` | `blade-warden` (the hero), `brine-mask`, `bell-diver`, `ribbon-eel`: `body.glb`, pictures (`skin` ink, `skin_c` colour, each also `_half`), `info.json`, sounds |

## How to set it up

One square is 1 unit. The middle of the board is the origin, x goes right, z comes towards the viewer. `board.at(x, y)` gives the middle of a square and `board.square_of(point)` the square of a point on the floor.

```gdscript
var board := InkBoard.new(rows)                     # rows: [["floor", "wall", ...], ...]
var hero := InkCreature.new("blade-warden", "_half")  # "" = full-size pictures
hero.scale = Vector3.ONE * hero.size
hero.position = board.at(1, 4)
hero.on_board()                                     # small on the screen: bolder ink, more light in colour. setp("far", 0.0) for close views
var ring := board.ring(Color("4fa3ff"))             # chalk ring and dark pool; move it with the creature
var fx := InkFx.new(camera)
```

Every frame call `tick(delta)` on the board, the effects and each creature. `colour(0.0)` is the ink drawing and `colour(1.0)` full colour, on all three.

- **Camera:** field of view 24, looking down 44 degrees, 21.8 units from the point (0, 0, 0.22). That shows a 12 × 9 board in 1040 × 600.
- **Light:** one `DirectionalLight3D`, rotation (-50, -38, 0), shadows on, orthogonal, distance 40, blur 0.5. No other light, no sky, background `050506`, tone mapping linear.
- **Sharpness:** MSAA 4× on the 3D view. Drawing it at twice the size (`scaling_3d_scale = 2`) keeps the pen lines clean; 1.5 is enough while things move.

## Calls

| Call | Effect |
|---|---|
| `creature.play(move, blend, speed)` | `idle` `walk` `run` `attack` `cast` `guard` `hurt` `death`. A creature without `run`, `cast` or `guard` uses `walk`, `attack`, `idle`. |
| `creature.stride(move, squares_per_second)` | the speed to pass to `play` so that the feet don't slide |
| `creature.face_towards(direction)` / `yaw_to(direction)` | turns its front; use `yaw_to` with `lerp_angle` for a smooth turn |
| `creature.aim_at = point` | Brine Mask only: where its beam must end (set it before `attack`) |
| `creature.length(move)` | seconds |
| `board.mark(squares, colour)`, `clear_marks()` | chalked squares: legal, chosen or area |
| `board.path(points, colour, dashed)` | chalk line with an arrow head; free it yourself |
| `board.see_through(square, 0..1)` | thins out a pillar or wall. 0.42 while somebody stands behind it looks right |
| `fx.slash`, `hit`, `missiles`, `fireball`, `splash`, `pulse` | each returns the seconds until it lands |

## When blows land

`creature.hit_time(move)` gives these numbers.

| Creature | Move | Lands after | Effect to add |
|---|---|---|---|
| Hero | `attack` | 0.90 s | `fx.slash` 0.10 s earlier, then `fx.hit` on the target |
| Hero | `cast` | leaves the hand at 0.97 s | `fx.missiles(from, to)` or `fx.fireball(from, to, squares)`; the time it returns is the flight |
| Brine Mask | `attack` | 1.35 s | its beam is built in: set `aim_at`; `fx.hit` with `InkFx.WATER` at the target |
| Bell Diver | `attack` | 1.00 s (bell) and 1.66 s (claw) | `fx.hit`, `fx.splash` |
| Ribbon Eel | `attack` | 1.10 s | `fx.hit` with `InkFx.WATER` |
| Stand-in | `attack` | 0.70 s | `fx.hit` |

## Which effect for which ability

| Ability | Move | Effect |
|---|---|---|
| Strikes, Decisive Blow | `attack` | `slash` + `hit` |
| Magic Missile | `cast` | `missiles` |
| Fireball | `cast` | `fireball` over the 3 × 3 squares |
| Charge | `run`, then `attack` at contact | `slash` + `hit` |
| Evade, Guard, Steady Guard | `guard` | `pulse` |
| Brine Lash (range 4) | `attack` | the beam |
| Brine Slap (range 1) | `attack` | the short beam + `splash` |
| Sunken Toll, Brass Helm | `attack` / `idle` | `hit` + `splash` / `pulse` |
| Coiling Snare, Slip the Current | `attack` / `idle` | `hit` / `splash` |
| Tide Crown, Crown Strike (stand-in) | `attack` | `splash` over the squares / `hit` |

## Colours and why

- The board is dark, cold stone, so that the creatures are the brightest thing on it. White ink on a white floor disappears.
- Chalk marks carry the team colours of the game (blue for heroes, red for monsters). They stay coloured in the black-and-white look, because the player must read them.
- Stone is sand-coloured rock. Moss is dark olive and grows where it stays damp: pillar bases, floor joints, the cliff's edge. Rust-brown streaks run down from the broken tops. The strength is `dyed` in the stone shaders.
- Fire is dull ember orange, magic is cold bone light, blows are chalk, brine is a sick green-grey. In black and white they are all white pen strokes.

## Weight and speed

Measured on the M3 Max with one hero and four walking enemies on the Pillar Hall, half-size creature pictures, in colour:

| | Grid area 1040 × 600, drawn at twice the size | Whole screen 1920 × 1080, drawn at 1.5 times |
|---|---|---|
| Frames a second | 120 (the screen's limit) | 120 (the screen's limit) |
| Slowest frame | 14.9 ms | 12.6 ms |
| Picture memory, with the 3D view itself | 248 MB | 398 MB |

- About 247,000 triangles and 44 draw calls. No weak computer has been tested.
- On the disk the game needs about 63 MB: `b/` (15 MB) and for each creature the body, the half-size pictures and the sounds. The full-size pictures add 70 MB and are only needed for close views.

## Made with

The models, pillars and wall block come from ink drawings made on this Mac with the tools in `docs/game-design/drawing-to-3d-model.md` ("Lessons from the hero and the grid"). An image model helped with the drawings, so the note about AI-made art on Steam applies here too.
