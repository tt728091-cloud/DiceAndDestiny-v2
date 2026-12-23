"""The Drowned Regent, light: one mesh, one texture sheet, fewer bones. -> work/regent_light.npz"""
from k import *; import json, fast_simplification as fs, xatlas, time; from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components
sys.path.insert(0,os.path.dirname(R)+'/regent/tools'); import rig
T0=time.time(); D=dict(np.load(W+'regent_parts.npz')); BN=[str(x) for x in D['bones']]; NM=list(rig.NAMES); mp=np.array([NM.index(b) for b in BN])
for k in list(D):
    if k.endswith('|I'): D[k]=mp[D[k]]
HD=np.array([rig.B[n]['h'] for n in NM]); TL=np.array([rig.B[n]['t'] for n in NM]); PAR=np.array([NM.index(rig.B[n]['p']) if rig.B[n]['p'] else -1 for n in NM])
REG=dict(skin=0,meat=1,eyes=2,bone=3,teeth=4,claws=5,crown=6,bowl=7,roots=8,brass=9,orb=10,water=11,cape=12,gown=13,hair=14,kelp=15,chain=16)
P=[]  # v,t,uv(per corner or None),I,W,region(per vertex),grad(per vertex),group
def put(v,t,I,Wt,reg,gr,uv=None,g='solid'): P.append(dict(v=np.asarray(v,float),t=np.asarray(t,int),I=np.asarray(I,int),W=np.asarray(Wt,float),r=np.broadcast_to(reg,(len(v),)).astype(int).copy(),g=np.broadcast_to(gr,(len(v),)).astype(float).copy(),uv=uv,k=g))
def simp(v,t,n,agg=3):
    if len(t)<=n: return v,t
    a,b=fs.simplify(v.astype(np.float32),t.astype(np.int32),target_count=int(n),agg=agg); return np.asarray(a,float),np.asarray(b,int)
part=lambda n:[D[n+'|'+k] for k in('v','t','I','W')]
def sub(n,lo,hi):
    v,t,I,Wt=part(n); m=(t>=lo).all(1)&(t<hi).all(1); return v[lo:hi].astype(float),t[m]-lo,I[lo:hi],Wt[lo:hi]
def near(v,s): return cKDTree(s).query(v)[1]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# --- flesh
v,t,I,Wt=part('flesh'); a,b=simp(v,t,8200); j=near(a,v); 
tips=np.array([HD[i] for i,n in enumerate(NM) if n[:-3] in('index','middle','ring','little','thumb') and n[-3] in '23']); dt=cKDTree(tips).query(a)[0]; g=np.maximum(1-ss(.0,.26,dt),1-ss(.05,.55,a[:,2])); put(a,b,I[j],Wt[j],REG['skin'],g)
# --- what is under it
o=0
for n,c,k in(('meat',6616,1300),('eyes',704,240),('bone',816,300),('bone',190,90),('teeth',2546,1500),('claws',2290,900)):
    v,t,I,Wt=sub('gore',o,o+c); o+=c; a,b=simp(v,t,k,2 if n!='teeth' else 6); j=near(a,v); put(a,b,I[j],Wt[j],REG[n],0. if n!='claws' else 1.)
o=0
for n,c,k in(('crown',7217,4200),('bowl',3486,1200)):
    v,t,I,Wt=sub('metal',o,o+c); o+=c
    if n=='crown' and os.path.exists(W+'regent_mid.npz'): q_=np.load(W+'regent_mid.npz'); mk=q_['r'][q_['t'][:,0]]==6; uu_,ii_=np.unique(q_['t'][mk],return_inverse=True); a,b=simp(v,t,4200,2)
    else: a,b=simp(v,t,k,3)
    j=near(a,v); put(a,b,I[j],Wt[j],REG[n],ss(a[:,2].min(),a[:,2].max(),a[:,2]))
# --- tentacles
v,t,I,Wt=part('roots'); a,b=simp(v,t,10000,3); j=near(a,v); g=np.zeros(len(a)); best=np.full(len(a),9.)
for s in rig.STR.values():
    if s['kind']!='root': continue
    q=s['pts']; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    for i in range(len(q)-1): d=q[i+1]-q[i]; x=np.clip((a-q[i])@d/(d@d),0,1); r=np.linalg.norm(a-q[i]-x[:,None]*d,axis=1); m=r<best; best=np.where(m,r,best); g=np.where(m,(L[i]+x*(L[i+1]-L[i]))/L[-1],g)
