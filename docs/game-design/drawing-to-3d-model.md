# From a hand drawing to a 3D model

How we turn one drawing into a light 3D model that looks like that drawing from every side, moves, and can be coloured.
Written 2026-12-22 from the first model made this way and approved, the Tall Apology. Extended the same evening with the second one, the Brine Mask, and in the night to 2026-12-23 with eight more (all waiting for a verdict).

**To use it, say:** "Take this drawing and make a 3D model from it following our rules", and give the picture.

- Approved example, black and white: `docs/ui-mockups/art-angles-2026-12-21/tall-apology-2026-12-22/`
- Same model with colour: `docs/ui-mockups/art-angles-2026-12-21/tall-apology-colour-2026-12-22/`
- Second example, a floating creature with colours from a painted picture: `docs/ui-mockups/art-angles-2026-12-21/brine-mask-model-2026-12-22/`
- Eight more, made with one shared line of steps (`line/`), each in `docs/ui-mockups/art-angles-2026-12-21/<name>-model-2026-12-23/`: `threadbare` (a crouching, stitched body), `thorn-seamstress` (robe of rags, thread, blade), `spore-cantor` (caps, roots, spores), `drowned-oracle` (floating, tentacles, chains), `bell-diver` (heavy body, bell, webbed limbs), `ribbon-eel` (no legs at all), `cradle` (six legs, carpentry), `burden` (a giant with a village on its back)
- Tools: `/Users/daddymere/games/drawing-to-3d-tools/` (outside Git, 65 GB after ten creatures). Each creature's own workshop is in `creatures/<name>/`
- Creatures to sketch from: `docs/minion-bestiary/index.html` (200 creatures)

**What is proven and what is not.** Steps 2 to 10 were done on ten creatures: bodies with hair and props, floating cloth, tentacles, a legless eel, a six-legged wooden box, a giant carrying houses. For the last eight the steps are scripts that take a settings file per creature (`creatures/<name>/cfg.py`, `moves.py`, `sfx.py`); start at "The build line" in part 5. The user's verdict is known only for the first one. Step 1, cleaning up a hand sketch, has not been tried yet. A creature with wings has not been tried either. No model has been put into the game or tested on a weaker computer.

---

## 1. The rules

These come from the user's own verdicts. They win over anything else in this document.

**The model**
1. **At least 90% the same as the drawing.** Seen from the drawing's own viewpoint, the two pictures must be hard to tell apart.
2. **Nothing added, nothing changed.** No cloth, armour, props, extra fingers or "improvements". If something is unclear in the drawing, ask or keep it plain.
3. **The drawing is the truth.** Its own ink goes on the model. Never replace it with a repainted version.
4. **It looks like a drawing from every side and in every move**, not only from the front.
5. **Scale figures are not part of the model.** A tiny person drawn to show size is left out.
6. **It must be light.** There will be many models and players may have weak computers. Stay under about 50,000 triangles and 40 MB of picture memory (10 MB at half size). The Tall Apology is 46,800 triangles.

**The look**

7. **Dark fantasy first**: strange, frightening, sorrowful. Chalk-white ink on a black void.
8. **No faces in the ground and no crowds of lanterns.**
9. **Bodies are plain, sexless husks.** No nudity detail, no sexual content.
10. **Original designs only.** Don't copy another game's creatures, and don't use a living artist's name in a prompt.

**Colour**

11. **White comes first and is always kept.** Colour is a switch. With colour off, the picture must be exactly the approved white one.
12. **Every colour has a reason you can say in one sentence.** Never random colours.
13. **Fresh blood has one source**, and it behaves like liquid from there.

**Working**

14. Never overwrite an approved version. Each new version gets its own folder.
15. Measure after every change, and also look at it from all round and close up.
16. Show progress along the way. Finish with pictures, a short film and a viewer to play with.
17. Don't put a model into the game, commit it or publish it without being asked.

**Looks the user has rejected**

| Tried | Verdict |
|---|---|
| 3D models straight from an AI shape maker, with its paint | "clay that's partially melting" |
| Realistic Blender model with scanned materials | "an EverQuest model, 1990s old", and too heavy |
| Drawn-looking model that only resembled the drawing, with an added loincloth | too different; led to the 90% rule |
| Twelve colour versions of one model | random colour |
| Everything in one solid bone colour | not liked |

---

## 2. What makes a good hand sketch

The model wears your lines. A crisp drawing gives a crisp model and a loose one gives a loose model.

**Must have**
- The **whole creature**, nothing cut off by the paper's edge.
- **Clear outlines**, especially hands, feet, claws and head.
- **Plain paper**, with no ruled lines and no strong shadow in the photo.

**Helps a lot**
- **A three-quarter view.** It shows depth better than flat side or front.
- **Limbs apart from the body.** A gap between arm and ribs saves a lot of guessing.
- **Shading strokes that follow the form**, round a leg or along a rib. The unseen sides are built from pieces of these strokes, so more hatching gives a better back.
- **A quick second sketch of the back or far side.** It can be rough. Without it I have to work out those sides myself.
- **Notes in words**: size next to a person, what is hair, bone or cloth, how it moves, what is only there for scale.
- **Colour notes**, if you have any, with the reason: "green where the moss grows".

**Taking the picture**
- Best: a scan at 400 dpi or more.
- Or a phone photo in daylight, straight from above, filling the frame, with no flash.
- Pencil, pen or ink are all fine. So is black on white or white on black.

