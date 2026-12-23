"""Ink the pilgrim. usage: pil_ink.py size pen-scale"""
from strips import *; from scipy.ndimage import map_coordinates; N=int(sys.argv[1]); K=float(sys.argv[2]); LG=np.load(W+'pil_light.npz'); MD=np.load(W+'pil_mid.npz'); H=np.load(W+'pil_hi.npz'); V,T,UV,RR,G_=LG['v'],LG['t'],LG['uv'],LG['r'],LG['g']; RC=eval(str(LG['rc'])); mv,mt,mn,mr=MD['v'],MD['t'],MD['n'],MD['r'].astype(int)
rt=RR[T[:,0]]; ti=np.where((rt<=13)|((rt==14)&(np.arange(len(T))<int(LG['nsolid']))))[0]; tid=np.full((N,N),-1,np.int32); ba=np.full((N,N,4),-9.,np.float32); raster(UV[ti].astype(np.float64),N,tid,ba); m=tid>=0; ty,tx=np.where(m); f=ti[tid[m]]; b=ba[m][:,:3]; VN=vnorm(V,T); tp=(V[T[f]]*b[...,None]).sum(1); tn=(VN[T[f]]*b[...,None]).sum(1); tn/=np.maximum(np.linalg.norm(tn,axis=1),1e-9)[:,None]; tg=(G_[T[f]]*b).sum(1); tr_=np.take_along_axis(RR[T[f]],b.argmax(1)[:,None],1)[:,0].astype(int); ur=np.zeros(len(tp)); lr=np.zeros(len(tp)); tq=tp.copy()
for reg,rc,G in((12,'cape','CX'),(13,'gown','SX')):
    q=tr_==reg; x0,y0,w,h=RC[rc]; u_,l_=((tx[q]+.5)/N-x0)/w,((ty[q]+.5)/N-y0)/h; ur[q],lr[q]=u_,l_; g=H[G]; tq[q]=np.stack([map_coordinates(g[...,k],[np.clip(u_,0,1)*(g.shape[0]-1),np.clip(l_,0,1)*(g.shape[1]-1)],order=1) for k in range(3)],-1); d_,i=cKDTree(mv[mr==reg]).query(tq[q]); tn[q]=mn[mr==reg][i]
