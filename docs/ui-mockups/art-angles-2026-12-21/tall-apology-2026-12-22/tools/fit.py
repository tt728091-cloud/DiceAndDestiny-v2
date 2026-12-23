"""Stand a 3D shape in front of the drawing's camera so its outline falls on the drawn outline. fit.py ck mask.png out.npz"""
import sys,time; sys.path.insert(0,'tools'); from cam import *; import cv2; from PIL import Image; from scipy import ndimage as nd; from scipy.optimize import minimize
import fast_simplification as fs
ck,mp,op=sys.argv[1:4]; T0=time.time(); d=np.load(ck); v=d[[k for k in d.files if k.startswith('v')][0]].astype(np.float64); f=d[[k for k in d.files if k.startswith('f')][0]].astype(np.int64)
UPZ='zup' in sys.argv
if UPZ: v=np.stack([v[:,0],v[:,2],-v[:,1]],1)
print('mesh',v.shape,f.shape,v.min(0).round(2),v.max(0).round(2))
g=np.asarray(Image.open(mp).convert('L')).astype(np.float32); m=nd.binary_closing(cv2.GaussianBlur(g,(0,0),1.5)>float(dict(a.split('=') for a in sys.argv if '=' in a).get('thr',26)),iterations=5); m=nd.binary_fill_holes(m) if 'fill' in sys.argv else m; l,n=nd.label(m); m=l==np.argmax(np.bincount(l.ravel())[1:])+1
rng=np.random.default_rng(0); a=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1); q=rng.choice(len(f),120000,p=a/a.sum()); b=rng.dirichlet((1,1,1),120000); X=(v[f[q]]*b[...,None]).sum(1); X0=X.mean(0)
def rot(y,p,r):
    cy,sy,cp,sp,cr,sr=np.cos(y),np.sin(y),np.cos(p),np.sin(p),np.cos(r),np.sin(r); return np.array([[cr,-sr,0],[sr,cr,0],[0,0,1]])@np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])
def place(q,X): return (X-X0)@rot(*q[:3]).T*q[3]+np.array([q[4],q[5],0])
K=4; H,W=1280//K,1024//K; ms=cv2.resize(m.astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)>.5
def ras(q):
    uv,_=proj(place(q,X)); i=(uv/K).astype(int); ok=(i[:,0]>=0)&(i[:,0]<W)&(i[:,1]>=0)&(i[:,1]<H); o=np.zeros((H,W),np.uint8); o[i[ok,1],i[ok,0]]=1; return cv2.morphologyEx(o,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))>0,1-ok.mean()
def loss(q): r,o=ras(q); return 1-(r&ms).sum()/(r|ms).sum()+o
ys,xs=np.where(m); cen=ground(np.array([[xs.mean(),ys.mean()]]),.9)[0]; hp=(ys.max()-ys.min())/450; best=[]
for y in np.radians([float(x) for x in dict(a.split("=") for a in sys.argv if "=" in a).get("yaw","-40,-25,-12,0,12,25,40").split(",")]):
    for p in np.radians([-8,0,8,16]):
        q=np.array([y,p,0,hp/(X[:,1].max()-X[:,1].min()),0,0.]); 
        for _ in range(2): uv,_d=proj(place(q,X)); q[3]*=hp*450/(uv[:,1].max()-uv[:,1].min()); uv,_d=proj(place(q,X)); q[4]+=((xs.min()+xs.max())-(uv[:,0].max()+uv[:,0].min()))/900; q[5]-=((ys.min()+ys.max())-(uv[:,1].max()+uv[:,1].min()))/900
        best.append((loss(q),tuple(q)))
best.sort(); print('coarse',[(round(b[0],3),np.degrees(b[1][:3]).round().tolist()) for b in best[:5]])
fin=[]
for l0,q in best[:4]:
    q=np.array(q); st=np.array([.1,.1,.05,.05,.03,.03]); r=minimize(loss,q,method='Nelder-Mead',options=dict(initial_simplex=np.vstack([q]+[q+st*np.eye(6)[i] for i in range(6)]),maxfev=350,xatol=1e-4,fatol=1e-5)); fin.append((r.fun,tuple(r.x)))
fin.sort(); q=np.array(fin[0][1]); print('fit overlap %.3f'%(1-fin[0][0]),'yaw/pitch/roll',np.degrees(q[:3]).round(1),'scale',q[3].round(3),[round(x[0],3) for x in fin],round(time.time()-T0,1),'s')
V=place(q,v); np.savez(op,v=V.astype(np.float32),f=f.astype(np.int32),q=q); r,_=ras(q); Image.fromarray(np.dstack([r*255,ms*255,ms*0]).astype(np.uint8)).resize((512,640)).save(op.replace('work','shot').replace('.npz','_fit.png'))
