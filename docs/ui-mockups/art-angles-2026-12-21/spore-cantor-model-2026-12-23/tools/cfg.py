NAME='The Spore Cantor'
DRAW='/Users/daddymere/games/Dice-and-Destiny-v2/docs/ui-mockups/art-angles-2026-12-21/spore-cantor-drawing-2026-12-22/01-spore-cantor.png'
MASK='/Users/daddymere/games/drawing-to-3d-tools/drawing/spore-cantor/M.npy'
COL='/Users/daddymere/games/Dice-and-Destiny-v2/dice-and-destiny-client/assets/battle/fighters/spore_cantor.png'
COLAT=3.0
GROUND=1955
SHAPE='sc-col'
import numpy as np
TRIS=33000
SAY={'all':'It shows a walking tree-like fungus creature seen from behind: big ragged mushroom caps with ribbed gills, bark and root trunk legs, hanging moss and leaves, thin root arms with trailing thorny tendrils, roots spreading on the ground.','left':'It shows a walking tree-like fungus creature seen from the side: big ragged mushroom caps with ribbed gills, long hollow trumpet mushrooms hanging in front, bark and root trunk legs, hanging moss and leaves, a thin root arm with trailing tendrils.','right':'It shows a walking tree-like fungus creature seen from the side: big ragged mushroom caps with ribbed gills, long hollow trumpet mushrooms hanging in front, bark and root trunk legs, hanging moss and leaves, a thin root arm with trailing tendrils.','top':'It shows a walking tree-like fungus creature seen from above and behind: the tops of three big ragged mushroom caps with veins, moss, roots spreading on the ground.'}
def recolour(col,pos,uv,own,c):
    """the sides nobody painted: moss is the picture's olive, never grass green; the big cap tops are dull plum with brown rot in them"""
    import cv2; h=cv2.cvtColor((col[None]/255).astype(np.float32),cv2.COLOR_RGB2HSV)[0]; w=1-np.clip(own/.35,0,1); H,S,V=h.T; n=h.copy(); gr=np.clip((H-58)/14,0,1)*(H<170); n[:,0]=np.where(H<170,np.minimum(H,56+np.clip(H-56,0,60)*.12),H); n[:,1]=S*(1-.42*gr); n[:,2]=V*(1-.38*gr)
    pk=((H>270)&(H<=360))*np.clip((S-.12)/.12,0,1); x,y,z=pos.T; f=lambda a,b,d,s:np.sin(x*a+np.sin(z*b+s)*1.7+y*d*.6+s)*np.sin(z*a*.9+np.sin(x*d+s*2)*1.9+y*b*.5); m=np.clip(.5+.5*(f(7.3,5.1,9.7,.4)+.6*f(17.,13.,21.,1.9)),0,1); n[:,1]=n[:,1]*(1-.16*pk-.14*pk*m); n[:,2]=n[:,2]*(1-pk*(.24+.20*m)); o=cv2.cvtColor(n[None].astype(np.float32),cv2.COLOR_HSV2RGB)[0]*255; br=np.array([.92,.80,.62])*o.mean(1)[:,None]*1.05; q=(pk*m**1.5*.42)[:,None]; o=o*(1-q)+br*q; return col*(1-w[:,None])+o*w[:,None]

SHEETSIDE=dict(z=1.2,dist=10.5)  # picture sheets only: room for the spore cloud
