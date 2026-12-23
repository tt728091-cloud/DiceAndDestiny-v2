"""light body: fewer triangles, flat map for the drawing -> work/low.npz"""
import sys; sys.path.insert(0,'tools'); from ras import *; import fast_simplification as fs,xatlas; from scipy.spatial import cKDTree; from scipy import sparse
N=int(sys.argv[1]) if len(sys.argv)>1 else 17000
d=np.load('work/body3.npz'); v,f=d['v'].astype(np.float64),d['f'].astype(np.int64)
e=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]; M=sparse.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(len(v),len(v))).tocsr(); M.data[:]=1; M=sparse.diags(1/np.maximum(np.asarray(M.sum(1)).ravel(),1))@M; dg=np.asarray((M>0).sum(1)).ravel(); cap=np.where(dg>40)[0]
k=np.zeros(len(v)); k[cap]=1
for _ in range(14): k=np.maximum(k,(M@k>0)*1.*k.max()*0+np.minimum(1,(M@k)*3))
for _ in range(60): v=v+(np.clip(k,0,1)*.8)[:,None]*(M@v-v)
for _ in range(1): v=v+.4*(M@v-v)
a,b=fs.simplify(v.astype(np.float32),f.astype(np.int32),target_count=N,agg=4); a=a.astype(float); b=b.astype(np.int64); n=fnorm(a,b); W=d['W']; t=cKDTree(v); _,j=t.query(a,k=4); w=W[j].mean(1)
vn=np.zeros_like(a); fn=np.cross(a[b[:,1]]-a[b[:,0]],a[b[:,2]]-a[b[:,0]]); [np.add.at(vn,b[:,q],fn) for q in range(3)]; vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12
at=xatlas.Atlas(); at.add_mesh(a.astype(np.float32),b.astype(np.uint32),vn.astype(np.float32)); co=xatlas.ChartOptions(); co.max_iterations=3; co.max_cost=3.; co.normal_deviation_weight=1.2; po=xatlas.PackOptions(); po.resolution=2048; po.padding=6; po.bilinear=True; at.generate(co,po); m,idx,uv=at[0]; print('charts',at.chart_count,'use',round(at.utilization,2),at.width,at.height)
np.savez('work/low.npz',v=a[m].astype(np.float32),f=idx.astype(np.int32),uv=uv.astype(np.float32),n=vn[m].astype(np.float32),W=w[m].astype(np.float32),vm=m,names=d['names'],J=d['J'],Jn=d['Jn'],hv=v.astype(np.float32),hf=f.astype(np.int32)); print('low',len(m),len(idx))