---

## 3. When I stop to ask

- **Once, if I had to re-ink the sketch.** You approve the inked drawing before I model it, because everything after copies it.
- If something in the drawing can be read two ways and it changes the shape.
- Otherwise I carry on to the finished white model, then the colour if you asked for it.

---

## 4. The steps

### Step 1: get the drawing ready
1. Keep the original file untouched. Straighten it, remove the paper tone and shadows, clean the edges.
2. If it is dark lines on white, turn it into white ink on black by swapping light and dark. Check that the shading still reads properly.
3. If it is too loose to put on a model, make an inked version that follows the same lines exactly. Lay it over the sketch to prove nothing moved. **Get it approved.**
4. Make the 1024 × 1280 working copy (`new.sh` does this) and a sharp copy three times larger, 3072 × 3840. A good scan can be the large copy. Otherwise enlarge it with `tools/sv.py 3 in=out`.
5. Match the large copy back to the original's own lights and darks (`art.py`).

**If the source is a painting or an older 3D model instead of a drawing**, make the ink drawing first (done for the Drowned Oracle, 2026-12-22, `docs/ui-mockups/art-angles-2026-12-21/drowned-oracle-drawings-2026-12-22/`, waiting for a verdict):
- Redraw it in about 11 overlapping close-ups, not as one picture. One picture loses the small things and stays soft.
- Line every close-up up with the source's exact outline, give each one a tone curve so neighbours match, then join them (`drawing/join.py`, `drawing/fin.py` in the tools folder).
- Look at every join at full size. Move joins off smooth bright things such as an orb; a line shows there first.
- Turn glows off in the source picture. A glow hides what is under it, and the redrawing then invents something.
- Newer scripts that work for any creature folder are in `drawing/any/` in the tools folder; `drawing/thorn-seamstress/` is a complete example. Order: `prep.py` (grey copy and close-up boxes, set the boxes per creature), `gen.py`, `join.py <folder>`, `fin.py <folder>`, `give.py`.
- Brighten dark reds before drawing, or red threads vanish into the black.
- Say in the prompt what must NOT be there ("no cracks", "no nails"). A word like "cracked" or "thorny" gets drawn everywhere.
- Give each centrepiece (face, glowing part, hands) a close-up of its own, so no join runs through it. `limits.json` says which parts of a close-up not to use.
- If a pale face comes out too white, `face.py` brings its pen shading back.
- `drawing/any/fit.py <folder>` compares every drawn close-up with its source. Below 0.85, look at it: that is how an invented figure in the hair and an added wooden deck were found in the Burden. Order those again as "trace what is there" and say which one to use in `pick.json`.
- Time: about half a minute per close-up. Expect 10 to 20 minutes for one picture with checks and fixes.

### Step 2: find the drawing's camera
Work out where the viewer stands: how high, how far, which way. Anything that is round and flat in the drawing gives the tilt, since a circle on the floor becomes an oval. With no such shape, use the feet. Everything later is checked through this one camera (`cam.py`).

### Step 3: see the body underneath
If hair, a prop or the ground hides the body, make a helper picture with those things removed, same pose, same place (`tools/gen.py klein`). It is only a guide for the shape. Line it up with the original stroke by stroke (`match.py`, `warp.py`, `warp2.py`).

### Step 4: rough body, then the real shape
1. Make a rough 3D body from the helper picture (`t3d/trellis2mlx`). **Use its shape only, never its paint.**
2. Remove stray walls and crumbs, stand it in front of the drawing's camera, give it one closed skin (`clean.py`, `fit.py`, `skin.py`).
3. Bend and stretch every limb so its joints sit on the drawn joints (`pose1.py`, `pose2.py`).
4. Trace the drawn outlines by hand and pull the model's edges onto them (`limbs.py`, `fitlimb.py`).
5. Reduce it to about 17,000 triangles (`low.py`).

### Step 5: put the drawing on it
1. Lay the drawing itself on every part the viewer can see (`bake1.py`).
2. Work out which way the pen runs over the whole skin (`flow.py`).
3. Cover the sides nobody drew with **pieces cut from the drawing's own strokes**, laid along that direction (`lap.py`).

### Step 6: hair, props and hands
- **Hair:** trace the bright hairs (`strands.py`). Make a dark body of hair with the drawing on it (`laphair.py`) and only the loose hairs as thin ribbons that turn to the viewer (`hair.py`).
- **Props and stone:** shapes and pictures both come from the drawing (`slabtop.py`, `props.py`).
- **Hands:** they never come out right by themselves. Trace each finger and rebuild them (`hands.py`, always after `props.py`).

### Step 7: bones and moves
Give it a skeleton and a few moves: standing, looking, reaching, a big one, and being hit (`rig.py`). Feet stay planted, and a hand holding something stays on it. Keep head turns small enough that nothing undrawn shows. Hair sways by itself. Then write the two model files (`export.py`).

The usual set for a fighter, as asked for on the Brine Mask: **walk, attack, taking damage, death**, plus a quiet resting move. If the user describes a move, build exactly those beats in that order and show them as numbered pictures.

### Step 8: the ink look
No lights or shadows from the engine, because the drawing already has them. Add a thin ink outline round the shape. Pack the pictures at full and half size (`mk.gd`).

