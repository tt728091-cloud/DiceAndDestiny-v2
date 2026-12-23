"""bones, who holds what, ropes, and the player that turns a pose into every bone for every picture. Each creature's moves.py uses this."""
from k import *; from scipy.spatial.transform import Rotation as Ro; from scipy.sparse import coo_matrix,diags; from scipy.sparse.linalg import splu
FPS=30; rot=lambda a:Ro.from_rotvec(np.radians(np.asarray(a,float))).as_matrix(); RI,UP,FW=np.eye(3); ax=lambda f=0,t=0,r=0:np.array([f,t,r],float)   # f nod forward (+ = towards viewer), t turn, r roll
b=np.load('work/body.npz'); v,f,kd,pt,PN=b['v'],b['f'],b['kd'],b['pt'],list(b['names']); vk=np.zeros(len(v),int); vp=np.zeros(len(v),int); vk[f.ravel()]=np.repeat(kd,3); vp[f.ravel()]=np.repeat(pt,3); _p,_z=proj(v); ZB,_FI,_=ras(_p,_z,f,Q,Q)
def surf(x,y,r=5):
    """front surface depth (world z) at a spot of the drawing"""
    q=ZB[max(int(y)-r,0):int(y)+r+1,max(int(x)-r,0):int(x)+r+1]; q=q[q<1e8]
    if not len(q):
        ys,xs=np.where(ZB<1e8); i=np.argmin((xs-x)**2+(ys-y)**2); return CC[2]-ZB[ys[i],xs[i]]
    return CC[2]-float(np.median(q))
def J(x,y,r=0,z=None):
    """a joint: spot in the drawing, r = how deep under the drawn surface (d-px), or z directly"""
    zz=surf(x,y)-r/K if z is None else z; return unproj(np.array([x,y],float),zz)
