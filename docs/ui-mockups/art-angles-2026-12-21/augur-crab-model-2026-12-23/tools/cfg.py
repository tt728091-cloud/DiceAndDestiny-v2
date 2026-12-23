NAME='The Augur Crab'
DRAW='/Users/daddymere/games/Dice-and-Destiny-v2/docs/ui-mockups/art-angles-2026-12-21/augur-crab-drawing-2026-12-23/01-augur-crab.png'
import os
if not os.path.exists(DRAW): DRAW='/Users/daddymere/games/drawing-to-3d-tools/drawing/augur-crab/grey.png'   # until the ink is done
MASK='/Users/daddymere/games/drawing-to-3d-tools/drawing/augur-crab/M.npy'
COL='/Users/daddymere/games/drawing-to-3d-tools/drawing/augur-crab/source.png'
COLAT=3.0
TILT=16.5; GROUND=1672
SHAPE='ac-col'
import numpy as np
TRIS=36000
SAY={'all':'It shows a squat old crab seen from behind, carrying a huge cracked stone bowl on its back: the outside of the bowl with riveted metal plates on its rim, wrapped rope, torn dark cloth and ragged seaweed hanging down, armoured crab legs ending in long curved dark claws. No face.','top':'It shows a huge old cracked stone bowl seen from above, filled with dark still water with faint rings, riveted metal plates on its rim, torn dark cloth tied round it, armoured crab legs with long curved dark claws sticking out below it. No face.'}
def glow(pos,uv,own,col,g,sh,pt):
    """the living pearl"""
    r=np.hypot((uv[:,0]-791)/74,(uv[:,1]-1084)/86); return np.clip((1.05-r)/.25,0,1)*np.clip(own/.25,0,1)
WA={}; import cv2
WP=[(150,480),(350,418),(660,388),(930,358),(1090,335),(1375,355),(1330,400),(1180,470),(1080,500),(850,520),(560,535),(330,535),(270,508)]   # pure water in the drawing: no stones, no brass
def reink(g,pos,nr,uv,own):
    """the half of the water that the bowl's rim hides in the drawing: the drawn half once more, turned half round, so it stays the same dark still water with rings"""
    from scipy.spatial import cKDTree
    x,y,z=pos.T; d=np.hypot((x-.078)/.50,(z+.31)/.55)<1.0; w=d&(y>.975)&(y<1.075)&(np.abs(nr[:,1])>.45); m_=np.zeros((2048,2048),np.uint8); cv2.fillPoly(m_,[(np.array(WP)/2+[700,420]).astype(np.int32)],1); s=np.where(w&(own>.35)&(np.abs(nr[:,1])>.8)&(m_[uv[:,1].astype(int).clip(0,2047),uv[:,0].astype(int).clip(0,2047)]>0))[0]; t=np.where(w&(own<.35))[0]
    T=cKDTree(pos[s][:,[0,2]]); q0=np.stack([x[t],z[t]],1); j=np.full(len(t),-1); best=np.full(len(t),9.)
    for r_,dx,dz in [(-1,.156,-.68),(1,-.10,-.24),(1,.14,-.26),(-1,.0,-.55),(-1,.32,-.60),(1,-.28,-.05),(1,.28,-.05),(1,0.,-.36),(1,-.25,-.30),(1,.25,-.30),(-1,.05,-.40),(-1,.25,-.42),(1,.1,.1),(-1,.1,-.85)]:   # half a turn or a shift: the first one that lands on drawn water counts
        dd,i=T.query(q0*r_+[dx,dz],workers=12); u=(best>.005)&(dd<best); j[u]=i[u]; best[u]=dd[u]
    k=1-np.clip(own[t]/.35,0,1); WA.update(t=t,s=s[j],k=k); print('water filled',len(t),'dots, not on drawn water %.4f'%(best>.012).mean())
    g=g.copy(); n_=g[s[j]]; n_=np.where(n_>90,90+(n_-90)*.5,n_); g[t]=g[t]*(1-k)+n_*k; return g
def recolour(col,pos,uv,own,c):
    t,s,k=WA['t'],WA['s'],WA['k'][:,None]; col=col.copy(); col[t]=col[t]*(1-k)+col[s]*k; return col
