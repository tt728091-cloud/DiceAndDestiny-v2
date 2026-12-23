"""The Tall Apology, light. -> work/apo_light.npz"""
from apo_rig import *; import apo_rig as rg, fast_simplification as fs, xatlas,time; from scipy.spatial import cKDTree
T0=time.time(); say=lambda *a:print(*a,'%.0fs'%(time.time()-T0),flush=True); D=np.load(W+'apo_hi.npz'); hv,ht=D['v'].astype(float),D['t'].astype(int); BN=np.load(W+'bones.npz'); B1=np.load(W+'body1.npz')
def simp(v,t,n,agg=3): a,b=fs.simplify(v.astype(np.float32),t.astype(np.int32),target_count=int(n),agg=agg); return np.asarray(a,float),np.asarray(b,int)
P=[]
def put(v,t,Wt,reg,gr,uv=None,g='solid'): P.append(dict(v=np.asarray(v,float),t=np.asarray(t,int),W=Wt,r=np.broadcast_to(reg,(len(v),)).astype(int).copy(),g=np.broadcast_to(gr,(len(v),)).astype(float).copy(),uv=uv,k=g))
# --- cloth round the hips first: its shape decides where its bones hang
_q=hv[(hv[:,2]>.78)&(hv[:,2]<1.68)&(hv[:,1]>-.14)][::3]; hipb=_q[B1['wa'][cKDTree(B1['v']).query(_q)[1]]<.1]
def ringr(z,n=72):
    p=hipb[np.abs(hipb[:,2]-z)<.03][:,:2]; th=np.arange(n)*2*np.pi/n; d=np.c_[np.sin(th),-np.cos(th)]; c=A(0,cen(z)); s=((p-c)@d.T).max(0); 
    # hull support -> radius of the convex outline
    r=np.min([s[(np.arange(n)+k)%n]/np.cos(2*np.pi*k/n) for k in range(-16,17)],0); return c,r
cen=lambda z:np.interp(z,[.85,1.2,1.5,1.62],[.235,.27,.325,.33])
ZS=np.linspace(1.548,.78,12); RR=[];CC=[]
for z in ZS: c,r=ringr(z); CC.append(c); RR.append(r)
RR=np.array(RR); CC=np.array(CC)
for i in range(1,len(ZS)): RR[i]=np.maximum(RR[i],RR[i-1]*.945)   # it hangs from the widest place
RR+=.012+np.linspace(0,.010,len(ZS))[:,None]
def ragp(a,z):
    i=np.interp(z,ZS[::-1],np.arange(len(ZS))[::-1]); i0=int(min(i,len(ZS)-2)); f=i-i0; k=(a/(2*np.pi)*72)%72; k0=int(k)%72; g=k-int(k); q=lambda j:RR[j][k0]*(1-g)+RR[j][(k0+1)%72]*g; r=q(i0)*(1-f)+q(i0+1)*f; c=CC[i0]*(1-f)+CC[i0+1]*f; return A(c[0]+np.sin(a)*r,c[1]-np.cos(a)*r,z)
add_rag(ragp); NM=list(B); IX={n:i for i,n in enumerate(NM)}; NB=len(NM); HD=np.array([B[n]['h'] for n in NM]); PAR=np.array([IX[B[n]['p']] if B[n]['p'] else -1 for n in NM]); print('bones',NB)
# --- who moves with what
btree=cKDTree(B1['v']); OWN={}
for k in [k[:-2] for k in BN.files if k.endswith('|v')]:
    b,_,sd=k.rpartition('.'); f=b.split('.')
    if k=='jaw': o='jaw'
    elif b=='hand_center' or f[0]=='metacarpal': o='hand.'+sd
    elif f[0] in('proximal','middle','distal') and len(f)==2: o='%s%d.%s'%(f[1],1 if f[0]=='proximal' else 2,sd)
    else: o='body'
    OWN.setdefault(o,[]).append(BN[k+'|v'].astype(float))
