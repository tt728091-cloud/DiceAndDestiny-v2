# The Tall Apology, matched to its drawing (2026-12-22)

Rebuilt so the 3D model looks like `01-hollow-dark-1-new.png` from the drawing's own viewpoint. Nothing added (no cloth); the tiny man is left out on request.

- `tall-apology.mp4` film, 48 s. `01`-`04` pictures. `look-at-it.command` opens the viewer (own Godot project in `stage/`, not the game).
- How: the drawing's camera was measured, the body, hair, hands, stone and cane were shaped to the drawn outlines, and the drawing itself was laid on the front. Sides the drawing never shows are covered with pieces of its own strokes laid along the skin. Unlit, thin ink outline, hair sways in the shader.
- Match from the front (tiny man masked out; 1 = identical picture): 0.968 fine detail, 0.978, 0.986, 0.992 coarse; outline overlap 0.961. Measured by `tools/cmp.py`.
- Cost: about 46,800 triangles, 2.9 MB of model files, textures 39 MB in memory at full size or 10 MB with `tex=_half`.
- `tools/` are the scripts used; they need the working folder they were written in (`$S`).
