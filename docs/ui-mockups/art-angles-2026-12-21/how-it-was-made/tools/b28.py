import sys; sys.path.insert(0,'tools')
from q import add
from pathlib import Path
S=Path('.').resolve(); r=lambda p: str(S/p)
B="Breathtaking cinematic photograph of a handmade dark fantasy tabletop world. Painted things are exquisitely carved and engraved miniatures in soot black, oily umber, dried crimson and tarnished verdigris bronze. Colourless things are chalk white carved bone with black cracks and charcoal shadows. Deep black background, one dim warm light from the left. "
E=" The colourless pieces are carved game figures: cloaked travellers, armoured knights, hooded women, beasts, towers. No skulls, no loose bones, no skeletons, no lanterns."
X=[
('ka1-above-and-below',1024,1536,[],"A tall poster seen exactly from the side, like a cross-section. In the upper half, a thick carved black wooden game board floats edge-on, and on top of it three tiny painted heroes in crimson and bronze face one large horned painted monster under a dim crimson sky. In the lower half, underneath the board, there is nothing but blackness, and out of it rise colossal chalk white giants wrapped in torn white cloth and long white hair, hundreds of times larger, reaching slowly up toward the underside of the board with pale cracked hands."),
('ka2-above-and-below',1024,1536,[],"A tall poster. At the very top, small, a carved black wooden game board seen from slightly below with tiny crimson painted heroes standing near its broken edge. One painted hero has fallen and drifts down into the dark, its crimson paint coming off in flakes and turning chalk white. Far below, filling the whole bottom of the picture, a crowd of thousands of chalk white carved game figures stands in the blackness, all looking up."),
('ka3-the-crowd',1536,1024,['cand/carved/p1-wanderer.png'],"One single painted hero, the hooded crimson traveller from the reference picture with spear and leather wraps, stands alone and small in the middle of an endless silent crowd of chalk white unpainted carved figures twice as tall, all turned toward the hero. The crimson hood is the only colour in the whole picture."),
('ka4-the-pinch',1024,1536,['cand/carved/p1-wanderer.png'],"A tall poster. A colossal chalk white cracked hand comes down from the black above and lifts the hooded crimson hero from the reference picture off a carved black game board by the hood, between two fingers. Crimson paint flakes off the hero's boots and cloak and drifts away, showing chalk white underneath. Five crimson dice lie on the board below."),
('ka5-the-table',1536,1024,[],"A very wide view of a colossal dark table in a black room. On the table, one small carved game board with tiny painted heroes and one large painted beast glows in a pool of warm light. Around the table, only half visible in the darkness, sit gigantic chalk white figures draped in white cloth, their faces hidden by hanging white hair, leaning in to watch, one pale finger resting on the edge of the board."),
('ka6-paint-and-dark',1024,1536,['cand/fav/k1-cairn-blood.png'],"A tall poster. The horned beast warrior from the reference picture stands facing us. Its upper half is richly painted in soot black, dried crimson and bronze; its lower half has lost all its paint and is cracked chalk white, and the paint falls from it in flakes like ash into the blackness below."),
]
J=[]
for n,(i,w,h,rf,p) in enumerate(X):
    for v in 'ab': J.append(dict(id=i+v,w=w,h=h,seed=1500+n*7+ord(v),refs=[r(q) for q in rf],prompt=B+p+E))
add(8,'klein','qa-ib-keyart','cand/key',J)
