"""The pilgrim, light. -> work/pil_light.npz"""
from pil_rig import *; import pil_rig as rg, fast_simplification as fs, xatlas; from scipy.spatial import cKDTree; from pen import say
H=np.load(W+'pil_hi.npz'); names=[str(x) for x in H['parts']]; PT=[{k:H['%d|%s'%(i,k)] for k in('v','rest','r','g','wa','wl','t')}|{'k':n} for i,n in enumerate(names)]
CX,CB,SX,SB=[H[k] for k in('CX','CB','SX','SB')]; NU,NL=CX.shape[0]-1,CX.shape[1]-1; MU,ML=SX.shape[0]-1,SX.shape[1]-1
def atz(G,ui,z): c=G[ui]; return A(*[np.interp(-z,-c[:,2],c[:,k]) for k in range(3)])
fc=lambda a,z:atz(CB,int(round(((a/(2*np.pi)+.5)%1)*NU)),z); fr=lambda a,z:atz(SB,int(round((a/(2*np.pi)%1)*MU)),z)
rb=[SPB+A(0,0,1.70)+A(.02+.012*i,.012*i,-.11*i) for i in range(4)]; soft(fc,fr,rb)
NM=list(B); IX={n:i for i,n in enumerate(NM)}; NB=len(NM); HD=np.array([B[n]['h'] for n in NM]); PAR=np.array([IX[B[n]['p']] if B[n]['p'] else -1 for n in NM]); print('bones',NB)
one=lambda n,b:(lambda q:(q.__setitem__((slice(None),IX[b]),1.),q)[1])(np.zeros((n,NB)))
def weights(q,wa,wl):
    n=len(q); Wt=np.zeros((n,NB)); ed=[UB[k] for k in ks]; u=q[:,2]; prev=np.ones(n); wt=np.clip(1-wa-wl,0,1)
    for i,k in enumerate(ks): c=ss(ed[i+1]-.05,ed[i+1]+.05,u) if i<len(ks)-1 else 0*u; Wt[:,IX[k]]+=wt*(prev-c); prev=c
    for sd in 'LR':
        m=1 if sd=='L' else -1; s=(q[:,0]*m>0); k,f,up=armw(q,sd); Q=q*A(m,1,1); cl=(1-ss(-.25,.25,up))*.8; w=wa*s; h=ss(.93,1.03,k)
        Wt[:,IX['clav.'+sd]]+=w*(1-f)*cl; Wt[:,IX['arm.'+sd]]+=w*(1-f)*(1-cl); Wt[:,IX['fore.'+sd]]+=w*f*(1-h); Wt[:,IX['hand.'+sd]]+=w*f*h; d=BJ['N']-BJ['K']; k=((Q-BJ['K'])@d)/(d@d); f=ss(-.13,.13,k); g=ss(.86,1.06,k); hp=1-ss(-.05,.22,((Q-BJ['H'])@(BJ['K']-BJ['H']))/((BJ['K']-BJ['H'])@(BJ['K']-BJ['H']))); w=wl*s
        Wt[:,IX['hips']]+=w*(1-f)*hp*.7; Wt[:,IX['thigh.'+sd]]+=w*(1-f)*(1-hp*.7); Wt[:,IX['shin.'+sd]]+=w*f*(1-g); Wt[:,IX['foot.'+sd]]+=w*g
    return Wt/np.maximum(Wt.sum(1),1e-6)[:,None]