### Step 9: measure and look
Run `again.sh`, then check all of these. Fix and repeat until every line passes.

| Check | Must be | Tall Apology |
|---|---|---|
| Alike in fine detail (`cmp.py`, "blur 0.8") | 0.90 or more, aim for 0.95 | 0.968 |
| Alike in broad shapes ("blur 6") | 0.97 or more | 0.992 |
| Outline overlap | 0.95 or more | 0.961 |
| Every body part by itself | 0.94 or more | 0.94 to 0.99 |
| Triangles | under about 50,000 | 46,800 |
| Picture memory, full / half | under 40 / 10 MB | 39 / 10 MB |

The numbers say how closely two pictures match (1 = identical); they are not a percentage of quality. So also **look**:
- side by side with the drawing;
- eight views all the way round, and one from above;
- hands, feet, head and joints at full size;
- several moments of every move.

### Step 10: colour, only on top of the approved white model
0. **If the user hands over a coloured picture, that picture is the colour template.** Line it up with the drawing, take each part's colour from it, and keep it muted and dark. Compare model and picture side by side; dark cloth usually needs lifting or its folds disappear.
1. Write the list first: each colour, where it goes, and why. For the Tall Apology:

   | Where | Colour | Why |
   |---|---|---|
   | Skin | grey ivory, waxy on the bones | dead skin, thin over bone |
   | Hollows and undersides | cold green-grey and violet | no warmth, no light |
   | Feet, shins, hands | plum | old blood sinks to the lowest parts |
   | Knees, elbows, ankles | raw red-brown | worn |
   | Hair and cane | old ivory | age |
   | Stone | cold slate, a little damp green | wet stone |
   | Fresh blood | dark red | one source, the cane |

2. Paint it in 3D under the ink, so it is right from every side (`paint.py`). Keep the blood separate from the other colours so it can be switched off.
3. Blood is dark and has crisp edges. It pools, runs along cracks and soaks into hair lock by lock. It is never pink, bright or airbrushed.
4. Check that colour off gives a **difference of 0** from the approved white picture.

### Step 11: hand it over
A new folder `docs/ui-mockups/<name>-<date>/` with:
- side by side, all the way round, close-ups and moves, as pictures;
- a short film with captions and sound;
- `look-at-it.command`, a viewer opened by double-click: spin, zoom, moves, colour on and off, half and half, sound, the drawing beside it;
- a README with the match numbers, the weight, what is finished and what is not;
- the scripts used.

**In the game** a model also gets `stuff.res`, a small map of what each spot is made of (flesh, metal, cloth; the rest is bone), so that cuts bleed only where there is flesh. Make it with `grid/stuff/stuff.py` in the tools folder; its first lines give the three commands. A new creature needs a few lines there that name its cloth and metal bones. Without the map the game judges by the paint, and pale skin counts as bone.

Run the viewer's self-test from that final folder. Say plainly what was not tested. So far that includes weak computers.

---

## 5. For the one doing the work

### The build line: start here (since 2026-12-23)

`/Users/daddymere/games/drawing-to-3d-tools/line/` builds any creature from the same scripts. Only three small files are written per creature, in `creatures/<name>/`:

| File | What it holds |
|---|---|
| `cfg.py` | name, drawing, outline (`MASK`), colour picture (`COL`, enlargement `COLAT`), floor line (`GROUND`), rough shape key (`SHAPE`), triangle budget, one sentence per side for the pen (`SAY`); if needed: strings drawn on afresh (`TUBES`), hanging things made afresh from the drawing (`SHELLS`), parts to cut (`cut`), parts to move (`shape`), where it glows (`glow`) |
| `moves.py` | bones, ropes and the five moves, in drawing coordinates (a 2048 square; `gridbig.py 0 0 2048 2048` prints them on the drawing) |
| `sfx.py`, `about.md` | sounds of every move; the text of the README |

```bash
cd /Users/daddymere/games/drawing-to-3d-tools
night-2026-12-23/shape.sh <key>                    # rough shape from the COLOUR picture (t3d/in/<key>.png); 4 to 13 minutes
line/go.sh <name> prep fit align body settle atlas guide  # sheet, camera, slide onto the drawing, light body, attach loose pieces, picture layout, helper views
line/go.sh <name> pen                              # the sides nobody drew, four at a time, as pen drawings; about 7 minutes
line/go.sh <name> tiles pen2                       # the same sides again in 16 sharp close-ups; 22 to 35 minutes
line/go.sh <name> moves paint export shots cmp     # bones, ink and colour, model file, pictures, match numbers
line/round.sh <name>                               # all eight sides, white and coloured, on one picture (shot/x.png): look at it
line/finish.sh <name>                              # sounds, film, picture sheets, hand-over folder, the viewer's self-test; about 3 minutes
night-2026-12-23/try.sh <name> <moves|export|none> anim=walk "at=0,.3,.6" ...   # one quick picture while tuning
```

`fit` finds the drawing's camera by itself. `align` slides the rough shape sideways until its painted-on picture sits on the drawing; depth is not touched. The ink then goes straight onto it, which is why the match is 0.99 without tracing a limb by hand.

Order for a creature that only has a painting: make the ink drawing first (step 1), then run the line with the painting as `COL`. For a rough picture without colours, let the picture maker paint the finished drawing, bend that painting onto the drawing with `drawing/any/match.py`, and mute it.

