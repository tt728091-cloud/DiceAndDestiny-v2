"""the colour layer: pigment under the ink, painted in 3D so it is right from every side.
Every colour has one reason: cold dead skin, bone showing where skin is thin, old blood sunk to the lowest parts, skin worn raw at the joints,
and fresh blood with ONE source (the spine cane), that stains the hands, runs into the cracks, is soaked up by the hair and drips off the edge.
rgb = pigment, alpha = how much blood. -> gd6/m/{body,shell,top,bits}_c.png"""
import time; T0=time.time(); from bk import *; S=os.environ['S']; OUT=S+'/gd6/m/'
J={str(n):B['J'][i] for i,n in enumerate(B['Jn'])}; hx=lambda s:np.array([int(s[i:i+2],16) for i in (0,2,4)],np.float32)/255; sst=lambda x,a,b:(lambda s:s*s*(3-2*s))(np.clip((np.asarray(x,np.float32)-a)/(b-a),0,1))
rng=np.random.default_rng(12); GR_=rng.random((64,64,64)).astype(np.float32)
def noise(p,f,o=3,s=0.):
    r=0;a=.5;t=0
    for k in range(o): r=r+a*nd.map_coordinates(GR_,((p*f*2**k+s+7.3*k)%64).T,order=1,mode='grid-wrap'); t+=a; a*=.5
    return r/t
def mix(a,b,k): k=np.asarray(k,np.float32)[...,None]; return a*(1-k)+b*k
def seg(p,a,b): d=b-a; t=np.clip(((p-a)@d)/(d@d),0,1); return np.linalg.norm(p-a-t[:,None]*d,axis=1),t
near=lambda p,j,r:np.exp(-(np.linalg.norm(p-J[j],axis=1)/r)**2)
SK=dict(base=hx('b3b19f'),wax=hx('e0d3ae'),cold=hx('82938f'),viol=hx('7d6a82'),liv=hx('83495a'),dead=hx('43334a'),raw=hx('a9604f'),vein=hx('4c6a6e'),weather=hx('aab0aa'))
def skin(p,n,rel):
    """p places, n which way they face, rel: +1 ridge .. -1 hollow, read off the drawing"""
    q=p.astype(np.float32); m1=noise(q,3.1); m2=noise(q,8.,3,11.); m3=noise(q,22.,2,5.); y=q[:,1]
    c=np.repeat(SK['base'][None],len(q),0); c=mix(c,SK['weather'],.7*sst(n[:,1],.1,.9)*sst(y,1.2,1.7)); c=mix(c,SK['cold'],.55*sst(m1,.45,.68)); c=mix(c,SK['viol'],.40*sst(m2,.52,.72))
    under=sst(-n[:,1]+.35*(m1-.5),-.15,.75); c=mix(c,SK['viol'],.50*under); c=mix(c,SK['cold'],.45*sst(-rel,.0,.8)*(1-.5*under)); c=mix(c,SK['viol'],.40*sst(-rel,.45,1.2)); c=mix(c,SK['wax'],.62*sst(rel,.05,.9)*(1-.35*under))
    # marbling: thin branching veins
    w=q+.05*np.stack([noise(q,6.,2,k) for k in (1.,21.,41.)],1); v=np.abs(noise(w,7.,2,31.)-.5); c=mix(c,SK['vein'],.50*(1-sst(v,.004,.022))*sst(m1,.38,.55)*(1-.6*sst(rel,.3,.9)))
    # old blood has sunk: feet, shins, hanging hands
    low=1-sst(y+.16*(m1-.5)+.05*(m2-.5),.08,.62); c=mix(c,SK['liv'],.72*low); toe=np.maximum(near(q,'toeN',.13),near(q,'toeF',.13)); c=mix(c,SK['dead'],.6*toe*sst(m2,.3,.6))
    arm=np.zeros(len(q),np.float32)
    for a,b in (('elN','wrN'),('elF','wrF')): d,t=seg(q,J[a],J[b]); arm=np.maximum(arm,sst(t,.45,1.)*(1-sst(d,.09,.13)))
    c=mix(c,SK['liv'],.42*arm*(.6+.8*(m1-.3)))
    # worn raw where bone presses
    raw=np.zeros(len(q),np.float32)
    for j,r in (('kneeN',.115),('kneeF',.115),('elN',.085),('elF',.05),('ankN',.075),('ankF',.075)): raw=np.maximum(raw,near(q,j,r))
    raw=np.maximum(raw,.6*near(q,'shN',.12)); c=mix(c,SK['raw'],.62*sst(raw*(.75+.6*(m2-.35)),.30,.95))
    c*=(.93+.16*m3)[:,None]
    # fresh blood from the cane: both hands, a little way up the wrists, in smears
    bl=np.zeros(len(q),np.float32); sm=noise(q*np.array([1.,.35,1.]),26.,2,3.)
    for a,b,e,k,lo in (('wrN','knN_','tipN',.75,.075),('wrF','knF_','tipF',1.,.09)): d1,t1=seg(q,J[a],J[b]); d2,t2=seg(q,J[b],J[e]); d=np.minimum(d1,d2); u=np.where(d1<d2,t1*.5,.5+t2*.5); bl=np.maximum(bl,k*(1-sst(d,lo,lo+.05))*sst(u+.75*(sm-.5),.12,.72))
    bl=np.maximum(bl,.55*(1-sst(np.linalg.norm(q-J['wrF'],axis=1),.03,.15))*sst(sm,.5,.62))
    return np.clip(c,0,1),bl