say('texels',len(tp))
wp=np.select([mr==12,mr==13,mr==2,mr==5,mr==1,mr==4],[1.2,1.4,2.5,1.4,.5,.6],1.5); fl=flow(mv,mt,mn,MD['pr']*1.,wp,8); pen=Pen(mv,mt,mn,mr)
dens=np.select([mr==0,mr==9,mr==3,mr==2,mr==6,mr==12,mr==13],[.55,.62,.5,.62,.55,1.0,.95],.85); dens=np.where((mr==12)&(mv[:,2]>1.36),.75,dens)
s1=pen.strokes(fl,[(.0135,.03,.20,2.2,6,40),(.0085,.14,.38,2.0,5,36),(.0056,.34,.62,1.8,4,28),(.0040,.58,.84,1.6,4,18)],dens=dens,K=K,h=.0034); an=np.radians(56); s2=pen.strokes(fl*np.cos(an)+np.cross(mn,fl)*np.sin(an),[(.0080,.54,.76,1.8,4,14),(.0052,.72,.94,1.6,3,11)],dens=dens,K=K,h=.0034); say('strokes')
wd=np.full(17,.00165); wd[[0,9,3,6]]=.00115; wd[2]=.0012; wd[[12]]=.0019; W1=lambda st,i:K*wd[st['r'][i]]*np.clip(st['ln'][i]/(.06*K),.5,1.35); T1=threshold(tq,tn,tr_,s1,W1,.62,h=.0034,P=K); T2=threshold(tq,tn,tr_,s2,lambda st,i:W1(st,i)*.75,.5,h=.0034,P=K); say('lines')
hv,hc,hr=MD['hv'],MD['hc'],MD['hr'].astype(int); d,i=cKDTree(sh(hv,hr)).query(sh(tq,tr_),k=3,workers=-1); c=hc[i].mean(1); c[tr_==14]=0
def cut_c(u,l): a=np.abs(u-.5)*2*np.pi; face=np.hypot(a/.90,(l-.188)/.098)-1; hem=np.interp(a,[0,.5,1.1,1.6,1.85,2.02,2.25,np.pi],[.560,.535,.530,.545,.61,.80,.945,.985]); return face*.11,(hem-l)*1.25
sc=tr_==12; sg_=tr_==13; dfc,dh=cut_c(ur[sc],lr[sc]); g=np.random.default_rng(4); ax=np.abs(ur[sc]-.5)*2*np.pi; xx=ur[sc]*2.05
kk=np.r_[0,np.cumsum(g.uniform(.03,.10,60))]; vv=g.random(60)**1.7; vv[1::2]*=.2; vv=np.r_[0,vv]; tear=np.interp(xx,kk,vv)*np.interp(ax,[0,1.4,2.2,np.pi],[.035,.03,.13,.17])+.010*np.interp(xx,np.arange(0,2.2,.008),g.random(275)); dh2=dh-tear
for _ in range(7):
    c0=g.uniform(.05,.30) if _%2 else g.uniform(.70,.95); Lh=g.uniform(.12,.34); y=dh; wv=.010*np.clip(1-y/Lh,0,1)**.8+1e-5; dx=np.abs(ur[sc]-c0-.010*np.sin(y*15+c0*9))*2.05; dh2=np.where(y<Lh,np.minimum(dh2,dx-wv),dh2)