def wchain(p,names,anchor,k2=2):
    n=len(p); Wt=np.zeros((n,NB)); Ds=[];Us=[]
    for m in names:
        Q=STR[m]['pts']; best=np.full(n,9.); u=np.zeros(n)
        for i in range(len(Q)-1): d=Q[i+1]-Q[i]; x=np.clip((p-Q[i])@d/(d@d),0,1); r=np.linalg.norm(p-Q[i]-x[:,None]*d,axis=1); k=r<best; best=np.where(k,r,best); u=np.where(k,i+x,u)
        Ds.append(best); Us.append(u)
    Ds,Us=np.array(Ds),np.array(Us); k2=min(k2,len(names)); o=np.argsort(Ds,0)[:k2]; d=np.take_along_axis(Ds,o,0); w=1/(d+.012)**2; w/=w.sum(0)
    for a in range(k2):
        for j,m in enumerate(names):
            s=o[a]==j; bs=[IX[anchor]]+[IX[b] for b in STR[m]['bones']]; y=np.clip(Us[j]+.5,0,len(bs)-1.001); i0=y.astype(int); f=y-i0; r=np.arange(n)[s]; np.add.at(Wt,(r,np.array(bs)[i0[s]]),(w[a]*(1-f))[s]); np.add.at(Wt,(r,np.array(bs)[i0[s]+1]),(w[a]*f)[s])
    return Wt
def simp(v,t,n,agg=3): a,b=fs.simplify(v.astype(np.float32),t.astype(np.int32),target_count=int(n),agg=agg); return np.asarray(a,float),np.asarray(b,int)
P=[]
def put(v,t,Wt,reg,gr,uv=None,g='solid',**k): P.append(dict(v=np.asarray(v,float),t=np.asarray(t,int),W=Wt,r=np.broadcast_to(reg,(len(v),)).astype(int).copy(),g=np.broadcast_to(gr,(len(v),)).astype(float).copy(),uv=uv,k=g))
BUD=dict(body=9500,face=1300)
def cull(v,t,extra,rays=70):
    q=RayMeshIntersector(trimesh.Trimesh(*join([(v,t)]+extra),process=False)); gr=np.random.default_rng(1); x=v[t]; nn=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]); nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-12)[:,None]; c=x.mean(1); vis=np.zeros(len(t),bool)
    for i in range(rays): d=gr.standard_normal((len(t),3)); d/=np.linalg.norm(d,axis=1)[:,None]; d*=np.sign((d*nn).sum(1))[:,None]; k=np.where(~vis)[0]; vis[k[~q.intersects_any(c[k]+nn[k]*.003,d[k])]]=True
    w=np.zeros(len(v),bool); w[t[vis]]=True; return w[t].any(1)
