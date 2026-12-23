"""slide the rough shape sideways until what is painted on it sits on the drawing (depth stays) -> work/warp.npz.
Compares the shape in its own colours with the colour picture (cfg.ALIGN or art/colour.png), point by point, and lets neighbours move together."""
from k import *; from scipy.sparse import diags,eye; from scipy.sparse.linalg import cg
d=np.load('work/fit.npz'); V,f,u=d['v'],d['f'],d['u']; col=roughcolour(cfg.SHAPE,u); n=1024; r=Q/n; A=graph(f,len(V)); L=diags(np.asarray(A.sum(1)).ravel())-A; m=cv2.resize(fitmask(),(n,n),interpolation=cv2.INTER_AREA)
tg=np.asarray(Image.open(getattr(cfg,'ALIGN','art/colour.png')).convert('RGBA').resize((n,n),1)).astype(np.float32); al=np.minimum(tg[...,3:]/255,m[...,None] if getattr(cfg,'ALIGNMASK',1) else 1); tg=tg[...,:3]*al; mk=m>.4
pins=np.array(getattr(cfg,'PINS',[]),float).reshape(-1,4)
def render(V):
    p,z=proj(V); zb,fi,bc=ras(p/r,z,f,n,n); w=np.dstack([1-bc.sum(2),bc]); c=np.einsum('hwk,hwkc->hwc',w,col[f[fi]])*255; n_=fnorm(V,f)[fi]; sh=.55+.45*np.abs(n_[...,2]); return np.where((fi>=0)[...,None],c,0).astype(np.float32),fi,zb,p,z,sh
def eq(a,ma,b,mb):
    """same light in both"""
    a=a.max(2) if a.ndim==3 else a; b=b.max(2) if b.ndim==3 else b; qa=np.quantile(a[ma],np.linspace(0,1,60)); qb=np.quantile(b[mb],np.linspace(0,1,60)); o=np.interp(a,qa+np.arange(60)*1e-3,qb); g=lambda x,s:cv2.GaussianBlur(x.astype(np.float32),(0,0),s)
    f_=lambda x,mm:np.where(mm,40+215*np.clip(x/max(np.quantile(x[mm],.98),1),0,1)**.7,0); return f_(o,ma).astype(np.uint8),f_(b,mb).astype(np.uint8)
D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); D.setFinestScale(1); D.setVariationalRefinementIterations(8)
if getattr(cfg,'PINWARP',0) and len(pins):   # hand-given matching spots first, as one smooth bend of the whole sheet; the automatic matching then only finishes
    from scipy.interpolate import RBFInterpolator; e=np.array([(x,y) for x in range(-200,2300,600) for y in range(-200,2300,600) if not(0<x<Q and 0<y<Q)],float); G_=RBFInterpolator(np.r_[pins[:,:2],e],np.r_[pins[:,2:]-pins[:,:2],e*0],kernel='thin_plate_spline',smoothing=cfg.PINWARP); p_,_z=proj(V); gy_,gx_=np.mgrid[0:Q+1:16,0:Q+1:16]; g_=G_(np.stack([gx_.ravel(),gy_.ravel()],1).astype(float)).reshape(gx_.shape+(2,)).astype(np.float32); q_=np.clip(p_/16,0,g_.shape[0]-1.001); s_=np.stack([samp(g_[...,k],q_[:,0]+.5,q_[:,1]+.5) for k in (0,1)],1); print('bent by hand: moved %.0f, most %.0f, left at the spots %.1f'%(np.abs(s_).mean(),np.abs(s_).max(),np.linalg.norm(G_(pins[:,:2])-(pins[:,2:]-pins[:,:2]),axis=1).mean())); V=unproj(p_+s_,V[:,2]); pins=pins[:0]
