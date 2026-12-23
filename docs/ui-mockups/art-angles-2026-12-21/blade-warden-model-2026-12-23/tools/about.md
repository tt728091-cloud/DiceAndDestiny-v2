# {NAME}, 3D model from its drawing (2026-12-23)

The hero for the grid battles. Built from `../blade-warden-drawing-2026-12-23/01-blade-warden.png`, which is an ink drawing of the game's own Blade Warden picture, turned the way it stands in battle. The colours are the colours of that picture. Made by `docs/game-design/drawing-to-3d-model.md`. Nothing added, nothing left out.

## Moves
- Rest ({idle}, loops): it breathes slowly, the cloak and the thorns settle a moment later, the head keeps watch.
- Walk ({walk}, loops): long, careful steps with the greatsword held low and away from the legs.
- Run ({run}, loops): bent forward, the cloak pulled out behind. This is the move for "charge" and for quick steps on the grid.
- Attack ({attack}): the blade goes up behind the shoulder, one long step, and the whole body follows it down across. It lands at 0.90 s.
- Casting ({cast}): the free claw gathers something in front of the chest and throws it. For Magic Missile and Fireball. It leaves the hand at 0.97 s.
- On guard ({guard}, loops): the blade stands across the body with the free claw braced behind it.
- Taking damage ({hurt}): turned half round by the blow, caught on the back foot.
- Death ({death}): one knee, then its own sword under both hands. The head sinks, the free claw lets go. It stays kneeling.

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
