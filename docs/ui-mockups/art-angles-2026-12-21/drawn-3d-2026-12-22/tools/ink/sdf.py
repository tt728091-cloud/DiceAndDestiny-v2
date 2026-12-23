"""Sculpting with real solid shapes: exact distance fields (OpenVDB) and fast noise (numba)."""
import sys, os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(R+'/work/bpylib')
import numpy as np, openvdb as vdb
from numba import njit, prange
def ls(v,t,vox,hw):
    return vdb.FloatGrid.createLevelSetFromPolygons(np.ascontiguousarray(v,np.float32),triangles=np.ascontiguousarray(t,np.uint32),transform=vdb.createLinearTransform(voxelSize=vox),halfWidth=hw)
def iso(g,val=0.):
    p,q=g.convertToQuads(val); q=q[:,::-1].astype(np.int64)
    return np.asarray(p,np.float32),np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]).astype(np.int32)
def fixdir(v,t):
    a=v[t[:,0]].astype(np.float64); vol=np.einsum('ij,ij->i',a,np.cross(v[t[:,1]],v[t[:,2]])).sum(); return (v,t) if vol>0 else (v,t[:,::-1])
def offset(v,t,off,vox):
    g=ls(v,t,vox,abs(off)/vox+3); return fixdir(*iso(g,off))
def close(v,t,r,off,vox):
    """skin stretched over whatever is inside: swell by r, shrink back to `off` from the original"""
    a,b=fixdir(*iso(ls(v,t,vox,r/vox+3),r)); return fixdir(*iso(ls(a,b,vox,(r-off)/vox+3),-(r-off)))
def opening(v,t,r,vox):
    a,b=fixdir(*iso(ls(v,t,vox,r/vox+3),-r)); return fixdir(*iso(ls(a,b,vox,r/vox+3),r))
def join(L):
    V=[];T=[];n=0
    for v,t in L: V.append(np.asarray(v,np.float32)); T.append(np.asarray(t)+n); n+=len(v)
    return np.concatenate(V),np.concatenate(T)
def union(L,vox,hw=3): return fixdir(*iso(ls(*join([fixdir(*x) for x in L]),vox,hw),0.))
def tube(P,rad,seg=20,caps=True):
    """closed tube along points P with radii rad (scalar or per point, or (n,seg) for shaped sections)"""
    P=np.asarray(P,float); n=len(P); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]
    N=np.zeros_like(P); a=np.array([0,0,1.]) if abs(T[0,2])<.9 else np.array([1.,0,0]); N[0]=np.cross(T[0],a); N[0]/=np.linalg.norm(N[0])
    for i in range(1,n):
        w=N[i-1]-T[i]*(N[i-1]@T[i]); N[i]=w/np.linalg.norm(w)
    B=np.cross(T,N); th=np.linspace(0,2*np.pi,seg,endpoint=False); rad=np.broadcast_to(np.asarray(rad,float).reshape(n,-1) if np.ndim(rad) else rad,(n,seg)) if np.ndim(rad)!=1 else np.repeat(np.asarray(rad,float)[:,None],seg,1)
    v=P[:,None]+rad[...,None]*(np.cos(th)[None,:,None]*N[:,None]+np.sin(th)[None,:,None]*B[:,None]); v=v.reshape(-1,3)
    i=np.arange(n-1)[:,None]*seg; j=np.arange(seg)[None]; k=(j+1)%seg
    q=np.stack([i+j,i+k,i+seg+k,i+seg+j],-1).reshape(-1,4); t=np.concatenate([q[:,:3],q[:,[0,2,3]]])
    c0=len(v); v=np.concatenate([v,P[:1],P[-1:]]); jj=np.arange(seg); kk=(jj+1)%seg
    t=np.concatenate([t,np.stack([np.full(seg,c0),kk,jj],1),np.stack([np.full(seg,c0+1),(n-1)*seg+jj,(n-1)*seg+kk],1)])
    return fixdir(v.astype(np.float32),t.astype(np.int32))
def spline(P,n):
    P=np.asarray(P,float); from scipy.interpolate import CubicSpline
    u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; return CubicSpline(u/u[-1],P)(np.linspace(0,1,n))