tot=np.zeros((len(V),2)); base=V.copy(); its=getattr(cfg,'ITS',[(30,40.),(20,12.),(12,4.),(8,1.5),(6,1.)])
for it,(cap,lam) in enumerate(its):
    R,fi,zb,p,z,sh=render(V); ma=fi>=0; a8,b8=eq(R,ma,tg,mk); F=D.calc(a8,b8,None); B=D.calc(b8,a8,None); gx,gy=np.meshgrid(np.arange(n,dtype=np.float32),np.arange(n,dtype=np.float32)); Bk=cv2.remap(B,gx+F[...,0],gy+F[...,1],1); err=np.linalg.norm(F+Bk,axis=2); mag=np.linalg.norm(F,axis=2); ok=ma&(err<1.5+.08*mag)&(mag<cap*3)
    inside=cv2.remap(m,gx+F[...,0],gy+F[...,1],1)>.3; ok&=inside; W=np.where(ok,1/(1+err),0).astype(np.float32)
    # outlines: the edge of the shape goes to the nearest edge of the drawing that faces the same way
    q=p/r; ix=np.clip(q.astype(int),0,n-1); vis=(z<zb[ix[:,1],ix[:,0]]+.012)&(q>=0).all(1)&(q<n).all(1); w=np.where(vis,W[ix[:,1],ix[:,0]],0); t=np.stack([samp(F[...,0],q[:,0],q[:,1]),samp(F[...,1],q[:,0],q[:,1])],1)
    if it>=1:
        sa=nd.gaussian_filter(ma.astype(np.float32),1.5); sb=nd.gaussian_filter(mk.astype(np.float32),1.5); ea=ma&~nd.binary_erosion(ma); eb=mk&~nd.binary_erosion(mk); ya,xa=np.where(ea); yb,xb=np.where(eb); ga=np.stack(np.gradient(sa)[::-1],-1)[ya,xa]; gb=np.stack(np.gradient(sb)[::-1],-1)[yb,xb]; nz=lambda x:x/(np.linalg.norm(x,axis=1,keepdims=True)+1e-6); from scipy.spatial import cKDTree; s_=cap*.6; d_,j=cKDTree(np.c_[xb,yb,nz(gb)*s_]).query(np.c_[xa,ya,nz(ga)*s_],distance_upper_bound=cap*1.1); g=np.isfinite(d_); E=np.zeros((n,n,2),np.float32); Ew=np.zeros((n,n),np.float32); E[ya[g],xa[g]]=np.stack([xb[j[g]]-xa[g],yb[j[g]]-ya[g]],1); Ew[ya[g],xa[g]]=1; near=nd.distance_transform_edt(Ew==0,return_indices=True); hit=(near[0][ix[:,1],ix[:,0]]<1.6)&vis; w[hit]=3.; t[hit]=E[near[1][0][ix[hit,1],ix[hit,0]],near[1][1][ix[hit,1],ix[hit,0]]]
    for x0,y0,x1,y1 in pins: h=(np.hypot(p[:,0]-x0,p[:,1]-y0)<14)&vis if it==0 else (np.hypot(p[:,0]-x1,p[:,1]-y1)<14)&vis&False; w[h]=25; t[h]=np.array([x1-x0,y1-y0])/r
    # smooth field for whatever cannot be seen
    G=np.zeros((n//8,n//8,3),np.float32); np.add.at(G,(ix[:,1]//8,ix[:,0]//8),np.c_[t*w[:,None],w]); G=cv2.GaussianBlur(G,(0,0),6)+1e-3*cv2.GaussianBlur(G,(0,0),25); sm=G[...,:2]/(G[...,2:]+1e-9); s0=sm[ix[:,1]//8,ix[:,0]//8]
    w2=w+.01; tt=(t*w[:,None]+s0*.01)/w2[:,None]; M_=diags(w2)+lam*L; Mi=diags(1/M_.diagonal()); x=np.stack([cg(M_,w2*tt[:,k],x0=s0[:,k],rtol=2e-4,maxiter=260,M=Mi)[0] for k in (0,1)],1); print('round',it,'moved',np.abs(x*r).mean().round(1),'most',np.abs(x*r).max().round(0),'seen & matched',(w>0).mean().round(2),'overlap',round((ma&mk).sum()/(ma|mk).sum(),3)); V=unproj(p+x*r,V[:,2])
R,fi,zb,p,z,sh=render(V); ma=fi>=0; print('final overlap',round((ma&mk).sum()/(ma|mk).sum(),3),'light match',np.corrcoef(cv2.GaussianBlur(R.max(2),(0,0),2)[mk],cv2.GaussianBlur(tg.max(2),(0,0),2)[mk])[0,1].round(3)); np.savez('work/warp.npz',v=V,f=f,u=u,col=col.astype(np.float32))
I=np.asarray(Image.open('art/drawing.png').convert('L').resize((n,n),1)); a_,_,_,_=clay(V,f,Cam(0,0,n)); g=(a_*235).astype(np.uint8); Image.fromarray(np.hstack([R.clip(0,255).astype(np.uint8),tg.clip(0,255).astype(np.uint8),np.dstack([I,g,g])])).save('shot/align.png'); tick('align')
