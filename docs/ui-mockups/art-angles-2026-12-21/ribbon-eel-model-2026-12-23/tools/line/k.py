"""shared by every step: the camera, the triangle drawer, small helpers. Run every script from creatures/<name>/ ; settings come from cfg.py there.
The drawing is padded to a square and measured in 2048 steps ('d-px'). One unit = K d-px, y=0 is the ground, z points at the viewer."""
import numpy as np,cv2,sys,os,json,time; from numba import njit; from scipy import ndimage as nd; from PIL import Image; Image.MAX_IMAGE_PIXELS=None
sys.path.insert(0,os.getcwd()); import cfg; T0=time.time()
Q=2048; K=Q*900/1941; D=9.; FX=K*D; CX=CY=Q/2; X0,Y0=getattr(cfg,'X0',Q/2),cfg.GROUND; T=np.array([(CX-X0)/K,(Y0-CY)/K,0.]); CC=T+np.array([0,0,D]); FOV=np.degrees(2*np.arctan(CY/FX))
for _d in ('art','work','shot'): os.makedirs(_d,exist_ok=True)
def tick(s): print('%5.1f s'%(time.time()-T0),s,flush=True)
# TILT (cfg): how many degrees the drawing looks down on the creature. The steps up to body.py work straight in front of the drawing; body.py then stands the model upright (TURN) and every later step uses the tilted camera
TILT=float(getattr(cfg,'TILT',0.)); _a=np.radians(TILT); TURN=np.array([[1,0,0],[0,np.cos(_a),np.sin(_a)],[0,-np.sin(_a),np.cos(_a)]]); RW=np.eye(3) if os.path.basename(sys.argv[0]) in ('prep.py','fit.py','align.py','body.py') else TURN; T=RW@T; C=RW@CC
def proj(X): q=np.asarray(X,float)@RW-CC; d=-q[...,2]; return np.stack([CX+FX*q[...,0]/d,CY-FX*q[...,1]/d],-1),d
def unproj(uv,z): uv=np.asarray(uv,float); d=CC[2]-np.asarray(z,float); return np.stack([CC[0]+(uv[...,0]-CX)/FX*d,CC[1]-(uv[...,1]-CY)/FX*d,CC[2]-d],-1)@RW.T
@njit(cache=True,nogil=True)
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
def vnorm(v,f):
    n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); o=np.zeros_like(v)
    for k in range(3):
        for c in range(3): o[:,c]+=np.bincount(f[:,k],n[:,c],len(v))
    return o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-12)
class Cam:
    """a turning camera round a point, same lens as the drawing's; H px high picture"""
    def __init__(s,yaw,pitch,H=1024,c=None,span=None,W=None):
        y,p=np.radians(yaw),np.radians(pitch); s.c=np.array(c if c is not None else T,float); s.R=np.array([[np.cos(y),0,-np.sin(y)],[-np.sin(y)*np.sin(p),np.cos(p),-np.cos(y)*np.sin(p)],[np.sin(y)*np.cos(p),np.sin(p),np.cos(y)*np.cos(p)]]); s.H=H; s.W=W or H; s.s=H/(span or Q/K)*D
    def __call__(s,X): q=(np.asarray(X,float)-s.c)@s.R.T; d=D-q[...,2]; return np.stack([s.W/2+s.s*q[...,0]/d,s.H/2-s.s*q[...,1]/d],-1),d
    def pos(s): return s.c+s.R[2]*D
def samp(im,x,y,mode=cv2.INTER_LINEAR):
    """read a picture at many places (any number of points)"""
    x=np.asarray(x,np.float32).ravel()-.5; y=np.asarray(y,np.float32).ravel()-.5; n=len(x); w=16384; m=-(-n//w)*w; X=np.zeros(m,np.float32);Y=np.zeros(m,np.float32); X[:n]=x;Y[:n]=y; o=[cv2.remap(im,X[i:i+w*2000].reshape(-1,w),Y[i:i+w*2000].reshape(-1,w),mode,borderMode=cv2.BORDER_REPLICATE).reshape((-1,)+im.shape[2:]) for i in range(0,m,w*2000)]; return np.concatenate(o)[:n]
def weld(v,f,tol=5e-5,*extra):
    _,i,inv=np.unique(np.round(v/tol).astype(np.int64),axis=0,return_index=True,return_inverse=True); f=inv.ravel()[f]; f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]; f=f[np.unique(np.sort(f,1),axis=0,return_index=True)[1]]; return (v[i],f)+tuple(e[i] for e in extra)
