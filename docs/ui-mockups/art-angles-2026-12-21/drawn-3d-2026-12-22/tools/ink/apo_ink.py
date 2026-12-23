"""Ink the giant and put the pictures together. usage: apo_ink.py size pen-scale"""
from strips import *; N=int(sys.argv[1]); K=float(sys.argv[2]); LG=np.load(W+'apo_light.npz'); MD=np.load(W+'apo_mid.npz'); V,T,UV,RR,G_=LG['v'],LG['t'],LG['uv'],LG['r'],LG['g']; RC=eval(str(LG['rc'])); mv,mt,mn,mr=MD['v'],MD['t'],MD['n'],MD['r'].astype(int); circ,lm=float(LG['circ']),float(LG['lm'])
rt=RR[T[:,0]]; ti=np.where(rt<=13)[0]; tid=np.full((N,N),-1,np.int32); ba=np.full((N,N,4),-9.,np.float32); raster(UV[ti].astype(np.float64),N,tid,ba); m=tid>=0; ty,tx=np.where(m); f=ti[tid[m]]; b=ba[m][:,:3]; VN=vnorm(V,T); tp=(V[T[f]]*b[...,None]).sum(1); tn=(VN[T[f]]*b[...,None]).sum(1); tn/=np.maximum(np.linalg.norm(tn,axis=1),1e-9)[:,None]; tg=(G_[T[f]]*b).sum(1); tr_=rt[f].astype(int); tq=tp.copy(); q=tr_==13; x0,y0,w,h=RC['gown']; ur,lr=((tx[q]+.5)/N-x0)/w,((ty[q]+.5)/N-y0)/h; tq[q]=np.c_[ur*circ,np.zeros(q.sum()),-lr*lm]; say('texels',len(tp))
fl=flow(mv,mt,mn,MD['pr']*1.,np.where(mr==0,.9,3.),8); q_=mr==13; fl[q_]=MD['pr'][q_]; pen=Pen(mv,mt,mn,mr); J=json.load(open(W+'joints.json')) if 'json' in globals() else __import__('json').load(open(W+'joints.json')); hands=[A(*J['T']['W.'+s])+A(.03,-.1,-.14) for s in 'LR']
dens=np.where(mr==0,.92,np.where(mr==3,.55,1.05)); [dens.__setitem__(slice(None),np.where((mr==0)&(np.linalg.norm(mv-c,axis=1)<.25),.66,dens)) for c in hands]; dens=np.where((mr==0)&(mv[:,1]<-.50)&(mv[:,2]>1.5),.66,dens)
s1=pen.strokes(fl,[(.0165,.03,.20,2.2,8,44),(.0102,.14,.38,2.0,6,40),(.0066,.34,.62,1.8,5,32),(.0046,.58,.84,1.6,4,20)],dens=dens,K=K); an=np.radians(56); s2=pen.strokes(fl*np.cos(an)+np.cross(mn,fl)*np.sin(an),[(.0095,.54,.76,1.8,4,16),(.0060,.72,.94,1.6,3,12)],dens=dens,K=K); say('strokes')
wd=np.full(17,.0020); wd[3]=.0012; wd[13]=.0024; W1=lambda st,i:K*wd[st['r'][i]]*np.clip(st['ln'][i]/(.07*K),.5,1.35); tn_=tn.copy(); tn_[tr_==13]=(0,-1,0); T1=threshold(tq,tn_,tr_,s1,W1,.62,P=K); T2=threshold(tq,tn_,tr_,s2,lambda st,i:W1(st,i)*.75,.5,P=K); say('lines')
hv,hc,hr=MD['hv'],MD['hc'],MD['hr'].astype(int); g=np.random.default_rng(0); q=np.where((hr!=0)|(g.random(len(hv))<.7))[0]; d,i=cKDTree(sh(hv[q],hr[q])).query(sh(tq,tr_),k=3,workers=-1); c=hc[q][i].mean(1)
# soft shade: closed in by the body, and by the hair for the head
q=RayMeshIntersector(trimesh.Trimesh(V,T[rt<=13],process=False)); st=max(1,N//1024); k=np.where((ty%st==0)&(tx%st==0))[0]; hit=np.zeros(len(k)); NR=40; g=np.random.default_rng(3)
for i in range(NR): d=g.standard_normal((len(k),3)); d/=np.linalg.norm(d,axis=1)[:,None]; d=d+tn[k]*1.02; d/=np.linalg.norm(d,axis=1)[:,None]; hit+=q.intersects_first(tp[k]+tn[k]*.006,d)>=0
ao=np.zeros((N//st+1,)*2,np.float32); wt=np.zeros_like(ao); ao[ty[k]//st,tx[k]//st]=hit/NR; wt[ty[k]//st,tx[k]//st]=1; ao=gaussian_filter(ao,1.)/np.maximum(gaussian_filter(wt,1.),1e-3); ao=ao[ty//st,tx//st]; ao[(tr_==13)]*=.35; say('shade')
fine,broad=np.clip(c[:,0],-4,4),np.clip(c[:,1],-4,4); P_=tp.astype(np.float64); n1=vnoise(P_,9.,1)*.6+vnoise(P_,21.,2)*.4; wob=vnoise(P_,60.,5); sk=tr_==0; face=ss(-.50,-.62,tp[:,1])*(tp[:,2]<1.78)*(tp[:,2]>1.4)*sk
tone=.27*ss(.25,.95,ao)+np.where(tr_==13,.075,.085)*np.clip(broad,-2,2.6)+.03*np.clip(fine,-2,3)*sk+np.where(tr_==13,.10,np.where(tr_==3,.02,.02))+.05*n1+.16*face+.75*ss(.50,.74,ao)*face
ink=np.where(sk,np.maximum(ss(1.7,2.3,broad+.4*wob),ss(2.0,2.8,fine+.3*wob)*.9),0)*(K<1.5)
u_=A(0,-.992,-.128); f_=A(0,.128,-.992); q_=tp-A(0,-.480,1.660); k_=np.sqrt((q_[:,0]/.037)**2+((q_@f_)/.074)**2+((q_@u_)/.054)**2); ink=np.where(sk&(k_<1.03),1.,ink)  # mouth: black
cut=np.ones(len(tp),np.float32); s=tr_==13; d=rags(ur,lr,circ,lm,12,.60,9); d=np.minimum(d,lr*lm-.006-.010*np.abs(np.sin(ur*circ*31+np.sin(ur*circ*70)))); cut[s]=ss(-.002*K,.002*K,d); ink[s]=np.maximum(ink[s],ss(.0085*K**.8,.0055*K**.8,d+.002*wob[s])); fr=ss(.09,.0,d)*ss(.62,.9,np.abs(((ur*circ/.011)%1)-.5)*2+.15*wob[s]); ink[s]=np.maximum(ink[s],fr*.9*(K<3)); tone[s]+=-.02+.12*ss(.25,.0,d)+.08*ss(.35,1.,lr)
# belt: a cord drawn round the top of the cloth
y=lr*lm; bt=(y>.030)&(y<.050); tw=np.abs(((ur*circ/.026+y/.05)%1)-.5)*2; ink[s]=np.where(bt&((np.abs(y-.040)>.0075)|(tw>.86)),1.,np.where(bt,0,ink[s])); T1[s]=np.where(bt,2.,T1[s]); T2[s]=np.where(bt,2,T2[s]); tone[s]=np.where(bt,-.1,tone[s])
# blood: from the hands and the mouth, down the cane
src=np.concatenate([np.array([A(*q) for s_ in 'LR' for f_ in J['F'][s_].values() for q in f_]),np.linspace(A(.125,-.40,1.168),A(.075,-.42,.2),24),A([0,-.60,1.52],[.03,-.60,1.53],[-.03,-.60,1.53])]); dn=np.concatenate([src+A(0,0,-z) for z in np.linspace(0,.6,31)]); dz=np.repeat(np.linspace(0,.6,31),len(src)); dd,i=cKDTree(dn*A(1,1,.5)).query(tp*A(1,1,.5),k=6,workers=-1); lane=.5+.5*vnoise(P_*A(1,1,.1),46.,9); bl=np.clip((dd*6.+dz[i]*.7).min(1)+(lane-.45)*.5+.12*n1,0,1); bl[s]=np.clip(1.05-lr+(lane[s]-.5)*.5,.12,1); ft=sk&(tp[:,2]<.35); bl[ft]=np.minimum(bl[ft],np.clip(.25+tp[ft][:,2]*2.6+(lane[ft]-.5)*.5,0,1)); say('blood')
def img(x,fill=0.): a=np.full((N,N),fill,np.float32); a[m]=x; return a
I=dict(T1=img(T1,2.),T2=img(T2,2.),ink=img(ink),tone=img(tone),grad=img(tg),blood=img(bl,1.),cut=img(cut))
x0,y0,w,h=RC['hair']; NV=int(LG['nv'])
for e in range(NV):
    x,y,ww,hh=[int(round(v*N)) for v in(x0+w*(e+.04)/NV,y0,w*.92/NV,h)]; T_,k_,a_,t_,e_=long_strip(hh,ww,70+e,bold=K); s_=np.s_[y:y+hh,x:x+ww]; I['T1'][s_]=T_.T; I['T2'][s_]=e_.T; I['ink'][s_]=k_.T; I['cut'][s_]=a_.T; I['tone'][s_]=t_.T; l=np.linspace(0,1,hh)[:,None]; I['grad'][s_]=l; I['blood'][s_]=np.clip(1.02-l*.95+.22*(np.random.default_rng(e).random((1,ww))-.5)*l,0.03,1)
full=m.copy(); xx,yy,ww,hh=[int(round(v*N)) for v in RC['hair']]; full[yy:yy+hh,xx:xx+ww]=True; dist,ix=distance_transform_edt(~full,return_indices=True); nr=dist<14
for k_ in I: a=I[k_]; a[nr]=a[ix[0][nr],ix[1][nr]]
b8=lambda a:(np.clip(a,0,1)*255+.5).astype(np.uint8); OUT=os.path.dirname(R)+'/gd5/m/src/'; Image.fromarray(np.stack([b8(I['T1']/1.25),b8(I['T2']/1.25),b8(I['ink']),b8(I['tone']+.5)],2)).save(OUT+'apology_ink_%d.png'%N,compress_level=1)
if K<1.5:
    wash=noise2(N,7,11,5)*.6+noise2(N,22,12,3)*.4; w3=np.full((N,N),.5,np.float32); w3[m]=.5+.5*(vnoise(P_,5.,31)*.55+vnoise(P_,13.,32)*.3+vnoise(P_,34.,33)*.2); w3=np.where(m,w3,wash); w3[nr]=w3[ix[0][nr],ix[1][nr]]; Image.fromarray(np.stack([b8(w3),b8(I['grad']),b8(I['blood']),b8(I['cut'])],2)).save(OUT+'apology_map.png',compress_level=1)
say('pictures',N)
