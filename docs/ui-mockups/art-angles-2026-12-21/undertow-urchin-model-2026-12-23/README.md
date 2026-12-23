# The Undertow Urchin, 3D model from its drawing (2026-12-23)

Built from `../undertow-urchin-drawing-2026-12-23/01-undertow-urchin.png` (ink, drawn the same day from your picture) with the colours of your picture, following `docs/game-design/drawing-to-3d-model.md`. Nothing added, nothing left out.

## Moves
- Rest (6.0 s, loops): it stands like a rock in the tide. The shell rises and sinks, the eye looks from side to side, and a slow current that is not there leans the spikes over, one group after the other.
- Walk (2.4 s, loops): one leg after the other, never more than two in the air; the shell sways after them.
- Attack (3.4 s): it sinks and draws every spike in while the eye flares, heaves the whole shell forward with all spikes out, then drags back whatever hangs on them. That pull is the undertow.
- Taking damage (1.8 s): the blow rings in the shell, all spikes jump out at once and the feelers close over the eye.
- Death (5.6 s): the eye goes dull, the legs fold one after the other, the shell drops and rolls onto its side, and the spikes sink like wet grass. The little bell is the last thing to be still.

## Colours and why
- Exactly the colours of your picture: cracked ivory shell, near-black iron spikes, drowned pale legs with a violet bruise in the folds, tarnished brass, rotten dark cloth.
- The only light is a dull green one in the eye. It flares before the blow and goes out in death.

## Known limits
- The back is not in the drawing. The shape maker had invented a second face there, so I replaced it with plain cracked shell and carried the spikes of the drawn front round it. It was inked afterwards in the same pen style, so it is rougher than the front.

## Numbers
- Match with the drawing from the front, colour off (1 = identical): 0.993 fine detail, 0.998 broad, outline overlap 0.960, weakest of the 16 squares 0.890. Measured by `tools/line/cmp.py`.
- Weight: 37,157 triangles, 76 bones, 3.6 MB model file, pictures 28 MB in memory at full size, 7 MB at half size (`tex=_half`).
- Film: 72 s, 63 MB.

## In this folder
- `undertow-urchin.mp4` the film; `01`-`05` pictures; `look-at-it.command` opens the viewer (its own small Godot project in `stage/`, not the game).
- Keys: 1 rest, 2 walk, 3 attack, 4 take damage, 5 die, C colour on / off, Left / Right how much colour, S half and half, M sound, D the drawing beside it, F front, Space spin, drag to turn, scroll to zoom.
- `tools/` are the scripts; they need their working folder, `~/games/drawing-to-3d-tools/creatures/undertow-urchin`.
- Not wired into the game. Not tested on weaker computers.