def fill(rgba,m): iv=nd.distance_transform_edt(~m,return_distances=False,return_indices=True); return rgba[iv[0],iv[1]]
def save(n,c,b): Image.fromarray((np.clip(np.dstack([c,b]),0,1)*255+.5).astype(np.uint8)).save(OUT+n+'_c.png',compress_level=1)
def relief(l,m,a,b): w=m.astype(np.float32); f=lambda s:cv2.GaussianBlur(l*w,(0,0),s)/(cv2.GaussianBlur(w,(0,0),s)+1e-3); x=f(a); y=f(b); return (x-y)/(.33*y+9)
# ---- body
N=2048; m,_,P,Nn=atlas(N); tx=cv2.resize(np.load('work/b2.npz')['tex'],(N,N),interpolation=cv2.INTER_AREA).astype(np.float32).mean(2); rel=relief(tx,m,8,64); c,b=skin(P[m],Nn[m],rel[m])
# the hair that lies over the neck and back is drawn on the body: it gets the colour of hair
im=Image.new('L',(1024,1280)); ImageDraw.Draw(im).polygon([(330,300),(345,240),(400,175),(470,140),(560,140),(640,170),(700,215),(735,262),(690,238),(640,205),(590,188),(562,192),(546,208),(520,224),(490,243),(463,282),(447,330),(440,400),(425,430),(330,430)],fill=255); hm=cv2.GaussianBlur(np.asarray(im).astype(np.float32)/255,(0,0),7); u_,_z=proj(P[m]); hk=nd.map_coordinates(hm,[u_[:,1]-.5,u_[:,0]-.5],order=1,mode='nearest')*sst(P[m][:,1],1.42,1.55); hk=sst(hk+.35*(noise(P[m].astype(np.float32),16.)-.5),.35,.65); c=mix(c,mix(np.repeat(hx('ddd6bf')[None],len(c),0),hx('b4b3a4'),sst(noise(P[m].astype(np.float32),9.,3,4.),.4,.65)),hk); C_=np.zeros((N,N,4),np.float32); C_[m]=np.c_[c,b]; C_=fill(C_,m); save('body',C_[...,:3],C_[...,3]); print('body',round(time.time()-T0,1))
# ---- hair: old ivory, colder underneath, smoke towards the ends; the ends drink the blood, lock by lock
HZ=np.load('work/hair.npz'); hst=HZ['st']; hid=np.repeat(np.arange(len(hst)-1),np.diff(hst)); from scipy.spatial import cKDTree; HT=cKDTree(HZ['p'][:len(hid)]); LK=np.random.default_rng(5).random(len(hst)).astype(np.float32); LK=.55*LK+.45*(lambda a:np.interp((a/(2*np.pi)+.5)*22,np.arange(64),np.random.default_rng(9).random(64)))(np.array([np.arctan2(*(HZ['p'][a:b].mean(0)[[2,0]]-[.33,-.38])) for a,b in zip(hst[:-1],hst[1:])]+[0.]))
def hair(p,own=None):
    q=p.astype(np.float32); a=np.arctan2(q[:,2]-.33,q[:,0]+.38); r=np.random.default_rng(5).random(4096).astype(np.float32); f=lambda k,s:np.interp((a/(2*np.pi)+.5)*k+s,np.arange(4096),r); y=q[:,1]; d_,i_=HT.query(q,k=14); w_=np.exp(-((d_-d_[:,:1])/.010)**2); lock=(LK[hid[i_]]*w_).sum(1)/w_.sum(1) if own is None else np.full(len(q),LK[own],np.float32); lock=np.clip((lock-.2)/.6,0,1); m1=noise(q,4.); m2=noise(q*np.array([1,.2,1.]),24.,2)
    c=np.repeat(hx('ddd6bf')[None],len(q),0); c=mix(c,hx('b9b7a4'),.7*sst(m2,.42,.65)); c=mix(c,hx('d8c48f'),.55*sst(m1,.45,.7)*sst(y,.5,1.2)); c=mix(c,hx('8c8a86'),.65*(1-sst(y+.35*(lock-.5),.25,1.0)))
    h=.13+.66*lock**2.; return c,(1-sst(y+.05*(m2-.5),h*.72,h*1.12))*(.82+.18*sst(m2,.3,.6))