for p in PT:
    v,t,k=p['v'].astype(float),p['t'],p['k']
    if k=='body':
        # what the hood always hides can go; the chest under the cloak stays, coarser
        a,b=simp(v,t,42000,3); a,b=simp(a,b,BUD['body'],3)
    elif k=='face':
        m=((v[:,1]<-.055)&(v[:,2]>1.52)&(v[:,2]<1.665))[t].any(1); u,i=np.unique(t[m],return_inverse=True); v2,t2=v[u],i.reshape(-1,3); a,b=simp(v2,t2,BUD['face'],3)
    elif k.startswith('hand'): a,b=simp(v,t,20000,3); a,b=simp(a,b,900,3)
    elif k=='spear' and p['r'][0]==9:   # the blade: four crisp edges
        zz=np.array([0,.14,.17,.22,.29,.36,.46,.58,.72,.86,1.]); WW_=np.interp(zz,[0,.12,.16,.22,.36,.55,.8,1],[.019,.017,.020,.034,.050,.043,.022,.0006]); TT_=np.interp(zz,[0,.12,.2,.4,.8,1],[.019,.017,.014,.0125,.0075,.0006]); C_=SPB+A(0,0,1.755)+A(0,0,.365)*zz[:,None]; a=np.concatenate([np.stack([c+A(w,0,0),c+A(0,h_,0),c-A(w,0,0),c-A(0,h_,0)]) for c,w,h_ in zip(C_,WW_,TT_)]+[C_[:1]]); m=len(zz); i=np.arange(m-1)[:,None]*4; j=np.arange(4)[None]; q=np.stack([i+j,i+(j+1)%4,i+4+(j+1)%4,i+4+j],-1).reshape(-1,4); b=np.r_[np.concatenate([q[:,:3],q[:,[0,2,3]]]),[[4*m,(x+1)%4,x] for x in range(4)]]
    elif k=='beads' and p['r'][0]==3: c=v.mean(0); q_=(v.max(0)-v.min(0)).mean()*.60; a=c+q_*A([1,0,0],[0,1,0],[-1,0,0],[0,-1,0],[0,0,1],[0,0,-1]); b=np.array([[0,1,4],[1,2,4],[2,3,4],[3,0,4],[1,0,5],[2,1,5],[3,2,5],[0,3,5]])
    else: n=len(t); r=int(p['r'][0]); a,b=simp(v,t,max(12 if k=='beads' else 36,int(n*(.055 if k=='beads' and n<1000 else .055 if r==3 and n>3000 else .13 if r==9 else .045 if r==2 else .085))),5)
    q=cKDTree(v).query(a)[1]; rr=p['r'][q]
    if k in('body','face'): wt=weights(p['rest'][q],p['wa'][q],p['wl'][q]); 
    elif k.startswith('hand'): wt=one(len(a),k)
    elif k=='spear': wt=one(len(a),'spear')
    elif k=='beads': wt=wchain(a,['p0'],'hand.L',1); near=ss(-.02,-.05,a[:,2]-HC['L'][2])[:,None]; wt=wt*near+one(len(a),'hand.L')*(1-near)
    else: wt=one(len(a),'hips')
    if k=='face': wt=one(len(a),'head')
    if k=='body':   # shirt that the cloak always covers is not needed
        q0=p['rest'][q]; up=np.maximum(armw(q0,'L')[2]*(q0[:,0]>0),armw(q0,'R')[2]*(q0[:,0]<0)); hid=(rr==1)&(q0[:,2]>1.245)&(up<.62); b=b[~hid[b].all(1)]
    put(a,b,wt,rr,p['g'][q]); print(k,int(rr[0]),len(t),'->',len(b))
AL=[(p['v'],p['t']) for p in P]
for i,p in enumerate(P):
    kp=cull(p['v'],p['t'],[x for j,x in enumerate(AL) if j!=i]); t2=p['t'][kp]; u,inv=np.unique(t2,return_inverse=True); p['t']=inv.reshape(-1,3); [p.__setitem__(k,p[k][u]) for k in('v','W','r','g')]
ns=len(P); say('solid tris',sum(len(p['t']) for p in P))
def grid(nu,nl): i=np.arange((nu+1)*(nl+1)).reshape(nu+1,nl+1); a,b,c,e=i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel(); return np.r_[np.c_[a,c,b],np.c_[a,e,c]]
from scipy.ndimage import map_coordinates
def samp(G,u,l): nu,nl=G.shape[0]-1,G.shape[1]-1; return np.stack([map_coordinates(G[...,k],[np.ravel(u)*nu,np.ravel(l)*nl],order=1) for k in range(3)],-1)
RC=dict(cape=(.003,.692,.620,.305),gown=(.630,.692,.367,.200),hair=(.710,.003,.040,.150))
def facing(v,t,c): f=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); return t if (f*(v[t].mean(1)-c)*A(1,1,0)).sum()>0 else t[:,::-1]
# cloak. rows sit closer at the hood
nu,nl=64,25; U=np.linspace(0,1,nu+1); lr=np.interp(np.linspace(0,1,nl+1),[0,.30,.55,1],[0,.20,.42,1]); Ug,Lg=np.meshgrid(U,lr,indexing='ij'); v=samp(CX,Ug,Lg); t=grid(nu,nl); an=(Ug.ravel()-.5)*2*np.pi; l=Lg.ravel()
def cut_c(u,l):  # distance inside the cloak's outline, metres: face opening, short in front, long behind
    a=np.abs(u-.5)*2*np.pi; face=np.hypot(a/.90,(l-.188)/.098)-1; hem=np.interp(a,[0,.5,1.1,1.6,1.85,2.02,2.25,np.pi],[.560,.535,.530,.545,.61,.80,.945,.985]); return face*.11,(hem-l)*1.25
