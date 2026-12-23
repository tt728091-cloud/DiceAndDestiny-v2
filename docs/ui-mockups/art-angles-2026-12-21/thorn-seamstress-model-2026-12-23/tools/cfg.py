NAME='The Thorn Seamstress'
DRAW='/Users/daddymere/games/Dice-and-Destiny-v2/docs/ui-mockups/art-angles-2026-12-21/thorn-seamstress-drawing-2026-12-22/01-thorn-seamstress.png'
MASK='/Users/daddymere/games/drawing-to-3d-tools/drawing/thorn-seamstress/M.npy'
COL='/Users/daddymere/games/Dice-and-Destiny-v2/dice-and-destiny-client/assets/battle/fighters/thorn_seamstress.png'
COLAT=3.0
GROUND=1772
SHAPE='ts-col'
import numpy as np
TRIS=31000
TUBES=dict(
 t1=dict(p=[(686,325,.196),(691,340,.20),(700,420,.21),(712,520,.22),(727,620,.23),(745,720,.24),(765,820,.25),(790,920,.25),(830,1000,.24),(880,1060,.22),(930,1078,.19),(968,1058,.165)],r=3.2,clear=1,snap=30),
 t2=dict(p=[(685,325,.196),(680,420,.18),(672,520,.16),(662,620,.14),(652,690,.125),(640,735,.11),(628,762,.105)],r=3.2,clear=1),
 t3=dict(p=[(546,505,.20),(548,580,.20),(557,680,.20),(572,780,.20),(592,870,.20),(620,960,.20),(650,1040,.19),(690,1110,.17),(730,1170,.15),(745,1190,.145)],r=3.2,clear=1),
 t4=dict(p=[(395,893,.25),(440,940,.28),(500,980,.31),(600,1010,.34),(700,1020,.36),(800,1012,.35),(900,985,.30),(1000,950,.22),(1105,921,.12)],r=3.2,clear=1),
 t5=dict(p=[(448,812,.13),(480,900,.17),(530,980,.21),(590,1050,.25),(660,1110,.28),(730,1140,.29),(790,1143,.28),(850,1115,.25),(900,1060,.21),(945,990,.17)],r=3.2,clear=1),
 t6=dict(p=[(1557,848,.43),(1530,910,.44),(1480,970,.44),(1420,1010,.42),(1350,1025,.38),(1270,1010,.32),(1200,970,.24),(1140,915,.14),(1108,888,.11)],r=3.2,clear=1))
def shape(V,uv,unproj):
    """the shape maker hung the blade far in front of its own handle: bring it back onto the ring"""
    V=V.copy(); m=(uv[:,0]>1596)&(uv[:,1]>1100)&(V[:,2]>-.06); z=V[m,2]; V[m]=unproj(uv[m],np.where(z>.47,z-.477,-.06+(z+.06)*.1))
    m=(uv[:,0]>1488)&(uv[:,0]<1582)&(uv[:,1]>950)&(uv[:,1]<1090)&(V[:,2]>.24)&(V[:,2]<.40); V[m]=unproj(uv[m],V[m,2]+.115); return V  # the tassel hangs under its own thread
SAY={'all':'It shows a tall ragged figure seen from behind: long torn strips of pale cloth layered like feathers down the whole back, thorny dead branches growing out of the shoulders and trailing on the ground, thin bone arms, thread spools, a hooked scythe blade.','left':'It shows a tall ragged figure seen from the side: a smooth faceless egg-shaped mask, layered torn strips of pale cloth, thorny dead branches growing out of the back and trailing on the ground, thin bone arms with thread spools, metal spike legs.','right':'It shows a tall ragged figure seen from the side: a smooth faceless egg-shaped mask, layered torn strips of pale cloth, thorny dead branches growing out of the back and trailing on the ground, a thin bone arm with a thread spool and a hooked scythe, metal spike legs.'}
def cut(V,uv):
    """the shape maker made a second blade behind the first: the drawing has one"""
    return (uv[:,0]>1652)&(uv[:,1]>1150)&(uv[:,1]<1520)&(V[:,2]<-.075)
