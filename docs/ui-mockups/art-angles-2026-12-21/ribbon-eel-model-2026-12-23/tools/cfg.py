NAME='The Ribbon Eel'
DRAW='/Users/daddymere/games/Dice-and-Destiny-v2/docs/ui-mockups/art-angles-2026-12-21/ribbon-eel-drawing-2026-12-23/01-ribbon-eel.png'
MASK='/Users/daddymere/games/drawing-to-3d-tools/drawing/ribbon-eel/M.npy'
COL='/Users/daddymere/.t3/userdata/attachments/fb32e51e-5c83-42b0-a36c-72ccd5bb594d-5416aced-7b05-422f-b31a-25d362f6c2ad.png'
COLAT=3.0
GROUND=2190
SHAPE='re-col'
import numpy as np
TRIS=31000
SAY={'all':'It shows a long floating eel seen from behind: a cracked pale skull, a dark wet leathery body with folds, a spine with small metal rings along its back, thin torn fins and three long wet cloth ribbons for a tail.','left':'It shows a long floating eel coming toward the viewer: a narrow cracked pale skull with open jaws and thin teeth, frilled gills, thin jointed whiskers, a dark wet leathery body and long wet cloth ribbons behind it.','right':'It shows a long floating eel swimming away, seen from behind: a dark wet leathery body bent in a curve, torn fins, three long wet cloth ribbons.','top':'It shows a long floating eel seen from above: a cracked pale skull, a dark wet leathery back with a spine and small metal rings along it, thin torn fins, long wet cloth ribbons.'}
def glow(pos,uv,own,col,g,sh,pt):
    """a dull light far down in the eye"""
    r=np.hypot((uv[:,0]-544)/34,(uv[:,1]-405)/36); return np.clip((1.05-r)/.3,0,1)*np.clip(own/.25,0,1)
WALKYAW=(8,-4)
_S=[(360,470),(400,400),(500,320),(620,235),(740,215),(770,270),(785,350),(740,405),(665,425),(640,462),(560,450),(480,440),(420,480)]; _J=[(400,640),(430,580),(520,520),(600,470),(690,410),(700,440),(600,540),(500,600),(410,690)]
MATCH=[dict(src=_S,to=[(300,540),(340,430),(400,390),(500,310),(620,225),(740,205),(780,270),(795,350),(745,415),(670,450),(600,500),(480,520),(380,560)],skip=(100,215,.10)),dict(src=_J,to=[(370,650),(400,600),(500,530),(600,480),(690,420),(710,450),(610,550),(500,615),(400,710)],skip=(100,215,.10))]
PULLIN=45
MINBIT=110

SEAM=1 # one skin all over: let the light run on smoothly from the drawn front onto the redrawn sides (off for creatures of many materials: it greys them)
EDGE=.95; EDGEQ=1.; SHEETCAM=dict(x=-.28)  # it lunges to its left: aim the picture sheets there
