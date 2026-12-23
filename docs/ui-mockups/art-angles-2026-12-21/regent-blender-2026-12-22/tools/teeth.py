"""Long, crooked, missing teeth instead of a dentist's model."""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from sdf import *; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
d=np.load(R+'/work/posed.npz'); g=np.random.default_rng(21); V=[];T=[];A=[];k=0
for nm,s in(('teethU',-1),('teethL',1)):
    v,t=d[nm+'|v'].astype(float),d[nm+'|t']; n=len(v); c,l=connected_components(coo_matrix((np.ones(len(t)*2,np.int8),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(n,n)),directed=False); fl=l[t[:,0]]; mid=v.mean(0)
    for i in range(c):
        p=v[l==i]; 
        if g.random()<.05: continue
        z0,z1=p[:,2].min(),p[:,2].max(); root=z1 if s<0 else z0; f=(p[:,2]-root)*s/(z1-z0); ctr=p.mean(0); ctr[2]=root; front=np.clip(1-abs(ctr[0])/.045,0,1); st=g.uniform(1.05,1.5)+.55*front*g.random(); q=p-ctr; tp=1-.42*np.clip(f,0,1)**1.5*g.uniform(.5,1); q[:,0]*=tp; q[:,1]*=tp; q[:,2]*=st
        a,b,c_=g.normal(0,.13),g.normal(0,.16),g.normal(0,.35); Rm=lambda ax,x:np.array({'x':[[1,0,0],[0,np.cos(x),-np.sin(x)],[0,np.sin(x),np.cos(x)]],'y':[[np.cos(x),0,np.sin(x)],[0,1,0],[-np.sin(x),0,np.cos(x)]],'z':[[np.cos(x),-np.sin(x),0],[np.sin(x),np.cos(x),0],[0,0,1]]}[ax]); q=q@(Rm('x',a)@Rm('y',b)@Rm('z',c_)).T
        tt=t[fl==i]; u,inv=np.unique(tt,return_inverse=True); mp=np.full(n,-1); mp[np.where(l==i)[0]]=np.arange((l==i).sum()); V.append(q+ctr);T.append(mp[tt]+k);A.append(1-np.clip(f,0,1)); k+=len(q)
V=np.concatenate(V).astype(np.float32); np.savez(R+'/work/teeth.npz',v=V,t=np.concatenate(T).astype(np.int32),root=np.concatenate(A).astype(np.float32),nu=0); print('TEETH',len(V))