def graph(f,n):
    from scipy.sparse import coo_matrix; e=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]; A=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); A.data[:]=1; return A
def pieces(v,f):
    from scipy.sparse.csgraph import connected_components as cc; n,l=cc(graph(f,len(v)),directed=False); a=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)/2; return l,np.bincount(l[f[:,0]],a,n)
def tidy(f,v,*extra): j,i=np.unique(f,return_inverse=True); return (i.reshape(-1,3),v[j])+tuple(e[j] for e in extra)
def clay(v,f,cam,l=(-.45,.6,.66),col=None):
    p,z=cam(v); zb,fi,bc=ras(p,z,f,cam.H,cam.W); n=fnorm(v,f)@cam.R.T; l=np.array(l)/np.linalg.norm(l); m=n[fi]; m=m*np.where(m[...,2:]<0,-1,1); a=.22+.78*np.clip(m@l,0,1); a=np.where(fi>=0,a,0); return a,fi,bc,zb
def shotsheet(v,f,name,yaws=(0,45,90,135,180,225,270,315),pitch=5,H=560,cols=4,hue=None):
    from concurrent.futures import ThreadPoolExecutor as TP; _r(np.zeros((3,2)),np.ones(3),np.array([[0,1,2]]),2,2)
    def one(y): a,fi,_,_=clay(v,f,Cam(y,pitch,H)); o=np.repeat((a*235+8)[...,None],3,2); 
        
    def one(y):
        a,fi,_,_=clay(v,f,Cam(y,pitch,H)); o=np.repeat((a*235+8)[...,None],3,2)
        if hue is not None: o=o*np.where((fi>=0)[...,None],hue[fi],1)
        return o.clip(0,255).astype(np.uint8)
    with TP(8) as p: I=list(p.map(one,yaws))
    while len(I)%cols: I.append(I[0]*0)
    Image.fromarray(np.vstack([np.hstack(I[i:i+cols]) for i in range(0,len(I),cols)])).save('shot/%s.png'%name)
def fitmask():
    """the outline used to place and slide the rough shape; cfg.FITMASK leaves parts out that are built from the drawing instead"""
    m=np.load('art/m.npy'); P=getattr(cfg,'FITMASK',None)
    if P: q=np.zeros((Q,Q),np.uint8); cv2.fillPoly(q,[np.array(P,np.int32)],1); m=m*q
    return m
def floorz(x,y,h=0.):
    """depth (straight in front of the drawing) at which a spot of the drawing is h above the floor"""
    d=np.array([(x-CX)/FX,-(y-CY)/FX,-1.]); t=(h-TURN[1]@CC)/(TURN[1]@d); return CC[2]-t
def rough(key):
    R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); d=np.load(f'{R}/t3d/ck/{key}/mesh_clean.npz'); v=d['vertices'].astype(float); f=d['faces'].astype(np.int64); v,f=weld(v,f); return v,f
def roughcolour(key,v):
    """the shape maker's own colour at points of the rough shape (0..1 rgb)"""
    from scipy.spatial import cKDTree; R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); t=np.load(f'{R}/t3d/ck/{key}/texture.npz'); g=float(json.load(open(f'{R}/t3d/ck/{key}/texture.json'))['mesh_grid_size']); c=t['tex_coords_spatial'].astype(np.float32); x=(v+.5)*g-.5; d,i=cKDTree(c).query(x,k=4,workers=12); w=1/(d+.05)**2; w/=w.sum(1,keepdims=True); return np.clip((t['tex_np'][:,:3][i]*w[...,None]).sum(1),0,1)
