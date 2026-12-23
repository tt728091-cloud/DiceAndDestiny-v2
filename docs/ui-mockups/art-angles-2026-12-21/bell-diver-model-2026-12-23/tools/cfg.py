NAME='The Bell Diver'
DRAW='/Users/daddymere/games/Dice-and-Destiny-v2/docs/ui-mockups/art-angles-2026-12-21/bell-diver-drawing-2026-12-23/01-bell-diver.png'
MASK='/Users/daddymere/games/drawing-to-3d-tools/drawing/bell-diver/M.npy'
COL='/Users/daddymere/.t3/userdata/attachments/fb32e51e-5c83-42b0-a36c-72ccd5bb594d-0c544afd-c612-473e-a6cd-1a535aa39a38.png'
COLAT=3.0
GROUND=1976
SHAPE='bd-col'
import numpy as np
TRIS=33000
SAY={'all':'It shows a hunched drowned diver seen from behind: a big old bronze bell with chains over the head, torn wet cloth, ropes and netting over the back holding white painted net floats, long scaly fin-edged arms, webbed feet.','left':'It shows a hunched drowned diver seen from the side: a big old bronze bell with a round window over the head, torn wet cloth, ropes with small bells, white painted net floats on the back, a long scaly fin-edged arm with claws, webbed feet.','right':'It shows a hunched drowned diver seen from the side: a big old bronze bell with a ring and chains over the head, torn wet cloth, ropes with small bells, white painted net floats on the back, a long scaly arm with a spiny fin and claws, webbed feet.','top':'It shows a hunched drowned diver seen from above and behind: the top of a big old bronze bell with a ring and chains, ropes and netting over the back holding white painted net floats, long scaly fin-edged arms, webbed feet.'}
def glow(pos,uv,own,col,g,sh,pt):
    """the drowned light behind the window: only the glass"""
    r=np.hypot((uv[:,0]-690)/88,(uv[:,1]-492)/112); gr=np.clip((col[:,1]-np.maximum(col[:,0],col[:,2])-1)/16,0,1); return np.clip((1.05-r)/.2,0,1)*np.clip(.25+gr,0,1)*np.clip(own/.25,0,1)*(pos[:,2]>.1)
def recolour(col,pos,uv,own,c):
    """the half of the bell nobody painted is the same tarnished brass as the painted half: warm rust-gold with dull green-grey tarnish in patches"""
    import cv2; from scipy.spatial import cKDTree; r=np.load('work/rig.npz',allow_pickle=True); v=np.load('work/body.npz')['v']; k=[str(n) for n in r['names']].index('bell'); _,j=cKDTree(v).query(pos,workers=12); on=(r['I'][j,0]==k)
    h=cv2.cvtColor((col[None]/255).astype(np.float32),cv2.COLOR_RGB2HSV)[0]; H,S,V=h.T; x,y,z=pos.T; ol=np.clip((H-40)/8,0,1)*(H<110)*np.clip((S-.10)/.08,0,1); br=((H>180)|(S<.12))*(y<1.62)*(z>-.30)*(x<.16); q=on*np.maximum(ol,br*.9)*(1-np.clip(own/.35,0,1))
    f=lambda a,b,d,s:np.sin(x*a+np.sin(z*b+s)*1.7+y*d*.6+s)*np.sin(z*a*.9+np.sin(x*d+s*2)*1.9+y*b*.5); m=np.clip(.5+.5*(f(9.3,6.1,11.7,.4)+.7*f(23.,17.,29.,1.9)),0,1); n=h.copy(); t=m**1.6
    n[:,0]=36+38*t*.8; n[:,1]=.56-.34*t; n[:,2]=np.maximum(V,.30)*(1.06-.20*t); o=cv2.cvtColor(n[None].astype(np.float32),cv2.COLOR_HSV2RGB)[0]*255; q=q[:,None]; print('bell recoloured %.3f of the dots'%(q>.5).mean()); return col*(1-q)+o*q

ATTACKSIDE=dict(dist=9.0,yaw=52,x=0.0,y=1.003)   # it looks to the lower left, so its side is seen from here
