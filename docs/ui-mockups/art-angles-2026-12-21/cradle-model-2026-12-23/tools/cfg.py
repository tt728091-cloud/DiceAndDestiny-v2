NAME='The Cradle'
DRAW='/Users/daddymere/games/Dice-and-Destiny-v2/docs/ui-mockups/art-angles-2026-12-21/cradle-drawing-2026-12-23/01-the-cradle.png'
MASK='/Users/daddymere/games/drawing-to-3d-tools/drawing/cradle/M.npy'
COL='/Users/daddymere/games/drawing-to-3d-tools/drawing/cradle/colour.png'
COLAT=3.0
GROUND=1850
SHAPE='cr-box'
import numpy as np
TRIS=30000
SAY={'all':'It shows an old wooden cradle walking on long thin jointed wooden insect legs, seen from behind: a deep box of cracked planks with corner posts, pale cloth wrapped over the rim, thin legs ending in claws.','left':'It shows an old wooden cradle walking on long thin jointed wooden insect legs, seen from the side: a deep box of cracked planks with corner posts, pale cloth wrapped over the rim, thin legs ending in claws.','right':'It shows an old wooden cradle walking on long thin jointed wooden insect legs, seen from the side: a deep box of cracked planks with corner posts, pale cloth wrapped over the rim, thin legs ending in claws.','top':'It shows an old wooden cradle on long thin jointed wooden insect legs, seen from above: the open box filled with pale wrapped cloth in folds, thin legs reaching out on all sides.'}

FITMASK=[(170,300),(270,270),(340,335),(420,325),(560,395),(700,415),(820,375),(1000,335),(1200,270),(1330,295),(1500,205),(1580,175),(1680,235),(1790,190),(1800,140),(1860,140),(1925,190),(1612,815),(1540,925),(1420,1058),(1130,1187),(1125,1220),(1050,1222),(960,1192),(640,1067),(590,1052),(520,987),(262,522)]
TILT=15; GROUND=1720
# the limbs, each from its own drawn outline: polygon round it, and how deep it lies along the way
_o=dict(over=1,maxr=40.)
SHELLS=dict(
 E=([(800,1128),(885,1128),(880,1200),(800,1540),(782,1595),(720,1612),(630,1640),(625,1625),(740,1520),(795,1200)],dict(_o,zpins=[(845,1135,('s',-.40)),(765,1530,None),(748,1572,('f',.05)),(645,1628,('f',.02))])),
 F=([[(1225,1140),(1330,1130),(1400,1250),(1410,1420),(1385,1405)],[(1470,1490),(1500,1480),(1550,1600),(1510,1600)]],dict(_o,zpins=[(1270,1150,('s',-.40)),(1385,1380,None),(1495,1530,('f',.09)),(1535,1590,('f',.02))])),
 C2=([(1435,1000),(1500,960),(1650,1150),(1665,1210),(1640,1210)],dict(_o,zpins=[(1465,1000,('s',-.12)),(1650,1180,-.30)])),
 A=([(560,905),(620,890),(690,900),(712,960),(708,1015),(690,1005),(640,960),(610,975),(600,1030),(440,1215),(425,1245),(400,1300),(245,1680),(230,1730),(180,1800),(140,1800),(70,1800),(60,1775),(190,1690),(330,1180),(400,1130),(530,960)],dict(_o,zpins=[(700,990,('s',.03)),(640,915,('s',.06)),(565,950,('s',.09)),(395,1180,None),(215,1690,('f',.08)),(85,1783,('f',.02))])),
 B=([(1050,1080),(1165,1005),(1155,960),(1190,930),(1240,945),(1290,1040),(1400,1200),(1415,1330),(1545,1730),(1610,1880),(1590,1885),(1490,1745),(1395,1420),(1330,1260),(1215,1040),(1190,1045),(1090,1125),(1055,1125)],dict(_o,zpins=[(1070,1095,('s',.03)),(1150,1030,('s',.06)),(1205,965,('s',.10)),(1375,1220,None),(1525,1745,('f',.09)),(1598,1873,('f',.02))])),
 C=([(1305,955),(1430,870),(1450,835),(1500,830),(1540,900),(1700,1130),(1712,1215),(1840,1590),(1870,1640),(1975,1715),(1960,1725),(1830,1680),(1800,1600),(1655,1215),(1625,1140),(1470,915),(1310,1015)],dict(_o,zpins=[(1315,990,('s',.03)),(1420,905,('s',.06)),(1475,870,('s',.09)),(1668,1160,None),(1818,1610,('f',.08)),(1960,1712,('f',.02))])),
 D=([(405,835),(440,825),(470,890),(435,905),(360,990),(362,1040),(325,1110),(300,1105),(290,1108),(230,1110),(235,1080),(320,930)],dict(_o,zpins=[(455,870,('s',-.05)),(330,960,None),(245,1095,.02)])),
 G=([(1600,815),(1680,825),(1770,925),(1772,1010),(1740,1000),(1730,1055),(1705,1040),(1715,955),(1680,890),(1575,885)],dict(_o,zpins=[(1580,850,('s',-.05)),(1660,850,None),(1755,960,-.14)])),
 S=([(1770,455),(1812,455),(1812,930),(1840,970),(1840,1060),(1770,1030),(1765,960),(1775,900)],dict(over=1,maxr=9.,zpins=[(1788,470,('s',.0)),(1790,900,.03),(1795,1010,.0)])))

