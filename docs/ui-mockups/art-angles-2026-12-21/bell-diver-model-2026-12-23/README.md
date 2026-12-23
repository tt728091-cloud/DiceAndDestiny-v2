# The Bell Diver, 3D model from its drawing (2026-12-23)

Built from `../bell-diver-drawing-2026-12-23/01-bell-diver.png` (ink, drawn the same night from your picture) with the colours of your picture, following `docs/game-design/drawing-to-3d-model.md`. Nothing added, nothing left out.

## Moves
- Rest (6.0 s, loops): it breathes under the weight, the bell leans slowly from side to side, claws and little bells hang and turn.
- Walk (2.4 s, loops): a heavy waddle on its flippers, the whole weight goes over the standing foot and the bell nods late.
- Attack (3.4 s): it rears up with both arms wide and the window flares, the bell comes down like a hammer and the long claw rakes across after it.
- Taking damage (1.7 s): struck like a bell. Thrown back, and the helmet keeps shaking after the blow.
- Death (5.4 s): the light in the window drowns, the knees give one after the other, it sinks under its own bell, and the bell tolls once on the floor.

## Colours and why
- Exactly the colours of your picture: tarnished brass for bell and fittings, eel-dark skin, rotten grey-green cloth, old rope, bone-white net floats.
- Green is only the glass of the window. It is the one light on it: it flares before the blow and goes out in death.

## Known limits
- The back is not in the drawing. It was drawn afterwards in the same pen style, so it is rougher than the front.

## Numbers
- Match with the drawing from the front, colour off (1 = identical): 0.994 fine detail, 0.999 broad, outline overlap 0.979, weakest of the 16 squares 0.984. Measured by `tools/line/cmp.py`.
- Weight: 36,382 triangles, 86 bones, 3.8 MB model file, pictures 29 MB in memory at full size, 7 MB at half size (`tex=_half`).
- Film: 72 s, 75 MB.

## In this folder
- `bell-diver.mp4` the film; `01`-`05` pictures; `look-at-it.command` opens the viewer (its own small Godot project in `stage/`, not the game).
- Keys: 1 rest, 2 walk, 3 attack, 4 take damage, 5 die, C colour on / off, Left / Right how much colour, S half and half, M sound, D the drawing beside it, F front, Space spin, drag to turn, scroll to zoom.
- `tools/` are the scripts; they need their working folder, `~/games/drawing-to-3d-tools/creatures/bell-diver`.
- Not wired into the game. Not tested on weaker computers.