# tentacles bend smoothly over the bones that are kept
kpr=lambda n:int(n.rsplit('.',1)[1])%2==0
Ir=I[j].copy(); Wr=Wt[j].copy().astype(float); best=np.full(len(a),9.); 
own=np.array([NM[i] for i in Ir[np.arange(len(a)),Wr.argmax(1)]])
for nm,s in rig.STR.items():
    if s['kind']!='root': continue
    m=np.array([o.rsplit('.',1)[0]==nm for o in own]); 
    if not m.any(): continue
    q=s['pts']; bs=[b for b in s['bones'] if kpr(b)]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; c=[]; 
    for b_ in bs: i=int(b_.rsplit('.',1)[1]); c.append((L[i]+L[min(i+2,len(L)-1)])/2)
    c=np.array(c); p_=a[m]; bd_=np.full(len(p_),9.); u=np.zeros(len(p_))
    for i in range(len(q)-1): d=q[i+1]-q[i]; x=np.clip((p_-q[i])@d/(d@d),0,1); r=np.linalg.norm(p_-q[i]-x[:,None]*d,axis=1); k=r<bd_; bd_=np.where(k,r,bd_); u=np.where(k,L[i]+x*(L[i+1]-L[i]),u)
    y=np.interp(u,c,np.arange(len(c))); i0=np.minimum(np.floor(y).astype(int),len(c)-1); i1=np.minimum(i0+1,len(c)-1); f=y-i0; ix=np.array([NM.index(b) for b in bs]); an_=u<c[0]; pa=NM.index(s['anchor']) if s['anchor'] in NM else ix[0]; I4=np.zeros((len(p_),4),int); W4=np.zeros((len(p_),4)); I4[:,0]=ix[i0]; I4[:,1]=ix[i1]; W4[:,0]=1-f; W4[:,1]=f; z=np.clip((c[0]-u)/max(c[0],1e-6),0,1)*.35; I4[:,2]=pa; W4*=(1-z)[:,None]; W4[:,2]=z; Ir[m]=I4; Wr[m]=W4
put(a,b,Ir,Wr,REG['roots'],g)
# --- hanging weights and shackles
pl=np.load(RW+'place.npz'); o=0; v,t,I,Wt=part('orn'); lo={n:len(np.load(RW+n+'_low.npz')['v']) for n in set(pl['mesh'].tolist())}; print('orn',sum(lo[n] for n in pl['mesh'].tolist()),len(v)); kk=0
for n in pl['mesh'].tolist():
    c=lo[n]
    if n[0]=='w' or n=='cuff': vv,tt,Ii,Ww=sub('orn',o,o+c); a,b=simp(vv,tt,150 if n=='cuff' else 110,8); j=near(a,vv); put(a,b,Ii[j],Ww[j],REG['brass'],0.); kk+=1
    o+=c
print('pendants',kk)
# --- orb, water
def ball(c,r,n=16,m=10):
    th=np.linspace(0,np.pi,m+1); ph=np.arange(n)*2*np.pi/n; v=[c+A(0,-r,0)]+[c+A(r*np.sin(a)*np.cos(p),-r*np.cos(a),r*np.sin(a)*np.sin(p)) for a in th[1:-1] for p in ph]+[c+A(0,r,0)]; t=[(0,1+j,1+(j+1)%n) for j in range(n)]
    for i in range(m-2):
        for j in range(n): a,b,q,e=1+i*n+j,1+i*n+(j+1)%n,1+(i+1)*n+j,1+(i+1)*n+(j+1)%n; t+=[(a,q,b),(b,q,e)]
    l=len(v)-1; t+=[(l,1+(m-2)*n+(j+1)%n,1+(m-2)*n+j) for j in range(n)]; return np.array(v),np.array(t)
