"""lift every traced hair into 3D, copy round the sides nobody drew, and build the dark body of hair under them -> work/hair.npz"""
import sys,time; sys.path.insert(0,'tools'); from cam import *; from ras import *; import cv2; from scipy import ndimage as nd; from scipy.spatial import cKDTree; from scipy.interpolate import interp1d
T0=time.time(); rng=np.random.default_rng(5); d=np.load('work/strands.npz'); P,st=d['p'],d['st']; B=np.load('work/low.npz'); hv,hf=B['hv'].astype(float),B['hf'].astype(np.int64); art=np.load('work/art3.npy').astype(np.float32).mean(2)
vn=np.zeros_like(hv); fn=np.cross(hv[hf[:,1]]-hv[hf[:,0]],hv[hf[:,2]]-hv[hf[:,0]]); [np.add.at(vn,hf[:,q],fn) for q in range(3)]; vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12
u,z=proj(hv); Db,fi,_=ras(u,z,hf,1280,1024); Db=np.where(fi>=0,Db,np.nan)
# the curtain: an oval tube, from the drawing's dense hair
VV=[290,320,350,400,450,520,600,700,800,900,960,1000,1040,1110]; tab=lambda y:interp1d(VV,y,fill_value='extrapolate')
UL=tab([292,268,256,243,238,236,236,237,238,236,230,218,200,190]); UR=tab([330,380,410,432,444,448,444,444,442,442,446,452,462,470]); DC=tab([8.62,8.62,8.62,8.62,8.62,8.63,8.65,8.69,8.73,8.77,8.79,8.80,8.80,8.80]); BD=tab([.05,.10,.13,.165,.18,.185,.18,.175,.17,.17,.18,.19,.21,.21])
def curtain(U,V): c=(UL(V)+UR(V))/2; a=(UR(V)-UL(V))/2; x=(U-c)/a; return np.where(abs(x)<1.42,DC(V)-BD(V)*np.sqrt(np.clip(1-x*x,0,1)),np.nan)
MX,MZ=-.39,.24; mound=lambda X,Z:.165*np.exp(-((X-MX)**2/.27**2+(Z-MZ)**2/.24**2))+.03*np.exp(-((X-MX+.2)**2/.42**2+(Z-MZ+.12)**2/.45**2))+.004
def pile(U,V):
    """where the sight line meets the heap of hair on the stone"""
    uv=np.stack([U,V],-1); o=np.full(U.shape,np.nan); pv=None
    for dd in np.arange(8.35,9.95,.012):
        q=unproj(uv,np.full(U.shape,dd)); h=q[:,1]-mound(q[:,0],q[:,2]); hit=(h<=0)&np.isnan(o); o[hit]=dd
    return o
S3=[];kind=[];BR=[];WD=[]
def width(p):  # half brightness width of each hair in drawing pixels
    t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9; n=np.stack([-t[:,1],t[:,0]],1); o=np.arange(-4,4.01,.25); q=p[:,None]+n[:,None]*o[None,:,None]; g=cv2.remap(art,(q[...,0]*3).astype(np.float32),(q[...,1]*3).astype(np.float32),1); m=g[:,12:21].max(1); w=np.ones(len(p)); r=np.ones((len(p),),bool); l=r.copy(); k0=16; wr=np.zeros(len(p)); wl=np.zeros(len(p))
    for k in range(1,17): r&=g[:,k0+k]>.6*m; l&=g[:,k0-k]>.6*m; wr+=r*.25; wl+=l*.25
    return np.clip(wr+wl+.25,.6,6),m