class Rig:
    def __init__(s): s.n=[];s.par=[];s.h=[];s.t=[];s.ropes=[];s.zone={};s.only={};s.rad={};s.nov=set()
    def bone(s,n,p,h,t=None,rad=1.,zone=None,hold=True):
        """rad: how fat the limb is, compared with others; zone: only inside this part of the drawing"""
        s.n.append(n); s.par.append(-1 if p is None else s.n.index(p)); s.h.append(np.asarray(h,float)); s.t.append(None if t is None else np.asarray(t,float)); s.rad[n]=rad
        if zone is not None: s.zone[n]=zone
        if not hold: s.nov.add(n)
        return n
    def chain(s,names,p,pts,**k):
        for i,n in enumerate(names): s.bone(n,p if i==0 else names[i-1],pts[i],pts[i+1] if i+1<len(pts) else None,**k)
    def rope(s,name,p,pts,n=6,k=140.,sway=.03,floor=0.,grav=0.,loose=.62,rad=1.,zone=None,hold=True,pin=1,tip=None,pinend=None):
        """a hanging or trailing thing; the first `pin` points follow bone p exactly. pinend: bone that holds the other end (a taut thread)"""
        P=np.array(pts,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.linspace(0,d[-1],n); X=np.stack([np.interp(t,d,P[:,i]) for i in range(3)],1); i0=len(s.n)
        for i in range(n): s.bone(f'{name}.{i}',p if i==0 else f'{name}.{i-1}',X[i],X[i+1] if i+1<n else X[i]+(X[i]-X[i-1])*.02,rad=rad,zone=zone,hold=hold)
        s.ropes.append(dict(name=name,p=p,i0=i0,n=n,X=X,k=k,sway=sway,floor=floor,grav=grav,loose=loose,L=d[-1],pin=pin,pinend=pinend))
    def done(s):
        s.h=np.array(s.h); s.t=np.array([s.h[i] if s.t[i] is None else s.t[i] for i in range(len(s.n))]); s.par=np.array(s.par); s.ix={n:i for i,n in enumerate(s.n)}; s.rid=set(j for r in s.ropes for j in range(r['i0'],r['i0']+r['n'])); print('bones',len(s.n))
    def weights(s,shells={},c=1.,near_shell=True,fix={},spots=[]):
        """heat spreading: every point listens to the nearest bone it may listen to, neighbours agree. shells: part name -> bone or rope that carries it"""
        nb=len(s.n); W=np.zeros((len(v),nb)); body=np.where(vk==0)[0]; X=v[body]; D2=np.full((len(X),nb),1e9); pp=_p[body]
        for j,n in enumerate(s.n):
            if n in s.nov: continue
            a,e=s.h[j],s.t[j]; dd=e-a; w=np.clip((X-a)@dd/(dd@dd+1e-12),0,1); D2[:,j]=np.linalg.norm(X-(a+w[:,None]*dd),axis=1)/s.rad[n]
            if n in s.zone:
                z=s.zone[n]; poly,rng=(z if isinstance(z,dict) else dict(p=z)).get('p'),(z.get('z') if isinstance(z,dict) else None); q=np.zeros((Q,Q),np.uint8); cv2.fillPoly(q,[np.array(poly,np.int32)],1); ins=samp(cv2.dilate(q,np.ones((5,5))).astype(np.float32),pp[:,0],pp[:,1])>.5
                if rng is not None: ins&=(X[:,2]>=rng[0])&(X[:,2]<=rng[1])
                D2[~ins,j]=1e6
        dm=D2.min(1); idx={i:k for k,i in enumerate(body)}; m=np.full(len(v),-1); m[body]=np.arange(len(body)); fb=m[f[kd==0]]; e=np.unique(np.sort(np.r_[fb[:,[0,1]],fb[:,[1,2]],fb[:,[2,0]]],1),axis=0)
        if hasattr(s,'cutedges'): e=e[~s.cutedges(e,D2)]
        l=np.linalg.norm(X[e[:,0]]-X[e[:,1]],axis=1)+1e-4; ar=np.bincount(fb.ravel(),np.repeat(np.linalg.norm(np.cross(X[fb[:,1]]-X[fb[:,0]],X[fb[:,2]]-X[fb[:,0]]),axis=1)/6,3),len(X))+1e-8; we=(ar[e[:,0]]+ar[e[:,1]])/2/l**2; n_=len(X); L=coo_matrix((np.r_[we,we],(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n_,n_)).tocsr(); L=diags(np.asarray(L.sum(1)).ravel())-L; H=c/np.maximum(dm,.004)**2*ar; P=(D2<=dm[:,None]*1.0001+1e-9).astype(float); P/=P.sum(1,keepdims=True); S=splu((L+diags(H)).tocsc()); u=np.unique(P.nonzero()[1]); o=np.zeros((n_,nb)); o[:,u]=S.solve((H[:,None]*P[:,u])); o=np.clip(o,0,None); W[body]=o/np.maximum(o.sum(1,keepdims=True),1e-9)
        from scipy.spatial import cKDTree; T_=cKDTree(X)
        done=[body]; order=sorted(range(len(PN)),key=lambda k_:PN[k_] not in shells)   # named parts first: the small bits may then follow them
        for k_ in order:
            n=PN[k_]
            if k_==0: continue
            i=np.where((vp==k_)&(vk>0))[0]
            if n in shells: done.append(i)
            elif len(done)>1: body=np.concatenate(done); T_=cKDTree(v[body]); done=[body]
            if not len(i): continue
            how=shells.get(n)
            if how is None:
                for poly,h_ in spots: # small bits inside this part of the drawing go with that bone or rope
                    if cv2.pointPolygonTest(np.array(poly,np.float32),tuple(float(q) for q in np.median(_p[i],0)),False)>=0: how=h_; break
            if how is None:   # little bits: move with what they touch
                dd,j=T_.query(v[i]); 
                if near_shell and dd.max()<.12: W[i]=W[body[j]]
                else: q=np.exp(-((dd-dd.min())/.02)**2); W[i]=(W[body[j]]*q[:,None]).sum(0)/q.sum()
            elif isinstance(how,str) and how in s.ix: W[i,s.ix[how]]=1
            elif isinstance(how,dict):   # a strut between two bones: a, b and where each end sits in the drawing
                a_,b_=np.array(how['p'][0],float),np.array(how['p'][1],float); d_=b_-a_; w=np.clip((_p[i]-a_)@d_/(d_@d_),0,1); W[i,s.ix[how['a']]]=1-w; W[i,s.ix[how['b']]]+=w
            elif isinstance(how,(list,tuple,str)):   # nearest among these bones / ropes, soft
                ids=[]; [ids.extend([j for j,q in enumerate(s.n) if q==h or q.startswith(h+'.')]) for h in ([how] if isinstance(how,str) else how)]; dd=[]
                for j in ids: a,e_=s.h[j],s.t[j]; d_=e_-a; w=np.clip((v[i]-a)@d_/(d_@d_+1e-12),0,1); dd.append(np.linalg.norm(v[i]-(a+w[:,None]*d_),axis=1))
                dd=np.array(dd).T; w=1/(dd+.004)**4; w/=w.sum(1,keepdims=True); W[np.ix_(i,ids)]=w
        for fn in fix.values() if isinstance(fix,dict) else fix: fn(W,s)
        whole(W,s)
        I=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,I,1); w/=np.maximum(w.sum(1,keepdims=True),1e-9); s.W=W; s.I,s.w=I,w; dom=I[:,0]; print('held most by',{s.n[j]:int(c) for j,c in zip(*np.unique(dom,return_counts=True)) if c>150}); return W
def whole(W,s,most=70):
    """a small loose piece (a strand, a scrap) belongs to one part only: points held by another bone or rope follow their nearest neighbour of the majority. Otherwise it is pulled long when the two parts move apart"""
    from scipy.sparse.csgraph import connected_components as cc; from scipy.spatial import cKDTree; fam=np.array([q.rsplit('.',1)[0] if i in s.rid else q for i,q in enumerate(s.n)]); u_,fi=np.unique(fam,return_inverse=True); e=np.r_[f[:,[0,1]],f[:,[1,2]]]; n,l=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(len(v),len(v))),directed=False); c=np.bincount(l,minlength=n); d=fi[W.argmax(1)]; k=0; od=np.argsort(l,kind='stable'); st=np.r_[0,np.cumsum(c)]
    for i in np.where((c>=4)&(c<=most))[0]:
        q=od[st[i]:st[i+1]]; g=d[q]; b=np.bincount(g).argmax(); bad=g!=b
        if bad.any() and not bad.all(): W[q[bad]]=W[q[~bad][cKDTree(v[q[~bad]]).query(v[q[bad]])[1]]]; k+=1
    print('small pieces given to one part',k)
