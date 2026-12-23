"""Remove muscle faces that whole skin covers completely, so they can never poke through. Updates work/meat_low.npz"""
import numpy as np,os,trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/work/"
S=np.load(W+"skin_low.npz"); d=dict(np.load(W+"meat_low.npz")); 
if 'v0' in d: d['v']=d.pop('v0')
if 'f0' not in d: d['f0']=d['f']
v=d['v'].astype(float); f=d['f0']; t=d['vm'][f]; sk=trimesh.Trimesh(S['v'].astype(float),S['vm'][S['f']],process=False); R=RayMeshIntersector(sk); g=np.random.default_rng(1)
tr=v[t]; n=np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]); n/=np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None]; esc=np.zeros(len(t)); m=0
for w in ([1/3,1/3,1/3],[.8,.1,.1],[.1,.8,.1],[.1,.1,.8]):
    c=np.einsum('fij,i->fj',tr,np.array(w))-n*.006
    for k in range(60): r=g.standard_normal((len(t),3)); r/=np.linalg.norm(r,axis=1)[:,None]; dr=n+r*.93; dr/=np.linalg.norm(dr,axis=1)[:,None]; esc+=~R.intersects_any(c,dr); m+=1
esc/=m; c=tr.mean(1); near=(np.abs(c[:,0])<.05)&(c[:,1]<-.40)&(c[:,2]>2.2)&(c[:,2]<2.31); print('forehead faces',near.sum(),'escape',np.percentile(esc[near],[10,50,90]).round(3)); print('all',np.percentile(esc,[10,30,50,70,90]).round(3)); open_=esc>.025
d['f']=f[open_]; d['t']=d['vm'][d['f']]; print('muscle faces kept',open_.sum(),'of',len(f)); np.savez(W+"meat_low.npz",**d)
