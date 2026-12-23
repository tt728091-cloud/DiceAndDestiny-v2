"""hood, heart and core from the rough shape (mask, earrings, ribbons taken away), light -> work/body.npz"""
import sys; sys.path[:0]=['bm','tools']; from cam import *; from traced import *; from ras import *; from mesh2 import *; import fast_simplification as fs; from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix,diags; from scipy.sparse.csgraph import connected_components as cc; import cv2
N=int(sys.argv[1]) if len(sys.argv)>1 else 12500
d=np.load('work/warp.npz'); X,f,u=d['v'].astype(float),d['f'].astype(np.int64),d['u'].astype(float); mm=np.load('work/maskmap.npz'); Zm=mm['z']; full=mm['full']
# weld
k=np.unique(np.round(u,5),axis=0,return_index=True,return_inverse=True); X,u,f=X[k[1]],u[k[1]],k[2].ravel()[f]; f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
ys,xs=np.where(full); s=slice(None,None,5); M=unproj(np.stack([xs,ys],1)[s]+.5,Zm[ys,xs][s]); T=cKDTree(M); dd,_=T.query(X); uv,z=proj(X); x,y,zz=u.T
bad=(dd<.03)&(zz>.13)
bad|=(zz>.172)&(y>.02)&(np.abs(x+.018)>.085)      # far side of the mask, earrings
bad|=(np.abs(x+.018)<.045)&(zz>.155)&(y<.14)       # chin beads
bad|=(zz>.255)|((zz>.235)&(y<.33)&(y>.02))
bad|=(y>.40)&(zz>.215)
W=np.zeros((1941,1941),np.uint8)
CUT=dict(r1=1,r2=1,r3=2,r4=0,r5=1,r5b=0,r6=2,r7=0,r6b=0,cl=1,cr=1,s1=1,h1=1,h2=1,c1=1,c2=1)
low=np.interp(uv[:,0],[640,700,760,850,950,1020,1080,1140,1200,1350],[720,760,790,800,890,890,870,830,790,840]); bad|=uv[:,1]>low
bad|=(np.abs(uv[:,0]-593)<26)&(uv[:,1]>560)&(uv[:,1]<720)
g=f[~bad[f].any(1)]
def comps(g):
    n,l=cc(coo_matrix((np.ones(len(g)*2),(np.r_[g[:,0],g[:,1]],np.r_[g[:,1],g[:,2]])),(len(X),)*2),directed=False); a=np.linalg.norm(np.cross(X[g[:,1]]-X[g[:,0]],X[g[:,2]]-X[g[:,0]]),axis=1)/2; return l,np.bincount(l[g[:,0]],a,n)
l,a=comps(g); o=np.argsort(-a)[:14]; print('biggest pieces',[(round(float(a[i]),3),np.round(u[l==i].mean(0),2).tolist()) for i in o]); g=g[a[l[g[:,0]]]>.006]; 
# only what can be seen from somewhere outside, and no cut-off stubs on the side the drawing never shows
def views(g):
    seen=np.zeros(len(g),bool); m0=X[np.unique(g)]; c0=(m0.min(0)+m0.max(0))/2
    for pt in (-50,-20,5,30,60):
        for yw in range(0,360,30):
            a,b=np.radians(yw),np.radians(pt); R=np.array([[1,0,0],[0,np.cos(b),-np.sin(b)],[0,np.sin(b),np.cos(b)]])@np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]]); q=(X-c0)@R.T*620; _,fi,_=ras(np.stack([450+q[:,0],450-q[:,1]],1),3000-q[:,2],g,900,900); seen[np.unique(fi[fi>=0])]=True
    return seen
zb,fi,_=ras(uv,z,g,1941,1941); fr=np.zeros(len(g),bool); fr[np.unique(fi[fi>=0])]=True; cy=uv[g][:,:,1].mean(1); cx=uv[g][:,:,0].mean(1)
def grow(m,k=2):
    vv=np.zeros(len(X),bool)
    for _ in range(k): vv[g[m].ravel()]=True; m=m|(vv[g].any(1))
    return m
stub=(cy>745)&(cx<1240)&~grow(fr,3); g=g[~stub]; sn=views(g); sn=grow(sn,1); g=g[sn]; l,a=comps(g); g=g[a[l[g[:,0]]]>.004]; print('kept',len(g),'of',len(f))
j,inv=np.unique(g,return_inverse=True); v=X[j]; g=inv.reshape(-1,3); uu=u[j]
e=np.r_[g[:,[0,1]],g[:,[1,2]],g[:,[2,0]]]; A=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(len(v),)*2).tocsr(); A.data[:]=1; A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
for _ in range(2): v=v+.4*(A@v-v)
a_,b_=v.astype(np.float32),g.astype(np.int32)
for ag in (5,7,9,10,10):
    if len(b_)<N*1.1: break
    a_,b_=fs.simplify(a_,b_,target_count=N,agg=ag,verbose=False); k_=np.unique(np.round(a_/.0025),axis=0,return_index=True,return_inverse=True); a_,b_=a_[k_[1]],k_[2].ravel()[b_].astype(np.int32); b_=b_[(b_[:,0]!=b_[:,1])&(b_[:,1]!=b_[:,2])&(b_[:,0]!=b_[:,2])]; b_=b_[np.unique(np.sort(b_,1),axis=0,return_index=True)[1]]; print('step',ag,len(b_))
a_=a_.astype(float); b_=b_.astype(np.int64)
n_,l_=cc(coo_matrix((np.ones(len(b_)*2),(np.r_[b_[:,0],b_[:,1]],np.r_[b_[:,1],b_[:,2]])),(len(a_),)*2),directed=False); ar=np.bincount(l_[b_[:,0]],np.linalg.norm(np.cross(a_[b_[:,1]]-a_[b_[:,0]],a_[b_[:,2]]-a_[b_[:,0]]),axis=1)/2,n_); b_=b_[ar[l_[b_[:,0]]]>.012]; j_,i_=np.unique(b_,return_inverse=True); a_,b_=a_[j_],i_.reshape(-1,3); print('loose scraps dropped',(ar<=.012).sum()); _,q=cKDTree(v).query(a_); print('light',len(a_),len(b_))
np.savez('work/body.npz',v=a_,f=b_,u=uu[q]); from PIL import Image; Image.fromarray(np.vstack([np.hstack([look(a_,b_,yy,5,600,600,s=520,c=np.array([.05,1.45,.1])) for yy in q_]) for q_ in ((0,45,90,135),(180,225,270,315))])).save('shot/body.png')