def sphere(c,r,n=24):
    th=np.linspace(1e-3,np.pi-1e-3,n); P=np.asarray(c,float)+np.c_[np.zeros(n),np.zeros(n),-r*np.cos(th)]; return tube(P,r*np.sin(th),n*2)
def normals(v,t):
    a,b,c=v[t[:,0]],v[t[:,1]],v[t[:,2]]; f=np.cross(b-a,c-a); n=np.zeros((len(v),3),np.float64)
    for i in range(3):
        for k in range(3): n[:,k]+=np.bincount(t[:,i],f[:,k],len(v))
    return (n/np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None]).astype(np.float32)
@njit(inline='always')
def _h(x,y,z,s):
    n=(x*374761393+y*668265263+z*2147483647+s*1274126177)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; return n^(n>>16)
@njit(inline='always')
def _g(h,x,y,z):
    h&=15; u=x if h<8 else y; w=y if h<4 else (x if h==12 or h==14 else z); return (u if h&1==0 else -u)+(w if h&2==0 else -w)
@njit
def _n(x,y,z,s):
    X=int(np.floor(x));Y=int(np.floor(y));Z=int(np.floor(z)); x-=X;y-=Y;z-=Z
    u=x*x*x*(x*(x*6-15)+10);v=y*y*y*(y*(y*6-15)+10);w=z*z*z*(z*(z*6-15)+10); r=0.
    for i in range(2):
        for j in range(2):
            for k in range(2): r+=(u if i else 1-u)*(v if j else 1-v)*(w if k else 1-w)*_g(_h(X+i,Y+j,Z+k,s),x-i,y-j,z-k)
    return r
@njit(parallel=True)
def fbm(P,f,oct=4,s=0,gain=.5,ridge=False):
    """noise at points P (n,3); f = frequency per axis (3)"""
    o=np.empty(len(P),np.float32)
    for i in prange(len(P)):
        a=1.;t=0.;m=0.;q=1.
        for k in range(oct):
            n=_n(P[i,0]*f[0]*q,P[i,1]*f[1]*q,P[i,2]*f[2]*q,s+k*17)
            if ridge: n=1-2*abs(n)
            t+=a*n;m+=a;a*=gain;q*=2.03
        o[i]=t/m
    return o
@njit(parallel=True)
def worley(P,f,s=0):
    """nearest and second nearest cell distance"""
    o=np.empty((len(P),2),np.float32)
    for i in prange(len(P)):
        x=P[i,0]*f[0];y=P[i,1]*f[1];z=P[i,2]*f[2]; X=int(np.floor(x));Y=int(np.floor(y));Z=int(np.floor(z)); a=9.;b=9.
        for u in range(-1,2):
            for v in range(-1,2):
                for w in range(-1,2):
                    h=_h(X+u,Y+v,Z+w,s); dx=X+u+(h&1023)/1023.-x; dy=Y+v+((h>>10)&1023)/1023.-y; dz=Z+w+((h>>20)&1023)/1023.-z; d=(dx*dx+dy*dy+dz*dz)**.5
                    if d<a: b=a;a=d
                    elif d<b: b=d
        o[i,0]=a;o[i,1]=b
    return o
F=lambda a,b=None,c=None: np.array([a,b if b is not None else a,c if c is not None else (b if b is not None else a)],np.float64)
def smooth(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def to_obj(name,v,t,smooth_=True):
    import bpy
    me=bpy.data.meshes.new(name); n=len(t); me.vertices.add(len(v)); me.vertices.foreach_set('co',np.asarray(v,np.float32).ravel())
    me.loops.add(n*3); me.loops.foreach_set('vertex_index',np.asarray(t,np.int32).ravel()); me.polygons.add(n); me.polygons.foreach_set('loop_start',np.arange(0,n*3,3,dtype=np.int32))
    me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.full(n,smooth_)); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def attr(o,name,x):
    a=o.data.attributes.new(name,'FLOAT','POINT'); a.data.foreach_set('value',np.asarray(x,np.float32))