OK_=list(OWN); OT=[cKDTree(np.concatenate(OWN[k])) for k in OK_]
def weights(p):
    n=len(p); Wt=np.zeros((n,NB)); _,j=btree.query(p,k=4); q=B1['rest'][j].mean(1); wa=B1['wa'][j].mean(1); wl=B1['wl'][j].mean(1); u=q[:,2]; tk=np.zeros((n,6)); ed=[UB[k] for k in ks]
    c=np.stack([ss(e-.05,e+.05,u) for e in ed[1:]]+[np.zeros(n)],1); prev=np.ones(n)
    for i in range(6): tk[:,i]=prev-c[:,i] if i<5 else prev; prev=c[:,i] if i<5 else prev
    wt=np.clip(1-wa-wl,0,1); 
    for i,k in enumerate(ks): Wt[:,IX[k]]+=wt*tk[:,i]
    for sd in 'LR':
        m=1 if sd=='L' else -1; s=q[:,0]*m>0; Q=q*A(m,1,1); d=BJ['W']-BJ['E']; k=((Q-BJ['E'])@d)/(d@d); f=ss(-.10,.10,k); up=((Q-BJ['S'])@(BJ['E']-BJ['S']))/((BJ['E']-BJ['S'])@(BJ['E']-BJ['S'])); cl=(1-ss(-.18,.16,up))*.75
        Wt[:,IX['clav.'+sd]]+=s*wa*(1-f)*cl; Wt[:,IX['arm.'+sd]]+=s*wa*(1-f)*(1-cl); Wt[:,IX['fore.'+sd]]+=s*wa*f
        d=BJ['N']-BJ['K']; k=((Q-BJ['K'])@d)/(d@d); f=ss(-.09,.09,k); g=ss(.95,1.07,k); hp=1-ss(-.02,.12,((Q-BJ['H'])@(BJ['K']-BJ['H']))/((BJ['K']-BJ['H'])@(BJ['K']-BJ['H']))); Wt[:,IX['hips']]+=s*wl*(1-f)*hp*.6; Wt[:,IX['thigh.'+sd]]+=s*wl*(1-f)*(1-hp*.6); Wt[:,IX['shin.'+sd]]+=s*wl*f*(1-g); Wt[:,IX['foot.'+sd]]+=s*wl*g
    # hands and jaw follow the nearest bone inside them
    Dm=np.stack([t.query(p)[0] for t in OT],1); hd=np.array([k.split('.')[0] not in('body','jaw') for k in OK_]); dh=Dm[:,hd].min(1); db=Dm[:,~hd].min(1); h=ss(.035,.012,dh)*(wa>.5); 
    for sd in 'LR':  # only past the wrist
        w0=TJ['W.'+sd]; X=unit(B['hand.'+sd]['t']-w0); near_=np.linalg.norm(p-w0,axis=1)<.42; h=np.where(near_&((p[:,0]*(1 if sd=='L' else -1)>-9)),np.maximum(h*0,h),h)
    w=np.exp(-(Dm-Dm[:,hd].min(1)[:,None])/.004)*hd; w/=w.sum(1)[:,None]; al=np.zeros(n)
    for sd in 'LR': w0=TJ['W.'+sd]; X=unit(B['hand.'+sd]['t']-w0); al=np.maximum(al,ss(-.03,.03,(p-w0)@X)*(np.linalg.norm(p-w0,axis=1)<.42)*ss(.05,.03,dh))
    Wt*=(1-al)[:,None]
    for i,k in enumerate(OK_):
        if hd[i]: Wt[:,IX[k]]+=al*w[:,i]
    ji=OK_.index('jaw'); jw=ss(.004,-.004,Dm[:,ji]-Dm[:,OK_.index('body')])*Wt[:,IX['head']]; Wt[:,IX['jaw']]+=jw; Wt[:,IX['head']]-=jw; return Wt
