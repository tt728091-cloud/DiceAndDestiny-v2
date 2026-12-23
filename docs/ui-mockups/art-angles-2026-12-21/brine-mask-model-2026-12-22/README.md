# The Brine Mask, 3D model from its drawing (2026-12-22)

Built from `../brine-mask-drawing-2026-12-22/01-brine-mask.png` (ink) with the colours of the original colour picture, following `docs/game-design/drawing-to-3d-model.md`. Nothing added, nothing left out. Not wired into the game.

- `brine-mask.mp4` film, 71 s. `01`-`05` pictures. `look-at-it.command` opens the viewer (own Godot project in `stage/`, not the game).
- Keys: 1 float, 2 walk, 3 attack, 4 take damage, 5 die, C colour on / off, Left / Right how much colour, S half and half, M sound, D the drawing beside it, F front, Space spin, drag to turn, scroll to zoom.

## Moves
- Walk: it has no legs, so it drifts forward and the ribbons pull and trail (2.4 s, loops).
- Attack (3.6 s): the green heart glows, washes out, the light climbs behind the mask, a beam in the heart's green leaves the open eye. With colour off the beam is drawn in white ink.
- Taking damage (1.6 s): head thrown back, heart dims, ribbons whip.
- Death (5 s): heart goes out, mask breaks along its drawn cracks, cloth sinks.
- Floating (6 s, loops) is the resting state.

## Colours and why
- Mask: old bone, stained brown where water ran down it.
- Cloth and ribbons: blue-black, wet for years; they catch a little green near the heart because the heart lights them.
- Beads and pin: old brass with green tarnish from salt water.
- Heart, and only the heart: green. It is its life and its weapon, so the beam has the same colour.

## Numbers
- Match from the front, colour off (1 = identical): 0.994 fine detail, 0.999 broad, outline overlap 0.980. Parts, fine detail: mask 0.995, hood 0.991, heart 0.981, ribbons 0.991-0.993. Measured by `tools/cmp.py`.
- Colour off is exactly the uncoloured model (largest difference 0).
- Weight: 32,489 triangles, 137 bones, 4.9 MB model file, pictures 25 MB in memory at full size, 6.4 MB at half size (`tex=_half`, match also 0.994 seen at 1941 pixels).
- About 120 pictures a second in the viewer on this Mac (M3 Max; the screen's limit).

## Known limits
- The far side and back are not in the drawing: they are the drawn side mirrored plus pieces of its own cloth strokes. The back of the hood is rougher than the front.
- Very close and from the side, pen lines on the mask's cheek stretch, because the drawing shows that cheek at a slant.
- Not tested on weaker computers.

`tools/` are the scripts used. They need their working folder, `~/games/drawing-to-3d-tools/creatures/brine-mask`.