v0=D['orb|v']; c=(v0.min(0)+v0.max(0))/2; v,t=ball(c,.064); 
f=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); t=np.where(((v[t].mean(1)-c)*f).sum(1)[:,None]>0,t,t[:,::-1]); one=lambda n,b:(np.tile([NM.index(b),0,0,0],(n,1)),np.tile([1.,0,0,0],(n,1))); orbc=c; put(v,t,*one(len(v),'orb'),REG['orb'],0.)
w=D['water|v']; c=(w.min(0)+w.max(0))/2; r=(w[:,0].max()-w[:,0].min())/2; n=20; v=np.r_[[c],c+np.c_[r*np.cos(np.arange(n)*2*np.pi/n),r*np.sin(np.arange(n)*2*np.pi/n),np.zeros(n)]]; put(v,[(0,1+j,1+(j+1)%n) for j in range(n)],*one(n+1,'bowl'),REG['water'],0.)
# --- throw away what can never be seen
def cull(names,rays=56):
    M=trimesh.Trimesh(*join([(p['v'],p['t']) for p in P]),process=False); q=RayMeshIntersector(M); gg=np.random.default_rng(1); before=after=0
    for p in P:
        if REGN[p['r'][0]] not in names: continue
        a,t=p['v'],p['t']; x=a[t]; nn=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]); nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-12)[:,None]; c=x.mean(1); vis=np.zeros(len(t),bool)
        for i in range(rays): d=gg.standard_normal((len(t),3)); d/=np.linalg.norm(d,axis=1)[:,None]; d*=np.sign((d*nn).sum(1))[:,None]; k=np.where(~vis)[0]; vis[k[~q.intersects_any(c[k]+nn[k]*.0025,d[k])]]=True
        w=np.zeros(len(a),bool); w[t[vis]]=True; vis=w[t].any(1); before+=len(t); after+=vis.sum(); t=t[vis]; u,inv=np.unique(t,return_inverse=True); p['t']=inv.reshape(-1,3); [p.__setitem__(k,p[k][u]) for k in('v','I','W','r','g')]
    print('culled',before,'->',after)
REGN={v:k for k,v in REG.items()}; cull(('skin','meat','bone','crown','bowl','teeth','eyes','claws','roots'))
nsolid=len(P)
# --- sheets: robe and skirt as plain grids, the rags are drawn (cut out in the picture)
RC=dict(cape=(.003,.797,.790,.200),gown=(.798,.003,.199,.500),hair=(.798,.508,.199,.340),chain=(.798,.852,.199,.030),kelp=(.798,.886,.199,.050))
def sheet_(n,nu,nl,flip):
    d=np.load(RW+n+'_hi.npz'); cv=d['v'].astype(float); q=d['vuv'].astype(float); circ=float(d['circ']); tr=cKDTree(q); lm=q[:,1].max(); U,L=np.meshgrid(np.linspace(.0,1,nu+1),np.linspace(0,1,nl+1)**1.0,indexing='ij'); X=np.c_[U.ravel()*circ,L.ravel()*lm]; dd,i=tr.query(X,k=5); w=1/(dd+1e-3)**2; w/=w.sum(1)[:,None]; v=(cv[i]*w[...,None]).sum(1); miss=dd[:,0]>.05
    v=v.reshape(nu+1,nl+1,3); ms=miss.reshape(nu+1,nl+1)
    for a in range(nu+1):  # carry on past holes and rags in a straight line
        for b in range(1,nl+1):
            if ms[a,b]: s=v[a,b-1]-v[a,max(b-2,0)]; s=s if np.linalg.norm(s)>1e-4 else A(0,0,-lm/nl); s=s*.5+A(0,0,-1)*lm/nl*.5; v[a,b]=v[a,b-1]+s/np.linalg.norm(s)*lm/nl
    for a in range(nu+1):  # gaps with cloth below them are bridged
        k=np.where(~ms[a])[0]
        if len(k)>1:
            for b in range(k[0],k[-1]):
                if ms[a,b]: lo=k[k<b].max(); hi=k[k>b].min(); f=(b-lo)/(hi-lo); v[a,b]=v[a,lo]*(1-f)+v[a,hi]*f
    for _ in range(6): v[1:-1,1:-1]=np.where(ms[1:-1,1:-1,None],(v[:-2,1:-1]+v[2:,1:-1]+v[1:-1,:-2]+v[1:-1,2:])/4,v[1:-1,1:-1])
    if n=='gown': v[-1]=v[0]=(v[0]+v[-1])/2
    print(n,'missing %.2f'%miss.mean(),'length',lm,'circ',circ); v=v.reshape(-1,3); I,Wt=rig.w_cloth(n,v); ids=np.arange((nu+1)*(nl+1)).reshape(nu+1,nl+1); a,b,c,e=ids[:-1,:-1].ravel(),ids[1:,:-1].ravel(),ids[1:,1:].ravel(),ids[:-1,1:].ravel(); t=np.r_[np.c_[a,b,c],np.c_[a,c,e]]
    x0,y0,ww,hh=RC[n]; uv=np.stack([x0+U*ww,y0+L*hh],-1) if not flip else np.stack([x0+L*ww,y0+U*hh],-1); m=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1)>1e-9; t=t[m]
    f=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); o=v[t].mean(1)*A(1,1,0)-A(0,.05,0); s=(f*o).sum()
    if s<0: t=t[:,::-1]
    put(v,t,I,Wt,REG[n],L.ravel(),uv.reshape(-1,2)[t],'sheet'); return v