def wchain(p,names,anchor,soft=.5,k2=2):
    """blend between neighbouring chains and along their joints"""
    n=len(p); Wt=np.zeros((n,NB)); Ds=[];Us=[]
    for m in names:
        Q=STR[m]['pts']; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; best=np.full(n,9.); u=np.zeros(n)
        for i in range(len(Q)-1): d=Q[i+1]-Q[i]; x=np.clip((p-Q[i])@d/(d@d),0,1); r=np.linalg.norm(p-Q[i]-x[:,None]*d,axis=1); k=r<best; best=np.where(k,r,best); u=np.where(k,i+x,u)
        Ds.append(best); Us.append(u)
    Ds,Us=np.array(Ds),np.array(Us); o=np.argsort(Ds,0)[:k2]; d=np.take_along_axis(Ds,o,0); w=1/(d+.015)**2; w/=w.sum(0)
    for a in range(k2):
        for j,m in enumerate(names):
            s=o[a]==j; bs=[IX[anchor]]+[IX[b] for b in STR[m]['bones']]; y=np.clip(Us[j]+.5,0,len(bs)-1.001); i0=y.astype(int); f=y-i0; r=np.arange(n)[s]; np.add.at(Wt,(r,np.array(bs)[i0[s]]),(w[a]*(1-f))[s]); np.add.at(Wt,(r,np.array(bs)[i0[s]+1]),(w[a]*f)[s])
    return Wt
one=lambda n,b:(lambda q:(q.__setitem__((slice(None),IX[b]),1.),q)[1])(np.zeros((n,NB)))
# --- skin
a,b=simp(hv,ht,60000,3); a,b=simp(a,b,11000,3); g=1-ss(.0,.5,a[:,2]); 
for sd in 'LR': g=np.maximum(g,ss(.34,.05,np.min([np.linalg.norm(a-A(*J['F'][sd][f][-1]),axis=1) for f in FN],0)))
put(a,b,weights(a),0,g); say('skin',len(b))
# --- the cane is somebody's spine
def box(c,h,Rm,tp=1.):
    s=A([-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]); q=s*h; q[4:,:2]*=tp; return q@Rm.T+c,np.array([[0,2,1],[0,3,2],[4,5,6],[4,6,7],[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7]])
gg=np.random.default_rng(2); L=[]; n=27; ax=unit(CT-CB); cz=np.linalg.norm(CT-CB)
def cyl(p,q,r0,r1,m=7,mid=None):
    a=unit(q-p); x=unit(np.cross(a,A(.3,1,.1))); y=np.cross(a,x); th=np.arange(m)*2*np.pi/m; ring=np.cos(th)[:,None]*x+np.sin(th)[:,None]*y; Rs=[(p,r0),((p+q)/2,mid)] if mid else [(p,r0)]; Rs+=[(q,r1)]; v=np.concatenate([c+ring*r for c,r in Rs]+[[p],[q]]); k=len(Rs); t=[]
    for j in range(k-1):
        for i in range(m): a0,b0=j*m+i,j*m+(i+1)%m; t+=[[a0,b0,b0+m],[a0,b0+m,a0+m]]
    e=k*m; t+=[[e,(i+1)%m,i] for i in range(m)]+[[e+1,(k-1)*m+i,(k-1)*m+(i+1)%m] for i in range(m)]; return v,np.array(t)
for i in range(n):
    f=(i+.5)/n; c=CB+(CT-CB)*(f*1.05+.0)+A(np.sin(i*.5)*.005,np.cos(i*.37)*.005,0); s=np.interp(f,[0,.15,1],[.62,.82,1.12]); h=cz/n*.36; tw=gg.normal(0,.16)+i*.05; Rm=np.array([[np.cos(tw),-np.sin(tw),0],[np.sin(tw),np.cos(tw),0],[0,0,1]]); 
    L.append(cyl(c-ax*h,c+ax*h,.0215*s,.0215*s,7,.0165*s))
    for dr,ln,w in((A(0,1,-.55),.046,.0075),(A(1,.35,.12),.036,.0065),(A(-1,.35,.12),.036,.0065)): d=Rm@unit(dr); L.append(cyl(c+d*.012*s,c+d*ln*s,w*s*1.25,w*s*.5,4))
