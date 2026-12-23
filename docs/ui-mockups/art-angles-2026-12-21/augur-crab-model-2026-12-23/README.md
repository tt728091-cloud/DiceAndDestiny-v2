# The Augur Crab, 3D model from its drawing (2026-12-23)

Built from `../augur-crab-drawing-2026-12-23/01-augur-crab.png` (ink, drawn the same day from your picture) with the colours of your picture, following `docs/game-design/drawing-to-3d-model.md`. Nothing left out; the only addition is three hidden back legs (see Known limits).

## Moves
- Rest (6.0 s, loops): it keeps its water level. The body shifts underneath, the bowl hardly moves, and the three knobs look about one by one.
- Walk (1.8 s, loops): sideways, as crabs do, with the claws ticking on the stone and the water slopping a little behind the beat.
- Attack (3.5 s): it reads the water first. Rings run over the bowl, the pearl lights and all three knobs look down into it. Then it knows where you will stand, and both front claws hook shut exactly there and drag.
- Taking damage (1.8 s): the blow lands on the bowl, which rocks and slops over. The crab ducks under it and pulls its knobs in.
- Death (5.6 s): the pearl goes blind, the legs give, and the bowl it kept level all its life tips over and runs out. The claws curl in under it.

## Colours and why
- Exactly the colours of your picture: old ivory clay and shell with sea-green stains, tarnished brass patches, black claws, grey rotten cloth, dark weed.
- The only light is the living pearl. It wakes when the crab reads the water and goes out in death. The water itself stays dark.

## Known limits
- The back is not in the drawing. It was inked afterwards in the same pen style, so it is rougher than the front.
- Your picture shows five legs. A crab that stands needs some behind too, so there are three more under the shell at the back, made from the same kind of leg. You only see them when you turn it round.

## Numbers
- Match with the drawing from the front, colour off (1 = identical): 0.995 fine detail, 0.999 broad, outline overlap 0.969, weakest of the 16 squares 0.974. Measured by `tools/line/cmp.py`.
- Weight: 39,588 triangles, 81 bones, 3.7 MB model file, pictures 28 MB in memory at full size, 7 MB at half size (`tex=_half`).
- Film: 72 s, 67 MB.

## In this folder
- `augur-crab.mp4` the film; `01`-`05` pictures; `look-at-it.command` opens the viewer (its own small Godot project in `stage/`, not the game).
- Keys: 1 rest, 2 walk, 3 attack, 4 take damage, 5 die, C colour on / off, Left / Right how much colour, S half and half, M sound, D the drawing beside it, F front, Space spin, drag to turn, scroll to zoom.
- `tools/` are the scripts; they need their working folder, `~/games/drawing-to-3d-tools/creatures/augur-crab`.
- Not wired into the game. Not tested on weaker computers.
