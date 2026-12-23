"""Quick look renderer (embree) + mesh helpers. Blender axes: x right, -y front, z up."""
import numpy as np, os, sys, warnings; warnings.filterwarnings('ignore')
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W=R+'/work/'; RW=os.path.dirname(R)+'/regent/work/'
from scipy import sparse
from PIL import Image
import trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector
A=lambda *a:np.array(a,float)
def load(p): d=np.load(p); return d['v'].astype(np.float64),d['t'].astype(np.int64)
def join(L):
    V=[];T=[];n=0
    for v,t in L: V.append(v);T.append(np.asarray(t)+n);n+=len(v)
    return np.concatenate(V),np.concatenate(T)
def vnorm(v,t):
    f=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); n=np.zeros_like(v)
    for i in range(3):
        for k in range(3): n[:,k]+=np.bincount(t[:,i],f[:,k],len(v))
    return n/np.maximum(np.linalg.norm(n,axis=1),1e-15)[:,None]
def lap(n,t):
    i=np.r_[t[:,0],t[:,1],t[:,2]]; j=np.r_[t[:,1],t[:,2],t[:,0]]; a=sparse.coo_matrix((np.ones(len(i)*2),(np.r_[i,j],np.r_[j,i])),(n,n)).tocsr(); a.data[:]=1; d=np.asarray(a.sum(1)).ravel(); return sparse.diags(1/np.maximum(d,1))@a
def smooth(x,L,it,k=.5):
    for _ in range(it): x=x+(L@x-x)*k
    return x
def cam(yaw,pit,size,look):
    y,p=np.radians(yaw),np.radians(pit); d=A(np.sin(y)*np.cos(p),-np.cos(y)*np.cos(p),np.sin(p)); r=A(np.cos(y),np.sin(y),0); u=np.cross(d,r)*1.; u=np.cross(d,r); 
    if u[2]<0: u=-u
    return d,r,u
def view(v,t,yaw=0,pit=5,size=2.2,look=(0,0,1),w=700,h=900,col=None,light=(-.5,.35,.9),ao=False,persp=None):
    """orthographic clay picture; light in camera axes (right, up, toward camera)"""
    d,r,u=cam(yaw,pit,size,look); m=trimesh.Trimesh(v,t,process=False); q=RayMeshIntersector(m); k=size/h
    X,Y=np.meshgrid((np.arange(w)-w/2+.5)*k,(h/2-np.arange(h)-.5)*k); O=np.array(look)+X.reshape(-1,1)*r+Y.reshape(-1,1)*u+d*20; D=np.broadcast_to(-d,O.shape)
    f=q.intersects_first(O,D); hit=f>=0; n=vnorm(v,t); N=np.zeros((len(O),3)); P=np.zeros((len(O),3)); fi=f[hit]; a=v[t[fi]]; fn=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); tt=((a[:,0]-O[hit])*fn).sum(1)/((D[hit]*fn).sum(1)+1e-20); p=O[hit]+D[hit]*tt[:,None]
    b=trimesh.triangles.points_to_barycentric(a,p); N[hit]=(n[t[fi]]*b[...,None]).sum(1); N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]; P[hit]=p
    L=light[0]*r+light[1]*u+light[2]*d; L=L/np.linalg.norm(L); s=np.clip(N@L,0,1)*.85+.12*(N@u*.5+.5)
    if ao is True or ao:
        sh=q.intersects_any(p+N[hit]*.002,np.broadcast_to(L,p.shape)); s[np.where(hit)[0][sh]]*=.35
    c=np.ones((len(O),3))*.82 if col is None else None
    if col is not None: c=np.zeros((len(O),3)); c[hit]=(col[t[fi]]*b[...,None]).sum(1)
    im=(np.clip(s,0,1)[:,None]**.8*c); im[~hit]=(.1,.11,.13); return (np.clip(im,0,1)*255).astype(np.uint8).reshape(h,w,3)
def sheet(L,p): Image.fromarray(np.concatenate(L,1)).save(p)