sheet_('cape',44,18,False); sheet_('gown',36,9,True)
# --- ribbons: hair, weed, chains
def ribbon(C,N_,w,uvr,I,Wt,reg,g0=0,g1=1,cross=False):
    n=len(C); tn=np.gradient(C,axis=0); tn/=np.linalg.norm(tn,axis=1)[:,None]; sd=np.cross(tn,N_); sd/=np.maximum(np.linalg.norm(sd,axis=1),1e-9)[:,None]; w=np.broadcast_to(w,(n,))[:,None]; x0,y0,ww,hh=uvr; s=np.linspace(0,1,n)
    for S_ in((sd,np.cross(tn,sd)) if cross else (sd,)):
        v=np.stack([C-S_*w,C+S_*w],1).reshape(-1,3); a=np.arange(n-1)*2; t=np.concatenate([np.stack([a,a+1,a+3],1),np.stack([a,a+3,a+2],1)]); uv=np.stack([np.stack([x0+s*ww,np.full(n,y0)],1),np.stack([x0+s*ww,np.full(n,y0+hh)],1)],1).reshape(-1,2); put(v,t,np.repeat(I,2,0),np.repeat(Wt,2,0),reg,np.repeat(g0+(g1-g0)*s,2),uv[t],'ribbon')
v,t,I,Wt=part('hair'); c,l=connected_components(sparse.coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),(len(v),len(v))),directed=False); st=np.r_[0,np.where(np.diff(l))[0]+1,len(v)]; print('strands',c,len(st)-1)
S_=[]
for a,b in zip(st[:-1],st[1:]):
    C=(v[a:b:2]+v[a+1:b:2]).astype(float)/2; S_.append((C,I[a:b:2],Wt[a:b:2]))