L.append(cyl(CB-A(0,0,0),CB+ax*.03,.004,.016,6))
cv,ct=join(L); f=np.cross(cv[ct[:,1]]-cv[ct[:,0]],cv[ct[:,2]]-cv[ct[:,0]]); print('cane',len(ct),cv.min(0).round(2),cv.max(0).round(2)); m_=trimesh.Trimesh(cv,ct,process=False); trimesh.repair.fix_normals(m_,multibody=True); put(np.array(m_.vertices),np.array(m_.faces),one(len(cv),'cane'),3,ss(0,1.2,cv[:,2]))
# a cord tied round the cane with small finger bones
M0=trimesh.Trimesh(P[0]['v'],P[0]['t'],process=False); RI=RayMeshIntersector(M0)
def cull(p,rays=60):
    q=RayMeshIntersector(trimesh.Trimesh(*join([(p['v'],p['t']) for p in P]),process=False)); gr=np.random.default_rng(1); a,t=p['v'],p['t']; x=a[t]; nn=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]); nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-12)[:,None]; c=x.mean(1); vis=np.zeros(len(t),bool)
    for i in range(rays): d=gr.standard_normal((len(t),3)); d/=np.linalg.norm(d,axis=1)[:,None]; d*=np.sign((d*nn).sum(1))[:,None]; k=np.where(~vis)[0]; vis[k[~q.intersects_any(c[k]+nn[k]*.002,d[k])]]=True
    w=np.zeros(len(a),bool); w[t[vis]]=True; t2=t[w[t].any(1)]; u,inv=np.unique(t2,return_inverse=True); print('hidden faces',len(t),'->',len(t2)); p['t']=inv.reshape(-1,3); [p.__setitem__(k,p[k][u]) for k in('v','W','r','g')]
for p in P: cull(p)
ns=len(P)
# --- sheets
RC=dict(gown=(.003,.830,.790,.167),hair=(.798,.003,.199,.994)); NV=6
def grid(V,nu,nl): i=np.arange((nu+1)*(nl+1)).reshape(nu+1,nl+1); a,b,c,e=i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel(); return np.r_[np.c_[a,c,b],np.c_[a,e,c]]
nu,nl=56,11; U=np.linspace(0,1,nu+1); LZ=np.linspace(0,1,nl+1); V=np.array([[ragp(u*2*np.pi,1.548-.74*l)+(lambda a:A(np.sin(a),-np.cos(a),0)*(.018*np.sin(a*13+l*2)+.012*np.sin(a*29))*l**.8)(u*2*np.pi) for l in LZ] for u in U]); V[-1]=V[0]
rx,ry,rw,rh=RC['gown']; Ug,Lg=np.meshgrid(U,LZ,indexing='ij'); uv=np.stack([rx+Ug*rw,ry+Lg*rh],-1).reshape(-1,2); t=grid(V,nu,nl); vv=V.reshape(-1,3); wr=wchain(vv,['r%d'%i for i in range(NR)],'hips'); k=(1-ss(.0,.10,Lg.ravel()))[:,None]; wr=wr*(1-k)+one(len(vv),'hips')*k; 
f=np.cross(vv[t[:,1]]-vv[t[:,0]],vv[t[:,2]]-vv[t[:,0]]); 
if (f*(vv[t].mean(1)-A(0,.3,0))*A(1,1,0)).sum()<0: t=t[:,::-1]
put(vv,t,wr,13,Lg.ravel(),uv[t],'sheet'); circ=float(np.linalg.norm(np.diff(V[:,3],axis=0),axis=1).sum()); say('rag',len(t),'round',circ)
def ribbon(C,N_,w,e,Wc,g0=0,g1=1,ln=1.):
    n=len(C); tn=np.gradient(C,axis=0); tn/=np.maximum(np.linalg.norm(tn,axis=1),1e-9)[:,None]; sd=np.cross(tn,N_); sd/=np.maximum(np.linalg.norm(sd,axis=1),1e-9)[:,None]; w=np.broadcast_to(w,(n,))[:,None]; x0,y0,ww,hh=RC['hair']; s=np.linspace(1-ln,1,n); v=np.stack([C-sd*w,C+sd*w],1).reshape(-1,3); a=np.arange(n-1)*2; t=np.concatenate([np.stack([a,a+1,a+3],1),np.stack([a,a+3,a+2],1)]); xa=x0+ww*(e+.04)/NV; xb=xa+ww*.92/NV; uv=np.stack([np.stack([np.full(n,xa),y0+s*hh],1),np.stack([np.full(n,xb),y0+s*hh],1)],1).reshape(-1,2); put(v,t,np.repeat(Wc,2,0),14,np.repeat(g0+(g1-g0)*np.linspace(0,1,n),2),uv[t],'ribbon')
