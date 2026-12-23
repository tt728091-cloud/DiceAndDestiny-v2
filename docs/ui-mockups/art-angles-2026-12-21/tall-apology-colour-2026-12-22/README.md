# The Tall Apology in colour (2026-12-22)

The same model as `../tall-apology-2026-12-22/` (left untouched) with a paint layer under the ink. With colour off the picture is pixel for pixel the approved one.

**Why each colour is there**
- Skin: grey-ivory dead flesh; waxy ivory where bone presses through; cold green-grey and violet in the hollows and undersides; faint dark veins.
- Feet, shins, hands: plum, because old blood sinks to the lowest parts. Knees, elbows, ankles: rubbed raw.
- Hair and cane: old ivory. Stone: cold slate with a little damp green.
- Fresh blood has one source, the spine cane: it stains the hands, runs along the cracks, is soaked up by the hair lock by lock and drips off the edge.

**Viewer** `look-at-it.command`: C colour, Left/Right how much, B blood, S half and half (follows the mouse), M sound, D drawing beside it, 1-5 moves, Space turn, F front, H hide, Esc close.

**How:** `tools/paint.py` paints in 3D (so it is right from every side) into four small pictures: pigment in rgb, amount of blood in alpha. `stage/paint.gdshaderinc` puts it under the ink with `col` (0-1), `gore` (0-1), `cut`. Extra cost about 10 MB of graphics memory, 2.5 MB at half size. New colour versions only need a new `paint.py`.