np.save('work/soak.npy',np.concatenate([hair(HZ['p'][a:b],k)[1] for k,(a,b) in enumerate(zip(hst[:-1],hst[1:]))])); sh=np.load('work/shell.npz'); N=1024; m,_,P,_n=atlas(N,sh['v'].astype(float),sh['f'].astype(np.int64),sh['uv'],sh['n'].astype(float)); c,b=hair(P[m]); C_=np.zeros((N,N,4),np.float32); C_[m]=np.c_[c,b]; C_=fill(C_,m); save('shell',C_[...,:3],C_[...,3])
# ---- stone top: cold slate, damp green at the far rim; blood pools at the cane and the hair and creeps along the cracks
U=2.1; N=1024; xx,zz=np.meshgrid((np.arange(N)+.5)/N*U-U/2,(np.arange(N)+.5)/N*U-U/2); p=np.stack([xx,0*xx,zz],-1).reshape(-1,3).astype(np.float32); rr=np.hypot(xx,zz)/.95; st=cv2.resize(np.asarray(Image.open('work/stone.png').convert('RGB')),(N,N),interpolation=cv2.INTER_AREA).astype(np.float32).mean(2); n1=noise(p,3.,4).reshape(N,N); n2=noise(p,9.,3,9.).reshape(N,N); loc=cv2.GaussianBlur(st,(0,0),14); crack=sst(1-st/(loc+6),.25,.7)
c=np.broadcast_to(hx('8d969b'),(N,N,3)); c=mix(c,hx('6d7d88'),.8*sst(n1,.4,.62)); c=mix(c,hx('b0a893'),.5*sst(n2,.52,.7)); c=mix(c,hx('6a7050'),.65*sst(n1+.35*(rr-.75)+.1*(n2-.5),.55,.70))
cf=ground(np.array([533.,1106.])); hf=np.array([-.45,0,.33]); d1=np.hypot(xx-cf[0],zz-cf[2]); d2=np.hypot((xx-hf[0])/1.15,zz-hf[2]); n3=noise(p,24.,3,2.).reshape(N,N); pool=lambda e:(1-sst(e,-.010,.010))*(.96+.04*sst(e,-.05,-.008)); ang0=lambda u:np.arctan2(*(lambda g:(g[0],g[2]))(ground(np.array([float(u),1128.])))); wx=xx+.10*(n2-.5)+.05*(n3-.5); wz=zz+.10*(n1-.5)
def creek(a,b,w):
    dx,dz=b[0]-a[0],b[1]-a[1]; t=np.clip(((wx-a[0])*dx+(wz-a[1])*dz)/(dx*dx+dz*dz),0,1); return np.hypot(wx-a[0]-t*dx,wz-a[1]-t*dz)-w*(1.15-.5*t)*(.7+.9*n3)