d1,d2=cut_c(Ug.ravel(),l); ok=((d1>-.045)&(d2>-.07))[t].any(1); t=facing(v,t[ok],A(0,0,0)); x0,y0,w,h=RC['cape']; uv=np.stack([x0+Ug*w,y0+Lg*h],-1).reshape(-1,2); cn=['c%d'%i for i in range(NC)]
wc=wchain(v,cn,'chest'); btree=cKDTree(PT[0]['v']); j=btree.query(v,k=12)[1]; wb=np.stack([weights(PT[0]['rest'][j[:,q]],PT[0]['wa'][j[:,q]],PT[0]['wl'][j[:,q]]) for q in range(12)]).mean(0); La=lap(len(v),grid(nu,nl)); 
for _ in range(14): wb=wb*.4+(La@wb)*.6
for x in('fore.L','fore.R','hand.L','hand.R'): wb[:,IX[x[:0]+x.replace('fore','arm').replace('hand','arm')]]+=wb[:,IX[x]]; wb[:,IX[x]]=0
hd=1-ss(.215,.335,l); lo=ss(.42,.60,l); wt=one(len(v),'head')*hd[:,None]+(wb*(1-lo)[:,None]+wc*lo[:,None])*(1-hd)[:,None]; wt/=wt.sum(1)[:,None]; used=np.unique(t); mp=np.full(len(v),0); mp[used]=np.arange(len(used)); put(v[used],mp[t],wt[used],12,l[used],uv[t],'sheet'); say('cloak',len(t))
nu,nl=44,8; Ug,Lg=np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nl+1),indexing='ij'); v=samp(SX,Ug,Lg); t=facing(v,grid(nu,nl),A(0,0,0)); x0,y0,w,h=RC['gown']; uv=np.stack([x0+Ug*w,y0+Lg*h],-1).reshape(-1,2); l=Lg.ravel(); wc=wchain(v,['r%d'%i for i in range(NR)],'hips'); k=(1-ss(.02,.22,l))[:,None]; ws=wc*(1-k)+one(len(v),'hips')*k; 
for sd in 'LR': m=1 if sd=='L' else -1; g_=(ss(.015,.085,v[:,0]*m)*ss(.12,.55,l)*.88)[:,None]; ws=ws*(1-g_)+one(len(v),'thigh.'+sd)*g_
put(v,t,ws,13,l,uv[t],'sheet'); say('skirt',len(t))
# ribbon under the blade: two tails
x0,y0,w,h=RC['hair']
for q,(ln,sd,off) in enumerate(((1.,A(1,.2,0),0.),(.72,A(.3,1,0),.004))):
    n=9; s=np.linspace(0,1,n); Q=STR['b0']['pts']; C=np.stack([np.interp(s*ln*3,np.arange(4),Q[:,k]) for k in range(3)],1)+np.outer(np.sin(s*7+q),A(.008,.008,0)); C+=A(.004,off,0); sd=unit(sd); wd=.024*np.interp(s,[0,.15,1],[.45,1,.9])[:,None]; v=np.stack([C-sd*wd,C+sd*wd],1).reshape(-1,3); a=np.arange(n-1)*2; t=np.concatenate([np.stack([a,a+1,a+3],1),np.stack([a,a+3,a+2],1)]); xa,xb=x0+w*(.5*q+.02),x0+w*(.5*q+.48); uv=np.stack([np.stack([np.full(n,xa),y0+s*h],1),np.stack([np.full(n,xb),y0+s*h],1)],1).reshape(-1,2); put(v,t,wchain(v,['b0'],'spear',1),14,np.repeat(s,2),uv[t],'ribbon')