st=cKDTree(M0.triangles_center); FN_=np.array(M0.face_normals); FC=np.array(M0.triangles_center)
def out(p,gap):
    d,i=st.query(p,k=6); nn=FN_[i].mean(0); nn/=np.linalg.norm(nn); h=((p-FC[i])@nn).mean(); return (p+nn*(gap-h) if h<gap and d[0]<.12 else p),nn,h
def grow(p,d,Ln,g,step=.04,G=.30,gap=.012,flo=.4,stop=None,wob=.05):
    C=[p]; N_=[]; o=d/np.linalg.norm(d); L=0; ph=g.uniform(0,6.28); lie=None
    while L<Ln:
        d=d*.82+A(0,0,-1)*G; 
        if p[2]<.03: 
            if lie is None: r=(p-HC)*A(1,1,0); lie=unit(unit(r)+g.normal(0,.55,3)*A(1,1,0))
            lie=unit(lie+np.cross(lie,A(0,0,1))*np.sin(L*7+ph)*.35); d=lie*.6+A(0,0,-.05)
        d=d+A(np.sin(L*8+ph),np.cos(L*6.3+ph),0)*wob; d/=max(np.linalg.norm(d),1e-9); p=p+d*step; p,nn,h=out(p,gap); p[2]=max(p[2],.006+.02*g.random()); C.append(p); N_.append(nn); L+=step
        if stop and stop(p,h): break
    return np.array(C)
def smooth_(C):
    for _ in range(3): C=np.r_[C[:1],C[1:-1]*.4+(C[:-2]+C[2:])*.3,C[-1:]]
    return C
