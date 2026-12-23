import sys; sys.path.insert(0,'tools')
from q import add
from b7 import KN2,E2
N=[('e09-wagon-mother',"a monstrous beetle whose humped shell is the torn canvas top of an old covered wagon stretched over wooden hoops, long jointed black wooden legs each ending in a broken wagon wheel, a wide dark mouth of splintered teeth under the front of the canvas."),
('e13-millstone-beast',"a headless hulking black four-legged beast with a wooden yoke; where its head should be there is only one huge round grey stone millstone wheel standing upright on its neck, crushed red grain pouring down its chest. It has no animal head and no eyes."),
('e14-the-keybed',"a low crocodile-shaped monster built from an old black harpsichord, its long jaws wide open and every tooth is an ivory or black keyboard key, broken bronze strings stretched like ribs along its lacquered wooden body, six short carved legs, a long tail of hammers."),
('e15-no-horse',"an empty crimson horse armour rearing up all by itself: a bridle, a neck plate, a saddle, leg plates and a long torn cloth hanging in the air in the shape of a horse, with wide gaps of empty black air between the pieces. There is no horse inside, nothing at all inside."),
('e22-cobblers-centipede',"a long low centipede with a laced oxblood leather body and two rows of twenty old shoes and boots for feet, every single foot is a different worn laced boot or buckled shoe, the front end rearing up as the open sole of a giant boot with nails for teeth."),
('e23-the-glover',"a bare black tree walking on its roots, dozens of old stuffed leather gloves growing at the ends of its branches like leaves, pointing and grasping in all directions, crimson stitching. The trunk is only a trunk, no body, no face."),
('e19-the-net-mender',"a huge sagging tent-like heap of black fishing net walking on many thin driftwood legs, tangled full of cork floats, bronze hooks and ivory fish skeletons, a dark hole in the front. It has no human body and no head.")]
add(8,'klein','qc-rerolls','cand/carved',[dict(id=f'{i}-{"ab"[k]}',w=1024,h=1280,seed=2300+n*7+k*50,prompt=f"{KN2}. The subject is {d} {E2}") for n,(i,d) in enumerate(N) for k in (0,1)])
