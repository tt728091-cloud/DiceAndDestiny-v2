"""Draws pen strokes along the real shape of a model and stores, for every spot, how dark it must get before the ink appears there."""
from k import *; import time; from scipy.spatial import cKDTree; from numba import njit,prange
T0=time.time(); say=lambda *a:print(*a,'%.0fs'%(time.time()-T0),flush=True)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x)-a)/(b-a),0,1))
OFF=10.  # regions live 10 m apart so a brush never paints through to the next part
def sh(p,r): q=np.array(p,float); q[:,0]+=OFF*np.asarray(r); return q
@njit(cache=True)
def raster(uv,N,tid,ba):
    for f in range(len(uv)):
        a,b,c=uv[f,0]*N-.5,uv[f,1]*N-.5,uv[f,2]*N-.5; d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(d)<1e-12: continue
        x0,x1=int(np.floor(min(a[0],b[0],c[0])))-1,int(np.ceil(max(a[0],b[0],c[0])))+1; y0,y1=int(np.floor(min(a[1],b[1],c[1])))-1,int(np.ceil(max(a[1],b[1],c[1])))+1
        ee=1.2/np.sqrt(abs(d))
        for y in range(max(y0,0),min(y1,N-1)+1):
            for x in range(max(x0,0),min(x1,N-1)+1):
                v=((x-a[0])*(c[1]-a[1])-(y-a[1])*(c[0]-a[0]))/d; w=((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]))/d; u=1-v-w; m=min(u,v,w)
                if m>=-1e-6: tid[y,x]=f; ba[y,x,0]=u; ba[y,x,1]=v; ba[y,x,2]=w; ba[y,x,3]=9.
                elif m>-ee and ba[y,x,3]<m and tid[y,x]<0 or (m>-ee and ba[y,x,3]<m and ba[y,x,3]<0): tid[y,x]=f; ba[y,x,0]=u; ba[y,x,1]=v; ba[y,x,2]=w; ba[y,x,3]=m
def flow(v,t,n,pr,wp=.35,it=10):
    """pen direction: along folds and muscles where the shape says so, else along the limb"""
    e=np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]; e=np.r_[e,e[:,::-1]]; d=v[e[:,1]]-v[e[:,0]]; L2=(d*d).sum(1)+1e-14; k=((n[e[:,1]]-n[e[:,0]])*d).sum(1)/L2; u=d/np.sqrt(L2)[:,None]; M=np.zeros((len(v),3,3)); c=np.bincount(e[:,0],minlength=len(v))+1e-9
    for i in range(3):
        for j in range(3): M[:,i,j]=np.bincount(e[:,0],k*u[:,i]*u[:,j],len(v))/c
    # tangent frame
    M=np.nan_to_num(M); pr=np.nan_to_num(pr); n=np.nan_to_num(n); an_=np.linalg.norm(n,axis=1)<.5; n=np.where(an_[:,None],A(0,0,1),n)
    a=np.where(np.abs(n[:,[2]])<.9,A(0,0,1),A(1,0,0)); x=np.cross(a,n); x/=np.linalg.norm(x,axis=1)[:,None]; y=np.cross(n,x); F=np.stack([x,y],2); m=np.einsum('nia,nij,njb->nab',F,M,F); w,V=np.linalg.eigh(m); s=np.abs(w[:,0])<np.abs(w[:,1]); mn=np.where(s[:,None],V[:,:,0],V[:,:,1]); an=np.abs(np.abs(w[:,1])-np.abs(w[:,0])); an=np.clip(an/np.percentile(an,85),0,1); dm=np.einsum('nia,na->ni',F,mn)
    p=pr-n*(pr*n).sum(1)[:,None]; pl=np.linalg.norm(p,axis=1); p/=np.maximum(pl,1e-6)[:,None]; TT=dm[:,:,None]*dm[:,None,:]*an[:,None,None]+p[:,:,None]*p[:,None,:]*(wp*np.clip(pl*2,0,1))[:,None,None]; L=lap(len(v),t); X=np.nan_to_num(TT).reshape(-1,9)
    for _ in range(it): X=X*.4+(L@X)*.6
    w,V=np.linalg.eigh(X.reshape(-1,3,3)); f=V[:,:,2]; f=f-n*(f*n).sum(1)[:,None]; f/=np.maximum(np.linalg.norm(f,axis=1),1e-9)[:,None]; s=np.sign((f*pr).sum(1)); return f*np.where(s==0,1,s)[:,None]