def cur(t,*ks):
    """hand-set curve through (time, value) with soft ends"""
    if t<=ks[0][0]: return np.asarray(ks[0][1],float)
    for (a,x),(b_,y) in zip(ks,ks[1:]):
        if t<=b_: q=(t-a)/(b_-a); q=q*q*(3-2*q); return np.asarray(x,float)*(1-q)+np.asarray(y,float)*q
    return np.asarray(ks[-1][1],float)
def between(a,b):
    a=a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12); b=b/(np.linalg.norm(b,axis=-1,keepdims=True)+1e-12); x=np.cross(a,b); c=(a*b).sum(-1); K_=np.zeros(x.shape[:-1]+(3,3)); K_[...,0,1]=-x[...,2];K_[...,0,2]=x[...,1];K_[...,1,0]=x[...,2];K_[...,1,2]=-x[...,0];K_[...,2,0]=-x[...,1];K_[...,2,1]=x[...,0]; return np.eye(3)+K_+K_@K_/np.maximum(1+c,1e-3)[...,None,None]
@njit(cache=True)
def _sim(goal,pin,k,z,grav,fl,L0,start,sub,dt,wet):
    F,N,_=goal.shape; p=goal[0].copy(); w=np.zeros((N,3)); o=np.zeros((F,N,3)); h=dt/sub
    for fr in range(F):
        f0=max(fr-1,0)
        for s in range(sub):
            a=(s+1)/sub; q=p.copy()
            for i in range(N):
                if pin[i]:
                    for c in range(3): p[i,c]=goal[f0,i,c]*(1-a)+goal[fr,i,c]*a
                    continue
                kk=k[f0,i]*(1-a)+k[fr,i]*a; dd=2*z*np.sqrt(kk)+wet[fr]
                for c in range(3):
                    g=goal[f0,i,c]*(1-a)+goal[fr,i,c]*a; acc=kk*(g-p[i,c])-dd*w[i,c]-(grav[fr,i] if c==1 else 0.); w[i,c]+=acc*h; p[i,c]+=w[i,c]*h
            for it in range(10):
                for r in range(len(start)-1):
                    for i in range(start[r],start[r+1]-1):
                        dx=p[i+1,0]-p[i,0];dy=p[i+1,1]-p[i,1];dz=p[i+1,2]-p[i,2]; l=np.sqrt(dx*dx+dy*dy+dz*dz)+1e-9; e=(l-L0[i])/l; a1=0. if pin[i] else .5; a2=1. if pin[i] else .5
                        if pin[i+1]: a1,a2=(0. if pin[i] else 1.),0.
                        p[i,0]+=dx*e*a1;p[i,1]+=dy*e*a1;p[i,2]+=dz*e*a1;p[i+1,0]-=dx*e*a2;p[i+1,1]-=dy*e*a2;p[i+1,2]-=dz*e*a2
                for i in range(N):
                    if not pin[i] and p[i,1]<fl[i]: p[i,1]=fl[i]
            for i in range(N):
                if not pin[i]:
                    for c in range(3): w[i,c]=(p[i,c]-q[i,c])/h
                    if p[i,1]<=fl[i]+1e-4: w[i,0]*=.90; w[i,2]*=.90; w[i,1]=max(w[i,1],0.)
        o[fr]=p
    return o
