"""light body from the lined-up rough shape: only what can be seen from outside, simplified; then thin things the shape maker missed, taken from the drawing -> work/body.npz"""
from k import *; from k import _r; import fast_simplification as fs; from scipy.spatial import cKDTree; from scipy.sparse import diags; from mesh2 import flat; from concurrent.futures import ThreadPoolExecutor as TP
N=getattr(cfg,'TRIS',26000); d=np.load('work/warp.npz'); V,f,u=d['v'],d['f'],d['u']; m=np.load('art/m.npy')
if hasattr(cfg,'shape'): V=cfg.shape(V,proj(V)[0],unproj)
if any(k.get('clear') for k in getattr(cfg,'TUBES',{}).values()):   # thin bits the shape maker left along strings that are drawn on afresh
    p,z=proj(V); _,fi_,_=ras(p,z,f,Q,Q); th=nd.distance_transform_edt(nd.binary_closing(fi_>=0,iterations=1)); ln=np.full((Q,Q),255,np.uint8); [cv2.polylines(ln,[np.array([q[:2] for q in k['p']],np.int32)],False,0,1) for k in cfg.TUBES.values() if k.get('clear')]; dl=nd.distance_transform_edt(ln>0); big=nd.binary_dilation(th>8,iterations=9); ix=np.clip(p.astype(int),0,Q-1); b=(dl[ix[:,1],ix[:,0]]<13)&~big[ix[:,1],ix[:,0]]; f=f[~b[f].any(1)]; print('old string bits taken out',int(b.sum()))
cut=getattr(cfg,'cut',None)
if cut is not None: b=cut(V,proj(V)[0]); f=f[~b[f].any(1)]; print('taken out by hand',int(b.sum()))
# outside the outline: gone (a few d-px grace)
if getattr(cfg,'PULLIN',0):   # what bulges a little past the outline is pressed in to the edge instead of cut off, or a ridge gets a slit along its top
    d_=nd.distance_transform_edt(m<.5); in_=nd.binary_erosion(m>.5,iterations=2); ix_=nd.distance_transform_edt(~in_,return_distances=False,return_indices=True); p,z=proj(V); xi,yi=np.clip(p.astype(int),0,Q-1).T; o_=d_[yi,xi]; q=(o_>0)&(o_<=cfg.PULLIN)&(z>.2); box=getattr(cfg,'PULLBOX',None)
    if box: b_=np.zeros((Q,Q),np.uint8); [cv2.fillPoly(b_,[np.array(r,np.int32)],1) for r in box]; q&=b_[yi,xi]>0
    t=np.stack([ix_[1][yi[q],xi[q]],ix_[0][yi[q],xi[q]]],1)+.5; V=V.copy(); V[q]=unproj(t.astype(float),C[2]-z[q]); print('pressed in to the outline: %d points, at most %.0f px'%(q.sum(),o_[q].max() if q.any() else 0))
far=nd.distance_transform_edt(m<.5); p,z=proj(V); fd=samp(far.astype(np.float32),p[:,0],p[:,1]); G=getattr(cfg,'GRACE',7.); f=f[~(fd[f]>G).all(1)]
l,a=pieces(V,f); f=f[a[l[f[:,0]]]>getattr(cfg,'MINPIECE',.0008)]
def views(v,f,H=900,yaws=range(0,360,30),pits=(-45,-15,10,35,70)):
    c=(v.min(0)+v.max(0))/2; sp=np.linalg.norm(v.max(0)-v.min(0))*1.02
    def one(a): cam=Cam(a[0],a[1],H,c,sp); p,z=cam(v); _,fi,_=ras(p,z,f,H,H); return np.unique(fi)
    s=np.zeros(len(f),bool)
    with TP(8) as P:
        for q in P.map(one,[(y,p) for y in yaws for p in pits]): s[q[q>=0]]=True
    return s
