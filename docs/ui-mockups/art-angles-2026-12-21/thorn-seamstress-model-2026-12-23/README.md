# The Thorn Seamstress, 3D model from its drawing (2026-12-23)

Built from `../thorn-seamstress-drawing-2026-12-22/01-thorn-seamstress.png` (ink) with the colours of her own colour picture, following `docs/game-design/drawing-to-3d-model.md`. Nothing added, nothing left out.

## Moves
- Rest (6.0 s, loops): the needle hand never quite stops, it makes a small stitching loop; threads, scythe and thorn branches sway.
- Walk (2.2 s, loops): she stalks on her two metal spikes, the skirt swings, the thorn train drags behind.
- Attack (3.1 s): she winds up, the scythe comes round in one flat sweep, then the needle goes in from above.
- Taking damage (1.5 s): thrown back, mask snapped aside, every thread jerks.
- Death (4.8 s): the seams let go. The arms fall one by one, she drops to her knees, folds, and the mask comes to rest last.

## Colours and why
- Exactly the colours of your colour picture: old bone for mask, arms and scythe, stained linen for the dress.
- Red is only her thread and what is wound or sewn with it; the thorn train is the same red dried dark.
- Spools and spike legs are old brass, the needle is the only clean steel, because she uses it.

## Known limits
- The back is not in the drawing. It was drawn afterwards in the same pen style, so it is rougher than the front.
- Seen from the side the mask is a shell with a dark hollow behind it.

## Numbers
- Match with the drawing from the front, colour off (1 = identical): 0.991 fine detail, 0.999 broad, outline overlap 0.977, weakest of the 16 squares 0.982. Measured by `tools/line/cmp.py`.
- Weight: 37,800 triangles, 149 bones, 4.9 MB model file, pictures 29 MB in memory at full size, 7 MB at half size (`tex=_half`).
- Film: 70 s, 57 MB.

## In this folder
- `thorn-seamstress.mp4` the film; `01`-`05` pictures; `look-at-it.command` opens the viewer (its own small Godot project in `stage/`, not the game).
- Keys: 1 rest, 2 walk, 3 attack, 4 take damage, 5 die, C colour on / off, Left / Right how much colour, S half and half, M sound, D the drawing beside it, F front, Space spin, drag to turn, scroll to zoom.
- `tools/` are the scripts; they need their working folder, `~/games/drawing-to-3d-tools/creatures/thorn-seamstress`.
- Not wired into the game. Not tested on weaker computers.