def trace(seed,v,n,f,tr,r,steps,h,wob,g):
    """follow the direction both ways from each seed. returns pos (S,2*steps+1,3), dir, vertex"""
    S=len(seed); K=2*steps+1; P=np.zeros((S,K,3),np.float32); D_=np.zeros((S,K,3),np.float32); J=np.zeros((S,K),np.int32); ok=np.ones((S,K),bool); a=g.normal(0,wob,S)
    for sg in(1,-1):
        p=v[seed].copy(); j=seed.copy(); d=f[j]*sg; al=np.ones(S,bool); aa=a.copy()
        for k in range(steps+1):
            i=steps+sg*k; P[:,i]=p; D_[:,i]=d*sg; J[:,i]=j; ok[:,i]=al
            if k==steps: break
            aa=aa*.9+g.normal(0,wob*.35,S); nn=n[j]; q=d*np.cos(aa)[:,None]+np.cross(nn,d)*np.sin(aa)[:,None]; p2=p+q*h; dist,j2=tr.query(sh(p2,r[j]),workers=-1); al=al&(dist<h*3.2)&(r[j2%len(r)]==r[j]); j2=np.where(al,j2,j); o=((p2-v[j2])*n[j2]).sum(1); p2=p2-n[j2]*o[:,None]; nd=f[j2]; nd=nd*np.sign((nd*d).sum(1)+1e-9)[:,None]; al=al&((nd*d).sum(1)>.55); p=np.where(al[:,None],p2,p); d=np.where(al[:,None],nd,d); j=j2
    return P,D_,J,ok
@njit(cache=True)
def choose(P,N_,ok,mid,rad,minl,maxl,cell,lev,HT,NX,SP,SN,SL,cnt,lo,hi):
    """keep strokes that stay clear of the ones already drawn; cut them short where they would run into another"""
    S,K=ok.shape; M=len(HT)
    for s in range(S):
        a=mid; b=mid; 
        for sg in(1,-1):
            for k in range(0,maxl[s]+1):
                i=mid+sg*k
                if i<0 or i>=K or not ok[s,i]: break
                p=P[s,i]; hit=False; c0=int(np.floor(p[0]/cell)); c1=int(np.floor(p[1]/cell)); c2=int(np.floor(p[2]/cell)); R2=rad[s]*rad[s]*(1. if k<2 else .30)
                for x in(-1,0,1):
                    for y in(-1,0,1):
                        for z in(-1,0,1):
                            q=HT[((c0+x)*73856093^(c1+y)*19349663^(c2+z)*83492791)%M]
                            while q>=0:
                                dx=SP[q,0]-p[0];dy=SP[q,1]-p[1];dz=SP[q,2]-p[2]
                                if dx*dx+dy*dy+dz*dz<R2 and SN[q,0]*N_[s,i,0]+SN[q,1]*N_[s,i,1]+SN[q,2]*N_[s,i,2]>.1: hit=True; break
                                q=NX[q]
                            if hit: break
                        if hit: break
                    if hit: break
                if hit: break
                if sg==1: b=i
                else: a=i
        lo[s]=a; hi[s]=b
        if b-a<minl: lo[s]=0; hi[s]=-1; continue
        for i in range(a,b+1):
            q=cnt[0]
            if q>=len(SP): return
            p=P[s,i]; SP[q]=p; SN[q]=N_[s,i]; SL[q]=s; h=((int(np.floor(p[0]/cell)))*73856093^(int(np.floor(p[1]/cell)))*19349663^(int(np.floor(p[2]/cell)))*83492791)%M; NX[q]=HT[h]; HT[h]=q; cnt[0]+=1
