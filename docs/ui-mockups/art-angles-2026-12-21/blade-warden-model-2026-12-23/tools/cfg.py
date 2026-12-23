NAME='The Blade Warden'
DRAW='/Users/daddymere/games/Dice-and-Destiny-v2/docs/ui-mockups/art-angles-2026-12-21/blade-warden-drawing-2026-12-23/01-blade-warden.png'
MASK='/Users/daddymere/games/drawing-to-3d-tools/drawing/blade-warden/M.npy'
COL='/Users/daddymere/games/drawing-to-3d-tools/drawing/blade-warden/source.png'
COLAT=3.0
TILT=8; GROUND=1920
SHAPE='bw-col'
import numpy as np
TRIS=34000
SAY={'all':'It shows a tall thin armoured knight seen from behind: bare branching antlers on a smooth bone helmet, thorny bone armour plates, a long torn cloak hanging in ragged strips from the shoulders to the ankles, plated legs, a huge notched greatsword held low in one hand.','left':'It shows a tall thin armoured knight seen from the side: bare branching antlers on a smooth pointed bone mask, thorny bone armour plates with curved spikes on shoulder and forearm, a long torn cloak in ragged strips, plated legs with pointed shoes.','right':'It shows a tall thin armoured knight seen from the side: bare branching antlers on a smooth pointed bone mask, thorny bone armour plates, a long torn cloak in ragged strips, plated legs with pointed shoes, a huge notched greatsword held low.','top':'It shows a tall thin armoured knight seen from above and behind: bare branching antlers on a smooth bone helmet, thorny bone shoulder plates, a long torn cloak hanging in ragged strips, a huge notched greatsword held low.'}
PINS=[(870,250,900,262),(790,205,800,232),(745,180,772,220),(664,107,690,90),(738,85,747,132),(885,215,885,195),(827,165,825,135),(832,112,826,55),(840,312,905,322),(775,300,880,318),(700,205,852,277),(735,298,840,301),
 (1080,320,1098,310),(1120,270,1105,265),(1110,220,1105,215),(1100,160,1085,150),(1095,110,1045,105),(1060,85,1005,72),(1022,66,973,51),(1130,160,1093,165),(1122,90,1078,110),(1119,40,1049,72),(1158,185,1106,200),(1171,135,1118,175),
 (1045,252,1034,253),(1070,350,1082,345),(1048,442,1030,462),(995,322,988,312),
 (777,592,808,565),(902,582,905,550),(840,664,850,608),(607,418,646,408),(658,500,676,480),(545,532,597,550),(590,578,622,570),
 (630,662,610,682),(555,780,545,770),(500,900,508,862),(500,980,520,942),(560,1035,570,985),(640,1062,632,990),(414,772,417,782),(440,870,455,865),(500,842,505,875),(472,1062,487,993),(530,1105,540,1055),(610,1095,610,1040),(640,870,625,870),(665,1150,655,1130),(700,1270,727,1225),
 (682,1312,673,1289),(740,1448,765,1400),(705,1600,715,1600),(662,1972,649,2000),(628,1870,632,1850),(1168,1345,1164,1277),(1002,1300,1012,1336),(1080,1362,1108,1430),(1130,1590,1115,1650),(1045,1722,1050,1788),(1310,1759,1316,1824),
 (1240,1612,1234,1682),(955,1745,998,1800),(922,1730,890,1790),(817,1640,772,1748),(1360,1115,1351,1132),(1860,1838,1864,1833),(1520,1370,1520,1368),(1640,1700,1640,1700),(234,1887,206,1924),(219,1776,190,1812),(228,1638,200,1665),(278,1434,264,1432),(330,1850,350,1850),(1158,716,1130,783),(1188,742,1186,836)]
PINWARP=20.
ITS=[(16,30.),(14,10.),(10,4.),(8,1.5),(6,1.),(5,1.)]
def recolour(col,pos,uv,own,c):
    """the cloak keeps the deep, dried red of the picture: laid under bright pen lines the same red came out half as bright again"""
    import cv2
    h=cv2.cvtColor(np.clip(col,0,255).astype(np.uint8)[None],cv2.COLOR_RGB2HSV)[0].astype(np.float32); d=np.minimum(h[:,0],180-h[:,0]); k=(np.clip((13-d)/5,0,1)*np.clip((h[:,1]-70)/40,0,1))[:,None]; print('red cloth %.3f of the dots'%(k>.5).mean()); return col*(1-k)+col*np.array([.62,.60,.60])*k
