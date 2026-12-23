"""stand the rough shape where the drawing's camera sees it (outline match) -> work/fit.npz"""
from k import *; from scipy.optimize import minimize; from concurrent.futures import ProcessPoolExecutor as PP
v,f=rough(cfg.SHAPE); m=fitmask(); n=256; k=Q/n; o=getattr(cfg,'FITOPEN',5); mo=cv2.morphologyEx((m>.5).astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*o+1,)*2)); ms=cv2.resize(mo.astype(np.float32),(n,n),interpolation=cv2.INTER_AREA)>.5
W=np.ones((n,n),np.float32)
for x0,y0,x1,y1,w in getattr(cfg,'FITW',[]): W[int(y0/k):int(y1/k),int(x0/k):int(x1/k)]=w
rng=np.random.default_rng(0); a=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1); NP=90000; s=rng.choice(len(f),NP,p=a/a.sum()); b=rng.dirichlet((1,1,1),NP); X=(v[f[s]]*b[...,None]).sum(1); c0=(v.min(0)+v.max(0))/2
def rot(y,p,r):
    cy,sy,cp,sp,cr,sr=np.cos(y),np.sin(y),np.cos(p),np.sin(p),np.cos(r),np.sin(r); return np.array([[cr,-sr,0],[sr,cr,0],[0,0,1]])@np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])
def place(q,X): return (X-c0)@rot(*q[:3]).T*q[3]+np.array([q[4],q[5],0])
E3=np.ones((3,3),np.uint8)
def draw(q): uv,_=proj(place(q,X)); i=(uv/k).astype(int); ok=((i>=0)&(i<n)).all(1); o=np.zeros((n,n),np.uint8); o[i[ok,1],i[ok,0]]=1; return cv2.morphologyEx(o,cv2.MORPH_CLOSE,E3)>0
def loss(q): r=draw(q); return 1-((r&ms)*W).sum()/((r|ms)*W).sum()
ys,xs=np.where(ms); H=(ys.max()-ys.min())*k/K; mid=unproj(np.array([(xs.min()+xs.max())/2*k,(ys.min()+ys.max())/2*k]),0.); S0=H/(v[:,1].max()-v[:,1].min())
bx=(xs.min()*k,xs.max()*k,ys.min()*k,ys.max()*k)
def start(a):
    """turned by a, sized and placed so that it fills the same box as the drawing"""
    q=np.r_[np.radians(a),S0,mid[0],mid[1]]; Y=X[::12]
    for _ in range(2): uv,_=proj(place(q,Y)); lo,hi=np.quantile(uv,.004,axis=0),np.quantile(uv,.996,axis=0); q[3]*=np.sqrt((bx[1]-bx[0])*(bx[3]-bx[2])/((hi[0]-lo[0])*(hi[1]-lo[1]))); uv,_=proj(place(q,Y)); lo,hi=np.quantile(uv,.004,axis=0),np.quantile(uv,.996,axis=0); q[4]+=((bx[0]+bx[1])-(lo[0]+hi[0]))/2/K; q[5]-=((bx[2]+bx[3])-(lo[1]+hi[1]))/2/K
    return loss(q),tuple(q)
def go(q): q=np.array(q); r=minimize(loss,q,method='Nelder-Mead',options=dict(initial_simplex=np.vstack([q]+[q+np.eye(6)[i]*[.14,.12,.1,.08*S0,.05,.05][i] for i in range(6)]),maxfev=110)); return r.fun,tuple(r.x)
def fine(q): q=np.array(q); r=minimize(loss,q,method='Nelder-Mead',options=dict(initial_simplex=np.vstack([q]+[q+np.eye(6)[i]*[.07,.06,.04,.03*S0,.02,.02][i] for i in range(6)]),maxfev=320,xatol=1e-4,fatol=1e-5)); return r.fun,tuple(r.x)
if __name__=='__main__':
    G=[(y,p,r_) for y in range(0,360,15) for p in ((0,-20,20) if getattr(cfg,'UPRIGHT',0) else (0,-25,25,-50,50,-90,90)) for r_ in ((0,-20,20) if getattr(cfg,'UPRIGHT',0) else range(0,360,30))]
    with PP(14) as P: g=sorted(P.map(start,G,chunksize=16)); best=sorted(P.map(go,[b[1] for b in g[:42]])); fin=sorted(P.map(fine,[b[1] for b in best[:10]]))
    print([(round(1-b[0],3),np.degrees(b[1][:3]).round().tolist()) for b in fin[:5]]); q=np.array(fin[0][1]); V=place(q,v); np.savez('work/fit.npz',v=V,f=f,u=v,q=q); np.save('work/fitq.npy',q)
    a_,fi,_,_=clay(V,f,Cam(0,0,1024)); I=np.asarray(Image.open('art/drawing.png').convert('L').resize((1024,1024),1)); g=(a_*235).astype(np.uint8); o1=np.dstack([g]*3); o2=np.dstack([I,g,g]); Image.fromarray(np.hstack([o1,o2])).save('shot/fit.png'); shotsheet(V,f,'rough'); print('overlap',round(1-fin[0][0],3),'size',(V.max(0)-V.min(0)).round(2)); tick('fit')
