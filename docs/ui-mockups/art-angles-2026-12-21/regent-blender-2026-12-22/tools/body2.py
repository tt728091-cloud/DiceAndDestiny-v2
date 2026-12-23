import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from sdf import *; import json, time
from scipy.spatial import cKDTree
T0=time.time(); say=lambda *a:print('BODY %.1f'%(time.time()-T0),*a,flush=True)
d=np.load(R+'/work/posed.npz'); P={k[:-2]:(d[k],d[k[:-2]+'|t']) for k in d.files if k.endswith('|v')}; J=json.load(open(R+'/work/joints.json')); A=lambda *a:np.array(a,float)
rng=np.random.default_rng(4); M=A(-1,1,1); mir=lambda m:(m[0]*np.float32([-1,1,1]),m[1][:,::-1])
pick=lambda f:[P[k] for k in P if f(k)]
S,E,W=[A(*x) for x in J['arm'][1:]]; Hj,Kn,An=[A(*x) for x in J['leg']]
reg={}  # name -> (mesh, limb axis)
def strands(a,b,off,n,r,seed,side=None,bulge=.5,k=14,spread=1.):
    """sinew: thin tapered cords running from a to b around the bone"""
    g=np.random.default_rng(seed); ax=(b-a)/np.linalg.norm(b-a); u=np.cross(ax,A(0,0,1) if abs(ax[2])<.8 else A(0,1,0)); u/=np.linalg.norm(u); w=np.cross(ax,u); out=[]
    for i in range(n):
        th=2*np.pi*(i+g.uniform(-.25,.25))/n; tw=g.uniform(-.9,.9); s=np.linspace(0,1,k); q=a+(b-a)*s[:,None]; rr=off*(np.sin(np.pi*np.clip(s*1.02,0,1)**.7)*bulge+ .45)
        q=q+rr[:,None]*(np.cos(th+tw*s)[:,None]*u+np.sin(th+tw*s)[:,None]*w); out.append(tube(spline(q,40),r*(.55+.6*np.sin(np.pi*np.linspace(0,1,40))**.8)*g.uniform(.75,1.2),12))
    return out