class Pen:
    def __init__(s,v,t,n,r,seed=1): s.v,s.t,s.n,s.r=v,t,n,r; s.tr=cKDTree(sh(v,r)); s.g=np.random.default_rng(seed); a=np.zeros(len(v)); f=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1)/6; [np.add.at(a,t[:,k],f) for k in range(3)]; s.a=a
    def strokes(s,f,levels,h=.004,steps=36,dens=None,cap=6000000,K=1.):
        """K = how coarse the pen is. levels: (spacing, tone from, tone to, tries per spacing^2, min length, max length in steps). spacing scales with dens per point"""
        dens=np.ones(len(s.v)) if dens is None else dens; HT=np.full(1<<22,-1,np.int32); NX=np.zeros(cap,np.int32); SP=np.zeros((cap,3),np.float32); SN=np.zeros((cap,3),np.float32); SL=np.zeros(cap,np.int32); cnt=np.zeros(1,np.int64); out=[]
        h=h*K**.8
        for li,(sp,p0,p1,tries,mn,mx) in enumerate(levels):
            sp=sp*K; mx=max(int(mx/K**.25),mn+2)
            w=s.a/(sp*dens)**2; nn=int(w.sum()*tries/ (mx*.35*h/sp)); nn=min(nn,170000); seed=s.g.choice(len(s.v),nn,p=w/w.sum()); st=min(steps,mx); P,D_,J,ok=trace(seed,s.v,s.n,f,s.tr,s.r,st,h,.10,s.g); N_=s.n[J].astype(np.float32); lo=np.zeros(nn,np.int64); hi=np.zeros(nn,np.int64); ml=np.maximum(mn,(s.g.random(nn)**1.4*mx).astype(np.int64)); P2=P.copy(); P2[...,0]+=OFF*s.r[seed][:,None]
            choose(P2,N_,ok,st,(sp*dens[seed]).astype(np.float64),mn,ml,.034*K,li,HT,NX,SP,SN,SL,cnt,lo,hi); k=np.where(hi>=lo)[0]; pr=p0+(p1-p0)*s.g.random(len(k)); n_=hi[k]-lo[k]+1; tot=n_.sum(); idx=np.repeat(np.arange(len(k)),n_); of=np.arange(tot)-np.repeat(np.r_[0,np.cumsum(n_)[:-1]],n_); i=lo[k][idx]+of; S_=k[idx]; x=of/np.maximum(n_[idx]-1,1); out.append(dict(p=P[S_,i],d=D_[S_,i],n=N_[S_,i],r=s.r[seed][S_],pr=pr[idx],x=x,ln=n_[idx]*h)); say('  level',li,'tried',nn,'kept',len(k),'points',tot)
        return {k:np.concatenate([o[k] for o in out]) for k in out[0]}
def threshold(tp,tn,tr_,st,width,grow=.5,K=6,h=.004,P=1.):
    """tone at which ink shows at each texel, from the strokes near it"""
    h=h*P**.8; kt=cKDTree(sh(st['p'],st['r'])); T=np.full(len(tp),2.,np.float32); CH=1500000
    def job(a):
        b=min(a+CH,len(tp)); d,i=kt.query(sh(tp[a:b],tr_[a:b]),k=K,distance_upper_bound=.011*P,workers=4); m=i<len(st['p']); i=np.where(m,i,0); e=tp[a:b,None]-st['p'][i]; al=(e*st['d'][i]).sum(2); e=e-st['d'][i]*al[...,None]; r=np.linalg.norm(e,axis=2); x=st['x'][i]; w=width(st,i)*np.sin(np.pi*np.clip(x*.94+.03,0,1))**.65; q=st['pr'][i]+grow*r/np.maximum(w,1e-5); q=np.where(m&(np.abs(al)<h*.8)&((tn[a:b,None]*st['n'][i]).sum(2)>.0),q,2.); T[a:b]=q.min(1)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex: list(ex.map(job,range(0,len(tp),CH)))
    return T
def noise_t(N,f,seed,oct=4):
    """cloud that repeats without a seam, 0..1"""
    g=np.random.default_rng(seed); o=np.zeros((N,N),np.float32); a=1.
    for k in range(oct): m=int(f*2**k)+1; q=np.tile(g.random((m,m)).astype(np.float32),(3,3)); o+=a*np.asarray(Image.fromarray(q).resize((3*N,3*N),Image.BICUBIC))[N:2*N,N:2*N]; a*=.5
    o-=o.min(); return o/o.max()
def noise2(N,f,seed,oct=4):
    """smooth tileable-ish cloud, 0..1"""
    g=np.random.default_rng(seed); from scipy.ndimage import zoom; o=np.zeros((N,N),np.float32); a=1.
    for k in range(oct): m=int(f*2**k)+3; q=g.random((m,m)).astype(np.float32); im=Image.fromarray(q).resize((N,N),Image.BICUBIC); o+=a*np.asarray(im); a*=.5
    o-=o.min(); return o/o.max()
@njit(parallel=True,cache=True)
def vnoise(p,f,s):
    """cloud noise in space, about -1..1"""
    o=np.zeros(len(p),np.float32)
    for i in prange(len(p)):
        x,y,z=p[i,0]*f,p[i,1]*f,p[i,2]*f; X=int(np.floor(x));Y=int(np.floor(y));Z=int(np.floor(z)); x-=X;y-=Y;z-=Z; x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z); r=0.
        for a in range(2):
            for b in range(2):
                for c in range(2):
                    h=((X+a)*374761393+(Y+b)*668265263+(Z+c)*1442695041+s*1274126177)&0xffffffff; h=((h^(h>>13))*1274126177)&0xffffffff; h=h^(h>>16); r+=(h/2147483648.-1)*(x if a else 1-x)*(y if b else 1-y)*(z if c else 1-z)
        o[i]=r
    return o
