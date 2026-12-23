# The Cradle, 3D model from its drawing (2026-12-23)

Built from `../cradle-drawing-2026-12-23/01-the-cradle.png` (ink, redrawn the same night from the rough picture `overnight/hollow/d02-the-cradle.jpg`), following `docs/game-design/drawing-to-3d-model.md`. Nothing added, nothing left out.

## Moves
- Rest (6.0 s, loops): it rocks itself, and what lies in it breathes.
- Walk (2.0 s, loops): it picks its way on its thin wooden legs, one after the other, the box swaying between them.
- Attack (3.2 s): it creeps up on its back legs, the bundle swells, and it comes down with both front claws at once.
- Taking damage (1.7 s): knocked back, two legs scramble, the box rocks itself steady.
- Death (5.6 s): the legs give way one after the other. The box drops, and rocks, and rocks less, and is still.

## Colours and why
- There was no colour picture for this one, so the colours were made for it: grey weathered wood and old stained linen, nothing else. The only thing that is not wood is what it was built to hold.

## Known limits
- The back is not in the drawing. It was drawn afterwards in the same pen style, so it is rougher than the front.

## Numbers
- Match with the drawing from the front, colour off (1 = identical): 0.997 fine detail, 0.999 broad, outline overlap 0.971, weakest of the 16 squares 0.988. Measured by `tools/line/cmp.py`.
- Weight: 36,452 triangles, 42 bones, 2.4 MB model file, pictures 28 MB in memory at full size, 7 MB at half size (`tex=_half`).
- Film: 71 s, 41 MB.

## In this folder
- `cradle.mp4` the film; `01`-`05` pictures; `look-at-it.command` opens the viewer (its own small Godot project in `stage/`, not the game).
- Keys: 1 rest, 2 walk, 3 attack, 4 take damage, 5 die, C colour on / off, Left / Right how much colour, S half and half, M sound, D the drawing beside it, F front, Space spin, drag to turn, scroll to zoom.
- `tools/` are the scripts; they need their working folder, `~/games/drawing-to-3d-tools/creatures/cradle`.
- Not wired into the game. Not tested on weaker computers.
