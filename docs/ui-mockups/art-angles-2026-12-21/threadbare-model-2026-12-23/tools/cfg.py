NAME='The Threadbare'
DRAW='/Users/daddymere/games/Dice-and-Destiny-v2/docs/ui-mockups/art-angles-2026-12-21/threadbare-drawing-2026-12-22/01-the-threadbare.png'
MASK='/Users/daddymere/games/drawing-to-3d-tools/drawing/threadbare/M.npy'
GROUND=1955
SHAPE='tb-col'
TIGHT=26
COL=None
YAWS=range(-75,80,15)
TRIS=30000
CARVEMIN=7; BACKSOFT=4.
SAY={'all':'It shows a starved creature seen from behind and from the side, sitting on the ground, wearing crudely sewn patches of short deer fur over its hunched back, bare sinew and bone between them, rough stitches where the hides meet, big deer ears, bird-like clawed feet.','left':'It shows a starved creature seen from its side, sitting on the ground: a deer mask with a big ear and a hanging jaw, a bony stitched arm, a hunched back covered with crudely sewn patches of short deer fur, a bent bony leg, a bird-like clawed foot.','right':'It shows a starved creature seen from its side, sitting on the ground: a deer mask with a big ear and a hanging jaw, a bony stitched arm raised in front, a hunched back covered with crudely sewn patches of short deer fur, a knee, bird-like clawed feet.','top':'It shows a starved creature seen from above and behind, sitting on the ground: the back of a deer head with two big ears, a hunched back covered with crudely sewn patches of short deer fur, a bony arm.'}
import numpy as np
TUBES={'thread':dict(p=[(1070,924,.512),(1395,632,.335)],r=3.6),'drop':dict(p=[(1108,972,.43),(1108,1040,.43),(1112,1150,.42),(1113,1260,.41),(1120,1330,.39),(1131,1410,.36),(1136,1500,.31),(1128,1600,.23),(1122,1660,.13)],r=3.4)}
def cut(V,uv):
    """the broken bits of thread the shape maker left: the thread is drawn on afresh"""
    a=np.array([1085.,908]); b=np.array([1395.,632]); d=b-a; t=((uv-a)@d)/(d@d); e=np.linalg.norm(uv-a-t[:,None]*d,axis=1); return (e<14)&(t>.06)&(t<.985)&(V[:,2]>.18+0*t)