nrm_=lambda x:x/np.linalg.norm(x,axis=1)[:,None]
g=np.random.default_rng(6); locks=0; tri0=sum(len(p['t']) for p in P); hn=['h%d'%i for i in range(NH)]
def res(C,n): L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; x=np.linspace(0,L[-1],n); return np.stack([np.interp(x,L,C[:,k]) for k in range(3)],1),L[-1]
sk=hv[(hv[:,1]<-.50)&(hv[:,2]>1.62)]; ctr=A(0,(sk[:,1].min()+sk[:,1].max())/2,1.80); print('head',sk.min(0).round(2),sk.max(0).round(2),HC.round(2))
def scalp(d): h,i,_=RI.intersects_location((HC+d*.6)[None],-d[None],False) if False else (None,None,None); return None
loc=lambda d:(lambda r:r[0][0] if len(r[0]) else None)(RI.intersects_location((HC+d*.7)[None],-d[None],multiple_hits=False))
for lay,(num,gap,wd) in enumerate(((46,.012,.040),(44,.030,.046),(30,.055,.036))):   # three layers, the last one loose
    for q in range(num):
        x=(q+.5*lay)/num; a=-2.55+5.1*((x*1.0)%1)+g.normal(0,.03); gapc=1.42; dl=np.sign(a-gapc)*.30*np.exp(-((a-gapc)/.36)**2) if lay<2 or abs(a-gapc)>.10 else 0.; sg=np.sign(a) if abs(a)>.02 else 1.; 
        # leave from the parting: crown line running from the brow to the nape
        b=np.interp(abs(a),[0,1.2,2.55],[-.95,-.45,.55]); d0=unit(A(sg*.10,b*1.0-.15,1.0-abs(b)*.35)); p=loc(d0); 
        if p is None: continue
        dr=A(np.sin(a),-np.cos(a)*1.0,-.35)*.35; C=grow(p+d0*gap,dr*1.0,g.uniform(2.35,3.15) if lay<2 else g.uniform(1.6,2.9),g,gap=gap,wob=.07+.03*lay,G=.24+.05*(lay==0)); C=smooth_(C); w_=dl*ss(1.76,1.50,C[:,2]); q_=C-HC; C=HC+np.c_[q_[:,0]*np.cos(w_)-q_[:,1]*np.sin(w_),q_[:,0]*np.sin(w_)+q_[:,1]*np.cos(w_),q_[:,2]]; C2,Ln=res(C,18); o=C2-(HC+A(0,.0,0)); o[:,2]=np.where(C2[:,2]>1.72,o[:,2],0.); o[C2[:,2]<.06]=(0,0,1); o/=np.maximum(np.linalg.norm(o,axis=1),1e-6)[:,None]; an=g.uniform(-.45,.45); o=o*np.cos(an)+np.cross(o,A(0,0,1))*np.sin(an); wc=wchain(C2,hn,'head'); k=(ss(1.56,1.82,C2[:,2]))[:,None]; wc=wc*(1-k)+one(18,'head')*k
        for _ in range(4): wc[1:-1]=(wc[:-2]+wc[1:-1]*2+wc[2:])/4
        wc=wc; ribbon(C2,o,wd*g.uniform(.9,1.4)*np.linspace(.75,1.25,18),int(g.integers(NV)),wc,ln=min(1,Ln/3.1+.02)); locks+=1
for q in range(54):
    a=q*2.39996; th=.12+1.25*((q*.618)%1)**.8; d0=unit(A(np.sin(a)*np.sin(th),-np.cos(a)*np.sin(th)-.25,np.cos(th))); p=loc(d0)
    if p is None or p[1]>-.50: continue
    C=[]; 
    for k in range(7):
        d1=unit(d0+unit(A(np.sin(a),-np.cos(a)*.6,-.9))*k*.17); p=loc(d1)
        if p is None: break
        C.append(p+d1*(.010+.004*g.random()))
    if len(C)<4: continue
    C=smooth_(np.array(C)); o=nrm_(C-HC); ribbon(C,o,g.uniform(.034,.05)*np.linspace(.8,1.15,len(C)),int(g.integers(NV)),one(len(C),'head'),0,.16,ln=.30); locks+=1
nb=0
for q in range(58):   # hair that fell backwards: over the neck, the hump and down the flanks
    x=g.uniform(-.9,.9); p=A(x*.05,g.uniform(-.60,-.34),2.15); h=RI.intersects_location(p[None],A(0,0,-1)[None],multiple_hits=False)[0]
    if not len(h): continue
    d=unit(A(x*1.3,1.,.12)); C=grow(h[0]+A(0,0,.012),d,g.uniform(.55,1.55),g,G=.085+.05*g.random(),gap=.010+.012*g.random(),wob=.13); C=smooth_(C); C2,Ln=res(C,14); o=np.array([out(p_,.0)[1] for p_ in C2]); o=o+A(0,0,.3); o/=np.linalg.norm(o,axis=1)[:,None]; wc=weights(C2); arms=[IX[k] for k in NM if k.split('.')[0] in('arm','fore','hand') or k[:-3] in FN]; wc[:,arms]*=0; wc/=np.maximum(wc.sum(1),1e-6)[:,None]; wc=np.where(wc.sum(1)[:,None]>.5,wc,one(14,'chest')); 
    for _ in range(6): wc[1:-1]=(wc[:-2]+wc[1:-1]*2+wc[2:])/4
    ribbon(C2,o,g.uniform(.026,.050)*np.linspace(1.1,.8,14),int(g.integers(NV)),wc,0,.75,ln=.75); nb+=1