for i in range(len(st)-1):
    p=P[st[i]:st[i+1]].astype(float); p=nd.gaussian_filter1d(p,2.5,axis=0,mode='nearest'); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; n=max(4,int(L[-1]/7)+1); p=np.stack([np.interp(np.linspace(0,L[-1],n),L,p[:,k]) for k in (0,1)],1); U,V=p.T
    c=curtain(U,V); b=Db[np.clip(V.astype(int),0,1279),np.clip(U.astype(int),0,1023)]-.012; pl=pile(U,V) if V.max()>985 else np.full(n,np.nan)
    c=np.where(V>1075,np.nan,c); b=np.where((U<470)&(V>430),np.nan,b); al=np.stack([c,b,np.where(V>985,pl,np.nan)]); 
    if np.isnan(al).all(): dd=np.full(n,np.nan)
    else: dd=np.where(np.isnan(al).all(0),np.nan,np.nanmin(np.where(np.isnan(al),1e9,al),axis=0))
    ok=~np.isnan(dd)
    if ok.sum()==0:  # stray hair in the air: hang it beside its nearest solid neighbour
        q=np.array([U.mean(),V.mean()]); 
        if U.mean()<470 and V.mean()>300: dd=DC(np.clip(V,290,1100))+0*V
        else: yy,xx=np.where(~np.isnan(Db[::4,::4])); j=np.argmin((xx*4-q[0])**2+(yy*4-q[1])**2); dd=np.full(n,Db[yy[j]*4,xx[j]*4])
    else: ii=np.arange(n); dd=np.interp(ii,ii[ok],dd[ok])
    w,m=width(p); k=0 if (np.isfinite(c).mean()>.5 or (U.mean()<460 and V.mean()>440)) else 1; k=2 if V.mean()>1000 else k
    dd=nd.gaussian_filter1d(dd,2.,mode='nearest')-rng.uniform(.000,.010)-(m.mean()/255)*.008; S3.append(unproj(p,dd)); kind.append(k); BR.append(m); WD.append(nd.gaussian_filter1d(w,2,mode='nearest'))
kind=np.array(kind); print('hairs',len(S3),'curtain/back/pile',np.bincount(kind),round(time.time()-T0,1))
# copies round the sides
ax=lambda V:np.stack([((UL(V)+UR(V))/2-512)/450,9.04-DC(V)],-1); C3=[];CB=[];CW=[];CK=[]
def rowof(y): return np.clip(1068-450*y,290,1110)
tr=cKDTree(hv); Jn=list(B['Jn']); J=B['J']; hn,hf_=J[Jn.index('shN')],J[Jn.index('shF')]; nrm=hn-hf_; nrm[1]=0; nrm/=np.linalg.norm(nrm); mid=J[Jn.index('chest')]
for s,k,br,w in zip(S3,kind,BR,WD):
    if k==0:
        V=rowof(s[:,1]); a=ax(V); r=s[:,[0,2]]-a; A=(UR(V)-UL(V))/900; Bz=BD(V)
        for ang in (180,90,-90,135,-135):
            t=np.radians(ang+rng.normal()*6); e=r/np.stack([A,Bz],1); e=np.stack([e[:,0]*np.cos(t)-e[:,1]*np.sin(t),e[:,0]*np.sin(t)+e[:,1]*np.cos(t)],1); g=np.degrees(np.arctan2(e[:,1],e[:,0]))  # 90 = towards the viewer
            if abs(ang)!=180 and not (np.median(e[:,1])<-.02): continue
            if abs(ang)==135 and rng.random()<.5: continue
            if ang==180 and np.median(e[:,1])>.1: continue
            e=e*np.stack([np.where(e[:,1]>.35,.97,.85),np.full(len(e),.97)],1); q=s.copy(); q[:,[0,2]]=a+e*np.stack([A,Bz],1); ku=s[:,1]<1.44; k0=np.argmax(ku); q=q[k0:]; br_,w_=br[k0:],w[k0:]
            if len(q)<4 or not ku.any() or q[-1,1]<-.01: continue
            C3.append(q); CB.append(np.minimum(br_*1.02,235)); CW.append(w_); CK.append(0)
    elif k==1:
        dist,j=tr.query(s); off=np.clip(((s-hv[j])*vn[j]).sum(1),.006,.12); q=s-2*((s-mid)@nrm)[:,None]*nrm; _,j2=tr.query(q); far=np.linalg.norm(q-hv[j2],axis=1); q2=np.where((far<.16)[:,None],hv[j2]+vn[j2]*off[:,None],q); q2=nd.gaussian_filter1d(q2,1.2,axis=0,mode='nearest')
        if np.linalg.norm(np.diff(q2,axis=0),axis=1).max()<.09: C3.append(q2); CB.append(br*.92); CW.append(w); CK.append(1)
    else:
        q=s.copy(); q[:,0]=2*MX-s[:,0]+.02; q[:,2]=2*MZ-s[:,2]-.1; 
        if (np.hypot(q[:,0]/.95,q[:,2]/.86)<1).all(): q[:,1]=np.maximum(mound(q[:,0],q[:,2])+.004,s[:,1]*0); C3.append(q); CB.append(br*.85); CW.append(w); CK.append(2)
print('copies',len(C3),np.bincount(CK))

