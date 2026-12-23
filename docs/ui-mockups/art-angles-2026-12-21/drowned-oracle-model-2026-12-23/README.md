# The Drowned Oracle (old version), 3D model from its drawing (2026-12-23)

Built from `../drowned-oracle-drawings-2026-12-22/01-old-drowned-oracle.png` (ink) with the colours of its own colour picture, following `docs/game-design/drawing-to-3d-model.md`. Nothing added, nothing left out.

## Moves
- Rest (6.0 s, loops): it hangs in the air as if under water, cloth and charms drifting.
- Walk (3.0 s, loops): it has no feet to walk on, so it glides forward and the cloth trails.
- Attack (3.4 s): the bowl lights up, it swings it round and throws the black water out in one burst.
- Taking damage (1.7 s): knocked back, water slops out of the bowl, the charms ring.
- Death (5.4 s): the light goes out, the cloth sinks in on itself and the bowl drops last.

## Colours and why
- Exactly the colours of your colour picture: bone helmet and hands, wet black-grey cloth and tentacles, old gold charms taken from the drowned.
- Green is only the light in its chest and the water that light has touched, in the bowl and running out of it. The attack is that same green.

## Known limits
- The back is not in the drawing. It was drawn afterwards in the same pen style, so it is rougher than the front.

## Numbers
- Match with the drawing from the front, colour off (1 = identical): 0.992 fine detail, 0.999 broad, outline overlap 0.973, weakest of the 16 squares 0.973. Measured by `tools/line/cmp.py`.
- Weight: 37,255 triangles, 119 bones, 4.5 MB model file, pictures 28 MB in memory at full size, 7 MB at half size (`tex=_half`).
- Film: 72 s, 55 MB.

## In this folder
- `drowned-oracle.mp4` the film; `01`-`05` pictures; `look-at-it.command` opens the viewer (its own small Godot project in `stage/`, not the game).
- Keys: 1 rest, 2 walk, 3 attack, 4 take damage, 5 die, C colour on / off, Left / Right how much colour, S half and half, M sound, D the drawing beside it, F front, Space spin, drag to turn, scroll to zoom.
- `tools/` are the scripts; they need their working folder, `~/games/drawing-to-3d-tools/creatures/drowned-oracle`.
- Not wired into the game. Not tested on weaker computers.