# --- one sheet for the solids: top 0.63 of the picture
at=xatlas.Atlas(); order=[]; base=0
for p in P[:ns]:
    v_,t_=p['v'],p['t']; c=v_[t_].mean(1); r0=p['r'][t_[:,0]]; s0=np.full(len(t_),1.); s0[(r0==0)]=1.35; s0[(r0==1)&(c[:,2]>1.12)&(np.abs(c[:,0])<.2)]=.55; s0[r0==9]=1.2; s0[(r0==3)]=1.0
    for sc in np.unique(s0): m=np.where(s0==sc)[0]; u,inv=np.unique(t_[m],return_inverse=True); at.add_mesh((smooth(v_[u],lap(len(u),inv.reshape(-1,3)),4 if p is P[0] else 0)*sc).astype(np.float32),inv.reshape(-1,3).astype(np.uint32)); order.append((base+m,inv.reshape(-1,3)))
    base+=len(t_)
best=None
for tpu in(430,470,510,550,590,630):
    pass
co=xatlas.ChartOptions(); co.max_iterations=4; co.max_cost=6.; co.normal_deviation_weight=1.2; co.roundness_weight=.01; po=xatlas.PackOptions(); po.padding=2; po.bilinear=True; po.rotate_charts=True; po.resolution=2048; at.generate(co,po); wd,hg=at.width,at.height; print('charts',at.chart_count,'use %.2f'%at.utilization,wd,hg)
k=min(.996/(wd/max(wd,hg)),.685/(hg/max(wd,hg))); print('texture used',k*wd/max(wd,hg),k*hg/max(wd,hg)); suv=np.zeros((base,3,2)); S_=A(wd,hg)/max(wd,hg)*k
for i,(m,ti) in enumerate(order): vm,f,uv=at[i]; f=f.reshape(-1,3); assert (vm[f]==ti).all(); suv[m]=uv[f]*S_+.002
V,T=join([(p['v'],p['t']) for p in P]); cat=lambda k:np.concatenate([p[k] for p in P]); WW=cat('W'); o=np.argsort(-WW,1)[:,:4]; w=np.take_along_axis(WW,o,1); w=np.where(w<.015,0,w); w/=w.sum(1)[:,None]; r=cat('r'); a3=np.linalg.norm(np.cross(V[T[:base,1]]-V[T[:base,0]],V[T[:base,2]]-V[T[:base,0]]),axis=1).sum()/2; _a,_b=suv[:,1]-suv[:,0],suv[:,2]-suv[:,0]; ua=np.abs(_a[:,0]*_b[:,1]-_a[:,1]*_b[:,0]).sum()/2; print('dots per metre at 2048: %.0f'%(2048*np.sqrt(ua/a3)))
np.savez(W+'pil_light.npz',v=V,t=T,uv=np.concatenate([suv]+[p['uv'] for p in P[ns:]]),I=o,W=w,r=r,g=cat('g'),bones=np.array(NM),par=PAR,head=HD,nsolid=base,rc=str(RC),str_=str({k:dict(bones=s['bones'],pts=s['pts'].tolist(),anchor=s['anchor'],kind=s['kind']) for k,s in STR.items()})); say('LIGHT',len(V),'verts',len(T),'tris',{int(i):int((r[T[:,0]]==i).sum()) for i in np.unique(r)})
PL=np.array([[.9,.75,.6],[.55,.6,.75],[.85,.82,.7],[.5,.35,.2],[.45,.42,.38],[.4,.28,.18],[.55,.33,.18],[0,0,0],[0,0,0],[.7,.75,.8],[0,0,0],[0,0,0],[.3,.33,.42],[.6,.45,.35],[.8,.2,.2]]); sheet([view(V,T,y,6,2.25,(0,0,1.05),620,900,col=PL[r],ao=True) for y in(25,-60,100,180)],R+'/shot/pl.png')