class Pose:
    """one moment: turn bones, place the body, plant feet"""
    def __init__(s,r): s.r=r; s.a={}; s.m={}; s.w={}; s.ik=[]; s.s={}; s.wm={}; s.free={}
    def turn(s,n,a): s.a[n]=s.a.get(n,np.zeros(3))+np.asarray(a,float)          # degrees round right/up/forward, in the parent's frame
    def world(s,n,a): s.w[n]=np.asarray(a,float)                                 # keep this bone turned like this in the world
    def aim(s,n,d0,d1,mix=1.):
        """turn a bone in the world so that what pointed along d0 in the drawing points along d1"""
        s.w[n]=np.degrees(Ro.from_matrix(between(np.asarray(d0,float)[None],np.asarray(d1,float)[None])[0]).as_rotvec())*mix
    def move(s,n,m): s.m[n]=s.m.get(n,np.zeros(3))+np.asarray(m,float)
    def reach(s,a,b_,end,target,pole,mix=1.): s.ik.append((a,b_,end,np.asarray(target,float),np.asarray(pole,float),mix))   # two-bone limb a,b_ whose far end bone `end` goes to target
    def bend(s,i,ib,ie,d,to,l,pole):
        """which way a knee points: at rest exactly as drawn, and the further the limb goes from there the more towards `pole`"""
        r=s.r; q=pole-d*(pole@d); q=q/(np.linalg.norm(q)+1e-9); e0=r.h[ie]-r.h[i]; d0=e0/(np.linalg.norm(e0)+1e-9); k0=r.h[ib]-r.h[i]; qr=k0-d0*(k0@d0); n_=np.linalg.norm(qr)
        if n_<.02*l: return q
        qr=between(d0[None],d[None])[0]@(qr/n_); a=np.clip((np.linalg.norm(to-e0)/l-.14)/.22,0,1); a=a*a*(3-2*a); th=np.arctan2(np.cross(qr,q)@d,np.clip(qr@q,-1,1)); th=th+2*np.pi if th<-2.4 else th   # the knee swings round the line from hip to foot
        return Ro.from_rotvec(d*th*a).as_matrix()@qr
    def solve(s):
        r=s.r; n=len(r.n); R=np.tile(np.eye(3),(n,1,1)); P=r.h.copy(); S=np.ones((n,3)); ikm={r.ix[q[0]]:q for q in s.ik}; ikb={r.ix[q[1]]:q for q in s.ik}; st={}
        for i in range(n):
            if i in r.rid and i not in [q['i0'] for q in r.ropes]: 
                p=r.par[i]; R[i]=R[p]; P[i]=P[p]+R[p]@(r.h[i]-r.h[p]); continue
            p=r.par[i]; nm=r.n[i]; Rp,Pp=(R[p],P[p]) if p>=0 else (np.eye(3),np.zeros(3)); h0=r.h[p] if p>=0 else np.zeros(3); sc=S[p] if p>=0 else np.ones(3); P[i]=Pp+Rp@((r.h[i]-h0)*sc); 
            if nm in s.m: P[i]=P[i]+s.m[nm]
            R[i]=Rp@rot(s.a[nm]) if nm in s.a else Rp
            if nm in s.w: R[i]=rot(s.w[nm]) if nm not in s.wm else (Ro.from_matrix(R[i])*Ro.from_rotvec((Ro.from_matrix(R[i]).inv()*Ro.from_matrix(rot(s.w[nm]))).as_rotvec()*s.wm[nm])).as_matrix()
            if nm in s.free: m_,R1,P1=s.free[nm]; P[i]=P[i]*(1-m_)+np.asarray(P1)*m_; R[i]=(Ro.from_matrix(R[i])*Ro.from_rotvec((Ro.from_matrix(R[i]).inv()*Ro.from_matrix(R1)).as_rotvec()*m_)).as_matrix()
            if nm in s.s: S[i]=s.s[nm]
            if i in ikm:
                a,b_,e,tg,pole,mix=ikm[i]; ib,ie=r.ix[b_],r.ix[e]; l1=np.linalg.norm(r.h[ib]-r.h[i]); l2=np.linalg.norm(r.h[ie]-r.h[ib]); 
                if mix<1: fk=P[i]+R[i]@(r.h[ie]-r.h[i]); tg=fk*(1-mix)+tg*mix
                d=tg-P[i]; L=np.clip(np.linalg.norm(d),abs(l1-l2)*1.02+1e-4,(l1+l2)*.9985); d=d/(np.linalg.norm(d)+1e-9); co=np.clip((l1*l1+L*L-l2*l2)/(2*l1*L),-1,1); q=s.bend(i,ib,ie,d,tg-P[i],l1+l2,pole); kn=P[i]+d*l1*co+q*l1*np.sqrt(1-co*co); en=P[i]+d*L; R[i]=between((R[i]@(r.h[ib]-r.h[i]))[None],(kn-P[i])[None])[0]@R[i]; st[ib]=(kn,en)
            if i in st: kn,en=st[i]; P[i]=kn; R[i]=between((R[i]@(r.h[r.ix[ikb[i][2]]]-r.h[i]))[None],(en-kn)[None])[0]@R[i]
        return R,P,S