ln=np.array([np.linalg.norm(np.diff(s[0],axis=0),axis=1).sum() for s in S_]); mid=np.array([np.r_[s[0][0],s[0][len(s[0])//2],s[0][-1]] for s in S_]); g=np.random.default_rng(5); order=np.argsort(-ln*(1+g.random(len(ln))*.5)); chosen=[]; tree=[]
for i in order:   # long strands first, evenly spread
    if ln[i]<.17: continue
    if tree and np.min(np.linalg.norm(np.array(tree)-mid[i],axis=1))<.075+.09*(ln[i]<.35): continue
    tree.append(mid[i]); chosen.append(i)
    if len(chosen)>=150: break
hx,hy,hw,hh=RC['hair']; NV=6
for q,i in enumerate(chosen):
    C,Ii,Ww=S_[i]; n=8 if ln[i]>.5 else 6; x=np.linspace(0,len(C)-1,n); n+=3; x=np.linspace(0,len(C)-1,n); C2=np.stack([np.interp(x,np.arange(len(C)),C[:,k]) for k in range(3)],1); j=x.round().astype(int); o=C2-A(0,.02,0); o[:,2]=0; o/=np.maximum(np.linalg.norm(o,axis=1),1e-6)[:,None]; a=g.uniform(-.5,.5); o=o*np.cos(a)+np.cross(o,A(0,0,1))*np.sin(a); e=q%NV; si=np.cross(o,A(0,0,1)); z_=np.linspace(0,1,n); C2=C2+si*(.022*np.sin(z_*g.uniform(5,9)+q)*z_)[:,None]; ribbon(C2+o*.006,o,(.028+.020*g.random())*np.minimum(1,.55+ln[i]),(hx,hy+hh*(e+.04)/NV,hw,hh*.92/NV),Ii[j],Ww[j],REG['hair'])
print('locks',len(chosen))
# more hair: over the scalp and down the back, on top of the robe, like the drawings
d=np.load(RW+'cape_hi.npz'); cv=d['v'].astype(float); q_=d['vuv'].astype(float); circ=float(d['circ']); ctr=cKDTree(q_); hp=np.load(RW+'posed.npz')['cranium|v'].astype(float); hc=(hp.min(0)+hp.max(0))/2; ih=NM.index('head')
for q in range(64):
    u=.13+.74*((q*.618034)%1); Ls=g.uniform(.65,1.30); n=9; s=np.linspace(0,1,n); l=.03+Ls*s; uu=u+np.cumsum(g.normal(0,.007,n))+.012*np.sin(s*g.uniform(5,9)+q)*s; dd,i=ctr.query(np.c_[uu*circ,l],k=4); C=cv[i].mean(1); o=C-A(0,-.05,0); o[:,2]=0; o/=np.linalg.norm(o,axis=1)[:,None]; C=C+o*(.014+.02*g.random()); 
    for _ in range(2): C[1:-1]=C[1:-1]*.4+(C[:-2]+C[2:])*.3
    # start under the crown band, near the scalp
    I_,W_=rig.w_cloth('cape',cv[i[:,0]]); a=g.uniform(-.35,.35); oo=o*np.cos(a)+np.cross(o,A(0,0,1))*np.sin(a); e=q%NV; ribbon(C,oo,g.uniform(.036,.060),(hx,hy+hh*(e+.04)/NV,hw,hh*.92/NV),np.asarray(I_),np.asarray(W_),REG['hair'])
for q in range(34):  # scalp: from the whorl to the band
    a=q*2.39996; n=5; s=np.linspace(0,1,n); th=(.16+s*1.22)*1.0; d_=np.stack([np.sin(th)*np.sin(a),np.sin(th)*np.cos(a),np.cos(th)],1); r=hp-hc; rr=(hp.max(0)-hp.min(0))/2+.030; C=hc+d_*rr*A(1.02,1.02,1.02); o=d_; e=q%NV; ribbon(C,o,g.uniform(.030,.042)*np.linspace(.6,1.2,n),(hx,hy+hh*(e+.04)/NV,hw*.5,hh*.92/NV),np.tile([ih,0,0,0],(n,1)),np.tile([1.,0,0,0],(n,1)),REG['hair'],0,.3)
for n,s in rig.STR.items():
    if s['kind'] not in('kelp','chain'): continue
    q=s['pts'] if s['kind']=='kelp' else s['pts'][:-1]; I_,W_=rig.w_strand(q,[n]); m=q.mean(0); o=np.tile(np.array([m[0],m[1]-.02,0])/max(np.hypot(m[0],m[1]-.02),1e-6),(len(q),1)); L=np.linalg.norm(np.diff(q,axis=0),axis=1).sum()
    if s['kind']=='kelp': x0,y0,ww,h_=RC['kelp']; ribbon(q,o,.026,(x0,y0+h_*(hash(n)%2)*.5,ww,h_*.5),I_,W_,REG['kelp'])
    else: x0,y0,ww,h_=RC['chain']; ribbon(q,o,.0115,(x0,y0,ww*min(1,L/.9),h_),I_,W_,REG['chain'],cross=True)
# --- fewer bones: hand each dropped bone's skin to the nearest one kept above it
def keep(n):
    if n.startswith(('c_','k')) and '.' in n: return int(n.rsplit('.',1)[1])<1
    if n.startswith('cape') : return int(n.rsplit('.',1)[1])%2==0 and int(n[4:].split('.')[0])%2==0
    if n.startswith('gown') : return int(n.rsplit('.',1)[1])%2==0 and int(n[4:].split('.')[0])%2==0
    if n[:-3] in('index','middle','ring','little','thumb') and n[-3]=='3': return False
    if n.startswith('t') and n[1:2] in 'LR' and '.' in n: return int(n.rsplit('.',1)[1])%2==0
    return True
kp=np.array([keep(n) for n in NM]); up=np.arange(len(NM))
for i in range(len(NM)):
    j=i
    while not kp[j]:
        n=NM[j]
        if n.startswith(('cape','gown')) and int(n[4:].split('.')[0])%2==1: h=n[:4]+str((int(n[4:].split('.')[0])-1))+'.'+n.rsplit('.',1)[1]; j=NM.index(h) if h in NM else PAR[j]
        else: j=PAR[j]
    up[i]=j
print('bones',len(NM),'->',kp.sum()); from collections import Counter; print(Counter(''.join(c for c in n.split('.')[0] if not c.isdigit())[:5] for n,k in zip(NM,kp) if k).most_common(40))
new=np.cumsum(kp)-1; npar=[-1]*kp.sum()
for i in range(len(NM)):
    if kp[i]:
        p=PAR[i]; npar[new[i]]=-1 if p<0 else new[up[p]]
# --- one texture sheet
SC=dict(skin=1.,meat=.6,eyes=2.2,bone=.6,teeth=1.4,claws=1.3,crown=1.55,bowl=1.25,roots=1.,brass=1.2,orb=2.6,water=.8)
cov=RayMeshIntersector(trimesh.Trimesh(*join([(p['v'],p['t']) for p in P[nsolid:nsolid+2]]),process=False)); at=xatlas.Atlas(); order=[]; base=0
for i,p in enumerate(P[:nsolid]):
    v_,t_=p['v'],p['t']; c=v_[t_].mean(1); s0=np.full(len(t_),SC[REGN[p['r'][0]]])
    if p['r'][0]==0:
        x=v_[t_]; nn=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]); nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-12)[:,None]; hid=cov.intersects_any(c+nn*.004,nn)&cov.intersects_any(c+nn*.004,nn+A(0,0,-.7)); s0=np.where(hid,.42,1.05); s0=np.where((c[:,2]>1.98)&(np.abs(c[:,0])<.2),2.3,s0); s0=np.where(np.linalg.norm(c-A(0,-.6,1.25),axis=1)<.34,1.7,s0)
    for sc in np.unique(s0):
        m=np.where(s0==sc)[0]; u,inv=np.unique(t_[m],return_inverse=True); at.add_mesh((smooth(v_[u],lap(len(u),inv.reshape(-1,3)),3)*sc).astype(np.float32),inv.reshape(-1,3).astype(np.uint32)); order.append((base+m,inv.reshape(-1,3)))
    base+=len(t_)
co=xatlas.ChartOptions(); co.max_iterations=4; co.max_cost=8.; co.normal_deviation_weight=1.2; co.roundness_weight=.01; po=xatlas.PackOptions(); po.resolution=2048; po.padding=2; po.bilinear=True; po.rotate_charts=True; at.generate(co,po); print('charts',at.chart_count,'use %.2f'%at.utilization,'size',at.width,at.height,'sheets',at.atlas_count)
asp=np.array([at.width,at.height])/max(at.width,at.height); suv=np.zeros((base,3,2))
for i,(m,ti) in enumerate(order):
    vm,f,uv=at[i]; f=f.reshape(-1,3); assert (vm[f]==ti).all(); suv[m]=uv[f]*asp*.790+.002
ST=np.concatenate([p['t'] for p in P[:nsolid]]); SV=np.concatenate([p['v'] for p in P[:nsolid]])
V,T=join([(p['v'],p['t']) for p in P]); cat=lambda k:np.concatenate([p[k] for p in P]); I=new[up[cat('I')]]; Wt=cat('W'); UV=np.concatenate([suv]+[p['uv'] for p in P[nsolid:]])
np.savez(W+'regent_light.npz',v=V,t=T,uv=UV,I=I,W=Wt,r=cat('r'),g=cat('g'),bones=np.array(NM)[kp],old=np.where(kp)[0],par=np.array(npar),head=HD[kp],tail=TL[kp],nsolid=len(ST),vsolid=len(SV),orb=orbc,rc=json.dumps(RC) if 'json' in globals() else str(RC)); 
for n,i in REG.items(): print(n,int((cat('r')[T[:,0]]==i).sum()),end='  ')
print('\nLIGHT',len(V),'verts',len(T),'tris %.0fs'%(time.time()-T0))
r=cat('r'); pal=np.array([[.9,.9,.88],[.8,.3,.3],[1,1,1],[.9,.85,.7],[1,1,.9],[.5,.4,.3],[.9,.75,.3],[.85,.65,.3],[.75,.45,.4],[.8,.6,.2],[.4,1,.3],[.3,.7,.7],[.45,.6,.55],[.6,.55,.45],[.95,.95,.95],[.3,.5,.3],[.7,.6,.4]])
sheet([view(V,T,y,8,3.0,(0,-.05,1.35),900,900,col=pal[r]) for y in(0,35,180)],R+'/shot/lr.png')
