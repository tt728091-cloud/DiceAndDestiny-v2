"""Put the pen work together into two small pictures. usage: compose_r.py size"""
from strips import *; from scipy.ndimage import distance_transform_edt,gaussian_filter
D=np.load(W+'regent_tex_%s.npz'%sys.argv[1]); N=int(D['N']); PK=float(D['K']); from functools import partial; m=D['m']; tp,tn,tr_,tg,c=D['tp'],D['tn'],D['tr'].astype(int),D['tg'],D['c']; T1,T2=D['T1'].copy(),D['T2'].copy(); LG=np.load(W+'regent_light.npz'); RC=eval(str(LG['rc'])); ty,tx=np.where(m); say('load')
# soft shade where the shape closes on itself
V,T=LG['v'],LG['t']; rf=LG['r'][T[:,0]]; q=RayMeshIntersector(trimesh.Trimesh(V,T[(rf<=13)],process=False)); g=np.random.default_rng(3); st=max(1,N//1024); k=np.where((ty%st==0)&(tx%st==0))[0]; hit=np.zeros(len(k)); NR=40
for i in range(NR):
    d=g.standard_normal((len(k),3)); d/=np.linalg.norm(d,axis=1)[:,None]; d=d+tn[k]*1.02; d/=np.linalg.norm(d,axis=1)[:,None]; o=tp[k]+tn[k]*.006; idx=q.intersects_first(o,d)
    h=idx>=0; hit+=h
ao=np.zeros((N//st+1,N//st+1),np.float32); wt=np.zeros_like(ao); ao[ty[k]//st,tx[k]//st]=hit/NR; wt[ty[k]//st,tx[k]//st]=1; ao=gaussian_filter(ao,1.0)/np.maximum(gaussian_filter(wt,1.0),1e-3); ao=ao[ty//st,tx//st]; say('shade')
fine,broad=np.clip(c[:,0],-4,4),np.clip(c[:,1],-4,4)
cl=np.isin(tr_,(12,13)); eng=np.isin(tr_,(6,7)); BI=np.array([.0,.12,-.10,.02,-.05,.05,.02,.03,.05,.0,0,0,.13,.08])
tone=.26*ss(.30,.95,ao)*np.where(cl,.45,1)+.075*np.clip(broad,-2.0,2.6)*np.where(cl,1.1,1)+.02*np.clip(fine,-2,3)*eng+BI[tr_]
n1=vnoise(tp.astype(np.float64),9.,1)*.6+vnoise(tp.astype(np.float64),21.,2)*.4
tone+=.05*n1
wob=vnoise(tp.astype(np.float64),60.,5)
ink=np.maximum(ss(1.25,1.75,fine+.3*wob)*eng,ss(1.75,2.25,broad+.45*wob)*np.where(cl,.0,1))
ink=ink*(1 if PK<1.5 else 0); hard=np.isin(tr_,(9,10,11)); ink[hard]=0; tone[hard]=0
# the thing in his mouth
o=tr_==10; q_=tp[o]-LG['orb']; r=np.linalg.norm(q_,axis=1); a=np.arccos(np.clip(-q_[:,1]/r,-1,1)); th=np.arctan2(q_[:,2],q_[:,0]); ir=ss(.86,.80,a); slit=ss(.0,.008,.017*np.clip(1-(q_[:,2]/.046)**2,0,1)-np.abs(q_[:,0])+.004)*(q_[:,1]<0); ring=ss(.05,.03,np.abs(a-.84)); ray=np.abs(((th*13/np.pi)%1)-.5)*2; ray=ss(.86,.95,ray+.10*np.sin(th*9))*(a<.8)*(a>.34); ink[o]=np.maximum.reduce([slit,ring,ray*.9]); tg=tg.copy(); tg[o]=np.where(a<.84,.25+.5*a/.84,1.); T1[o]=2; T2[o]=2
# cloth: folds from the pen, rags cut here
cut=np.ones(len(tp),np.float32)
for n,rid,circ,lm,dep,hl,sd in(('cape',12,3.4558,1.88,.42,9,5),('gown',13,1.885,1.0675,.30,8,8)):
    s=tr_==rid; x0,y0,w,h=RC[n]; a=((tx[s]+.5)/N-x0)/w; b=((ty[s]+.5)/N-y0)/h; u,l=(a,b) if n=='cape' else (b,a); d=rags(u,l,circ,lm,sd,dep,hl); e=(np.minimum(u,1-u)*circ if n=='cape' else np.full(len(u),9.))
    d=np.minimum(d,e-.004-.010*np.abs(np.sin(l*lm*37+np.sin(l*lm*91)))); cut[s]=ss(-.002*PK,.002*PK,d); ink[s]=np.maximum(ink[s],ss(.0085*PK**.8,.0055*PK**.8,d+.002*wob[s])); fr=ss(.10,.0,d)*ss(.62,.9,np.abs(((u*circ/.011)%1)-.5)*2+.15*wob[s]); ink[s]=np.maximum(ink[s],fr*.9); tone[s]+=.10*ss(.25,.0,d)
    tone[s]+=.16*ss(.35,1.,l)
# how far blood would have run to get here (0 = at the wound, 1 = clean to the last)
mm=LG['r']==1; src=[LG['v'][mm]]; hv=np.load(RW+'skin.npz'); w_=hv['wound']; src.append(hv['v'][(w_>.5)][::40]); src.append(LG['orb'][None]+A([0,-.02,-.07],[.02,-.03,-.08],[-.02,-.03,-.08],[0,-.05,-.12])); cr=LG['v'][(LG['r']==6)&(LG['v'][:,2]<2.36)]; src.append(cr[::25]); src=np.concatenate(src); 
dn=np.concatenate([src+A(0,0,-z) for z in np.linspace(0,.9,46)]); dz=np.repeat(np.linspace(0,.9,46),len(src)); kt=cKDTree(dn*A(1,1,.5)); dd,i=kt.query(tp*A(1,1,.5),k=6,workers=-1); lane=.5+.5*vnoise(tp.astype(np.float64)*A(1,1,.10),46.,9); ran=(dd*7.5+dz[i]*.85).min(1); bl=np.clip(ran+(lane-.45)*.55+.12*n1,0,1); bl=np.where(np.isin(tr_,(2,10,11)),1.,bl)
tips=np.isin(tr_,(5,)); bl[tips]=np.minimum(bl[tips],.25)
say('blood')
def img(x,fill=0.): a=np.full((N,N),fill,np.float32); a[m]=x; return a
I=dict(T1=img(T1,2.),T2=img(T2,2.),ink=img(ink),tone=img(tone),grad=img(tg),blood=img(bl,1.),cut=img(cut))
def paste(rc,F):
    x0,y0,w,h=[int(round(v*N)) for v in rc]; T_,k_,a_,t_,*e_=F(w,h); s=np.s_[y0:y0+h,x0:x0+w]; I['T1'][s]=T_; I['T2'][s]=e_[0] if e_ else 2.; I['ink'][s]=k_; I['cut'][s]=a_; I['tone'][s]=t_; I['grad'][s]=np.linspace(0,1,w)[None]; I['blood'][s]=np.clip(.75+.3*np.random.default_rng(1).random((h,w)),0,1)
x0,y0,w,h=RC['hair']; NV=6
for e in range(NV): paste((x0,y0+h*(e+.04)/NV,w,h*.92/NV),lambda a,b:hair_strip(a,b,40+e,bold=PK))
x0,y0,w,h=RC['kelp']; [paste((x0,y0+h*.5*e,w,h*.5),lambda a,b:kelp_strip(a,b,e)) for e in(0,1)]; paste(RC['chain'],lambda a,b:chain_strip(a,b))
# spread colours a few texels past every edge so nothing shows at the seams
full=m.copy()
for n in('hair','kelp','chain'): x0,y0,w,h=[int(round(v*N)) for v in RC[n]]; full[y0:y0+h,x0:x0+w]=True
dist,ix=distance_transform_edt(~full,return_indices=True); nr=dist<14
for k_ in I: a=I[k_]; a[nr]=a[ix[0][nr],ix[1][nr]]
wash=noise2(N,7,11,5)*.6+noise2(N,22,12,3)*.4; w3=np.full((N,N),.5,np.float32); w3[m]=.5+.5*(vnoise(tp.astype(np.float64),5.,31)*.55+vnoise(tp.astype(np.float64),13.,32)*.3+vnoise(tp.astype(np.float64),34.,33)*.2); w3=np.where(m,w3,wash); w3[nr]=w3[ix[0][nr],ix[1][nr]]
b8=lambda a:(np.clip(a,0,1)*255+.5).astype(np.uint8); OUT=os.path.dirname(R)+'/gd5/m/'
Image.fromarray(np.stack([b8(I['T1']/1.25),b8(I['T2']/1.25),b8(I['ink']),b8(I['tone']+.5)],2)).save(OUT+'src/regent_ink_%d.png'%N,compress_level=1); PK<1.5 and Image.fromarray(np.stack([b8(w3),b8(I['grad']),b8(I['blood']),b8(I['cut'])],2)).save(OUT+'src/regent_map.png',compress_level=1); say('pictures')
pv=[Image.fromarray(b8(np.where(I['T1']<t_,0,1)*np.where(I['ink']>.5,0,1)*(.25+.75*I['cut']))).resize((1000,1000),Image.BOX) for t_ in(.45,.85)]; a=Image.new('L',(2000,1000)); a.paste(pv[0],(0,0)); a.paste(pv[1],(1000,0)); a.save(R+'/shot/tex_%d.png'%N)