s=views(V,f)
for _ in range(1): vv=np.zeros(len(V),bool); vv[f[s].ravel()]=True; s|=vv[f].any(1)
f=f[s]; l,a=pieces(V,f); f=f[a[l[f[:,0]]]>getattr(cfg,'MINPIECE',.0008)]; f,v,u=tidy(f,V,u); tick('seen from outside: %d'%len(f))
def closed(v,f,u,h):
    """one clean closed skin round everything: gaps under 3 cells are bridged, insides are filled, thin sheets keep one cell of thickness"""
    from skimage.measure import marching_cubes; e0,e1,e2=v[f[:,0]],v[f[:,1]],v[f[:,2]]; ar=np.linalg.norm(np.cross(e1-e0,e2-e0),axis=1)/2; n=np.maximum(1,np.ceil(ar/(h*.45)**2)).astype(int); t=np.repeat(np.arange(len(f)),n); r=np.random.default_rng(0).random((len(t),2)); q=r.sum(1)>1; r[q]=1-r[q]; X=e0[t]+(e1-e0)[t]*r[:,:1]+(e2-e0)[t]*r[:,1:]; lo=v.min(0)-6*h; dim=np.ceil((v.max(0)+6*h-lo)/h).astype(int); g=np.zeros(dim,bool); g[tuple(((X-lo)/h).astype(int).T)]=True; tick('cells %s'%dim)
    from concurrent.futures import ThreadPoolExecutor as TP_
    def dist(m,cap=6):
        """distance inside a band, slab by slab"""
        N_=m.shape[0]; k=12; ed=np.linspace(0,N_,k+1).astype(int); o=np.empty(m.shape,np.float32)
        def one(j): a,b_=max(ed[j]-cap-1,0),min(ed[j+1]+cap+1,N_); q=nd.distance_transform_edt(m[a:b_]).astype(np.float32); o[ed[j]:ed[j+1]]=np.minimum(q[ed[j]-a:ed[j+1]-a],cap)
        with TP_(12) as P: list(P.map(one,range(k)))
        return o
    # what can never be seen from outside is solid: look from many sides, keep the cells no view reaches
    hc=h*2; dc=(np.array(dim)+1)//2; ax_=[lo[i]+(np.arange(dc[i])+.5)*hc for i in range(3)]; cen=(v.min(0)+v.max(0))/2; rad=np.linalg.norm(v.max(0)-v.min(0))/2*1.02; NV=getattr(cfg,'CARVE',90); H_=700; cnt=np.zeros(tuple(dc),np.uint8); from threading import Lock; lk=Lock(); k_=np.arange(NV)+.5; phi_=np.arccos(1-2*k_/NV); th=np.pi*(1+5**.5)*k_; dirs=np.stack([np.cos(th)*np.sin(phi_),np.cos(phi_),np.sin(th)*np.sin(phi_)],1)
    def carve(w):
        z_=w; x_=np.cross([0,1,0] if abs(w[1])<.95 else [1,0,0],z_); x_/=np.linalg.norm(x_); y_=np.cross(z_,x_); s_=H_/2/rad; p=np.stack([H_/2+(v-cen)@x_*s_,H_/2-(v-cen)@y_*s_],1); zb_,_,_=_r(p,10-(v-cen)@z_,f,H_,H_); zb_=cv2.dilate(-zb_,np.ones((3,3)))*-1.
        gx=lambda d:[((ax_[i]-cen[i])*d[i]).astype(np.float32) for i in range(3)]; X_,Y_,Z_=gx(x_),gx(y_),gx(z_); u_=(X_[0][:,None,None]+X_[1][None,:,None]+X_[2][None,None])*s_+H_/2; w_=H_/2-(Y_[0][:,None,None]+Y_[1][None,:,None]+Y_[2][None,None])*s_; d_=10-(Z_[0][:,None,None]+Z_[1][None,:,None]+Z_[2][None,None]); q=zb_[np.clip(w_,0,H_-1).astype(np.int32),np.clip(u_,0,H_-1).astype(np.int32)]; o=d_<q-hc*.3
        with lk: cnt[o]+=1
    with TP_(10) as P: list(P.map(carve,dirs))
    ins=cnt<=getattr(cfg,'CARVEMIN',2); ins=nd.binary_opening(ins,iterations=1); tick('solid inside %.3f'%ins.mean()); ins=np.repeat(np.repeat(np.repeat(ins,2,0),2,1),2,2)[:dim[0],:dim[1],:dim[2]]
    R_=getattr(cfg,'BRIDGE',1.6); d1=dist(~g); far_=(d1>R_)&~ins; l,_=nd.label(far_); out=l==l[0,0,0]; del l; so=dist(out); si=dist(~out); phi=np.where(out,so-.5,.5-si); p0=phi; phi=nd.gaussian_filter(p0,getattr(cfg,'SOFT',.7))
    if getattr(cfg,'BACKSOFT',3.):   # thick parts turned away from the drawing: loose flakes of fur are smoothed into one hide
        it=getattr(cfg,'THICK',5); deep=nd.binary_dilation(nd.binary_erosion(cnt<=2,iterations=it),iterations=it+4); pv,zv=proj(v); zq,_,_=ras(pv,zv,f,Q,Q); zq=cv2.erode(zq,np.ones((9,9))); ii=np.stack(np.where(deep),1); cc=lo+(ii+.5)*hc; uv_,z_=proj(cc); bh=np.clip((z_-samp(np.minimum(zq,99),uv_[:,0],uv_[:,1])-.05)/.06,0,1); wv=np.zeros(deep.shape,np.float32); wv[deep]=bh; wv=nd.gaussian_filter(wv,1.5); wv=np.repeat(np.repeat(np.repeat(wv,2,0),2,1),2,2)[:dim[0],:dim[1],:dim[2]]; phi=phi*(1-wv)+nd.gaussian_filter(p0,getattr(cfg,'BACKSOFT',3.))*wv
    V_,F_,_,_=marching_cubes(phi,-(R_-.9)); V_=V_*h+lo+h*.5; F_=F_[:,::-1].astype(np.int64); l,a=pieces(V_,F_); F_=F_[a[l[F_[:,0]]]>getattr(cfg,'MINSOLID',.0015)]; F_,V_=tidy(F_,V_)
    T_=cKDTree(X[::3]); dd,j=T_.query(V_,workers=12); mv=(X[::3][j]-V_)*(dd<3*h)[:,None]; A_=graph(F_,len(V_)); A_=diags(1/np.maximum(np.asarray(A_.sum(1)).ravel(),1))@A_
    for _ in range(3): mv=.4*mv+.6*(A_@mv)
    V_=V_+mv*.72; _,j=cKDTree(v).query(V_,workers=12); return V_,F_,u[j]
