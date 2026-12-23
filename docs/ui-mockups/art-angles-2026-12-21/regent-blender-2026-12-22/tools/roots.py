import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from sdf import *; import json, time
from scipy.spatial import cKDTree
T0=time.time(); say=lambda *a:print('ROOT %.1f'%(time.time()-T0),*a,flush=True)
J=json.load(open(R+'/work/joints.json')); Kn=np.array(J['leg'][1]); An=np.array(J['leg'][2])
TT=[ # path, base radius, tip radius
 ('L1',[(.05,.09,1.60),(.30,.27,1.58),(.66,.24,1.38),(.95,.02,1.02),(1.02,-.24,.66),(.90,-.42,.46),(.74,-.42,.50),(.70,-.33,.58)],.078,.008),
 ('L2',[(.06,.08,1.38),(.30,.30,1.10),(.58,.36,.70),(.88,.20,.36),(1.12,-.08,.20),(1.20,-.36,.30),(1.10,-.54,.46),(.96,-.54,.52)],.074,.007),
 ('L3',[(.04,.09,1.30),(.18,.32,.86),(.36,.42,.36),(.56,.28,.055),(.74,-.02,.035),(.72,-.32,.035),(.54,-.52,.06),(.38,-.56,.16)],.068,.007),
 ('L4',[(.05,.10,1.74),(.30,.36,1.92),(.58,.42,2.20),(.84,.22,2.36),(.96,-.04,2.24),(.90,-.24,2.02),(.76,-.28,1.92),(.68,-.20,1.96)],.060,.007),
 ('R1',[(-.05,.09,1.56),(-.34,.24,1.46),(-.70,.16,1.18),(-.94,-.08,.80),(-.96,-.34,.52),(-1.10,-.52,.38),(-1.27,-.50,.46),(-1.30,-.38,.56)],.080,.008),
 ('R2',[(-.05,.08,1.34),(-.24,.34,1.00),(-.52,.44,.52),(-.84,.30,.14),(-1.08,.02,.04),(-1.10,-.26,.05),(-.92,-.46,.10),(-.76,-.44,.20)],.072,.007),
 ('R3',[(-.03,.10,1.28),(-.12,.34,.80),(-.26,.50,.34),(-.40,.60,.06),(-.62,.62,.04),(-.80,.50,.05),(-.86,.34,.12),(-.80,.26,.20)],.058,.006),
 ('R4',[(-.05,.10,1.78),(-.36,.34,1.86),(-.72,.36,1.98),(-1.02,.14,1.92),(-1.12,-.14,1.68),(-1.02,-.32,1.46),(-.88,-.32,1.42),(-.84,-.22,1.50)],.060,.007)]
hx=[Kn*[-1,1,1]*(1-s)+An*[-1,1,1]*s for s in np.linspace(0,1,9)]; TT.append(('Leg',[(-.06,.06,1.24),(-.17,.10,1.00)]+[tuple(p+np.array([np.cos(a)*.066,np.sin(a)*.070+.02,0])) for p,a in zip(hx,np.linspace(1.2,1.2+4.6*np.pi/1.6,9))]+[(-.30,-.10,.03),(-.33,-.28,.03)],.024,.005))
parts=[];cl=[];cr=[];ci=[];cu=[];spec={}; g=np.random.default_rng(11)
for n,(name,P,r0,r1) in enumerate(TT):
    N=220; C=spline(P,N); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; u=L/L[-1]; rad=r1+(r0-r1)*(1-u)**1.25
    wob=np.stack([fbm(np.c_[u*7,np.full(N,n*3.1),np.full(N,k*9.)],F(1),2,k) for k in range(3)],1)*.035*np.minimum(u*4,1)[:,None]; C=C+wob; C[:,2]=np.maximum(C[:,2],rad*.95)
    T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; Nn=np.zeros_like(C); Nn[0]=np.cross(T[0],[0,0,1.]); Nn[0]/=np.linalg.norm(Nn[0])
    for i in range(1,N): w=Nn[i-1]-T[i]*(Nn[i-1]@T[i]); Nn[i]=w/np.linalg.norm(w)
    B=np.cross(T,Nn); ks=5 if r0>.03 else 3; mesh=[tube(C,rad*.62,18)]
    for k in range(ks):  # twisted strands that part and rejoin
        ph=2*np.pi*k/ks; tw=g.uniform(1.6,2.6)*2*np.pi; loose=1.04+.30*np.sin(u*np.pi*g.uniform(3,6)+k*2); en=np.clip((1.02-u)*14,0,1)*(1 if k<ks-1 else np.clip((g.uniform(.62,.85)-u)*9,0,1))
        o=rad*.58*loose; Q=C+o[:,None]*(np.cos(ph+tw*u)[:,None]*Nn+np.sin(ph+tw*u)[:,None]*B); mesh.append(tube(Q,np.maximum(rad*.46*en*(1+.18*np.sin(u*40+k*2)),.0012),14))
    for k in range(int(4+r0*150)):  # thorns, hooked back towards the body
        i=int(N*g.uniform(.16,.93)); a=g.uniform(0,2*np.pi); d=np.cos(a)*Nn[i]+np.sin(a)*B[i]; Lh=rad[i]*g.uniform(1.0,2.1)+.012; s=np.linspace(0,1,14); q=C[i]+d*(rad[i]*.55+s*Lh)[:,None]-T[i]*(Lh*.75*s**1.8)[:,None]; mesh.append(tube(q,np.maximum(rad[i]*.42*(1-s)**.8,.0007),12))
    parts.append(join([fixdir(*m) for m in mesh])); cl.append(C);cr.append(rad);ci.append(np.full(N,n));cu.append(L); spec[name]=dict(P=C[::11].tolist()+[C[-1].tolist()],r=rad[::11].tolist()+[float(rad[-1])],len=float(L[-1]))
v,t=join(parts); say('bundles',len(v)); a,b=fixdir(*iso(ls(v,t,.0020,.005/.0020+3),.005)); v,t=fixdir(*iso(ls(a,b,.0020,.0065/.0020+3),-.0042)); say('fused',len(v))
C=np.concatenate(cl);rad=np.concatenate(cr);idx=np.concatenate(ci);U=np.concatenate(cu); d,i=cKDTree(C).query(v,workers=-1); T=np.concatenate([np.gradient(c,axis=0) for c in cl]); T/=np.linalg.norm(T,axis=1)[:,None]
X=v.astype(np.float64); rel=X-C[i]; along=U[i]+(rel*T[i]).sum(1); lat=rel-T[i]*(rel*T[i]).sum(1)[:,None]; Q=np.c_[along+idx[i]*7.3,lat[:,0]+lat[:,1]*.7,lat[:,2]+lat[:,1]*.7]; sc=np.clip(rad[i]/.05,.25,1)
bark=fbm(Q,F(20,150,150),4,3,.55,True); fine=fbm(Q,F(90,420,420),3,5,.5,True); ring=fbm(Q,F(160,30,30),2,8,.5,True)
n=normals(v,t); disp=(bark*.0040+fine*.0010+np.clip(ring-.3,0,1)*.0018)*sc; v=(v+n*disp[:,None]).astype(np.float32); 
np.savez(R+'/work/roots.npz',v=v,t=t,id=idx[i].astype(np.int16),u=(U[i]).astype(np.float32),cav=bark.astype(np.float32),rad=rad[i].astype(np.float32)); json.dump(spec,open(R+'/work/roots.json','w')); say('saved',len(v),v.min(0).round(2),v.max(0).round(2))
