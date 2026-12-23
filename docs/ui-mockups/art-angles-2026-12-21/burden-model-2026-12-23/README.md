# The Burden, 3D model from its drawing (2026-12-23)

Built from `../burden-drawing-2026-12-23/01-the-burden.png` (ink, redrawn the same night from the rough picture `overnight/hollow/d04-the-burden.jpg`), following `docs/game-design/drawing-to-3d-model.md`. Nothing added, nothing left out.

## Moves
- Rest (6.0 s, loops): it breathes under the load; the houses creak a moment later.
- Walk (3.0 s, loops): slow, never a step too many. The back sags on every footfall and the whole village leans after it.
- Attack (3.6 s): it straightens under the load, the village leans back, and the fist comes down with all of it behind.
- Taking damage (1.8 s): it flinches and every house rattles.
- Death (6.0 s): the knees go, and still it lets the village down slowly. Then it does not get up. The church bell is the last to stop.

## Colours and why
- There was no colour picture for this one, so the colours were made for it: cold blue-grey hide, dead white hair, houses in old brown timber, and rust-brown sailcloth between them.
- The creature is cold and the village is warm: you can see at once what is alive on it and what it carries.

## Known limits
- The back is not in the drawing. It was drawn afterwards in the same pen style, so it is rougher than the front.
- The drawing shows one arm. The other is hidden behind the hair and the load, so the model has none there either, instead of a made-up one.
- The hair is many thin strands. From straight behind you see where they are fastened.

## Numbers
- Match with the drawing from the front, colour off (1 = identical): 0.991 fine detail, 0.998 broad, outline overlap 0.963, weakest of the 16 squares 0.953. Measured by `tools/line/cmp.py`.
- Weight: 40,677 triangles, 58 bones, 3.5 MB model file, pictures 28 MB in memory at full size, 7 MB at half size (`tex=_half`).
- Film: 73 s, 57 MB.

## In this folder
- `burden.mp4` the film; `01`-`05` pictures; `look-at-it.command` opens the viewer (its own small Godot project in `stage/`, not the game).
- Keys: 1 rest, 2 walk, 3 attack, 4 take damage, 5 die, C colour on / off, Left / Right how much colour, S half and half, M sound, D the drawing beside it, F front, Space spin, drag to turn, scroll to zoom.
- `tools/` are the scripts; they need their working folder, `~/games/drawing-to-3d-tools/creatures/burden`.
- Not wired into the game. Not tested on weaker computers.
