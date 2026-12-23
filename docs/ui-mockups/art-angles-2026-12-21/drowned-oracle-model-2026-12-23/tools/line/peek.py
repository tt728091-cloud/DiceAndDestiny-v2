from k import *; b=np.load('work/warp.npz'); p,z=proj(b['v']); zb,fi,_=ras(p,z,b['f'],Q,Q)
for a in sys.argv[1:]: x,y=map(int,a.split(',')); q=zb[y-6:y+7,x-6:x+7]; q=q[q<1e8]; print(a,'z',(C[2]-np.quantile(q,[0,.5,1])).round(3) if len(q) else None)
