# The Threadbare, 3D model from its drawing (2026-12-23)

Built from `../threadbare-drawing-2026-12-22/01-the-threadbare.png`, following `docs/game-design/drawing-to-3d-model.md`. Nothing added, nothing left out.

## Moves
- Rest (6.0 s, loops): it breathes, an ear flicks, the needle hand hovers, the thread sways.
- Walk (1.9 s, loops): a low, crouched creep on its bird feet, needle held up.
- Attack (3.1 s): it draws the needle back, lunges and drives it in twice, then hauls the thread tight.
- Taking damage (1.4 s): the head is thrown back, the jaw drops, the rags whip.
- Death (4.6 s): the thread goes slack, it folds forward over its own knees and the needle hand drops.

## Colours and why
- There was no colour picture of this one, so the colours follow what each patch was: deer hide is fawn, the fish or snake patches are dark blue-green, skin taken from drowned things is blue-grey.
- Bare flesh between the seams is dark raw red, brightest at the fresh knee, because that is where it has just cut.
- Its own bones and teeth are old ivory; the hide on its back has turned mossy, because the old pieces rot.

## Known limits
- The back and far side are not in the drawing. They were drawn afterwards in the same pen style, so they are rougher than the front.
- In death the skin of the neck stretches where the head hangs down.

## Numbers
- Match with the drawing from the front, colour off (1 = identical): 0.994 fine detail, 0.999 broad, outline overlap 0.947, weakest of the 16 squares 0.983. Measured by `tools/line/cmp.py`.
- Weight: 31,532 triangles, 51 bones, 2.6 MB model file, pictures 27 MB in memory at full size, 7 MB at half size (`tex=_half`).
- Film: 69 s, 49 MB.

## In this folder
- `threadbare.mp4` the film; `01`-`05` pictures; `look-at-it.command` opens the viewer (its own small Godot project in `stage/`, not the game).
- Keys: 1 rest, 2 walk, 3 attack, 4 take damage, 5 die, C colour on / off, Left / Right how much colour, S half and half, M sound, D the drawing beside it, F front, Space spin, drag to turn, scroll to zoom.
- `tools/` are the scripts; they need their working folder, `~/games/drawing-to-3d-tools/creatures/threadbare`.
- Not wired into the game. Not tested on weaker computers.