dcl=np.minimum(dfc,dh2); dsk=rags(ur[sg_],lr[sg_],2.0,.51,8,.13,2)
# soft shade: what is closed in by the body and by the cloth that hangs over it
ctri=np.where(rt==12)[0]; cu=UV[ctri].mean(1); x0,y0,w,h=RC['cape']; uu,ll=(cu[:,0]-x0)/w,(cu[:,1]-y0)/h; a1,a2=cut_c(uu,ll); solid=np.r_[np.where(rt<=9)[0],ctri[(a1>0)&(a2>0)],np.where(rt==13)[0]]; q=RayMeshIntersector(trimesh.Trimesh(V,T[solid],process=False)); st=max(1,N//1024); k=np.where((ty%st==0)&(tx%st==0))[0]; hit=np.zeros(len(k)); NR=48; g=np.random.default_rng(3)
for i in range(NR): d=g.standard_normal((len(k),3)); d/=np.linalg.norm(d,axis=1)[:,None]; d=d+tn[k]*1.02; d/=np.linalg.norm(d,axis=1)[:,None]; hit+=q.intersects_first(tp[k]+tn[k]*.007,d)>=0
ao=np.zeros((N//st+1,)*2,np.float32); wt=np.zeros_like(ao); ao[ty[k]//st,tx[k]//st]=hit/NR; wt[ty[k]//st,tx[k]//st]=1; ao=gaussian_filter(ao,1.)/np.maximum(gaussian_filter(wt,1.),1e-3); ao=ao[ty//st,tx//st]; say('shade')
fine,broad=np.clip(c[:,0],-4,4),np.clip(c[:,1],-4,4); P_=tq.astype(np.float64); n1=vnoise(P_,9.,1)*.6+vnoise(P_,21.,2)*.4; wob=vnoise(P_,60.,5); body=tr_<=5; cloth=(tr_==12)|(tr_==13)
tone=.30*ss(.25,.95,ao)+np.select([tr_==12,tr_==13,tr_==2,tr_==5,tr_==9,tr_==3],[.105,.10,.07,.075,.03,.03],.08)*np.clip(broad,-2.2,2.6)+.032*np.clip(fine,-2,3)+.05*n1+np.select([tr_==12,tr_==13,tr_==1,tr_==4,tr_==5,tr_==6,tr_==2,tr_==9,tr_==0],[.13,.03,.05,.09,.20,.27,-.06,-.08,.02],0.)+np.where(tr_==3,np.where(tp[:,0]>.1,-.05,.16),0)
sm=tr_<=5; ink=np.where(sm,np.maximum(ss(1.9,2.6,broad+.4*wob),ss(2.2,3.,fine+.3*wob)*.9),0)*(K<1.5); ink=np.where(tr_==2,np.maximum(ink,ss(1.25,1.9,broad+.3*wob)),ink); ink=np.where((tr_==0)|(tr_==6)|((tr_==9)&(tp[:,2]<1.5)),np.maximum(ss(1.3,2.0,broad+.3*wob),ss(1.5,2.2,fine+.3*wob))*(K<2.5),ink); ink=np.where(cloth,ss(2.1,2.6,broad+.4*wob)*(K<1.5),ink)
# face in the dark of the hood, two pale eyes
fz=(tr_==0)&(tp[:,2]>1.49)&(np.abs(tp[:,0])<.12); wr=(tr_==2)&(tp[:,2]>1.44)&(tp[:,1]<-.02); ex=np.abs(tp[:,0])-.0345; ez=tp[:,2]-1.5625-.10*ex; eye=np.hypot(ex/.0135,ez/.0052); tone=np.where(fz,.62,tone); tone=np.where(wr,tone+.10+.35*ss(1.50,1.55,tp[:,2]),tone); es=max(1.,K**.55); eye=eye/es; on=fz&(eye<1); tone=np.where(on,-.5,tone); T1=np.where(on,2.,T1); T2=np.where(on,2.,T2); ink=np.where(fz,np.where(eye<1,0.,1.),ink); ink=np.where(on&(np.hypot(ex+.001,ez)<.0030*es**.5)&(K<2.5),1.,ink)
cut=np.ones(len(tp),np.float32); cut[sc]=ss(-.0018*K,.0018*K,dcl); cut[sg_]=ss(-.0018*K,.0018*K,dsk); e=.0060*K**.8
ink[sc]=np.maximum(ink[sc],ss(e*1.4,e,dcl+.0015*wob[sc])); ink[sg_]=np.maximum(ink[sg_],ss(e*1.4,e,dsk+.0015*wob[sg_]))
rim=ss(.010,.012,dfc)*ss(.0165,.0145,dfc)*(np.abs(((np.arctan2((lr[sc]-.188)/.098,(ur[sc]-.5)*2*np.pi/.9)*9)%1)-.5)<.33); ink[sc]=np.maximum(ink[sc],rim*(K<2.5))   # stitches round the hood
hemst=ss(.013,.015,dh2)*ss(.020,.018,dh2)*(np.abs(((xx/.030)%1)-.5)<.32); ink[sc]=np.maximum(ink[sc],hemst*(K<1.5)*.8); fr=ss(.055,.0,dh2)*ss(.62,.9,np.abs(((xx/.0095)%1)-.5)*2+.15*wob[sc]); ink[sc]=np.maximum(ink[sc],fr*.9*(K<3)); fr=ss(.06,.0,dsk)*ss(.62,.9,np.abs(((ur[sg_]*2./.0095)%1)-.5)*2+.15*wob[sg_]); ink[sg_]=np.maximum(ink[sg_],fr*.9*(K<3)); tone[sc]+=.10*ss(.2,.0,dh2); tone[sg_]+=.06*ss(.4,1.,lr[sg_])+.10*ss(.25,.0,lr[sg_])
# stitches and flap on the leather, edges of the belt
le=(tr_==6)&(tp[:,2]>.98)&(tp[:,2]<1.03); y=np.abs(tp[:,2]-1.005); ink=np.where(le&(y>.0125)&(y<.0150)&(np.abs((np.arctan2(tp[:,0],-tp[:,1])*13)%1-.5)<.34)&(K<2.5),1.,ink)
# blade: a middle ridge and an edge
bl=(tr_==9)&(tp[:,2]>1.80); s=H['v'] if 'v' in H.files else None; bx=np.abs(tp[:,0]+.300); ink=np.where(bl&(bx<.0016*max(1,K*.7))&(tp[:,2]<2.09),1.,ink); tone=np.where(bl,np.where(tp[:,0]+.3>0,.16,-.20)+.05*n1,tone)
# blood: from the blade down the shaft; up from the boots and the hems
bld=np.ones(len(tp)); lane=.5+.5*vnoise(P_*A(1,1,.12),50.,9); sp=(tp[:,2]>1.2)&np.isin(tr_,[9,3,2])&(np.hypot(tp[:,0]+.30,tp[:,1]+.25)<.07); bld=np.where(sp,np.clip((2.12-tp[:,2])/1.0+(lane-.5)*.35,0.02,1),np.clip(.42+tp[:,2]*.9+(lane-.5)*.55+.2*n1,.10,1)); hnd=np.min([np.linalg.norm(tp-A(-.300,-.250,1.075),axis=1)],0); bld=np.where((hnd<.12)&(tr_==0),np.clip(.35+(lane-.5)*.6,0,1),bld); say('marks')
def img(x,fill=0.): a=np.full((N,N),fill,np.float32); a[m]=x; return a
I=dict(T1=img(T1,2.),T2=img(T2,2.),ink=img(ink),tone=img(tone),grad=img(tg),blood=img(bld,1.),cut=img(cut)); full=m.copy(); x0,y0,w,h=RC['hair']
for e in range(2):
    x,y,ww,hh=[int(round(v*N)) for v in(x0+w*(.5*e+.02),y0,w*.46,h)]; u,l=np.meshgrid((np.arange(ww)+.5)/ww,(np.arange(hh)+.5)/hh); d=np.minimum(np.minimum(u,1-u)*.048-.004-.003*np.sin(l*21+e),(1-l)*.33-.02-.05*np.abs(np.sin(u*7+e))); s_=np.s_[y:y+hh,x:x+ww]; I['cut'][s_]=ss(-.0018*K,.0018*K,d); I['ink'][s_]=ss(e_:=.0055*K**.8,e_*.7,d); I['T1'][s_]=.62+.5*np.abs(((u*4+.5*np.sin(l*7+e))%1)-.5)*2; I['tone'][s_]=-.22+.16*np.sin(l*17+u*3+e); I['grad'][s_]=l; I['blood'][s_]=np.clip(.35+l*.6,0,1); full[s_]=True
dist,ix=distance_transform_edt(~full,return_indices=True); nr=dist<14
for k_ in I: a=I[k_]; a[nr]=a[ix[0][nr],ix[1][nr]]
b8=lambda a:(np.clip(a,0,1)*255+.5).astype(np.uint8); OUT=os.path.dirname(R)+'/gd5/m/src/'; Image.fromarray(np.stack([b8(I['T1']/1.25),b8(I['T2']/1.25),b8(I['ink']),b8(I['tone']+.5)],2)).save(OUT+'pilgrim_ink_%d.png'%N,compress_level=1)
if K<1.5:
    wash=noise2(N,7,11,5)*.6+noise2(N,22,12,3)*.4; w3=np.full((N,N),.5,np.float32); w3[m]=.5+.5*(vnoise(P_,5.,31)*.55+vnoise(P_,13.,32)*.3+vnoise(P_,34.,33)*.2); w3=np.where(m,w3,wash); w3[nr]=w3[ix[0][nr],ix[1][nr]]; Image.fromarray(np.stack([b8(w3),b8(I['grad']),b8(I['blood']),b8(I['cut'])],2)).save(OUT+'pilgrim_map.png',compress_level=1)
say('pictures',N)
