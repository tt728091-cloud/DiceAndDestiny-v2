# The Blade Warden, 3D model from its drawing (2026-12-23)

The hero for the grid battles. Built from `../blade-warden-drawing-2026-12-23/01-blade-warden.png`, which is an ink drawing of the game's own Blade Warden picture, turned the way it stands in battle. The colours are the colours of that picture. Made by `docs/game-design/drawing-to-3d-model.md`. Nothing added, nothing left out.

## Moves
- Rest (6.0 s, loops): it breathes slowly, the cloak and the thorns settle a moment later, the head keeps watch.
- Walk (1.5 s, loops): long, careful steps with the greatsword held low and away from the legs.
- Run (0.8 s, loops): bent forward, the cloak pulled out behind. This is the move for "charge" and for quick steps on the grid.
- Attack (2.6 s): the blade goes up behind the shoulder, one long step, and the whole body follows it down across. It lands at 0.90 s.
- Casting (2.4 s): the free claw gathers something in front of the chest and throws it. For Magic Missile and Fireball. It leaves the hand at 0.97 s.
- On guard (4.0 s, loops): the blade stands across the body with the free claw braced behind it.
- Taking damage (1.5 s): turned half round by the blow, caught on the back foot.
- Death (5.0 s): one knee, then its own sword under both hands. The head sinks, the free claw lets go. It stays kneeling.

## Colours and why
- Exactly the colours of the game's picture: old bone for mask, antlers and armour, dried-blood red for the torn cloth, brass at the hilt, rust and worn steel on the blade.
- The red on the model was measured against the picture and is as dark as there.
- Nothing on it glows, because nothing in the picture does.

## The mask
- One closed, mirrored shell with a dark head inside, whole from every angle. Its outline, its ridge and both eyes are measured from the drawing (`tools/mask.py`).
- The half that is drawn carries the drawing. The other cheek is that half mirrored, with more pen lines because it lies in shadow.
- The eyes are painted black, they are not holes.

## Known limits
- The back is not in the drawing. It was drawn afterwards in the same pen style, so it is rougher than the front.

## Numbers
- Match with the drawing from the front, colour off (1 = identical): 0.995 fine detail, 0.998 broad, outline overlap 0.979, weakest of the 16 squares 0.970. Measured by `tools/line/cmp.py`.
- Weight: 39,585 triangles, 74 bones, 4.1 MB model file, pictures 28 MB in memory at full size, 7 MB at half size (`tex=_half`).
- Film: 78 s, 58 MB.

## In this folder
- `blade-warden.mp4` the film; `01`-`05` pictures; `06` the mask from six sides, before and after it was built new; `look-at-it.command` opens the viewer (its own small Godot project in `stage/`, not the game).
- Keys: 1 rest, 2 walk, 3 attack, 4 take damage, 5 die, 6 run, 7 cast, 8 on guard, C colour on / off, Left / Right how much colour, S half and half, M sound, D the drawing beside it, F front, Space spin, drag to turn, scroll to zoom.
- `tools/` are the scripts; they need their working folder, `~/games/drawing-to-3d-tools/creatures/blade-warden`.
- Not wired into the game. Not tested on weaker computers.
