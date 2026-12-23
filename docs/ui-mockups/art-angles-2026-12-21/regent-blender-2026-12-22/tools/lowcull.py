"""Like low.py, but first throws away every face that can never be seen from outside. usage: lowcull.py name tris"""
import numpy as np, sys, os, time, xatlas, trimesh, fast_simplification as fs
from trimesh.ray.ray_pyembree import RayMeshIntersector
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/work/'; n,target=sys.argv[1],int(sys.argv[2]); t0=time.time()
def load(k): d=np.load(W+k+'.npz'); return d['v'].astype(np.float32),d['t'].astype(np.int32)
def simp(v,t,c): return fs.simplify(v,t,target_count=c,agg=4) if len(t)>c*1.02 else (v,t)
v,t=load(n); a,b=simp(v,t,int(target*3.2)); a=np.asarray(a,np.float64); b=np.asarray(b)
V=[];T=[];k=0
for o in ('skin','meat','bones','head','teeth'):
    x,y=load(o); x,y=simp(x,y,260000); V.append(x);T.append(np.asarray(y)+k);k+=len(x)
R_=RayMeshIntersector(trimesh.Trimesh(np.concatenate(V),np.concatenate(T),process=False))
tr=a[b]; nn=np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]); nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-12)[:,None]; c=tr.mean(1); g=np.random.default_rng(0); vis=np.zeros(len(b),bool)
for i in range(72):
    d=g.standard_normal((len(b),3)); d/=np.linalg.norm(d,axis=1)[:,None]; d*=np.sign((d*nn).sum(1))[:,None]; q=np.where(~vis)[0]; hit=R_.intersects_any(c[q]+nn[q]*.0012,d[q]); vis[q[~hit]]=True
# grow by one ring so no gaps show
vv=np.zeros(len(a),bool); vv[b[vis]]=True; vis=vv[b].any(1); vv[:]=False; vv[b[vis]]=True; vis=vv[b].any(1); b=b[vis]; u,inv=np.unique(b,return_inverse=True); a=a[u].astype(np.float32); b=inv.reshape(-1,3).astype(np.int32); kept=vis.mean()
a,b=simp(a,b,target); a=np.asarray(a,np.float32); b=np.asarray(b,np.uint32)
at=xatlas.Atlas(); at.add_mesh(a,b); co=xatlas.ChartOptions(); co.max_iterations=3; co.max_cost=4.; po=xatlas.PackOptions(); po.resolution=2048; po.padding=3; po.bilinear=True; at.generate(co,po); m,f,uv=at[0]
np.savez(W+n+'_low.npz',v=a,t=b.astype(np.int32),vm=m,f=f.astype(np.int32),uv=uv); print('LOWC',n,'visible %.2f'%kept,len(b),'charts',at.chart_count,'use %.2f'%at.utilization,'%.0fs'%(time.time()-t0))
