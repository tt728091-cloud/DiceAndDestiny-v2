"""putting drawings on the model: shared helpers"""
import sys,os; sys.path.insert(0,'tools'); from cam import *; from ras import *; import cv2; from numba import njit,prange; from PIL import Image,ImageDraw; from scipy import ndimage as nd
B=np.load('work/low.npz',allow_pickle=True); V,F,UV,VN,W=[B[k] for k in ('v','f','uv','n','W')]; V=V.astype(float); F=F.astype(np.int64); VN=VN.astype(float); NM=list(B['names']); HV,HF=B['hv'].astype(float),B['hf'].astype(np.int64)
GR=dict(pelvis=0,waist=0,chest=0,neck=5,skull=5,shN=1,elN=1,wrN=1,knN_=1,shF=2,elF=2,wrF=2,knF_=2,hipN=3,kneeN=3,ankN=3,hipF=4,kneeF=4,ankF=4); GV=np.array([GR[n] for n in NM])[W.argmax(1)]; GF=np.array([np.bincount(GV[t],minlength=6).argmax() for t in F])
def smooth_n(v,f): vn=np.zeros_like(v); fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); [np.add.at(vn,f[:,q],fn) for q in range(3)]; return vn/(np.linalg.norm(vn,axis=1,keepdims=True)+1e-12)
HN=smooth_n(HV,HF)
def lerp(A,f,fi,bc): t=f[fi]; w=np.dstack([1-bc.sum(2),bc]); return (A[t]*w[...,None]).sum(2)
def atlas(N,v=V,f=F,uv=UV,n=VN):
    p=uv*N; _,fi,bc=ras(p,np.ones(len(p)),f,N,N); m=fi>=0; pos=np.where(m[...,None],lerp(v,f,fi,bc),0); nr=np.where(m[...,None],lerp(n,f,fi,bc),0); nr/=np.linalg.norm(nr,axis=2,keepdims=True)+1e-9; return m,fi,pos,nr
class V0:   # the drawing's own camera with the same face as Cam
    C=C; proj=staticmethod(proj)
    F=FW
def samp(im,uv): return cv2.remap(im,uv[...,0].astype(np.float32)-.5,uv[...,1].astype(np.float32)-.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def dmap(cam,H,Wd,k,v=V,f=F): u,z=cam.proj(v); zb,fi,_=ras(u*k,z,f,H*k,Wd*k); return zb,fi
VIEWS=dict(y45=(45,4),y90=(90,4),y135=(135,4),y180=(180,4),y225=(225,4),y270=(270,4),y315=(315,4),t30=(20,58),t210=(200,58)); CC=(HV.min(0)+HV.max(0))/2
def vcam(k): y,p=VIEWS[k]; return Cam(y,p,T=CC,fx=4450.)
def shade(cam,tex,H=1280,Wd=1024,v=V,f=F,uv=UV,bg=0,ss=2,hull=True):
    u,z=cam.proj(v); zb,fi,bc=ras(u*ss,z,f,H*ss,Wd*ss); m=fi>=0; q=lerp(uv,f,fi,bc)*tex.shape[0]; c=samp(tex.astype(np.float32),q); c=np.where(m[...,None],c,bg)
    if hull: zz=np.where(m,zb,1e9); near=nd.minimum_filter(zz,2*ss+1); c[(zz-near>.05)&m]=4
    return cv2.resize(c,(Wd,H),interpolation=cv2.INTER_AREA),cv2.resize(m.astype(np.float32),(Wd,H),interpolation=cv2.INTER_AREA)