print('locks',locks,'back',nb,'tris',sum(len(p['t']) for p in P)-tri0); say('hair')
# --- one sheet
SC={0:1.,3:1.5}; at=xatlas.Atlas(); order=[]; base=0
for p in P[:ns]:
    v_,t_=p['v'],p['t']; c=v_[t_].mean(1); s0=np.full(len(t_),SC[int(p['r'][0])])
    if p['r'][0]==0:
        s0=np.where(c[:,1]<-.50,np.where(c[:,2]>1.74,.45,1.5),s0); 
        for sd in 'LR': s0=np.where(np.linalg.norm(c-TJ['W.'+sd]-A(.03,-.1,-.14),axis=1)<.25,1.45,s0)
        s0=np.where((c[:,2]>1.0)&(c[:,2]<1.55)&(c[:,1]>.12)&(np.abs(c[:,0])<.4),.6,s0)
    for sc in np.unique(s0): m=np.where(s0==sc)[0]; u,inv=np.unique(t_[m],return_inverse=True); at.add_mesh((smooth(v_[u],lap(len(u),inv.reshape(-1,3)),4 if p['r'][0]==0 else 0)*sc).astype(np.float32),inv.reshape(-1,3).astype(np.uint32)); order.append((base+m,inv.reshape(-1,3)))
    base+=len(t_)
co=xatlas.ChartOptions(); co.max_iterations=4; co.max_cost=8.; co.normal_deviation_weight=1.; co.roundness_weight=.01; po=xatlas.PackOptions(); po.resolution=2048; po.padding=2; po.bilinear=True; po.rotate_charts=True; at.generate(co,po); print('charts',at.chart_count,'use %.2f'%at.utilization,at.width,at.height,at.atlas_count); asp=A(at.width,at.height)/max(at.width,at.height)*A(.790,.822); 
k=min(.790/ (at.width/max(at.width,at.height)),.822/(at.height/max(at.width,at.height))); suv=np.zeros((base,3,2)); S_=A(at.width,at.height)/max(at.width,at.height)*k
for i,(m,ti) in enumerate(order): vm,f,uv=at[i]; f=f.reshape(-1,3); assert (vm[f]==ti).all(); suv[m]=uv[f]*S_+.002
V,T=join([(p['v'],p['t']) for p in P]); cat=lambda k:np.concatenate([p[k] for p in P]); WW=cat('W'); o=np.argsort(-WW,1)[:,:4]; w=np.take_along_axis(WW,o,1); w=np.where(w<.015,0,w); w/=w.sum(1)[:,None]
np.savez(W+'apo_light.npz',v=V,t=T,uv=np.concatenate([suv]+[p['uv'] for p in P[ns:]]),I=o,W=w,r=cat('r'),g=cat('g'),bones=np.array(NM),par=PAR,head=HD,nsolid=base,rc=str(RC),circ=circ,lm=.74,nv=NV,rag=np.array([[ragp(a,z) for z in RZ] for a in RA])); r=cat('r'); say('LIGHT',len(V),'verts',len(T),'tris',{int(i):int((r[T[:,0]]==i).sum()) for i in np.unique(r)})
pal=np.ones((17,3))*.8; pal[3]=(.95,.85,.5); pal[13]=(.7,.35,.3); pal[14]=(.95,.95,1.); sheet([view(V,T,y,8,2.6,(0,-.15,1.15),col=pal[r],ao=True) for y in(90,40,-50,180)],R+'/shot/al.png')
