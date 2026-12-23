NAME='The Drowned Oracle'
DRAW='/Users/daddymere/games/Dice-and-Destiny-v2/docs/ui-mockups/art-angles-2026-12-21/drowned-oracle-drawings-2026-12-22/01-old-drowned-oracle.png'
COL='/Users/daddymere/games/Dice-and-Destiny-v2/dice-and-destiny-client/assets/battle/fighters/drowned_oracle.png'
COLAT=3.0
GROUND=1800
SHAPE='od-col'
MASK='colour'
import numpy as np
TRIS=30000
SAY={'all':'It shows a drifting drowned figure seen from behind: a tall pointed bone helmet with side horns, a long torn wet cloth veil like old leather, and many long smooth tapering tentacles streaming out below it.','left':'It shows a drifting drowned figure seen from the side: a tall pointed bone helmet with side horns, a long torn wet cloth veil, thin bone arms holding a wide bowl in front, many long smooth tapering tentacles streaming out behind, small old metal charms hanging on chains.','right':'It shows a drifting drowned figure seen from the side: a tall pointed bone helmet with side horns, a long torn wet cloth veil, thin bone arms holding a wide bowl in front, many long smooth tapering tentacles streaming out behind, small old metal charms hanging on chains.','top':'It shows a drifting drowned figure seen from above and behind: a pointed bone helmet, a wide torn wet cloth veil, long smooth tapering tentacles streaming out behind.'}
def cut(V,uv):
    """the shape maker's charms do not sit where the drawn ones hang: they are made afresh from the drawing"""
    c=np.load('work/warp.npz')['col']; return ((uv[:,1]>1040)&(c[:,2]<c[:,0]*.62)&(c[:,0]>.12))|((uv[:,1]>1300)&(V[:,2]>.55))
_c=dict(c1=([(386,1025),(378,1025),(358,1140),(356,1230),(322,1270),(322,1335),(352,1352),(320,1380),(350,1425),(348,1450),(366,1494),(386,1450),(384,1425),(408,1380),(380,1352),(410,1335),(410,1270),(382,1230),(382,1140),(390,1040)],.30),
 c2=([(512,1145),(532,1145),(532,1385),(572,1430),(572,1475),(532,1505),(534,1590),(516,1692),(496,1590),(498,1505),(460,1475),(460,1430),(504,1385)],.33),
 c3=([(748,1190),(766,1190),(770,1440),(784,1465),(796,1540),(768,1590),(755,1545),(744,1572),(722,1540),(736,1465),(742,1440)],.36),
 c4=([(830,935),(850,935),(854,1135),(894,1170),(894,1240),(870,1262),(870,1370),(828,1370),(828,1262),(792,1240),(792,1170),(826,1135)],.52),
 c5=([(916,1030),(936,1030),(942,1345),(978,1380),(978,1420),(946,1450),(942,1500),(948,1580),(923,1650),(900,1580),(908,1500),(902,1450),(870,1420),(870,1380),(906,1345)],.52),
 c6=([(1404,1415),(1428,1415),(1432,1505),(1450,1535),(1450,1615),(1420,1647),(1388,1615),(1388,1535),(1402,1505)],-.04),
 c7=([(1496,1180),(1524,1180),(1528,1300),(1564,1325),(1564,1430),(1542,1442),(1526,1502),(1510,1442),(1474,1430),(1474,1325),(1498,1300)],-.01))
SHELLS={k:(p,dict(over=1,zpins=[(sum(q[0] for q in p)/len(p),y,z) for y in range(min(q[1] for q in p)+4,max(q[1] for q in p),25)],maxr=52.,rim_=4.5)) for k,(p,z) in _c.items()}
def glow(pos,uv,own,col,g,sh,pt):
    """the orb in the chest and the drowned light in the bowl"""
    r=np.hypot((uv[:,0]-740)/82,(uv[:,1]-690)/84); orb=np.clip((1.12-r)/.35,0,1)*(pos[:,2]>.05); gr=np.clip((col[:,1]-np.maximum(col[:,0],col[:,2])-4)/22,0,1)*(uv[:,1]>560); return np.clip(np.maximum(orb,gr*.9),0,1)*np.clip(own/.25,0,1)

SHEETSIDE=dict(z=1.0,dist=10.5)  # picture sheets only: room for the water