def play(r,T_,fn,loop=False,stiff=None,grav=None,wet=None,goal=None,settle=.8,damp=.38,floor=None):
    """fn(t, pose) sets the pose; ropes swing behind. returns turn, place, size for every bone and picture"""
    nf=int(round(T_*FPS)); cyc=3 if loop else 1; pre=0 if loop else int(settle*FPS); tt=np.arange(nf*cyc+1+pre)/FPS-pre/FPS; F=len(tt); n=len(r.n); R=np.zeros((F,n,3,3)); P=np.zeros((F,n,3)); S=np.ones((F,n,3)); memo={}
    for i,t in enumerate(tt):
        t=t%T_ if loop else max(t,0.); k_=round(t*FPS)
        if k_ not in memo: q=Pose(r); fn(t,q); memo[k_]=q.solve()
        R[i],P[i],S[i]=memo[k_]
    if r.ropes:
        st=[0]; [st.append(st[-1]+q['n']) for q in r.ropes]; N=st[-1]; G=np.zeros((F,N,3)); pin=np.zeros(N,bool); KK=np.zeros((F,N)); GR=np.zeros((F,N)); FL=np.zeros(N); L0=np.zeros(N); w0=2*np.pi*tt/T_*max(1,round(T_/3.)); idx=np.concatenate([np.arange(q['i0'],q['i0']+q['n']) for q in r.ropes])
        for j,q in enumerate(r.ropes):
            a,e=st[j],st[j+1]; pb=r.ix[q['p']]; x=(q['X']-r.h[pb])[None]*S[:,pb][:,None]; G[:,a:e]=P[:,pb][:,None]+np.einsum('fij,fnj->fni',R[:,pb],np.broadcast_to(x,(F,)+x.shape[1:])); s_=np.linspace(0,1,q['n'])
            if q['pinend']: pe=r.ix[q['pinend']]; ge=P[:,pe]+np.einsum('fij,j->fi',R[:,pe],q['X'][-1]-r.h[pe]); G[:,a:e]+=(ge-G[:,e-1])[:,None]*s_[None,:,None]; pin[e-1]=True
            ph=j*2.39996; am=q['sway']*s_**1.3; G[:,a:e]+=np.stack([am*np.sin(w0[:,None]-3.6*s_+ph),am*.35*np.sin(w0[:,None]-3.*s_+ph*1.7),am*.9*np.cos(w0[:,None]-3.6*s_+ph*.6)],2); pin[a:a+q['pin']]=True; KK[:,a:e]=q['k']*(1-q['loose']*s_); GR[:,a:e]=q['grav']; FL[a:e]=q['floor']; L0[a:e-1]=np.linalg.norm(np.diff(q['X'],axis=0),axis=1)
        if goal: G=goal(tt%T_ if loop else np.maximum(tt,0),G,{q['name']:slice(st[j],st[j+1]) for j,q in enumerate(r.ropes)},P,R)
        if stiff: KK*=np.array([stiff(max(t,0)) for t in tt])[:,None]
        if grav: GR+=np.array([grav(max(t,0)) for t in tt])[:,None]
        if floor is not None: FL=np.maximum(FL,floor)
        X=_sim(G,pin,KK,damp,GR,FL,L0,np.array(st),8,1/FPS,np.zeros(F) if wet is None else np.array([wet(max(t,0)) for t in tt],float))
        for j,q in enumerate(r.ropes):
            a,e=st[j],st[j+1]; i0=q['i0']; d0=np.zeros((q['n'],3)); d1=np.zeros((F,q['n'],3)); pb=r.ix[q['p']]
            for i in range(q['n']): lo,hi=max(i-1,0),min(i+1,q['n']-1); d0[i]=q['X'][hi]-q['X'][lo]; d1[:,i]=X[:,a+hi]-X[:,a+lo]
            Rp=R[:,pb][:,None]; rd=np.einsum('faij,aj->fai',np.broadcast_to(Rp,(F,q['n'],3,3)),d0); R[:,i0:i0+q['n']]=between(rd,d1)@Rp; P[:,i0:i0+q['n']]=X[:,a:e]
    if loop: a=nf*(cyc-1); R,P,S=R[a:a+nf+1].copy(),P[a:a+nf+1].copy(),S[a:a+nf+1]; P=P+(P[0]-P[-1])[None]*np.linspace(0,1,nf+1)[:,None,None]**2; R[-1]=R[0]
    else: R,P,S=R[pre:],P[pre:],S[pre:]
    return R,P,S
