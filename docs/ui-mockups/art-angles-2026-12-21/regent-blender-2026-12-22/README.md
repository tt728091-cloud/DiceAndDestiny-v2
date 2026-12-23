# The Drowned Regent, rebuilt in Blender (22 December 2026)

One creature, rebuilt from nothing in Blender 5.3.1 to replace the AI-made model that looked like melting clay.

- `drowned-regent.mp4` – the clip (38 s, sound): climbs out, face, grid walk, attack, hit, death, then old model beside new.
- `pictures/` – final pictures. `progress/` – how he looked along the way.
- `look-at-him.command` – double-click: a small viewer. Drag to look around, scroll to zoom, keys 1–6 play his moves.
- `blender/drowned-regent-animated.blend` – the model with bones and six moves (idle, walk, attack, hit, death, rise). Textures are read from `stage/r/`.
- `stage/` – the stand-alone Godot 4.6 stage. It is **not** connected to the game; no game file was changed.
- `tools/` – the scripts that built him. They expect the temporary work folder's layout, so they are a record, not a one-click rebuild.

## Numbers
About 548,000 triangles, 43.5 MB model, 4096-pixel textures. At 1920×1080 on an M3 Max: about 120 pictures a second alone, about 80 in the whole scene.

## What was used, and its licence
All of these are free for commercial use with no credit needed (CC0):
- Blender Studio Human Base Meshes v1.4.1 (skeleton, skull, body): https://www.blender.org/download/demo-files/
- Poly Haven (sackcloth, wood, bark, rust, metal, skies): https://polyhaven.com
- ambientCG (surface scans): https://ambientcg.com

The two heroes and the "before" model in `stage/old/` are the earlier AI-made ones, kept only for contrast.

## Helpers tried
- Blender Lab's own MCP server (https://www.blender.org/lab/mcp-server/): works; useful for looking up the 5.3 manual. The building itself was done with Blender Python scripts.
- Community blender-mcp (https://github.com/ahujasid/mcp-for-blender): read, not run – it can send usage data and prompts out, and its extras are mostly AI model generators.