**Lessons from the line**
- Make the rough shape from the **colour** picture. From ink it comes out flat or hollow.
- Loose threads, chains and charms from the shape maker sit at the wrong depth or double up. Take them out (`clear=1` in `TUBES`) and draw them on from the drawing.
- Sides that no picture covers get pen hatching in one direction (`hatch()` in `paint.py`). Smooth grey there looks like clay, and hatching in two directions looks like basket weave.
- A stiff thing held in a hand (needle, staff) must belong to one bone completely, turned at the hand. Otherwise it bends or its tip stays behind.
- Bend knees close to the way they are drawn. A shin that twists in a step turns its undrawn side to the viewer and goes dark.
- `tears()` finds faces that only join two parts because they touch in the drawing, and drops them. What can be seen in the drawing stays as loose scraps.
- Smoke is round lobes with strokes thick where the light falls. Thrown water is long drops that point the way they fly (`wet=1`). Clean rings and even contour lines look like a map or a science-fiction screen.
- When the body is rebuilt, run `moves` again before `export`: the number of points changed.
- Pause the picture makers while the viewer tests itself (`viewercheck.sh` does it), or the graphics chip runs out of time.
- Colours on the sides nobody drew are never stronger or brighter than the same hue is in the colour picture (`calm()` in `paint.py`). Before that, moss and mushroom caps turned neon.
- Dark cloth and tentacles need a lift or they vanish on black (`lift` in `paint.gdshaderinc`). Compare the dark, middle and bright tones of model and picture as numbers. It only touches the colour switch, never white.
- Set the floor line (`GROUND`) at the lowest foot or toe in the drawing. If it is higher, the moves press that foot flat.
- Lift the heel together with the ankle, otherwise the foot goes through the floor in a step.
- Points next to a thin stiff thing get its weight by mistake: a scrap of the spool flew off with the needle. Look at the attack frame by frame.
- Godot's import sometimes hangs for ever. `g.sh` stops it after 40 seconds and tries again; test pictures are kept out of the import with `.gdignore`.
- **A drawing that looks down on the creature** needs `TILT` in `cfg.py` (degrees; the Cradle's is 15). Without it the model leans towards the viewer and its feet cannot all touch the floor. `fit` tells how far the shape leans. Set `TILT` and `GROUND` before `prep` and run everything again from there; a changed floor line moves everything.
- **Thin legs that stand in the wrong place** in the rough shape: cut them off the shape (`creatures/cradle/box.py`), place only the rest (`FITMASK`), and build every leg from its own drawn outline (`SHELLS`). Its depth comes from pins: `('s', d)` = d in front of the body there, `('f', h)` = h above the floor, `None` = in between. What the drawing hides, such as the top of a back leg, is a plain string (`TUBES`).
- Parts built this way follow the bones named in `CARRY`: one, a chain, or a strut between two.
- After `body` always run `atlas` before `paint` and `export`, or the skin is stretched like a web between the legs.
- Try a creature early with the rough picture in place of the finished drawing (a copy of its folder). Wrong legs show up an hour sooner.
- **Never tell a close-up what the whole creature is.** Asked for "a crouching creature seen from behind", the picture maker draws a whole small creature into every close-up, and the back of the model ends up covered in jumbled figures. It reads as fur or rags from far away, so it is easy to miss: three models were handed over like that and had to be redone. The close-up order now only says "an enlarged detail, trace what is there" (`PART` in `views.py`), and `joinviews.py` compares each close-up with the place it belongs to: outline and shading must both match above 0.8, otherwise it prints `WRONG, not used` and the coarser whole view stays. Look at `work/pen2/back.png` before painting: it must show one creature.
- **Things made by a carpenter are built, not guessed.** The shape maker's box had torn rims and holes. `creatures/cradle/wood.py` keeps only its cloth (picked by colour) and builds posts, rails, boards and floor on the corners read off the drawing; the red line in `shot/x.png` shows where it leaves the outline. Pass the old shape's colours on to the new parts, or the helper views come out black.
- Wood, metal and stone do not bend: give every point of such a part to one bone (`stiff()` in the Cradle's `moves.py`, passed as `fix`).
- `SHELLGROW` lets a limb built from its outline take in its own thin edges, and `BITSABOVE` drops crumbs along thin limbs. Without them small scraps float beside the feet.
- **A creature that does not face the viewer** walks and strikes the wrong way if forward is taken as "towards the viewer". Set `FACE` at the top of `moves.py` (the Burden: 45 degrees to the left); `FW`, `RI` and `ax` follow it. The feet tell the angle.
- **Run `settle` after `body`.** Pieces that are only joined to the body in the drawing (rags, bells, a blade) hang in the air when seen from the side. `settle.py` slides each one along the line of sight until it touches: the front view stays the same to the dot. `loose.py` lists what still hangs. It also lays steep fillers flat: without that, the eel's two feelers were joined by what looked like ladder rungs from the side. If the undrawn sides were already redrawn, the paint step looks them up at the old place by itself (`work/viewbody.npz`).
- Where two redrawn sides meet, the pen lines change over quickly but the overall light changes slowly (`paint.py`); otherwise a dark band runs across smooth surfaces.
- If a thing is half drawn and half not (the bell of the Bell Diver), its unseen half may get a different colour. Give that part its own rule in `recolour` in `cfg.py`, with the colours of the drawn half.
- The film checks by itself that no pose leaves the picture (`keepin` in `film.py`) and steps back if needed. `refilm.sh` makes only the film again.
- `finish.sh` prints `!!! FILM OR SOUNDS MISSING` when a sound recipe fails; run `sfxk.py` once right after writing `sfx.py`.
- A strip of cloth that hangs in front of something far behind it must be anchored with a fixed depth (`H(x,y,z)`), not with the depth found at that spot (`J`, `d_`); otherwise it swings from the thing behind.
- One background job may only run for two hours. A queue of pictures is stopped then; finished pictures are kept, so start it again.
- Two thin parts that swing far apart (the Burden's hair against its load) may still be joined by a stretched skin. `TEARALL=<length>` in `cfg.py` lets them come apart when they are pulled further than that.
- `recolour(col,pos,uv,own,c)` in `cfg.py` changes colours only where nobody painted (`own` is 0 there and 1 on the painted side). Mute first: moss that is olive in the painting comes out twice as bright on the redrawn sides.
- **Look at the creature from the front of its own face, not only from the drawing's side.** The eel's skull had a slit along its top and one half ivory, one half grey: neither shows in the drawing's view. Two settings in `cfg.py` cure it. `PULLIN=45` presses what bulges past the outline in to the edge instead of trimming it, and keeps ridges solid. `MATCH=[outline]` marks a thing made of one material: its unseen half gets the same share of dark, middle and bright and the same colours as its drawn half (`skip=` leaves out a neighbour of another colour, such as the gills). Set `PULLIN` before `guide`, so the redrawn views already show the closed ridge.
- Use `PULLIN` only where a slit shows. It costs about half a hundredth of the outline match.
- **The redrawn sides are never exactly in place.** The picture maker shifts and stretches everything by up to 2%. `joinviews.py` slides every close-up onto its place, and `paint.py` lines every side up with the model (`regis.py`) before laying it on. Without that, roof edges and ropes are doubled and look smeared. The log says how well each side fits before and after, and how far it agrees with the real drawing where both can be seen. A close-up that fails the check with a low shading number is often only shifted: look at it before ordering a new one.
- `INSIDE=1` is for a thing whose empty inside shows in a move, like the Cradle's box when it tips: places no view ever showed get fine pen lines instead of copied shards. Not for bodies: it lights up shadows that should stay black.
- A loose end of cloth that floats seen from the side but not from the front: bring its points to the depth of the part it belongs to, along the line of sight (`creatures/cradle/strip.py`), then `atlas moves paint export`.
- `SEAM=1` lets the light run on smoothly where the drawn front meets a redrawn side. Good for a creature with one skin all over (the eel). It greys a creature made of many materials: on the Seamstress the pale cloth lost its contrast, so it is off unless asked for.
- The outline number also counts near-black folds inside the body. The Threadbare gets 0.947 although its silhouette fits. Before changing a body for that number, colour the misses (red = only in the drawing, green = only in the model) and look where they are.
- The picture sheets step the camera back until every pose fits (`back()` in `sheets.py`), but they don't know about spores and spray. `SHEETSIDE=dict(z=1.2,dist=10.5)` and `SHEETCAM=dict(x=...)` in `cfg.py` make room by hand (not `ATTACKCAM`, which the film uses too and needs in full).
- A creature without a colour picture gets one made from its drawing. That one comes out too bright every time: mute it before painting (the Burden's `COL` is the muted copy).
- Chains built with `SHELLS` pinch to nothing from exactly the side and look like loose beads. `rim_=4.5` gives them a real edge, inked from the chain itself.
- After a new `paint`, test pictures need the `export` mode of `try.sh`. With `none` the old picture stays on the new body and everything looks scrambled.
- `g.sh` stops by itself when a script does not load. Before that a typing error left it waiting for ever.
- **Look at the rough shape from behind before anything else.** The shape maker likes to invent a second face there. The Undertow Urchin had a whole one. `creatures/undertow-urchin/plainback.py` cuts it off, closes the shell with its own round shape (`shellfit.py`) and carries the spikes of the drawn front round it.
- **Holes in glass or bowls look like carved faces.** `creatures/alembic-slug/glass.py` puts smooth round flasks in their place. A missing claw is copied from a drawn one (`creatures/augur-crab/tuck.py`). Scripts like these run directly after `align`, every time, and then `body settle atlas`.
- `line/floor.py` (feet) and `line/sole.py` (one flat sole) measure `TILT` and `GROUND`, so they don't have to be guessed.
- A creature needs legs where the drawing hides them, or it cannot stand when it is turned round. Build them from the drawn ones and say so in the hand-over.
- Small loose pieces belong to one bone completely (`whole()` in `rigk.py`), otherwise a spike or a drop loses its middle when it is flung out.
- Test every move for stretched skin with `night-2026-12-23/longedge.py <move> <second>`, from the front and from behind (`poses.sh`, `CAMY=160`). It takes seconds and needs no paint.
- One material on one simple shape (the urchin's shell): colour everything on that shape that nobody drew with one rule (`recolour` with the fitted shell). Before that its back looked like camouflage.
- **Compare the finished drawing with the source side by side, always.** A close-up can pass the numbers and still invent something: the crab's bowl got a second rim. Name the bad area in `drawing/<name>/limits.json` and join again; the neighbouring close-ups fill it.
- **The rest pose must be the drawing.** A knee that bends towards a guessed direction turns the whole leg, even when the foot stands still: the crab's claws were 68 degrees off and looked mangled, while the front comparison (made without any move) still said 0.995. `reach()` in `rigk.py` now keeps every knee as drawn at rest and only lets it swing round when the foot moves far. Run `ink/py line/restcheck.py <name>` after every `moves`: nothing above about 12 degrees, except feelers and ropes that never stop moving.
- Check the first painted model **in its rest move**, not only in the drawn pose (`try.sh <name> export anim=idle "at=0,2"`). Clay pictures hide a twisted leg, ink shows it at once.
- A surface that the drawing shows only half (the water in the crab's bowl): fill the rest from the drawn half, turned or shifted, with `reink` and `recolour` in `cfg.py`. Give it an outline of the pure surface, or stones and brass come along.
- At most two picture jobs at the same time. Three push the memory out to disk and everything gets slower.
- **Glass and metal must not flatten when the body collapses.** The model file hands a squash down to everything that hangs on the squashed bone; the slug's flasks went flat like dough. `export.py` now hangs those parts from the root, so only the body itself is pressed. Look at the last frame of every death.
- A soft hem that dips below the floor line gets pressed flat or cut off. `LIFT` in `cfg.py` raises the whole creature by that much (the slug's is .068).
- **Check that the glow picture is not empty** (the see-through channel of `skin_c.png`). The slug's was, so nothing lit up and no check noticed. Pick glowing liquid by its hue, not by its brightness.
- After `finish`, the packed pictures keep the old colours. Take fresh test pictures with `try.sh <name> export ...`, or you judge the previous version.
- Something that flies out (acid, spray) needs its own room: `ATTACKCAM` for the film, `SHEETSIDE` for the picture sheets. Give it the exact colour of the liquid it came from.

**Lessons from the hero and the grid (2026-12-23)**
- When arms or legs of the rough shape stand in another place than drawn, the automatic matching slides them onto the wrong neighbour. Give 40 to 80 matching spots by hand (`PINS=[(x on the shape, y, x on the drawing, y)]`) and set `PINWARP=20.` in `cfg.py`: the whole sheet is bent through these spots first, as one smooth bend, and the matching only finishes. The Blade Warden went from .85 to .914 outline that way.
- A creature drawn from behind the shoulder (`FACE` = 45 degrees or more) needs its forward direction in `moves.py`; `info.json` then tells the grid which way its front looks.
- More moves than the five: `run`, `cast` and `guard` in `moves.py` go through the whole line (model file, sounds, film, sheets, viewer keys 6, 7, 8).
- **More moves for a finished creature** (2026-12-24): write them in `moves2.py` next to `moves.py` (for the Brine Mask in `tw/`), fill `OUT['run']`, `OUT['guard']` and `INFO` (`step_run`, `feet`), and run `line/addmoves.py`. It takes the bones and helpers from `moves.py`, adds the moves to the model file in 2 seconds and leaves the body, its skin and the old moves byte for byte as they were, so nothing has to be painted or packed again. It lists places that are pulled apart and what dips under the floor. `line/look2.sh <gd folder> <yaw> run guard` with `line/sheet2.py` shows them as strips in 4 seconds. Then copy `body.glb` into the game's `kit/c/<name>/`, merge `work/info2.json` into its `info.json` and import.
- **What makes a run and a guard readable on the board:** a run changes the whole shape (bent forward, everything loose streaming back) and covers 1.6 to 2.6 squares a second; a guard makes the creature smaller and puts something of its own in front of its weak spot. Ropes and tentacles get their places from a goal function, not from turned bones.
- **Its size in the game** is `board.size` in `info.json`, not the size it was modelled at. The user chose heights of 1.2 (Brine Mask) to 1.8 squares (the hero) for creatures of one square, so a new one of its kind belongs between them: `board.size` = wanted height ÷ the model's own height. A model stays as sharp at any size, so never remake one for that.
- **A creature that carries a light** (an orb, a lamp, a burning heart) gets `"light"` in `info.json`: `bone` and `at` (where the light is, as in `fx`), `reach` (how far it shines, in the model's own units), `rest` (its share at rest, about a third; the rest comes with `glow` in a move, and a `glow` of -1 puts it out), `through` (how much comes through cloth, 0 to 1; which part of the skin is cloth is told by the stuff map) and `power`. Without it a glowing thing lights nothing around it and looks pasted on, and a hood or veil hides it from most sides. Keep it weak: the pen strokes must stay readable.
- **Its voice in the game** is not the film's sound: the game wants `<model>_attack`, `_hurt`, `_death`, `_step`, `_guard` and `_idle` in its bank (`sound.md`); a creature without them uses `someone_…`. `"feet": {"walk": […], "run": […]}` in `info.json` says at which share of the stride a foot comes down.
- **Things that are not creatures** (pillars, a gate post): `grid/tools/propfit.py` stands the rough shape upright and tries every turn, because four quarter turns of a square base look alike in outline; it compares the shading too. `grid/tools/propguide.py` takes the guide pictures from the full rough shape, so that a carved rope runs on round the back. `grid/tools/queue4.sh <key>` does the whole pillar.
- **Textures for a floor or a wall** come from drawn pictures, not from the model line: `grid/tools/boardtex.py` cuts them out, takes the paper's own light away and makes them repeat.
- **On the grid the creatures must be the brightest thing.** White ink on a white floor disappears. The board is dark stone with chalk lines, the creatures stay as they are, and a dark pool with a chalk ring sets each one on the floor.
- Small on the screen, fine pen lines turn to grey. The shaders have `far=1` and `bold=.65` for the board: a little more contrast, taken from the picture's own blurred copy. Set `far=0` for close views. `creature.on_board()` sets all of it at once, and gives the coloured version more light so that it stands out from the stone.
- **The board needs colour with reasons too.** The pillars' own grey-green tint looked like no colour at all next to the creatures (the user noticed). `weather.gdshaderinc` lays thin washes over any stone: sand-coloured rock, dark moss where it stays damp (bases, joints, the cliff's edge), rust-brown streaks where rain ran down. Bright or even moss looks like paint: keep it dark olive and patchy.
- A model whose join shows from the side can still stand on the board, because the camera never goes round it. `GOOD` in `grid/tools/props.py` names the turn at which its drawn side looks at the camera.
- **Fire** comes from drawings as well (`grid/tools/firetex.py`): four thin tongues, two camp-fire shapes and one ball of fire on one sheet. Tongues worked out by formula looked like tents.

Everything below is the older, hand-made way of the first two creatures. It is still right for hair, hands and masks that need special care.

### Starting the hand-made way
```bash
cd /Users/daddymere/games/drawing-to-3d-tools
./new.sh <name> <drawing>          # makes creatures/<name>/ and leaves the example alone
export S=$PWD/creatures/<name>     # every script reads its folder from S
cd $S/tw                           # run the scripts from here
P=$S/ink/py                        # python with the geometry and picture libraries
```

**These scripts are not a button.** They are the Tall Apology's own scripts, with its measurements written inside. Redo these for each creature:

| Script | What to set by hand |
|---|---|
| `cam.py` | tilt, height and scale of the drawing's camera (450 drawing pixels = 1 unit, tilt 2.5° for the example) |
| `limbs.py` | traced outline of every limb; `None` where a stretch is hidden |
| `pose1.py`, `pose2.py` | each joint on the rough shape and in the drawing, depth and thickness of each limb |
| `warp.py`, `bake1.py` | the areas where hair or props cover the body |
| `strands.py`, `hair.py`, `laphair.py` | the hair area and how the hair hangs; skip all three if there is none |
| `lap.py` | the area whose strokes must not be reused on skin |
| `slabtop.py`, `props.py` | stone and props; skip if there are none |
| `hands.py` | finger outlines, wrist position |
| `rig.py`, `export.py` | bones, moves, and which parts exist |
| `cmp.py` | the box to compare and the boxes for each body part |
| `paint.py` | the whole colour plan |

These work as they are: `ras.py`, `bk.py`, `clean.py`, `fit.py`, `match.py`, `skin.py`, `low.py`, `flow.py`, `art.py`, `around.py`, `lk.py`, `views.py`, `mk.gd`. The stage and viewer expect `apology.glb` and `stone.glb`; rename them in `export.py`, `apology.gd` and `play.gd` if you like. The drawing size 1024 × 1280 is written into most scripts, so a wide creature needs those numbers changed everywhere.

### Order that worked
```bash
# helper pictures: write the jobs first (see tw/jobs1.json, jobs2.json, jobs3.json); run gen.py and sv.py from $S
venv/bin/python tools/gen.py klein tw/jobs2.json tw/cand
venv/bin/python tools/sv.py 3 art/drawing.png=tw/cand/orig3.png tw/cand/nohead-a.png=tw/cand/nohead3.png

# rough body: tw/tools/bg1.sh has the exact command and options (512 is too coarse, use 768)
$P tools/clean.py $S/t3d/ck/<shape>/mesh_clean.npz work/body0.npz
$P tools/fit.py work/body0.npz cand/nohead-a.png work/body_fit.npz fill
$P tools/match.py cand/nohead-a.png work/m_nohead.npz; $P tools/warp.py; $P tools/warp2.py
$P tools/skin.py work/body_fit.npz work/body_rm.npz .0036 .0040 2.8
$P tools/pose1.py; $P tools/pose2.py; $P tools/fitlimb.py; $P tools/low.py 17000

# the drawing on the model
$P tools/art.py; $P tools/strands.py; $P tools/slabtop.py
$P tools/bake1.py; $P tools/flow.py; $P tools/hair.py; $P tools/lap.py; $P tools/laphair.py
$P tools/props.py; $P tools/hands.py; $P tools/export.py

$S/again.sh ph     # rebuild props, hands and hair, export, take the pictures, measure
$S/col.sh e        # paint, export, take the colour pictures
# pack the pictures, once per name: body shell top bits, and body_c shell_c top_c bits_c
cd $S/gd6 && HOME=$S/gdhome /opt/homebrew/bin/godot --headless --path . --script res://mk.gd -- body
./g.sh shot=a "cam=45,5,9,0,.95,0;180,5,9,0,.95,0" cols=2 col=1   # any view
```
Run steps that don't depend on each other side by side. Run the film in parts; its start and end are in seconds, not frames.

These stages use their own Godot project in `gd6/` and their own home folder. The game itself is only ever started with `./scripts/godot.sh`.

### Lessons that cost time
- **Image makers can't draw the unseen sides.** They gave clean white or grey clay every time. Use strokes cut from the drawing.
- When mixing stroke pieces, let the strongest one win (weights to the power 14). Averaging them makes a blur.
- **Smooth only along the viewing direction.** One harmless-looking smoothing moved the outline and dropped the legs from 0.991 to 0.926.
- Pull the drawing in slightly from the outline before laying it on. Otherwise the edges smear like a barcode.
- Limbs that touch in the drawing get glued together in the rough body. Cut them apart before posing.
- Taper the forearm into the rebuilt hand, or the wrist shows a flap.
- Thick flat ribbons look like paper strips. Use ribbons only for loose, thin hairs.
- Hair lying on the back is part of the body picture. Mask it, or it gets coloured as skin.
- `again.sh` deletes the packed pictures. Pack them again with `mk.gd` before running the viewer or the film.
- The viewer's self-test must draw its own frame, because the Mac doesn't draw a window that is off screen.

### A floating or cloth creature (the Brine Mask)
Its scripts are in `creatures/brine-mask/tw/bm/`; `creatures/brine-mask/go.sh bpt` rebuilds and measures it, then `rig.py` must run again because the point count changed.

| Part | How it is made |
|---|---|
| Mask or other hard shell | cut out of the drawing piece by piece along its drawn cracks (`mask.py`), so it can really break apart in the death move |
| Ribbons, straps, tails | traced edge by edge, one flat strip each (`traced.py`, `parts.py`); every strip needs a hidden root that reaches into the body, or it floats when seen from behind |
| Beads, rods | turned shapes that carry the drawn bead, folded round to the back |
| Hood, body | the rough shape made light (`body.py`), the drawing on the front, the drawn side mirrored to the far side (`bake.py`) |
| Glowing part | its own smooth shape just behind the drawn front, carrying the drawn strokes round; the light shape crumples small round things |
| Movement | ribbons are ropes with weight: `rig.py` works them out, they lag, keep their length and lie on the floor |
| Glow and beam | a small picture says where the light sits; `creature.gd` holds the timing curves, `beam.gdshader` draws the beam with pen lines |

Extra checks this creature taught us:
- **Look at the back for accidental faces.** Two mirrored holes read as eyes. Holes are not mirrored any more.
- **Look for scraps that hang on nothing** from the side and from below. `bake.py` lists and removes them. If a scrap is in the drawing, find out what it hangs from.
- After laying the drawing on again, the packed picture must be a multiple of 8 wide and high, or the packer blurs everything (the match fell from 0.995 to 0.985).
- Measure at the model's resting pose, not in the middle of the floating move.
- Pictures at half size still match 0.994, so half size is enough for the game's normal camera.

### A mask, a face or another hard mirrored part (the Blade Warden)
The shape maker left a slit from the eye to the chin and almost no far cheek. From the front nobody could see it, because the drawing is laid on top. The user found it by turning the model.

- **Look at the face close up while turning it:** 0, 15, 30, 45, 60, 75, 90 degrees to both sides, from above, white and colour. `creatures/blade-warden/headshots.sh <name>` does it. Eight small pictures of the whole body are not enough.
- **Look at the bare shape too** (`head.py`, grey clay). A hole can hide under the ink.
- **Don't patch such a part, build it new.** `creatures/blade-warden/mask.py` traces the near edge, far edge and ridge in the drawing and works out one closed, mirrored shell that fits all three and both eyes, with the drawing's own perspective. Without the perspective the tip was 5 steps too low. It takes the old pieces out and puts a dark head inside. Run it after `settle`, then `atlas moves paint export`.
- Don't let the fit make the face too wide or too round: it needs a limit on how far the head is turned and how round the ridge may be.
- **The undrawn cheek is the drawn one mirrored**, laid on by `reink` and `recolour` in `cfg.py`. Things that lie over the drawn half (the antler) are filled in first. Shade is made of more pen lines, never of flat grey.
- **Give every strip the drawing sees the drawing's own ink** (`vis` in `cfg.py`). Strips next to an edge used to get the redrawn side and showed as hairlines. This lifted the fine match from 0.989 to 0.995 and joined the broken antler. Copy it for the next creature.
- After a new model file, import again before taking pictures, or Godot shows the old shape with the new ink.

### Where the tools came from
If the tools folder is ever lost:

| Folder | Source | Licence |
|---|---|---|
| `models/klein` | `mflux-community/flux2-klein-4b-mflux-bf16`, revision `45572819`, run with `mflux` 0.24.0 | Apache 2.0 |
| `models/seedvr2` | `numz/SeedVR2_comfyUI`, 3B fp16, revision `09ced710` | check before shipping |
| `models/trellis2` | `microsoft/TRELLIS.2-4B`, revision `af44b45f` | MIT |
| `models/trellis1` | `microsoft/TRELLIS-image-large`, only the small decoder, revision `25e0d31f` | check before shipping |
| `models/dinov3` | `timm/vit_large_patch16_dinov3.lvd1689m`, revision `30c11095` | Meta's DINOv3 licence, check before shipping |
| `t3d/trellis2mlx` | `github.com/lyonsno/trellis2mlx`, commit `449bfbc0` | see its LICENSE |

Python libraries: numpy, scipy, numba, pillow, trimesh, embreex, fast-simplification, xatlas, opencv-python-headless, scikit-image. Godot 4.6.2.

Steam asks games to say when they contain AI-made art. That applies wherever one of these image or shape programs helped.