def cut(L,Bq,Wq,Kq,orig):
    o=[[],[],[],[]]
    for p,b_,w_,k_ in zip(L,Bq,Wq,Kq):
        if orig: u_,_=proj(p); d2=np.linalg.norm(np.diff(u_,axis=0),axis=1)/450
        else: d2=np.full(len(p)-1,.016)
        d3=np.linalg.norm(np.diff(p,axis=0),axis=1); off=(np.hypot(p[:,0]/1.0,p[:,2]/.95)>1.)|(p[:,1]<-.02); j=np.where((d3>np.maximum(4.*d2,.03))|off[1:]|off[:-1])[0]; a=0
        for e_ in np.r_[j,len(p)-1]:
            if e_+1-a>=3: o[0].append(p[a:e_+1]); o[1].append(b_[a:e_+1]); o[2].append(w_[a:e_+1]); o[3].append(k_)
            a=e_+1
    return o
ok_=[i for i,s in enumerate(S3) if not ((lambda u:u[:,0].mean()<222 and u[:,1].mean()<900)(proj(s)[0]))]; S3,BR,WD,kind=[S3[i] for i in ok_],[BR[i] for i in ok_],[WD[i] for i in ok_],kind[ok_]; S3,BR,WD,kind=cut(S3,BR,WD,kind,True); C3,CB,CW,CK=cut(C3,CB,CW,CK,False); bad_=[i for i,s in enumerate(C3) if CK[i]!=1 and s[:,0].max()>.02 or (np.linalg.norm(np.diff(s,axis=0),axis=1).sum()<.05) or (s[:,0].mean()<-.66 and s[:,1].mean()>.35)]; keep_=[i for i in range(len(C3)) if i not in set(bad_)]; C3,CB,CW,CK=[[L[i] for i in keep_] for L in (C3,CB,CW,CK)]; kind=np.array(kind); print('after cutting',len(S3),len(C3)); AL=S3+C3; n0=len(S3); np.savez('work/hair.npz',p=np.concatenate(AL).astype(np.float32),st=np.r_[0,np.cumsum([len(a) for a in AL])],br=np.concatenate(BR+CB).astype(np.float32),w=np.concatenate(WD+CW).astype(np.float32),kind=np.r_[kind,CK],n0=n0)
# dark body of hair
from skimage.measure import marching_cubes; import fast_simplification as fs,xatlas
h=.009; lo=np.array([-1.0,-.02,-.45]); N=((np.array([.12,2.02,.80])-lo)/h).astype(int); X=np.stack(np.meshgrid(*[lo[i]+np.arange(N[i])*h for i in range(3)],indexing='ij'),-1); V=np.clip(1068-450*X[...,1],290,1110); A=(UR(V)-UL(V))/900*np.interp(V,[290,420,560,1000,1060],[.95,.93,.84,.84,.90]); Bz=BD(V)*np.interp(V,[290,420,560],[.92,.92,.86]); c=(UL(V)+UR(V))/2; dx=(X[...,0]-(c-512)/450); dz=X[...,2]-(9.04-DC(V)); F=(np.sqrt((dx/A)**2+(dz/Bz)**2)-1)*np.minimum(A,Bz); yy_=X[...,1]; F=np.where(yy_>1.36,(np.sqrt((dx/A)**2+(dz/Bz)**2+(np.clip(yy_-1.36,0,1)/.325)**2)-1)*np.minimum(A,Bz),F)
lab=B['W'][:, :0]; sg=lambda a,b:(lambda t:np.linalg.norm(hv-(a+t[:,None]*(b-a)),axis=1))(np.clip(((hv-a)@(b-a))/((b-a)@(b-a)),0,1)); jn=lambda k:J[Jn.index(k)]; hd=(np.linalg.norm(hv-jn('skull')*.35-jn('headend')*.65,axis=1)<.20)|((sg(jn('neck')*.75+jn('skull')*.25,jn('skull'))<.17)&(hv[:,0]<-.2)); t2=cKDTree(hv[hd]); nb=np.where((np.abs(F)<.12).ravel())[0]; dq,_=t2.query(X.reshape(-1,3)[nb],distance_upper_bound=.08); H=np.full(F.size,.05); H[nb]=np.minimum(dq,.08)-.022; H=H.reshape(F.shape); H=np.where(X[...,1]<1.02,.05,H); k_=.05; hh=np.clip(.5+.5*(H-F)/k_,0,1); F=H*(1-hh)+F*hh-k_*hh*(1-hh); m=X[...,1]-mound(X[...,0],X[...,2]); keep=mound(X[...,0],X[...,2])>.018; F=np.minimum(F,np.where(keep,m,.05)*.8); F=np.maximum(F,-X[...,1]+.002); F=nd.gaussian_filter(F,1.3)
v,f,_,_=marching_cubes(F,0.); v=v*h+lo; f=f[:,::-1] if (v[f[:,0]]*np.cross(v[f[:,1]],v[f[:,2]])).sum()<0 else f; a,b=fs.simplify(v.astype(np.float32),f.astype(np.int32),target_count=5200,agg=3); a=a.astype(float); vn2=np.zeros_like(a); fn=np.cross(a[b[:,1]]-a[b[:,0]],a[b[:,2]]-a[b[:,0]]); [np.add.at(vn2,b[:,q],fn) for q in range(3)]; vn2/=np.linalg.norm(vn2,axis=1,keepdims=True)+1e-12
at=xatlas.Atlas(); at.add_mesh(a.astype(np.float32),b.astype(np.uint32),vn2.astype(np.float32)); co=xatlas.ChartOptions(); co.max_iterations=3; po=xatlas.PackOptions(); po.resolution=2048; po.padding=6; at.generate(co,po); mm,idx,uv=at[0]; np.savez('work/shell_raw.npz',v=a,f=b)
# new hairs combed from the shoulders and neck over the far side of the head, so the hair has no edge there
va=np.concatenate([hv,a]); na=np.concatenate([vn,vn2]); ta=cKDTree(va); r2=np.random.default_rng(12); H0=np.load('work/hair.npz'); L4=[];n4=0
cand=np.where((va[:,1]>1.56)&(va[:,0]<.02)&(va[:,0]>-.42)&(va[:,2]<.36)&(na[:,2]<.55)&(na[:,1]>-.15))[0]; uz,zz_=proj(np.concatenate([va])); zf,_,_=ras(uz,zz_,np.concatenate([hf,b+len(hv)]),1280,1024); seeds=va[r2.choice(cand,520,replace=False)]
for p in seeds:
    path=[]; v_=np.array([-1.,-.15,.10])+r2.normal(0,.12,3); off=r2.uniform(.004,.016); L_=r2.uniform(.45,1.25); ph=r2.uniform(0,6.3); f1=r2.uniform(16,26); q=p.copy()
    for s_ in np.arange(0,L_,.016):
        dd,jj=ta.query(q,k=6); w_=1/(dd+.004); n_=(na[jj]*w_[:,None]).sum(0); n_/=np.linalg.norm(n_)+1e-9; c_=(va[jj]*w_[:,None]).sum(0)/w_.sum(); h_=(q-c_)@n_; q=q+n_*(off-h_)*.6; path.append(q.copy()); hang=np.clip((q[0]+.12)/-.22,0,1); g_=np.array([-.75*(1-hang)-.06,-.35-1.*hang,.12*(1-hang)]); t_=v_*.55+g_*.75+.16*np.array([np.sin(ph+f1*s_)*.3,0,np.sin(ph+f1*s_)]); t_-=n_*(t_@n_); t_/=np.linalg.norm(t_)+1e-9; v_=t_; q=q+t_*.016
        if q[1]<.12: break
    path=np.array(path); 
    uu_,dd_=proj(path); ii_=np.clip(uu_.astype(int),0,[1023,1279]); seen=(dd_<zf[ii_[:,1],ii_[:,0]]+.004).mean()
    if seen>.12 or ((path[:,0]>-.17)&(path[:,1]<1.52)).any() or path[-1,1]>1.25: continue
    if len(path)>8 and np.isfinite(path).all() and path[:,0].max()<.08: path=nd.gaussian_filter1d(path,1.5,axis=0,mode='nearest'); L4.append(path)
P4=np.concatenate(L4); b4=np.concatenate([np.full(len(x),r2.uniform(120,235))*np.linspace(.8,1,len(x)) for x in L4]); w4=np.concatenate([np.full(len(x),r2.choice([1.2,1.7,2.1,2.4])) for x in L4]); np.savez('work/hair.npz',p=np.concatenate([H0['p'],P4.astype(np.float32)]),st=np.r_[H0['st'],H0['st'][-1]+np.cumsum([len(x) for x in L4])],br=np.concatenate([H0['br'],b4.astype(np.float32)]),w=np.concatenate([H0['w'],w4.astype(np.float32)]),kind=np.r_[H0['kind'],np.full(len(L4),3)],n0=H0['n0']); print('combed',len(L4))
np.savez('work/shell.npz',v=a[mm].astype(np.float32),f=idx.astype(np.int32),uv=uv.astype(np.float32),n=vn2[mm].astype(np.float32)); print('shell',len(idx),'charts',at.chart_count,at.width,round(time.time()-T0,1))
