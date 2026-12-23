# The Ribbon Eel, 3D model from its drawing (2026-12-23)

Built from `../ribbon-eel-drawing-2026-12-23/01-ribbon-eel.png` (ink, drawn the same night from your picture) with the colours of your picture, following `docs/game-design/drawing-to-3d-model.md`. Nothing added, nothing left out.

## Moves
- Rest (6.0 s, loops): it hangs in the air; a slow wave runs from the skull through the body and out through the three cloth tails, the jaw opens and closes.
- Walk (2.4 s, loops): it has no feet, so it swims. The same wave, stronger and faster.
- Attack (3.4 s): the neck draws back into a coil with the jaws wide, it strikes and snaps shut, and the tails whip past underneath to hold what it bit.
- Taking damage (1.8 s): the skull is thrown back and a whiplash runs down the body.
- Death (5.6 s): one long shudder that does not come back. The eye goes out, it sinks, turns on its side and lies on the floor like a wet rag.

## Colours and why
- Exactly the colours of your picture: old ivory skull, charcoal wet skin, brass rings on the spine, muted green gills and rotten sea-green cloth.
- The only light is a dull one far down in the eye. It shows before the bite and goes out in death.

## Known limits
- The far side is not in the drawing. It was drawn afterwards in the same pen style, so it is rougher than the near side.

## Numbers
- Match with the drawing from the front, colour off (1 = identical): 0.997 fine detail, 1.000 broad, outline overlap 0.985, weakest of the 16 squares 0.993. Measured by `tools/line/cmp.py`.
- Weight: 33,614 triangles, 83 bones, 3.3 MB model file, pictures 22 MB in memory at full size, 5 MB at half size (`tex=_half`).
- Film: 72 s, 45 MB.

## In this folder
- `ribbon-eel.mp4` the film; `01`-`05` pictures; `look-at-it.command` opens the viewer (its own small Godot project in `stage/`, not the game).
- Keys: 1 rest, 2 walk, 3 attack, 4 take damage, 5 die, C colour on / off, Left / Right how much colour, S half and half, M sound, D the drawing beside it, F front, Space spin, drag to turn, scroll to zoom.
- `tools/` are the scripts; they need their working folder, `~/games/drawing-to-3d-tools/creatures/ribbon-eel`.
- Not wired into the game. Not tested on weaker computers.
