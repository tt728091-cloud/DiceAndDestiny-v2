NAME='The Undertow Urchin'
DRAW='/Users/daddymere/games/Dice-and-Destiny-v2/docs/ui-mockups/art-angles-2026-12-21/undertow-urchin-drawing-2026-12-23/01-undertow-urchin.png'
import os
if not os.path.exists(DRAW): DRAW='/Users/daddymere/games/drawing-to-3d-tools/drawing/undertow-urchin/grey.png'   # until the ink is done
MASK='/Users/daddymere/games/drawing-to-3d-tools/drawing/undertow-urchin/M.npy'
COL='/Users/daddymere/games/drawing-to-3d-tools/drawing/undertow-urchin/source.png'
COLAT=3.0
TILT=6; GROUND=1821
SHAPE='uu-col'
import numpy as np
TRIS=36000; TEARALL=.10   # thin cloth between two legs comes apart instead of stretching to a plate
TUBES={'ragtop':dict(p=[(650,1070,-.205),(655,1160,-.215),(656,1264,-.231)],r=(15,13))}   # the long rag goes on behind the front left leg up to the cloth it hangs from; without this it floats when the shell sinks
SAY={'all':'It shows a squat sea urchin creature seen from behind: a big round cracked bone shell bristling with many long thick dark pointed spikes, torn dark cloth hanging down over it, standing on five jointed wrinkled pale legs with metal bands, round suckers and flat blunt feet. No eye, no face.','top':'It shows a squat sea urchin creature seen from above: a big round cracked bone shell bristling with many long thick dark pointed spikes, torn dark cloth between them, five jointed wrinkled pale legs with metal bands spread out round it. No eye, no face.'}
def glow(pos,uv,own,col,g,sh,pt):
    """the green eye, only the glass of it"""
    r=np.hypot((uv[:,0]-807)/42,(uv[:,1]-823)/56); return np.clip((1.05-r)/.25,0,1)*np.clip(own/.25,0,1)

def recolour(col,pos,uv,own,c):
    """where the made-up face was pressed out of the back: the ivory of the drawn shell, a little dirtier in patches"""
    from k import TURN; C_,R_=np.load('work/shell.npy').reshape(2,3); e=np.linalg.norm((pos@TURN-C_)/R_,axis=1)   # everything that lies on the round shell is shell; spikes, rags and legs stand out of it
    q=(np.clip((1.075-e)/.03,0,1)*(e>.86)*(1-np.clip((own-.05)/.35,0,1)))[:,None]; x,y,z=pos.T; m=.5+.5*np.sin(x*17+np.sin(z*13+y*9)*1.8)*np.sin(z*15+np.sin(x*11)*1.7+y*7); sh=np.array([214,199,174.])*(.80+.22*m)[:,None]*np.array([1,1,1.])+np.array([-3,-3,-4.])*(1-m)[:,None]; print('shell recoloured %.3f'%(q>.5).mean()); return col*(1-q)+sh*q