# the hidden tops of the two back legs, up into the underside of the box
TUBES=dict(E0=dict(p=[(846,1175,-.19),(850,1040,-.15),(853,900,-.11)],r=(33,26)),F0=dict(p=[(1235,930,-.08),(1290,1130,-.13),(1408,1370,-.23),(1505,1525,-.34)],r=(30,17)))

CARRY=dict(A=['Ac','Af','At','Ae'],B=['Bc','Bf','Bt','Be'],C=['Cc','Cf','Ct','Ce'],C2=dict(a='box',b='Ct',p=[(1465,1000),(1645,1180)]),E=['Ef','Et','Ee'],E0=['Ef','Et'],F=['Ff','Ft','Fe'],F0=['Ff','Ft','Fe'],D=['Df','Dt','De'],G=['Gf','Gt','Ge'],S=['s2'])
ATTACKCAM=dict(dist=11.2,yaw=-10,x=0.,y=1.02); ATTACKSIDE=dict(dist=10.6,yaw=-64,x=0.,y=.95); DEATHCAM=dict(dist=10.2,yaw=-8,x=0.,y=.62); WALKYAW=(-6,-18)

# the strip of cloth tied to the left post, lying over the hidden back rail
SHELLS['W']=([(338,352),(345,335),(430,325),(470,345),(540,400),(590,398),(700,420),(690,450),(560,455),(470,400),(420,365),(360,372)],dict(maxr=16.,zpins=[(350,350,('s',.0)),(430,350,('s',-.02)),(620,412,('s',.0))]))
MINBIT=150
SHELLGROW=9; BITSABOVE=1190

def recolour(col,pos,uv,own,c):
    """the sides nobody painted: wood gets the colours of the painted wood, cloth those of the painted cloth, limbs those of the painted limbs"""
    from scipy.spatial import cKDTree
    w=np.load('work/wood.npz'); dw=cKDTree(w['wood']).query(pos,workers=12)[0]; dc=cKDTree(w['cloth']).query(pos,workers=12)[0]; wood=(dw<.03)&(dw<dc+.004); out=col.copy(); seen=own>=.35; qs=np.linspace(0,1,33)
    cloth=~wood&(dc<.03)
    for s in (wood,cloth,~wood&~cloth):
        o,n=s&seen&(own<.999),s&~seen
        if o.sum()<5000: o=s&seen
        if o.sum()<500 or n.sum()<50: print('  left alone',int(o.sum()),int(n.sum())); continue
        L=col.mean(1); eb=np.quantile(L[o],qs); bi=np.clip(np.searchsorted(eb,L[o])-1,0,31); tab=np.stack([np.median(col[o][bi==i],0) if (bi==i).any() else col[o].mean(0) for i in range(32)]); rk=np.interp(L[n],np.quantile(L[n],qs)+np.arange(33)*1e-3,qs)*32-.5; new=np.stack([np.interp(rk,np.arange(32),tab[:,k]) for k in range(3)],1); m=new.mean(1,keepdims=True); new=new*.75+m*.25; e=np.clip(own[n]/.35,0,1)[:,None]; out[n]=new*(1-e)+col[n]*e; print('  unseen',int(n.sum()),'from painted',int(o.sum()),tab.mean(0).round())
    return out

INSIDE=1  # the inside of the box shows when it tips
