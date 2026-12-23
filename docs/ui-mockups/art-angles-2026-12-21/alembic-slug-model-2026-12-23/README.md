# The Alembic Slug, 3D model from its drawing (2026-12-23)

Built from `../alembic-slug-drawing-2026-12-23/01-alembic-slug.png` (ink, drawn the same day from your picture) with the colours of your picture, following `docs/game-design/drawing-to-3d-model.md`. Nothing added, nothing left out.

## Moves
- Rest (6.0 s, loops): it breathes through its skin, the four feelers search the air, and what boils in the glass makes the brass frames tremble.
- Walk (2.4 s, loops): it has no feet, so it creeps. It stretches, holds on with the front and pulls the rest after it, and waves run through the pale edge of its foot.
- Attack (3.7 s): the flasks boil up, it rears, and the crooked glass neck spits a long arc of acid. Then the head comes down and the row of fangs scrapes over whatever has gone soft.
- Taking damage (1.9 s): everything soft pulls together at once, the feelers shrink back and the glass rattles in its frames.
- Death (5.6 s): the light goes out, the body lets go and spreads, and the big flask leans over and drips empty.

## Colours and why
- Exactly the colours of your picture: near-black wet skin, old ivory fangs and foot, raw pink feelers, copper clamps.
- Green is only the acid: in the glass, in its cracks, and where it has run down the skin. It flares before the spit and goes out in death.

## Known limits
- The far side is not in the drawing. It was drawn afterwards in the same pen style, so it is rougher than the near side.
- The glass is drawn, not see-through: the light and the bubbles are pen strokes on it, as in the drawing.
- The shape maker had torn holes into the three flasks, so I replaced their glass with smooth round flasks of the drawn size before the ink went on.

## Numbers
- Match with the drawing from the front, colour off (1 = identical): 0.995 fine detail, 0.999 broad, outline overlap 0.980, weakest of the 16 squares 0.990. Measured by `tools/line/cmp.py`.
- Weight: 36,437 triangles, 49 bones, 2.7 MB model file, pictures 27 MB in memory at full size, 7 MB at half size (`tex=_half`).
- Film: 73 s, 52 MB.

## In this folder
- `alembic-slug.mp4` the film; `01`-`05` pictures; `look-at-it.command` opens the viewer (its own small Godot project in `stage/`, not the game).
- Keys: 1 rest, 2 walk, 3 attack, 4 take damage, 5 die, C colour on / off, Left / Right how much colour, S half and half, M sound, D the drawing beside it, F front, Space spin, drag to turn, scroll to zoom.
- `tools/` are the scripts; they need their working folder, `~/games/drawing-to-3d-tools/creatures/alembic-slug`.
- Not wired into the game. Not tested on weaker computers.
