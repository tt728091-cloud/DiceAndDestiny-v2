import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from sdf import *; import json
from rg import Matrix, math
def L(n): d=np.load(R+f'/work/{n}.npz'); return d['v'],d['t']
c=np.load(R+'/work/posed.npz')['cranium|v']; y=float((c[:,1].min()+c[:,1].max())/2)
CM=Matrix.Translation((0,y-.012,2.285))@Matrix.Rotation(math.radians(5),4,'Y')@Matrix.Rotation(math.radians(-6),4,'X'); json.dump([list(r) for r in CM],open(R+'/work/crown_m.json','w'))
r=np.load(R+'/work/roots.npz'); keep=~np.isin(r['id'],[3,7,8])  # raised ones tear through instead
mp=np.cumsum(keep)-1; t=r['t'][keep[r['t']].all(1)]; rv=(r['v'][keep],mp[t])
bv,bt=L('bowl'); P=[L('skin'),L('head'),rv,(bv+np.float32([0,-.60,1.265]),bt)]
# the crown only matters as a rim the hood hangs from
v,t=join(P); g=ls(v,t,.007,5); v,t=fixdir(*iso(g,.007)); np.savez(R+'/work/collider.npz',v=v,t=t); print('COLL',len(v),len(t))
