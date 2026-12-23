# The Spore Cantor, 3D model from its drawing (2026-12-23)

Built from `../spore-cantor-drawing-2026-12-22/01-spore-cantor.png` (ink) with the colours of its own colour picture, following `docs/game-design/drawing-to-3d-model.md`. Nothing added, nothing left out.

## Moves
- Rest (6.0 s, loops): it breathes, caps and trumpets lift and sink, the nets sway.
- Walk (3.0 s, loops): it hauls itself along on its root feet, never lifting more than a few at once.
- Attack (3.3 s): it draws one long breath, the trumpets swell, then it sings a cloud of spores out of them.
- Taking damage (1.6 s): caps thrown back, spores knocked loose, stalks creak.
- Death (5.0 s): the stalks buckle, the caps sink over each other and a last puff leaves it.

## Colours and why
- Exactly the colours of your colour picture. The caps are bruise violet on top, where they are oldest; stalks and roots are the grey-brown of dead wood.
- Yellow-green is only what is alive on it: moss, leaves and the spore berries. The spores it sings out have that same colour.

## Known limits
- The back is not in the drawing. It was drawn afterwards in the same pen style, so it is rougher than the front.

## Numbers
- Match with the drawing from the front, colour off (1 = identical): 0.991 fine detail, 0.998 broad, outline overlap 0.976, weakest of the 16 squares 0.977. Measured by `tools/line/cmp.py`.
- Weight: 37,931 triangles, 49 bones, 3.6 MB model file, pictures 28 MB in memory at full size, 7 MB at half size (`tex=_half`).
- Film: 71 s, 86 MB.

## In this folder
- `spore-cantor.mp4` the film; `01`-`05` pictures; `look-at-it.command` opens the viewer (its own small Godot project in `stage/`, not the game).
- Keys: 1 rest, 2 walk, 3 attack, 4 take damage, 5 die, C colour on / off, Left / Right how much colour, S half and half, M sound, D the drawing beside it, F front, Space spin, drag to turn, scroll to zoom.
- `tools/` are the scripts; they need their working folder, `~/games/drawing-to-3d-tools/creatures/spore-cantor`.
- Not wired into the game. Not tested on weaker computers.