if getattr(cfg,'REMESH',1): v,f,u=closed(v,f,u,getattr(cfg,'CELL',.004)); tick('closed skin: %d'%len(f)); s=views(v,f); vv=np.zeros(len(v),bool); vv[f[s].ravel()]=True; s|=vv[f].any(1); f,v,u=tidy(f[s],v,u); tick('seen from outside: %d'%len(f))
A=graph(f,len(v)); A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
pv,zv=proj(v); zq,_,_=ras(pv,zv,f,Q,Q); sf=zv<samp(cv2.dilate(-zq,np.ones((7,7)))*-1.,pv[:,0],pv[:,1])+.03
for i in range(getattr(cfg,'SMOOTHBACK',22)):
    w=np.where(sf,.5 if i<getattr(cfg,'SMOOTH',5) else 0,.6)[:,None]; w=w if i%2==0 or i<6 else -w*.96*(~sf)[:,None]*0.0+w; v=v+w*(A@v-v)
def simp(v,f,N):
    a_,b_=v.astype(np.float32),f.astype(np.int32)
    for ag in (4,5,6,7,8,9,10,10):
        if len(b_)<N*1.06: break
        a_,b_=fs.simplify(a_,b_,target_count=max(N,int(len(b_)*.3)),agg=ag,verbose=False); a_,b_=weld(a_.astype(float),b_.astype(np.int64),.0018); a_,b_=a_.astype(np.float32),b_.astype(np.int32)
    return a_.astype(float),b_.astype(np.int64)