rimp=lambda a:(1.06*np.sin(a),1.06*np.cos(a)); ck=np.minimum.reduce([creek((cf[0],cf[2]),rimp(ang0(533)),.017),creek((-.44,.55),rimp(ang0(339)),.026),creek((-.52,.50),rimp(ang0(275)),.021),creek((cf[0]-.02,cf[2]-.02),(-.25,.52),.013)])
e1=d1+.16*(n2-.5)+.05*(n3-.5)-.05*crack-.075; e2=d2+.42*(n1-.5)+.26*(n2-.5)+.06*(n3-.5)-.12*crack-.245; e1=np.minimum(e1,ck); q1=pool(e1); q2=pool(e2); run=sst(crack,.35,.8)*(1-sst(np.minimum(d1/.62,d2/.80)+.5*(n1-.5),.60,.95)); sp=noise(p,46.,1,6.).reshape(N,N); drops=sst(sp,.86,.89)*(1-sst(np.minimum(d1/.35,d2/.6),.5,1.))
uvs,_z=proj(np.stack([xx,0*xx,zz],-1)); im=Image.new('L',(1024,1280)); ImageDraw.Draw(im).polygon([(74,1050),(150,1030),(230,1005),(430,1005),(474,1060),(440,1080),(380,1086),(300,1100),(230,1092),(130,1070)],fill=255); lie=samp(cv2.GaussianBlur(np.asarray(im).astype(np.float32)/255,(0,0),4),uvs)*sst(st-loc*.75,4,34)*sst(zz,-.12,.02); c=mix(c,hx('d3cbb4'),lie)
b=np.clip(np.maximum.reduce([q1,q2,run*.95,drops*.9,lie*(.35+.6*sst(-d2+.3*(n2-.5),-.62,-.38))]),0,1); save('top',c.astype(np.float32),b.astype(np.float32))
# ---- small things: skirt strip, cane, hands (half the size of bits.png: 2048 x 512)
W_,H_=2048,512; C_=np.zeros((H_,W_,4),np.float32); Q=np.load('work/props.npz'); an=(np.arange(W_)+.5)/W_*2*np.pi-np.pi; tv=(np.arange(128)+.5)/128; A_,T_=np.meshgrid(an,tv); p=np.stack([np.sin(A_)*.9,-T_*.3,np.cos(A_)*.9],-1).reshape(-1,3).astype(np.float32); n1=noise(p,4.,3).reshape(A_.shape); n2=noise(p*np.array([1,.25,1.],np.float32),20.,2,8.).reshape(A_.shape); c=np.broadcast_to(hx('838c93'),(128,W_,3)); c=mix(c,hx('626f7a'),.8*sst(n1,.42,.62)); c=mix(c,hx('5d6a45'),.75*sst(n1+.25*(T_-.5),.56,.72)*sst(n2,.35,.55)); bs=np.zeros_like(A_)
r_=np.random.default_rng(21)
for a0,wd,k_ in ((ang0(275),.060,6),(ang0(339),.070,7),(ang0(533),.045,5)):
    for q_ in range(k_):   # thin runs of different length, each with a round heavy end
        c0=a0+r_.normal(0,wd*.55); w0=r_.uniform(.004,.011); ln=r_.uniform(.25,1.15) if q_ else 1.3; dd=np.abs(A_-c0+.018*(n2-.5)*T_); w_=w0*(1.5-.8*sst(T_,0,.25)+.55*sst(T_,ln-.22,ln-.05)); bs=np.maximum(bs,(1-sst(dd,w_*.75,w_*1.25))*(1-sst(T_,ln-.03,ln+.01)))
C_[:128]=np.dstack([c,np.maximum(bs,.9*(1-sst(T_+.12*(n2-.5),.01,.05))*np.maximum.reduce([1-sst(np.abs(A_-a0),.04,.09) for a0 in (ang0(275),ang0(339),ang0(533))]))])
yy=np.linspace(1.12,0,384)[:,None]; xx=(np.arange(64)[None]+.5)/64*2-1; p=np.stack([np.broadcast_to(xx*.035,(384,64)),np.broadcast_to(yy,(384,64)),0*xx+0*yy],-1).reshape(-1,3).astype(np.float32); n1=noise(p,14.,3).reshape(384,64); n2=noise(p*np.array([1,.3,1.],np.float32),40.,2,4.).reshape(384,64); bone=cv2.resize(np.asarray(Image.open('work/bits.png').convert('RGB'))[256:1024,:128],(64,384),interpolation=cv2.INTER_AREA).astype(np.float32).mean(2)
c=np.broadcast_to(hx('dccba6'),(384,64,3)); c=mix(c,hx('a0855f'),.65*sst(n1,.45,.65)); c=mix(c,hx('6b4a35'),.6*sst(1-bone/90,.2,.8)); vv=np.linspace(583,1109,384)[:,None]; b=np.maximum.reduce([(1-sst(np.abs(vv-752),40,105)),1-sst(vv,600,650),sst(vv,1040,1100)])*np.ones((1,64)); b=np.clip(b*(.55+.9*(n2-.1))+sst(n2,.60,.68)*.65*(1-sst(vv,800,1050)),0,1); C_[128:512,:64]=np.dstack([c,b])
h=np.load('work/hands.npz'); uv=h['uv']*[W_,H_]; _,fi,bc=ras(uv,-h['n'][:,2]+2.,h['f'].astype(np.int64),H_,W_); mh=fi>=0; Ph=lerp(h['v'],h['f'],np.maximum(fi,0),bc)[mh]; Nh=lerp(h['n'],h['f'],np.maximum(fi,0),bc)[mh]; hl=cv2.resize(np.asarray(Image.open('work/bits.png').convert('RGB')),(W_,H_),interpolation=cv2.INTER_AREA).astype(np.float32).mean(2); rl=relief(hl,mh,3,16)
c,b=skin(Ph,Nh,rl[mh]); H4=np.zeros((H_,W_,4),np.float32); H4[mh]=np.c_[c,b]; H4=fill(H4,mh); zone=np.zeros((H_,W_),bool); zone[128:,64:]=1; C_[zone]=H4[zone]; save('bits',C_[...,:3],C_[...,3]); print('all painted',round(time.time()-T0,1))
