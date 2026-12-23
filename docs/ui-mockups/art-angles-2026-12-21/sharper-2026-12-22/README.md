# Sharper pieces: proof of concept (2026-12-22)

Why the earlier pictures looked soft: the pieces were dark ~1000 px paintings pushed into raised shapes, not true
models, so arms, bowls and bases stretched when seen from above. Lens blur was on, and the viewer page showed the
pictures shrunk to 1120 px.

What replaced it: true 3D models, painted, on a real 3D board, running live in Godot.

## What is here

- `compare.html`: before/after sliders, the five techniques, spinnable pieces. Open it in a browser.
- `pictures/`: 4K stills taken from the live scenes.
- `live-battles.mp4`: the live scenes filmed.
- `live-scene/`: a small stand-alone Godot 4.6 project. It is not part of the game.
- `drawings/`: the redraws each model was made from.
- `tools/`: the scripts, for the record. They expect the working folder they were written in.

## Run the live scene

    godot --path <this folder>/live-scene                       # Drowned Regent
    godot --path <this folder>/live-scene -- cfg=cairn.json     # Cairnknuckle
    godot --path <this folder>/live-scene -- cfg=hollow.json    # The Hollow Dark

Drag to turn, scroll to zoom, 1 / 2 / 3 for preset cameras, Space for Cairnknuckle's swing, Esc to quit. This is a separate project, so it does not
use the game's launcher or touch its saves.

## How one piece is made

1. Redraw the creature in even light at 1536 px (FLUX.2 klein, on this Mac).
2. Turn that picture into a 3D model (TRELLIS.2, through trellis2mlx). `512` size: about 2-3 minutes with the Mac to
   itself. `768` size, for bosses: about 3.5 minutes with the Mac to itself (8-14 while other jobs ran).
3. `paint3d.py`: line the redraw up with the model and paint its detail on.
4. `refine.py`: photograph the model from the game's camera, redraw that photograph sharply, paint it back on.
5. `smooth.py`: join the shading across seams, so curved surfaces stop looking faceted.

## Licences to check before shipping

- TRELLIS.2: MIT. trellis2mlx: see its repository.
- DINOv3 (the picture reader inside TRELLIS.2): Meta's own DINOv3 licence.
- FLUX.2 klein (the version used here): Apache 2.0.

## Measured on this Mac (M3 Max)

- Live at 1920x1080 with nothing optimised: Drowned Regent battle (9 pieces) 139 frames a second, Cairnknuckle 169,
  Hollow Dark 207.
- Cairnknuckle at 196,000 triangles instead of 471,000 looks nearly the same close up. That was done by lowering
  `--target-faces` when the model is made. Thinning a finished model in Blender (`slim.py`) broke it.

## Animation

`rig_cairn.py` gives Cairnknuckle ten bones and one cleaver swing, by script in Blender. Press Space in his scene.
The automatic skeleton tools found (UniRig, Puppeteer) ask for an NVIDIA card, so they were not tried.

## Known limits

- Backs are the tool's guess unless a back view was redrawn (Scout and Ash Widow have one).
- Only Cairnknuckle has a skeleton. The others sway softly.
- Shaggy fur comes out muddled at the `512` size. The Cairn Ram was remade at `768` and is much better.
- `768` is not always better: it gave the Cairn Ram real fur, but its first try at the Mourning Pillar turned the
  round hoods boxy. Two more tries (`pictures/mourning-pillar-three-tries.png`: kept, new 512, new 768) were no clear
  gain. Up close it still has small holes and chipped edges, so plain draped cloth is the weakest material so far.
- 27-65 MB per piece. They need slimming before going into the real game.
- The Regent's green orb and Cairnknuckle's back cloth were added by script (`orb.py`, `skirt.py`).
