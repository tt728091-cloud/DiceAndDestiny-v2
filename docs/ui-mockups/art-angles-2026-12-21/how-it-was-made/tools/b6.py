import sys; sys.path.insert(0,'tools')
from q import add
from pathlib import Path
S=Path('.').resolve()
V=dict(back="photographed from directly behind, so only its back is visible and its face cannot be seen",left="photographed exactly from its side in full profile, facing the left edge of the picture",right="photographed exactly from its side in full profile, facing the right edge of the picture",front="photographed exactly from the front, facing the camera")
def turn(n,src,views,seed): return [dict(id=f'{n}-{v}',w=1024,h=1024,seed=seed+i,refs=[str(S/src)],prompt=f"The exact same creature as in the image, with the same body, proportions, costume, colours, engraved details and materials, now {V[v]}. The whole creature is visible from head to feet with space around it. Same lighting, same dark background.") for i,v in enumerate(views)]
add(14,'klein','facings-1','cand/facings',turn('cairn','cand/fav/k1-cairn-blood.png',('back','left','right'),4000)+turn('warden','cand/fav/k6-blade-warden.png',('back','left','right'),4010)+turn('apology','art/01-hollow-dark-1-new.png',('back','front','right'),4020))
K="Photograph of beautifully hand-carved dark fantasy tabletop game pieces, fine incised scrimshaw engraving, soot black, umber, dried crimson and tarnished verdigris bronze with aged bone accents, on worn black leather, low warm side light, near-black background, shallow focus. "
T=[('kit-dice',"A scattered handful of large old six-sided dice, half of them carved from aged bone with crimson pips, half from black horn with bone pips, one die much larger than the rest with a tiny engraved skull instead of the one."),
('kit-tokens',"Nine round engraved bronze status tokens laid in three rows of three, each with one simple bold carved symbol: a drop of blood, a flame, a shield, a snake, an eye, a broken bone, a thorn, a moon, a hand."),
('kit-cards',"Five tall playing cards fanned out on the leather, thick black lacquered cards with carved tarnished bronze borders, each showing a different painted dark fantasy scene: a jagged blade, a horned skull mask, a burning hand, a raven, a cracked shield. No writing."),
('kit-relics',"Six small strange relics in a row: a bone whistle, a jar with a pickled black moth, a bronze thimble crown, a crimson cord with knots, a cracked glass eye, a key made from a finger bone."),
('kit-board-corner',"Close view of the corner of a carved wooden game board with square dark slate tiles, bronze edging, a bone die resting on it and a small hooded hero figure standing on one tile."),
('kit-hexmap',"A dark fantasy hexagonal tile world map seen from above at an angle, each large hexagon a separate carved miniature landscape: black forest, bog, bone hills, ruined chapel, grey village, thorn orchard, ash plain, dark lake. One tiny hooded hero figure stands on a tile. No writing."),
('kit-hexmap-fog',"A dark fantasy hexagonal tile world map seen from above, a few revealed carved landscape hexagons in the middle surrounded by many face-down blank black lacquer hexagon tiles disappearing into fog. No writing."),
('kit-boss-box',"An opened black lacquered wooden game box lined with oxblood velvet, a huge horned monster figure lying in its shaped compartment beside dice, tokens and folded board.")]
add(15,'klein','kit','cand/kit',[dict(id=i,w=1536 if n in(2,5,6) else 1280,h=960,seed=4100+n,prompt=K+d) for n,(i,d) in enumerate(T)])
