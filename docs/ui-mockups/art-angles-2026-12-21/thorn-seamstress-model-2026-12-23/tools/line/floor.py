"""floor.py : tilt of the drawing and the floor line from the feet (depth from work/fit.npz or warp.npz, place from the drawing)"""
from k import *; import sys
from scipy.optimize import least_squares
F=json.loads(sys.argv[1]); src=sys.argv[2] if len(sys.argv)>2 else 'fit'; d=np.load(f'work/{src}.npz'); V,f=d['v'],d['f']; p,z=proj(V); zb,fi,_=ras(p,z,f,Q,Q)
P=[]
for x,y,mx,my in F:
    q=zb[my-90:my+30,mx-50:mx+51]; q=q[q<1e8]; zw=CC[2]-np.median(q); P.append((x,y,zw))
P=np.array(P); print('depths',P[:,2].round(2)); s=np.linspace(0,30,121)
def off(tl,g):
    a=np.radians(tl); Rn=np.array([[1,0,0],[0,np.cos(a),np.sin(a)],[0,-np.sin(a),np.cos(a)]]); dep=CC[2]-P[:,2]; T0=np.array([(CX-X0)/K,(g-CY)/K,0.]); C0=T0+[0,0,D]; X=np.stack([C0[0]+(P[:,0]-CX)/FX*dep,C0[1]-(P[:,1]-CY)/FX*dep,C0[2]-dep],1); return (X@Rn.T)[:,1]
r=least_squares(lambda q:off(q[0],q[1]*1000),[10,cfg.GROUND/1000]); print('tilt %.1f ground %.0f'%(r.x[0],r.x[1]*1000),'feet off the floor',off(r.x[0],r.x[1]*1000).round(3))
for tl in (8,10,12,15,18): r2=least_squares(lambda q:off(tl,q[0]*1000),[1.8]); print(tl,'ground %.0f'%(r2.x[0]*1000),off(tl,r2.x[0]*1000).round(3))
