"""which way the pen runs and how dark it is, everywhere on the skin: measured in the drawing, carried on over the rest -> work/flow.npz"""
import time; T0=time.time(); from bk import *; import scipy.sparse as sp; from scipy.sparse.linalg import cg; from scipy.spatial import cKDTree; import trimesh
src=np.load('work/src3.npy').astype(np.float32).mean(2); n=len(HV)
E=np.unique(np.sort(np.concatenate([HF[:,[0,1]],HF[:,[1,2]],HF[:,[2,0]]]),1),axis=0); A=sp.coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr(); dg=np.asarray(A.sum(1)).ravel(); Lp=sp.diags(dg)-A
# groups on the dense skin
tr=cKDTree(V); _,j=tr.query(HV); g=GV[j]; wj=W[j]
u,z=proj(HV); zb,fi,_=ras(u*2,z,HF,2560,2048); iu=np.clip((u*2).astype(int),0,[2047,2559]); vis=abs(zb[iu[:,1],iu[:,0]]-z)<.012; ff=fi[iu[:,1],iu[:,0]]; gs=np.where(ff>=0,g[HF[ff,0]],-1); face=-(HN*(HV-C)/np.linalg.norm(HV-C,axis=1,keepdims=True)).sum(1)
kn=(vis&(face>.45))|((gs==g)&(face<-.45)&~vis)
b=cv2.GaussianBlur(src,(0,0),1.5); gx,gy=cv2.Sobel(b,cv2.CV_32F,1,0),cv2.Sobel(b,cv2.CV_32F,0,1); bl=lambda a:cv2.GaussianBlur(a,(0,0),11); xx,yy,xy=bl(gx*gx),bl(gy*gy),bl(gx*gy); th=.5*np.arctan2(2*xy,xx-yy)+np.pi/2; coh=np.hypot(xx-yy,2*xy)/(xx+yy+1e-3); tone=cv2.GaussianBlur(src,(0,0),14)
p3=np.clip((u*3).astype(int),0,[3071,3839]); T=th[p3[:,1],p3[:,0]]; K=coh[p3[:,1],p3[:,0]]; d3=np.stack([np.cos(T),-np.sin(T),0*T],1); # up = -v
# lift to the skin: the tangent whose picture is that line
vd=(HV-C)/np.linalg.norm(HV-C,axis=1,keepdims=True); nn=HN; dt=d3-vd*((d3*nn).sum(1)/((vd*nn).sum(1)+np.where((vd*nn).sum(1)<0,-1e-3,1e-3)))[:,None]; dt/=np.linalg.norm(dt,axis=1,keepdims=True)+1e-9; dt=np.nan_to_num(dt); kn&=dg>0; dg=np.maximum(dg,1e-3)
# where nothing is drawn: along the limb
J=B['J']; Jn=list(B['Jn']); nx=dict(pelvis='waist',waist='chest',chest='neck',neck='skull',skull='headend',shN='elN',elN='wrN',wrN='knN_',knN_='tipN',shF='elF',elF='wrF',wrF='knF_',knF_='tipF',hipN='kneeN',kneeN='ankN',ankN='toeN',hipF='kneeF',kneeF='ankF',ankF='toeF'); bd=np.array([J[Jn.index(nx[k])]-J[Jn.index(k)] for k in NM]); bd/=np.linalg.norm(bd,axis=1,keepdims=True); TT=np.einsum('vb,bi,bj->vij',wj,bd,bd)
ax=np.linalg.eigh(TT)[1][:,:,2]; trunk=g==0; ribs=np.cross(ax,nn); ax=np.where(trunk[:,None],ribs*.8+np.array([0,-1,0])*.5,ax); ax-=nn*(ax*nn).sum(1,keepdims=True); ax/=np.linalg.norm(ax,axis=1,keepdims=True)+1e-9
q6=lambda t:np.stack([t[:,0]**2,t[:,1]**2,t[:,2]**2,t[:,0]*t[:,1],t[:,0]*t[:,2],t[:,1]*t[:,2]],1)
wk=kn*np.clip(K,0.05,1)*2.; wa=np.where(kn,0,.004); M=Lp*1.+sp.diags(wk+wa); rhs=q6(dt)*wk[:,None]+q6(ax)*wa[:,None]; Q=np.stack([cg(M,rhs[:,i],x0=q6(ax)[:,i],rtol=1e-4,maxiter=400)[0] for i in range(6)],1); S3=np.empty((n,3,3)); S3[:,0,0],S3[:,1,1],S3[:,2,2]=Q[:,0],Q[:,1],Q[:,2]; S3[:,0,1]=S3[:,1,0]=Q[:,3]; S3[:,0,2]=S3[:,2,0]=Q[:,4]; S3[:,1,2]=S3[:,2,1]=Q[:,5]; Pn=np.eye(3)-nn[:,:,None]*nn[:,None,:]; dr=np.linalg.eigh(np.nan_to_num(Pn@S3@Pn))[1][:,:,2]; print('directions',round(time.time()-T0,1))
# darkness: openness of the skin + creases, matched to what the drawing does
mesh=trimesh.Trimesh(HV,HF,process=False); from trimesh.ray.ray_pyembree import RayMeshIntersector; R=RayMeshIntersector(mesh); rng=np.random.default_rng(1); sub=rng.choice(n,26000,replace=False); ao=np.zeros(len(sub)); m=40
for i in range(m):
    dd=rng.normal(size=(len(sub),3)); dd/=np.linalg.norm(dd,axis=1,keepdims=True); dd=dd+HN[sub]; dd/=np.linalg.norm(dd,axis=1,keepdims=True)+1e-9; ao+=~R.intersects_any(HV[sub]+HN[sub]*.004,dd)
ao/=m; ds,jj=cKDTree(HV[sub]).query(HV,k=4); ao=(ao[jj]/(ds+1e-4)).sum(1)/(1/(ds+1e-4)).sum(1); S1=sp.diags(1/dg)@A
def sm(x,k):
    for _ in range(k): x=.5*x+.5*(S1@x)
    return x
cv=lambda k:((sm(HV,k)-HV)*HN).sum(1); c1,c2=cv(12)*100,cv(80)*20; X=np.stack([np.ones(n),ao,ao**2,HN[:,1],np.clip(HN[:,1],0,1)*ao,np.clip(c1,-1,1),np.clip(c2,-1,1),c2*ao],1); tk=tone[p3[:,1],p3[:,0]]; TN=np.empty(n)
kv=vis&(face>.45); Ws=np.linalg.lstsq(X[kv],tk[kv],rcond=None)[0]; pr=X@Ws; print('darkness guess vs drawn',np.corrcoef(pr[kv],tk[kv])[0,1].round(3),tk[kv].mean().round(1),pr[~kn].mean().round(1)); pr=np.clip((pr-pr[kv].mean())*1.35+tk[kv].mean()*.92,22,175)
wk=kn*3.; M=Lp+sp.diags(wk+.02); TN=cg(M,tk*wk+pr*.02,x0=np.where(kn,tk,pr),rtol=1e-4,maxiter=300)[0]
np.savez('work/flow.npz',dr=dr.astype(np.float32),tone=TN.astype(np.float32),kn=kn,ao=ao.astype(np.float32),pr=pr.astype(np.float32)); print(round(time.time()-T0,1))