a_,b_=simp(v,f,N); l,a=pieces(a_,b_); b_=b_[a[l[b_[:,0]]]>getattr(cfg,'MINLIGHT',.0012)]; b_,a_=tidy(b_,a_); _,q=cKDTree(v).query(a_); ub=u[q]; tick('light body: %d triangles'%len(b_))
VV=[a_];FF=[b_];UU=[ub]; KD=[np.zeros(len(b_),int)]; PT=[np.zeros(len(b_),int)]; nv=len(a_)
# --- what the drawing shows and the body does not
def cover(v,f): p,z=proj(v); zb,fi,_=ras(p,z,f,Q,Q); return zb,fi>=0
zb,cv=cover(a_,b_); miss=(m>.45)&~cv; print('drawing not covered: %.2f %%'%(100*miss.sum()/(m>.5).sum())); El=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2)
def shell(mask,name,zpins=None,thick=1.,kind=1,maxr=40.,rim_=0.):
    """rounded two-sided shape from a pixel mask: depth from where it touches the body, thickness from its own width"""
    global nv
    ys,xs=np.where(mask); x0,x1,y0,y1=max(xs.min()-6,0),min(xs.max()+7,Q),max(ys.min()-6,0),min(ys.max()+7,Q); M=mask[y0:y1,x0:x1]; dt=nd.distance_transform_edt(M); w=dt.max(); step=np.clip(w*1.1,4.,14.); 
    try: P,T,rim=flat(M,tol=.8,step=step,inner=np.clip(w*.95,5.,22.))
    except Exception as e: print('  skip',name,e); return
    if len(T)<1: return
    # depth: solve over the mask with the touching body as known
    zz=zb[y0:y1,x0:x1]; ring=nd.binary_dilation(M,iterations=4)&(zz<1e8); kn=ring; Zk=np.where(zz<1e8,zz,0)
    if zpins is not None and len(zpins): 
        kn=np.zeros_like(M); Zk=np.zeros_like(zz)
        for x,y,zv in zpins: xi,yi=int(np.clip(x-x0,0,M.shape[1]-1)),int(np.clip(y-y0,0,M.shape[0]-1)); kn[max(yi-3,0):yi+4,max(xi-3,0):xi+4]=True; Zk[max(yi-3,0):yi+4,max(xi-3,0):xi+4]=C[2]-zv
    if zpins is None and kn.any():
        q=Zk[kn]
        if q.max()-q.min()>.10: hi_,ed=np.histogram(q,bins=np.arange(q.min()-.02,q.max()+.06,.04)); hi_=hi_+np.r_[hi_[1:],0]+np.r_[0,hi_[:-1]]; c_=(ed[:-1]+.02)[hi_.argmax()]; kn&=np.abs(Zk-c_)<.05
    if not kn.any(): Z=np.full(M.shape,D-0.)
    else:
        R=M|kn; id_=np.full(M.shape,-1); id_[R]=np.arange(R.sum()); from scipy.sparse import coo_matrix; from scipy.sparse.linalg import spsolve; r=[];c=[]
        for a0,b0 in ((id_[:-1],id_[1:]),(id_[:,:-1],id_[:,1:])): o=(a0>=0)&(b0>=0); r.append(a0[o]);c.append(b0[o])
        r=np.concatenate(r);c=np.concatenate(c); nR=R.sum(); W=coo_matrix((np.ones(len(r)*2),(np.r_[r,c],np.r_[c,r])),(nR,nR)).tocsr(); Lp=diags(np.asarray(W.sum(1)).ravel())-W; k_=kn[R]*1.; s_=spsolve((Lp+diags(k_*2+1e-7)).tocsc(),k_*2*Zk[R]+1e-7*np.median(Zk[kn])); Z=np.zeros(M.shape); Z[R]=s_; i=nd.distance_transform_edt(~R,return_distances=False,return_indices=True); Z=Z[i[0],i[1]]
    zc=samp(Z.astype(np.float32),P[:,0],P[:,1]); dd=samp(dt.astype(np.float32),P[:,0],P[:,1]); 
    # local half width: widest circle near this point
    lw=nd.grey_dilation(dt,size=(int(min(w,maxr))*2+1,)*2); lw=cv2.GaussianBlur(lw.astype(np.float32),(0,0),2.); h=np.clip(samp(lw,P[:,0],P[:,1]),1.,maxr); e=np.clip(dd/h,0,1); t_=h*np.sqrt(np.clip(1-(1-e)**2,0,1))/K*thick; rimv=np.unique(np.array(rim).ravel()) if len(rim) else np.zeros(0,int); t_[rimv]=0; t_=np.maximum(t_,np.minimum(rim_,h*.75)/K) if rim_ else t_; uv=P+[x0,y0]; F1=unproj(uv,C[2]-zc+t_); B1=unproj(uv,C[2]-zc-t_); n=len(P); ib=np.arange(n)+n; wall=np.zeros((0,3),int)
    if rim_:   # chains: a real edge, so that they do not pinch to nothing from the side
        e=np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]; _,j_,c_=np.unique(np.sort(e,1),axis=0,return_index=True,return_counts=True); e=e[j_[c_==1]]; wall=np.r_[np.c_[e[:,1],e[:,0],e[:,0]+n],np.c_[e[:,1],e[:,0]+n,e[:,1]+n]]
    else: ib[rimv]=rimv
    Vn=np.r_[F1,B1]; Fn=np.r_[T,ib[T][:,::-1],wall]; Fn=Fn[(Fn[:,0]!=Fn[:,1])&(Fn[:,1]!=Fn[:,2])&(Fn[:,0]!=Fn[:,2])]; Fn,Vn=tidy(Fn,Vn); PN.append(name); VV.append(Vn);FF.append(Fn+nv); nv+=len(Vn); UU.append(np.full((len(Vn),3),np.nan)); KD.append(np.full(len(Fn),kind)); PT.append(np.full(len(Fn),len(PN)-1)); return len(Fn)