def skin(r,R,P,S,fr,X=None):
    """the body at one moment (for quick looks)"""
    X=v if X is None else X; o=np.zeros_like(X)
    for k_ in range(4): j=r.I[:,k_]; o+=r.w[:,k_,None]*(P[fr][j]+np.einsum('nij,nj->ni',R[fr][j],(X-r.h[j])*S[fr][j]))
    return o
def film(r,OUT,name='moves',moves=None,cam=(0,4),H=420,n=6,times=None,zoom=1.2):
    from concurrent.futures import ThreadPoolExecutor as TP; rows=[]; lum=np.load('work/vtone.npy') if os.path.exists('work/vtone.npy') else None; lum=lum if lum is not None and len(lum)==len(v) else None
    for m in moves or OUT:
        R,P,S=OUT[m]; F=len(R); fr=[int(round(q*FPS)) for q in times[m]] if times and m in times else [int(round(q)) for q in np.linspace(0,F-1,n+1)[:-1]]+([] if m in('idle','walk') else [F-1]); fr=[min(q,F-1) for q in fr][:n]
        def one(q): X=skin(r,R,P,S,q); X[:,1]=np.where(X[:,1]<.015,.015*np.exp((X[:,1]-.015)/.05),X[:,1]); cm=Cam(cam[0],cam[1],H,span=Q/K*zoom); a,fi,bc,_=clay(X,f,cm); return ((a*(1 if lum is None else np.where(fi>=0,.35+.65*lum[f[fi]].mean(-1),0)))*245).clip(0,255).astype(np.uint8)
        with TP(8) as p: I=list(p.map(one,fr))
        g0=int(Cam(cam[0],cam[1],H,span=Q/K*zoom)(np.zeros((1,3)))[0][0,1]); [q.__setitem__((min(max(g0,0),H-1),slice(None,None,4)),70) for q in I]; rows.append(np.hstack(I))
    Image.fromarray(np.vstack(rows)).save(f'shot/{name}.png')
