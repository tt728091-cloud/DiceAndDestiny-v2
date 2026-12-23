"""small triangle drawer: which triangle and how deep, at every pixel"""
import numpy as np; from numba import njit
@njit(cache=True)
def _r(p,z,f,H,W):
    zb=np.full((H,W),1e9,np.float32); fi=np.full((H,W),-1,np.int32); bc=np.zeros((H,W,2),np.float32)
    for t in range(len(f)):
        a,b,c=f[t]; x0,y0,x1,y1,x2,y2=p[a,0],p[a,1],p[b,0],p[b,1],p[c,0],p[c,1]; ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(ar)<1e-12: continue
        l=max(0,int(np.floor(min(x0,x1,x2)-.5))); r=min(W-1,int(np.ceil(max(x0,x1,x2)))); u=max(0,int(np.floor(min(y0,y1,y2)-.5))); d=min(H-1,int(np.ceil(max(y0,y1,y2))))
        for y in range(u,d+1):
            for x in range(l,r+1):
                px,py=x+.5,y+.5; w1=((px-x0)*(y2-y0)-(x2-x0)*(py-y0))/ar; w2=((x1-x0)*(py-y0)-(px-x0)*(y1-y0))/ar
                if w1<-1e-6 or w2<-1e-6 or w1+w2>1+1e-6: continue
                q=1/((1-w1-w2)/z[a]+w1/z[b]+w2/z[c])
                if q<zb[y,x]: zb[y,x]=q; fi[y,x]=t; bc[y,x,0]=w1*q/z[b]; bc[y,x,1]=w2*q/z[c]
    return zb,fi,bc
def ras(p,z,f,H,W): return _r(np.asarray(p,np.float64),np.asarray(z,np.float64),np.asarray(f,np.int64),H,W)
def fnorm(v,f): n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def look(v,f,yaw,pitch,H=600,W=600,s=None,c=None):
    """plain clay view, for checking shapes"""
    y,p=np.radians(yaw),np.radians(pitch); R=np.array([[1,0,0],[0,np.cos(p),-np.sin(p)],[0,np.sin(p),np.cos(p)]])@np.array([[np.cos(y),0,-np.sin(y)],[0,1,0],[np.sin(y),0,np.cos(y)]]); c=(v.min(0)+v.max(0))/2 if c is None else c; q=(v-c)@R.T; s=s or .92*min(H,W)/(v.max(0)-v.min(0)).max(); P=np.stack([W/2+q[:,0]*s,H/2-q[:,1]*s],1); zb,fi,_=ras(P,100-q[:,2],f,H,W); n=fnorm(q,f); l=np.array([-.5,.6,.62]); a=np.where(fi>=0,40+200*np.clip(abs(n[fi]@l),0,1),12); return np.repeat(a[...,None],3,2).astype(np.uint8)