PN=['body']; own=np.zeros((Q,Q),bool)
def tube(P,r,name,ns=5,kind=1):
    """a thread or root: a thin round string through points in space"""
    global nv
    P=np.array(P,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(2,int(d[-1]/getattr(cfg,'TUBESTEP',.03))+1); t=np.linspace(0,d[-1],n); P=np.stack([np.interp(t,d,P[:,i]) for i in range(3)],1); P[1:-1]=P[1:-1]*.5+(P[:-2]+P[2:])*.25; T_=np.gradient(P,axis=0); T_/=np.linalg.norm(T_,axis=1,keepdims=True); a=np.cross(T_,[0,0,1.]); a/=np.linalg.norm(a,axis=1,keepdims=True)+1e-9; b_=np.cross(T_,a); w=np.linspace(0,2*np.pi,ns,endpoint=False); rr=np.broadcast_to(np.asarray(r,float),(2,)) ; rr=np.interp(t,[0,d[-1]],rr)/K; R=P[:,None]+(a[:,None]*np.cos(w)[None,:,None]+b_[:,None]*np.sin(w)[None,:,None])*rr[:,None,None]; i=np.arange(n-1)[:,None]*ns; j=np.arange(ns)[None]; j2=(j+1)%ns; F_=np.concatenate([np.stack([i+j,i+j2,i+ns+j2],-1).reshape(-1,3),np.stack([i+j,i+ns+j2,i+ns+j],-1).reshape(-1,3)]); PN.append(name); VV.append(R.reshape(-1,3)); FF.append(F_+nv); nv+=n*ns; UU.append(np.full((n*ns,3),np.nan)); KD.append(np.full(len(F_),kind)); PT.append(np.full(len(F_),len(PN)-1)); print('  string',name,len(F_))
def depth(x,y): q=zb[max(int(y)-5,0):int(y)+6,max(int(x)-5,0):int(x)+6]; q=q[q<1e8]; return C[2]-float(np.median(q)) if len(q) else None
def near(x,y): ys_,xs_=np.where(cv); i=np.argmin((xs_-x)**2+(ys_-y)**2); return depth(xs_[i],ys_[i])
def snap(pts,far):
    """slide a roughly placed string sideways onto the line that is really drawn"""
    I=cv2.GaussianBlur(np.asarray(Image.open('art/drawing.png').convert('L')).astype(np.float32),(0,0),1.3); P=np.array([[q[0],q[1]] for q in pts],float); z=[q[2] for q in pts]; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(3,int(d[-1]/9)); t=np.linspace(0,d[-1],n); from scipy.interpolate import PchipInterpolator as PI; X=np.stack([PI(d,P[:,i])(t) for i in (0,1)],1); T=np.gradient(X,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); N=np.stack([-T[:,1],T[:,0]],1); O=np.arange(-far,far+.1,1.); Y=X[:,None]+N[:,None]*O[None,:,None]; g=samp(I,Y[...,0],Y[...,1]).reshape(n,-1); lo=np.minimum(samp(I,(Y+N[:,None]*6)[...,0],(Y+N[:,None]*6)[...,1]).reshape(n,-1),samp(I,(Y-N[:,None]*6)[...,0],(Y-N[:,None]*6)[...,1]).reshape(n,-1)); c=-(np.clip(g,0,170)-.6*lo)/60+.0012*O[None]**2; pay=.10*(O[:,None]-O[None])**2; A=c[0].copy(); B=[]
    for i in range(1,n): q=A[None]+pay; j=q.argmin(1); B.append(j); A=q.min(1)+c[i]
    k=[int(A.argmin())]
    for j in B[::-1]: k.append(int(j[k[-1]]))
    k=np.array(k[::-1]); of=cv2.GaussianBlur(O[k].astype(np.float32)[None],(0,0),.8,borderType=cv2.BORDER_REPLICATE)[0]; X=X+N*of[:,None]; print('    slid by at most %.0f, now on ink %.2f'%(np.abs(of).max(),(samp(I,X[:,0],X[:,1])>45).mean())); kz=[i for i,q in enumerate(z) if q is not None]; Z=np.interp(t,d[kz],[z[i] for i in kz]); return [[float(a),float(b),float(e)] for (a,b),e in zip(X,Z)]
for name,kw in getattr(cfg,'TUBES',{}).items():
    pts=[]; last=None
    for q_ in kw['p']: z_=q_[2] if len(q_)>2 and q_[2] is not None else depth(q_[0],q_[1]); pts.append([q_[0],q_[1],z_])
    if kw.get('clear') and kw.get('snap',18): pts=snap(pts,kw.get('snap',18))
    k_=[i for i,q_ in enumerate(pts) if q_[2] is not None]; zz=np.interp(range(len(pts)),k_,[pts[i][2] for i in k_]); (print('   ',name,'depths',zz.round(2).tolist()) if len(zz)<20 else None); W3=np.stack([unproj(np.array(pts[i][:2],float),zz[i]) for i in range(len(pts))]); tube(W3,kw.get('r',3.5),name); q=np.zeros((Q,Q),np.uint8); cv2.polylines(q,[np.array([q_[:2] for q_ in pts],np.int32)],False,1,int(2*np.max(kw.get('r',3.5))+5)); own|=q>0
for name,(poly,kw) in getattr(cfg,'SHELLS',{}).items():   # shapes named by hand: a polygon round them in the drawing
    q=np.zeros((Q,Q),np.uint8); [cv2.fillPoly(q,[np.array(r,np.int32)],1) for r in (poly if isinstance(poly[0][0],(tuple,list)) else [poly])]; gr=getattr(cfg,'SHELLGROW',0); q=q|((cv2.dilate(q,El(gr))>0)&~cv&~own).astype(np.uint8) if gr else q; mk=(q>0)&(m>.45)&(~cv if not kw.get('over') else True); l,n=nd.label(mk,np.ones((3,3))); c=np.bincount(l.ravel())[1:] if n else []; mk=np.isin(l,[i+1 for i in range(n) if c[i]>12]); own|=mk; kw={k:v for k,v in kw.items() if k!='over'}
    if kw.get('zpins') is not None:   # a pin's depth: a number, ('s',d) = d in front of the body there, ('f',h) = h above the floor, None = between its neighbours
        zp=[]
        for x,y,z_ in kw['zpins']:
            if isinstance(z_,tuple): z_=(near(x,y)+z_[1]) if z_[0]=='s' else floorz(x,y,z_[1])
            zp.append([x,y,z_])
        ln=np.r_[0,np.cumsum([np.hypot(a[0]-b[0],a[1]-b[1]) for a,b in zip(zp[1:],zp)])]; k_=[i for i,q_ in enumerate(zp) if q_[2] is not None]; kw['zpins']=[(x,y,float(np.interp(l_,ln[k_],[zp[i][2] for i in k_]))) for (x,y,_),l_ in zip(zp,ln)]; print('   ',name,'depths',[round(q_[2],2) for q_ in kw['zpins']])
    if mk.any(): print('  %s: %s triangles'%(name,shell(mk,name,**kw)))
rest=miss&~own; l,n=nd.label(cv2.morphologyEx(rest.astype(np.uint8),cv2.MORPH_CLOSE,El(1)),np.ones((3,3))); c=np.bincount((l*rest).ravel(),minlength=n+1); c[0]=0; o=np.argsort(-c)[:getattr(cfg,'MAXBITS',90)]; nb=0; tot=0; OB=nd.find_objects(l)
inkd=np.asarray(Image.open('art/drawing.png').convert('L')).astype(np.float32)-7; lm=np.bincount((l*rest).ravel(),(inkd*rest).ravel(),n+1)/np.maximum(c,1); dark=0
for i in o:
    if lm[i]<getattr(cfg,'DARKBIT',20): dark+=1; continue
    if c[i]<getattr(cfg,'MINBIT',60): break
    if (OB[i-1][0].start+OB[i-1][0].stop)/2>getattr(cfg,'BITSABOVE',9999): continue   # crumbs along thin limbs
    s_=OB[i-1]; q=np.zeros((Q,Q),bool); q[s_]=(l[s_]==i)&(m[s_]>.4); t=shell(q,'bit%d'%nb,maxr=12.)
    if t: nb+=1; tot+=t
print('dark gaps left alone',dark,'small bits',nb,'triangles',tot)
v=np.concatenate(VV); f=np.concatenate(FF); u=np.concatenate(UU); kd=np.concatenate(KD); pt=np.concatenate(PT); _,c2=cover(v,f); left=(m>.5)&~c2; print('still not covered: %.2f %%'%(100*left.sum()/(m>.5).sum()),'triangles',len(f)); v=v@TURN.T; np.savez('work/body.npz',v=v,f=f,u=u,kd=kd,pt=pt,names=np.array(PN))
for q in ('body0','viewbody'):   # these belong to the body before this one
    if os.path.exists(f'work/{q}.npz'): os.replace(f'work/{q}.npz',f'work/{q}-old.npz')
hue=np.ones((len(f),3)); hue[kd==1]=[1,.55,.3]; shotsheet(v,f,'body',hue=hue); I=np.dstack([cv*90+0,c2*90,(m>.5)*200]).astype(np.uint8); Image.fromarray(I).save('shot/cover.png'); tick('body')