def tears(r,OUT,more=2.8,least=.07):
    """faces that only join two parts because they touch in the drawing get pulled apart by the moves: find and drop them"""
    far=np.zeros(len(v)); e=np.unique(np.sort(np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],1),axis=0); l0=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1); mx=l0.copy()
    from concurrent.futures import ThreadPoolExecutor as TP; J_=[(m,i) for m in OUT for i in range(0,len(OUT[m][0]),2)]
    def one(a): X=skin(r,*OUT[a[0]],a[1]); return np.linalg.norm(X[e[:,0]]-X[e[:,1]],axis=1),np.linalg.norm(X-v,axis=1)
    with TP(10) as P:
        for l,g_ in P.map(one,J_): np.maximum(mx,l,out=mx); np.maximum(far,g_,out=far)
    bad=(mx>l0*more)&(mx-l0>least); k_=set(map(tuple,e[bad])); n=len(v); key=e[bad][:,0]*n+e[bad][:,1]; F_=np.sort(np.stack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],1),2); d=np.isin(F_[...,0]*n+F_[...,1],key).any(1)&(kd==0)
    if getattr(cfg,'TEARALL',0): w=(mx>l0*4)&(mx-l0>cfg.TEARALL); d|=np.isin(F_[...,0]*n+F_[...,1],e[w][:,0]*n+e[w][:,1]).any(1)   # thin parts (cloth, hair) too, when they are pulled very far
    np.save('work/drop.npy',d)
    # those that can be seen in the drawing stay as loose scraps, each following whichever of its corners moves least
    p_,z_=proj(v); fi=ras(p_,z_,f,Q,Q)[1]; seen=np.bincount(fi[fi>=0],minlength=len(f))>0; hold=np.full(len(f),-1); q=d&seen; hold[q]=f[q][np.arange(q.sum()),far[f[q]].argmin(1)]; np.save('work/hold.npy',hold); print('of these kept as scraps',int(q.sum())); print('faces pulled apart and dropped',int(d.sum()),'area %.3f of %.2f'%(lambda a:(a[d].sum(),a.sum()))(np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)/2)); return d
def save(r,OUT,info):
    global f,kd,pt
    d=tears(r,OUT); f=f[~d]; mv={}
    for k_,(R,P,S) in OUT.items(): mv[k_+'_R'],mv[k_+'_P'],mv[k_+'_S']=R,P,S; Y=np.stack([skin(r,R,P,S,i)[:,1] for i in range(0,len(R),6)]); X=Y.min(1); lo=Y.min(0); q=r.I[:,0]; w_=sorted([(round(float(lo[q==j].min()),3),r.n[j]) for j in np.unique(q)])[:5]; print(k_,len(R),'pictures, lowest point %.3f to %.3f'%(X.min(),X.max()),w_ if X.min()<-.02 else '','fastest joint %.2f'%(np.linalg.norm(np.diff(P,axis=0),axis=2).max()*FPS))
    np.savez('work/moves.npz',**mv); np.savez('work/rig.npz',I=r.I,W=r.w,names=np.array(r.n),par=r.par,head=r.h); info=dict(info); info.update(tx=T[0],ty=T[1],tz=T[2],tilt=TILT,name=cfg.NAME); json.dump(info,open('work/info.json','w'),default=lambda o:np.asarray(o).tolist()); tick('moves saved')
