NAME='The Alembic Slug'
DRAW='/Users/daddymere/games/Dice-and-Destiny-v2/docs/ui-mockups/art-angles-2026-12-21/alembic-slug-drawing-2026-12-23/01-alembic-slug.png'
import os
if not os.path.exists(DRAW): DRAW='/Users/daddymere/games/drawing-to-3d-tools/drawing/alembic-slug/grey.png'   # until the ink is done
MASK='/Users/daddymere/games/drawing-to-3d-tools/drawing/alembic-slug/M.npy'
COL='/Users/daddymere/games/drawing-to-3d-tools/drawing/alembic-slug/source.png'
COLAT=3.0
TILT=0; GROUND=1680
SHAPE='as-col'
import numpy as np
TRIS=36000
SAY={'all':'It shows a giant wet slug seen from behind, with three round dark glass flasks of different sizes in worn metal bands standing in a row on its back, the biggest with a long bent glass neck: dark glossy folded skin with small bumps and running slime, a pale wavy fleshy skirt along the ground, a tapering tail with a ridge of small metal spikes. No eyes.','top':'It shows a giant wet slug seen from above, with three round dark glass flasks of different sizes in worn metal bands standing in a row on its back: dark glossy folded skin with small bumps, a pale wavy fleshy skirt all round it, a tapering tail with small metal spikes. No eyes.'}
def glow(pos,uv,own,col,g,sh,pt):
    """what burns in the glass: only the green liquid, its veins and the slime that has run out"""
    import cv2
    h=cv2.cvtColor((np.clip(col,0,255)[None]/255).astype(np.float32),cv2.COLOR_RGB2HSV)[0]; k=np.clip((h[:,0]-58)/8,0,1)*np.clip((135-h[:,0])/20,0,1)*np.clip((h[:,1]-.22)/.2,0,1)*np.clip((h[:,2]-.12)/.30,0,1); print('acid %.3f of the drawn dots'%(k[own>.35]>.5).mean()); return k*np.clip(own/.25,0,1)
LIFT=.068   # the wavy edge of its foot hangs a little below the floor line
def reink(g,pos,nr,uv,own):
    """the wet black skin on the side nobody drew: as dark as the drawn skin, with only the wet lights left. Told by its dark colour in the rough shape, so copper, glass, feelers and the pale edge keep their light"""
    import cv2
    y,x,ah,aw=SHEET; c=ROUGH; v=c.max(1); s=(v-c.min(1))/(v+1e-3); k=np.clip((.46-v)/.14,0,1)*np.clip((.62-s)/.2,0,1)*np.clip((.95-pos[:,1])/.12,0,1)
    o=np.zeros((ah,aw),np.float32); w=o.copy(); o[y,x]=k; w[y,x]=1; B=lambda q:cv2.GaussianBlur(q,(0,0),9); k=(B(o)/(B(w)+1e-6))[y,x]; k=np.clip((k-.25)/.4,0,1)*(1-np.clip(own/.35,0,1))
    t=np.clip(g/255,0,1); n=255*np.where(t<.62,t**2.1*1.02,t**1.25); print('wet skin %.3f of the dots, light %.0f -> %.0f, drawn skin %.0f'%((k>.5).mean(),g[k>.5].mean(),n[k>.5].mean(),g[(own>.6)&(v<.32)&(s<.45)].mean())); return g*(1-k)+n*k
ATTACKCAM=dict(dist=12.6,yaw=4,x=-.75,y=.95); SHEETSIDE=dict(z=.9,dist=11.5)   # room for the arc of acid
