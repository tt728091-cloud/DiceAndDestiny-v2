"""High detail sculpt -> light game mesh with its own texture layout. usage: low.py name tris"""
import numpy as np, sys, os, time, xatlas, fast_simplification as fs
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/work/'; n,target=sys.argv[1],int(sys.argv[2]); t0=time.time()
d=np.load(W+n+'.npz'); v,t=d['v'].astype(np.float32),d['t'].astype(np.int32)
if len(t)>target*1.05: a,b=fs.simplify(v,t,target_count=target,agg=int(sys.argv[3]) if len(sys.argv)>3 else 4)
else: a,b=v,t
a=np.asarray(a,np.float32); b=np.asarray(b,np.uint32)
at=xatlas.Atlas(); at.add_mesh(a,b); co=xatlas.ChartOptions(); co.max_iterations=2; co.max_cost=3.; co.normal_deviation_weight=1.2
po=xatlas.PackOptions(); po.resolution=2048; po.padding=4; po.bilinear=True; at.generate(co,po); m,f,uv=at[0]
np.savez(W+n+'_low.npz',v=a,t=b.astype(np.int32),vm=m,f=f.astype(np.int32),uv=uv); print('LOW',n,len(t),'->',len(b),'charts',at.chart_count,'use %.2f'%at.utilization,'%.0fs'%(time.time()-t0))
