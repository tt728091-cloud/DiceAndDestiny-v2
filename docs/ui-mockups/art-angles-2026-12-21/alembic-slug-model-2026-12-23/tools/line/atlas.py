"""flatten the light body onto one picture and note, for every dot of it, where it sits -> work/atlas.npz"""
from k import *; import xatlas
b=np.load('work/body.npz'); v,f,u,kd,pt=b['v'],b['f'],b['u'],b['kd'],b['pt']; p,z=proj(v); zb,fi,_=ras(p,z,f,Q,Q); seen=np.bincount(fi[fi>=0],minlength=len(f)); fn=fnorm(v,f); ar=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)/2; front=(seen>.25*ar*K*K*np.abs(fn[:,2]))&(seen>1)|(kd==1); print('faces seen in the drawing',front.mean().round(2))
A=graph(f,len(v)); vv=np.bincount(f[front].ravel(),minlength=len(v))>0; TPU=getattr(cfg,'TPU',1500.); BK=getattr(cfg,'BACK',.62); lim=getattr(cfg,'SHEET',4096)
def pack(tpu):
    X=xatlas.Atlas(); G=[]
    for g,s in ((front,1.),(~front,BK)):
        i=np.where(g)[0]; j,k=np.unique(f[i],return_inverse=True); X.add_mesh((v[j]*s).astype(np.float32),k.reshape(-1,3).astype(np.uint32)); G.append((i,j))
    co=xatlas.ChartOptions(); co.max_iterations=1; co.max_cost=6.; co.normal_deviation_weight=.8; po=xatlas.PackOptions(); po.padding=4; po.bilinear=True; po.resolution=lim; po.texels_per_unit=tpu; po.resolution=0; po.max_chart_size=0; po.rotate_charts=True; X.generate(co,po); return X,G
for t in range(4):
    X,G=pack(TPU); w,h=X.width,X.height; tick('charts %d use %.2f size %dx%d dots per unit %.0f'%(X.chart_count,X.utilization,w,h,TPU))
    if max(w,h)<=lim*1.02 or w*h<=lim*lim*1.03: break
    TPU*=np.sqrt(lim*lim*.97/(w*h))
VM=[];UV=[];FF=[];FI=[];n=0
for k,(i,j) in enumerate(G): m_,t_,uv=X[k]; VM.append(j[m_]); UV.append(uv); FF.append(t_.astype(np.int64)+n); FI.append(i); n+=len(m_)
VM,UV,FF,FI=map(np.concatenate,(VM,UV,FF,FI)); px=UV*[w,h]; aw,ah=[-(-q//8)*8 for q in (w,h)]; _,ti,bc=ras(px,np.ones(len(px)),FF,ah,aw); y,x=np.where(ti>=0); t=ti[y,x]; w12=bc[y,x].astype(float); wt=np.stack([1-w12.sum(1),w12[:,0],w12[:,1]],1).astype(np.float32); vi=VM[FF[t]]; vn=vnorm(v,f)
pos=np.einsum('ij,ijk->ik',wt,v[vi]).astype(np.float32); nr=np.einsum('ij,ijk->ik',wt,vn[vi]); nr/=np.linalg.norm(nr,axis=1,keepdims=True)+1e-9; uu=np.einsum('ij,ijk->ik',wt,u[vi]).astype(np.float32)
np.savez('work/atlas.npz',size=np.array([aw,ah]),y=y.astype(np.int32),x=x.astype(np.int32),face=FI[t].astype(np.int32),pos=pos,nr=nr.astype(np.float32),u=uu,vm=VM,uv=px/[aw,ah],f=FF,fi=FI,tpu=TPU); tick('dots %.1f M of %.1f M, sheet %dx%d'%(len(t)/1e6,aw*ah/1e6,aw,ah))