# --- torso
sp=[k for k in P if k.startswith(('spine_lumbar','spine_thoracic'))]
tor=pick(lambda k:k in sp or k in('ripcage','hip','sacral') or k.startswith(('clavicle','shoulder')))
z=np.linspace(0,1,12); belly=tube(np.c_[0*z,.045-.05*z,1.62-.36*z],np.c_[[.105-.02*np.sin(np.pi*z)]*1].T*np.ones((12,1))*(1-.45*np.abs(np.sin(np.linspace(0,2*np.pi,32,endpoint=False))))[None],32)
reg['torso']=(close(*join(tor+[belly]),.032,.0045,.0026),A(0,0,1))
say('torso',len(reg['torso'][0][0]))
# --- neck: spine, windpipe and stretched tendons
cv=pick(lambda k:k.startswith('spine_cerv') or k in('spine_thoracic_t1','spine_thoracic_2')); hd=A(*J['head']); cl=P['clavicle.L'][0]; ci=cl[np.argmin(cl[:,0])]; cm=cl[np.argsort(cl[:,0])[len(cl)//3]]
base=P['cranium'][0]; low=base[(base[:,2]<np.percentile(base[:,2],22))]; mast=low[np.argmax(low[:,0]*1.0+low[:,1]*.6)]
jw=P['jaw'][0]; chin=jw[np.argmin(jw[:,1]+jw[:,2])]; hy=(hd+ci)/2+A(0,-.05,-.01)
L=list(cv)
for x,y in ((mast+A(-.006,0,-.005),ci+A(.006,-.004,.004)),(mast+A(-.012,.004,0),cm+A(0,0,.004)),(hd+A(.03,.03,0),P['shoulder_scapula.L'][0].mean(0)+A(-.02,.0,.06)),(hd+A(.018,-.02,-.02),ci+A(.01,.02,0)),(hd+A(.012,.045,0),A(.03,.09,1.93))):
    c=(x+y)/2+A(-.012,.012,-.012); t=tube(spline([x,c,y],30),np.interp(np.linspace(0,1,30),[0,.5,1],[.0085,.0055,.0095]),12); L+=[t,mir(t)]
wp=spline([hd+A(0,-.055,-.05),hy,ci*A(0,1,1)+A(0,.012,-.01)],60); L.append(tube(wp,.0145+.0022*np.sin(np.arange(60)*1.35),20))
reg['neck']=(close(*join(L),.014,.0025,.002),A(0,.45,.9)); say('neck')
# --- arms
up=close(*join([P['arm_humerus.L']]+strands(S,E,.022,7,.0085,1)+strands(S,(S+E)/2,.027,4,.011,2)),.016,.0025,.002); ua=(E-S)/np.linalg.norm(E-S)
fo=close(*join([P['arm_radius.L'],P['arm_ulna.L']]+strands(E,W,.023,9,.0062,3,bulge=.75)),.009,.0022,.0017); fa=(W-E)/np.linalg.norm(W-E)
reg['armU.L']=(up,ua); reg['armL.L']=(fo,fa); say('arms')
hn=[P['hand_center.L']]+[P['metacarpal.%s.L'%f] for f in('index','middle','ring','little','thumb')]
pn=A(*J['palm'][1]); hdv=A(*J['palm'][0]); tend=[]
for f in('index','middle','ring','little'):
    a=W-pn*.026+hdv*.01; b=A(*J['fingers'][f][1])-pn*.0165; tend.append(tube(spline([W-fa*.05-pn*.018,a,(a+b)/2-pn*.004,b],30),np.linspace(.0052,.0036,30),10))
reg['hand.L']=(close(*join(hn+tend),.017,.0028,.0016),hdv); claws=[]
for f in('index','middle','ring','little','thumb'):
    ks=[k for k in P if k.endswith('.'+f+'.L') and not k.startswith('metac')]; js=[A(*x) for x in J['fingers'][f]]
    pads=[sphere(q,.0112 if f!='thumb' else .0125,12) for q in js[1:-1]]
    g=close(*join([P[k] for k in ks]+pads+[tube(spline(js[max(0,len(js)-5):],30),.0066,12)]),.009,.0024,.0013); reg['fin.%s.L'%f]=(g,(js[-1]-js[1])/np.linalg.norm(js[-1]-js[1]))
    # claw: long, hooked, flattened
    d1=js[-1]-js[-2]; d1/=np.linalg.norm(d1); cv_=np.cross(np.cross(d1,pn if f!='thumb' else A(-.9,-.1,-.45)),d1); cv_/=np.linalg.norm(cv_); s=np.linspace(0,1,26)
    q=js[-1]-d1*.017-cv_*.004+d1*(s*.062)[:,None]+cv_*(.030*s**2.2)[:,None]; claws.append(tube(q,np.maximum(.0078*(1-s)**.62,.0004)*np.where(s<.12,.85+s,1),16))
say('hands')
# --- legs
reg['legU.L']=(close(*join([P['leg_femur.L']]+strands(Hj,Kn,.030,8,.012,5)),.022,.003,.0024),(Kn-Hj)/np.linalg.norm(Kn-Hj))
reg['legL.L']=(close(*join([P['leg_tibula.L'],P['leg_fibula.L'],P['leg_patella.L']]+strands(Kn+A(0,.02,0),An+A(0,.03,0),.026,8,.0078,6,bulge=.8)),.013,.003,.002),(An-Kn)/np.linalg.norm(An-Kn))
ft=[k for k in P if k.endswith('.L') and (k.startswith('foot') or k.startswith('metatarsal') or (k.split('.')[1] in '12345' and k.split('.')[0] in('proximal','middle','distal')))]
toes=[k for k in ft if k.split('.')[0] in('proximal','middle','distal')]; ftd=[]
for i in range(1,6):
    b=P['metatarsal.%d.L'%i][0]; e=b[np.argmin(b[:,1])]; ftd.append(tube(spline([An+A(0,-.05,.03),(An+e)/2+A(0,0,.030),e+A(0,0,.012)],24),.0048,10))
reg['foot.L']=(close(*join([P[k] for k in ft if k not in toes]+ftd+[tube(spline([An+A(.0,.05,-.07),An+A(.02,-.05,-.075),An+A(.01,-.14,-.09)],20),.022,16)]),.022,.0035,.002),A(0,-1,0))
for i in range(1,6): reg['toe%d.L'%i]=(close(*join([P[k] for k in toes if k.split('.')[1]==str(i)]),.012,.0048,.0016),A(0,-1,0)); 
tc=[]
for i in range(1,6):
    v=P['distal.%d.L'%i][0]; e=v[np.argmin(v[:,1])]; s=np.linspace(0,1,20); q=e+A(0,.012,.006)+np.c_[0*s,-s*.042,-.012*s**2+.004*np.sin(np.pi*s)]; tc.append(tube(q,np.maximum(.0085*(1-s)**.6,.0004),14))
say('legs')
# --- torn cheeks: webbing between skull and jaw
cr=P['cranium'][0]; jv=P['jaw'][0]; L=[]; g=np.random.default_rng(8)
ck=cr[(cr[:,0]>.062)&(cr[:,2]<np.percentile(cr[:,2],30))&(cr[:,1]>cr[:,1].min()+.05)]; jb=jv[(jv[:,0]>.03)]
ys=np.linspace(cr[:,1].min()+.075,cr[:,1].min()+.21,8)
for i,y in enumerate(ys):
    a=ck[np.argmin(abs(ck[:,1]-y)+.3*abs(ck[:,2]-ck[:,2].min()-.03))]; yb=np.interp(i,[0,7],[jb[:,1].min()+.03,jb[:,1].max()-.02]); b=jb[np.argmin(abs(jb[:,1]-yb)-.25*jb[:,2])]
    if i in(1,): continue
    m=(a+b)/2+A(-.010-.012*g.random(),g.uniform(-.008,.008),-.004); n=26; s=np.linspace(0,1,n); L.append(tube(spline([a,m,b],n),(.0024+.0085*np.abs(2*s-1)**2.2)*g.uniform(.8,1.3),10))
chk=close(*join(L),.010,.0012,.0014); reg['cheek.L']=(chk,A(0,.2,-1))
# rotten face: thin skin clinging to skull and jaw, lips pulled back off the teeth
reg['face']=(close(*P['cranium'],.013,.0030,.0016),A(0,.2,1)); reg['chin']=(close(*P['jaw'],.010,.0030,.0016),A(0,1,.2)); say('face')
for k in list(reg):
    if k.endswith('.L'): reg[k[:-2]+'.R']=(mir(reg[k][0]),reg[k][1]*M)
claws=claws+[mir(c) for c in claws]+tc+[mir(c) for c in tc]
say('cheeks; union')
# --- the drowned skin: real anatomy over the sinew, then torn open so muscle and bone show
VX=.0017; fl=np.load(R+'/work/flesh.npz'); allv,allt=join([fixdir(*m) for m,_ in reg.values()]); fv,ft=fixdir(fl['v'],fl['t'])
a,b=fixdir(*iso(ls(allv,allt,VX,.006/VX+3),.006)); g=ls(a,b,VX,.014/VX+2); gf=ls(fv,ft,VX,.014/VX+2); lo=np.floor(np.minimum(allv.min(0),fv.min(0))/VX).astype(int)-12; hi=np.ceil(np.maximum(allv.max(0),fv.max(0))/VX).astype(int)+12; ij=tuple(int(x) for x in lo)
D=np.empty(hi-lo,np.float32); g.copyToArray(D,ijk=ij); Df=np.empty(hi-lo,np.float32); gf.copyToArray(Df,ijk=ij)
zz=(np.arange(D.shape[2])+lo[2])*VX; yy=(np.arange(D.shape[1])+lo[1])*VX; hw=smooth(zz,1.99,2.05)[None,:]*(1-smooth(yy,-.20,-.10))[:,None]; D+=(.006-.0022+.0014*hw)[None].astype(np.float32)  # on the face the real anatomy wins
kk=.010; hh=np.clip(kk-np.abs(D-Df),0,None); D=np.minimum(D,Df)-hh*hh/(4*kk); del Df,hh; say('union',D.shape); a=fv; allv=fv
on=lambda x,y,z:tuple(surf[ts.query([x,y,z])[1]].astype(float)); fm=E+(W-E)*.45; fr=E+(W-E)*.68; sm=Kn+(An-Kn)*.42
surf=np.concatenate([fv[::5],np.concatenate([m[0] for m,_ in reg.values()])[::9]]); ts=cKDTree(surf)
raw=[(.125,-.15,1.625,.060,1.35),(-.075,-.17,1.755,.036,1.9),(-.150,-.12,1.565,.030,1.2),(.13,.0,1.60,.045,1.5),(-.14,.03,1.72,.05,1.4),(.165,-.02,1.875,.024,.8),
 (fm[0]+.02,fm[1]-.01,fm[2]+.02,.036,1.6),(-fr[0]-.012,fr[1],fr[2]+.02,.032,1.6),(S[0]+.05,S[1]-.03,S[2]-.13,.042,1.7),(-S[0]-.06,S[1]-.03,S[2]-.20,.036,1.8),(-S[0]-.02,S[1]-.05,S[2]-.02,.022,1.),
 (sm[0]-.01,sm[1]-.04,sm[2],.038,2.4),(-sm[0],sm[1]-.035,sm[2]+.12,.034,2.2),(-sm[0],sm[1]-.035,sm[2]-.16,.026,2.),(Kn[0],Kn[1]-.05,Kn[2]+.13,.035,1.6),
 (.068,-.44,2.075,.017,.9),(.086,-.415,2.092,.018,1.),(.104,-.375,2.112,.022,1.1),(-.100,-.40,2.155,.020,1.2),(-.075,-.30,2.345,.036,.8),(.10,-.36,2.30,.016,1.0),(.012,-.505,2.168,.0165,1.0),(-.045,-.44,1.955,.018,1.),
 (.030,-.245,2.50,.050,1.0),(-.048,-.165,2.46,.030,1.0),(.0,-.335,2.47,.020,1.0)]
for f in('index','middle','ring','little'):
    q=J['fingers'][f]; raw.append((*(A(*q[2])+A(0,0,.012)),.0095,1.)) if f in('index','ring') else raw.append((*(A(*q[1])*A(-1,1,1)+A(0,0,.014)),.0105,1.))
holes=[(*on(x,y,z),r,el) for x,y,z,r,el in raw]; say('grid',D.shape)
def hole(X,h):
    x,y,z,r,el=h; q=(X-A(x,y,z))/A(1,1,el); X=X.astype(np.float64); k=min(1,.030/r)
    return np.linalg.norm(q,axis=1)-r*(1+1.10*fbm(X,F(46*k,46*k,20*k),4,int(abs(z)*1000))+.16*fbm(X,F(120,120,40),2,5))
shell=np.maximum(D,-(D+.0052))
from bonepts import bonepts; bt=cKDTree(bonepts(R))
for hx,hy,hz,r,el in holes:
    c=A(hx,hy,hz); box=np.r_[c-r*2.4,c+r*2.4].reshape(2,3); box[0,2]-=r*el; box[1,2]+=r*el; i0=np.maximum(np.floor(box[0]/VX).astype(int)-lo,0); i1=np.minimum(np.ceil(box[1]/VX).astype(int)-lo,D.shape)
    ix=np.stack(np.meshgrid(*[np.arange(i0[k],i1[k]) for k in range(3)],indexing='ij'),-1).reshape(-1,3); X=(ix+lo)*VX; h=hole(X,(hx,hy,hz,r,el)); sl=tuple(slice(i0[k],i1[k]) for k in range(3)); shp=i1-i0; shell[sl]=np.maximum(shell[sl],-h.reshape(shp).astype(np.float32))
G=vdb.FloatGrid(background=.01); G.copyFromArray(np.clip(shell,-.01,.01),ijk=tuple(int(x) for x in lo),tolerance=0); G.transform=vdb.createLinearTransform(voxelSize=VX); v,t=fixdir(*iso(G,0.)); say('shell',len(v),len(t)); del shell
# drop crumbs
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
n=len(v); c,l=connected_components(coo_matrix((np.ones(len(t)*2,np.int8),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(n,n)),directed=False); cnt=np.bincount(l); keep=cnt[l]>4000; mp=np.cumsum(keep)-1; t=mp[t[keep[t].all(1)]]; v=v[keep]; say('parts',c,len(v))
# --- fine sculpt: wrinkles run along each limb, thin skin clings over bone
nm=normals(v,t); names=list(reg); tr=cKDTree(np.concatenate([reg[k][0][0][::6] for k in names])); own=np.concatenate([np.full(len(reg[k][0][0][::6]),i) for i,k in enumerate(names)]); dd,ii=tr.query(v,k=6,workers=-1); w=1/(dd+1e-4)**2; w/=w.sum(1)[:,None]
axs=np.stack([reg[k][1]/np.linalg.norm(reg[k][1]) for k in names]); ax=np.einsum('ij,ijk->ik',w,axs[own[ii]]); ax/=np.linalg.norm(ax,axis=1)[:,None]
X=v.astype(np.float64); wr=np.zeros(len(v))
for i,k in enumerate(names):  # noise in each limb's own frame, blended
    wi=(w*(own[ii]==i)).sum(1); s=wi>.01
    if not s.any(): continue
    a=axs[i]; u=np.cross(a,A(0,0,1) if abs(a[2])<.8 else A(0,1,0)); u/=np.linalg.norm(u); Q=X[s]@np.stack([a,u,np.cross(a,u)],1); small=k.startswith(('fin','hand','toe','cheek','face','chin')); f=1.7 if small else 1.
    r1=fbm(Q,F(16*f,92*f,92*f),4,3,.55,True); r2=fbm(Q,F(110*f,40*f,40*f),3,9,.5,True)  # long sinew lines, cross creases
    wr[s]+=wi[s]*((r1*.0021+np.clip(r2-.35,0,1)*.0016)/f**.7)
bd=bt.query(v,workers=-1)[0]; cling=smooth(bd,.004,.016)
cell=worley(X,F(210),4); crack=smooth(cell[:,1]-cell[:,0],.0,.16); fine=fbm(X,F(420),3,12)
hdm=smooth(X[:,2],1.99,2.06)*(1-smooth(X[:,1],-.24,-.12)); disp=wr*(.30+.45*cling)*(1-.72*hdm)-(1-crack)*.00020+fine*.00022+fbm(X,F(22),3,33)*.0014*cling*(1-.6*hdm)+.0050*(1-smooth(bd,.005,.026))*(1-hdm)
wd=np.full(len(v),9.)
for h in holes:
    m=np.linalg.norm((X-A(*h[:3]))/A(1,1,h[4]),axis=1)<h[3]*2.6; wd[m]=np.minimum(wd[m],hole(X[m],h))
disp*=smooth(wd,-.002,.012); disp+=.0024*np.exp(-((wd-.010)/.006)**2)
v=(v+nm*disp[:,None]).astype(np.float32); nm2=normals(v,t); say('sculpted')
inner=(fbm(X,F(1),1,0)*0); np.savez(R+'/work/skin.npz',v=v,t=t,bone=bd.astype(np.float32),wr=wr.astype(np.float32),crack=crack.astype(np.float32),socket=np.exp(-(np.minimum(np.linalg.norm(X-fl['eye'],axis=1),np.linalg.norm(X-fl['eye']*A(-1,1,1),axis=1))/.052)**2).astype(np.float32),wound=np.exp(-np.maximum(wd,0)/.010).astype(np.float32))
say('saved')
