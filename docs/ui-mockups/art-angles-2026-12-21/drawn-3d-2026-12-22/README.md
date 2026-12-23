# 3D models that look like ink drawings (22 December 2026)

Two monsters from The Hollow Dark, one hero and a grid board. They are real 3D models with bones and moves, but they look drawn in pen and watercolour from every side.

- `drawn-3d.mp4` – the film (70 s, sound).
- `look-at-them.command` – double-click for a small viewer. Drag to turn, scroll to zoom, Up/Down changes the model, Left/Right changes the colours, 1–6 play the moves, Space turns by itself, H hides the text, Esc closes.
- `pictures/` – final pictures: old and new Regent side by side, white and colour, all twelve colour versions of each model, the grid.
- `progress/` – how they looked along the way.
- `stage/` – a stand-alone Godot 4.6 project. It is **not** connected to the game; no game file was changed.
- `tools/` – the scripts that built everything. They expect the temporary work folder's layout, so they are a record, not a one-click rebuild.

## How it works
1. A detailed sculpt is made once, and a pen program traces strokes along its folds and muscles.
2. The strokes are put on a light copy of the sculpt. Each point remembers how dark the shade must get before its ink shows, so light and shadow add or remove pen strokes instead of grey.
3. A second, slightly larger black copy gives the outline.
4. From far away the drawing is swapped for one drawn again with a thicker pen, so it stays readable.
5. Moves are stored, not calculated live, and shown at 12 drawings a second, like hand-drawn animation.
6. A colour version is one picture of 32×16 dots. The model and the ink stay the same.

## Numbers
| | triangles | model | pictures | graphics memory |
|---|---|---|---|---|
| The Drowned Regent | 41,664 | 3.9 MB | 5.8 MB | about 7 MB |
| The Tall Apology | 20,836 | 2.1 MB | 5.6 MB | about 7 MB |
| The hero with the spear | 17,739 | 1.3 MB | 4.5 MB | about 7 MB |
| The realistic Regent from this morning | 548,000 | 43.5 MB | eighteen or more, 4096 pixels wide | – |

Speed at 1920×1080 on an M3 Max:

| | normal Godot renderer | simplest renderer (for old computers) |
|---|---|---|
| 5 creatures and the board | about 410 pictures a second | about 700 |
| 36 creatures | about 426 | 276 |
| 150 creatures | 250 | 12 |

The realistic Regent ran at about 120 alone and 80 in his whole scene.

## Limits
- Only tested on this one fast Mac, never on a weak computer.
- The simplest renderer slows down badly with very large crowds.
- A few loose hairs on The Tall Apology kink when the head lifts.
- The dark "night" colours get messy from far away.

## What was used, and its licence
- Blender Studio Human Base Meshes v1.4.1, free for commercial use with no credit needed (CC0): https://www.blender.org/download/demo-files/ – the base for skeleton, skull and bodies.
- Everything else (clothes, hair, tentacles, crown, weapons, board, ink, colours, sounds) comes from the scripts in `tools/`.
