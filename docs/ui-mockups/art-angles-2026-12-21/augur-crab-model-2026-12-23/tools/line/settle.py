"""settle.py : pieces that hang in the air are slid along the line of sight until they touch the body: the front view stays exactly the same, from the side nothing floats. Run after body (keeps the first body in work/body0.npz)."""
from k import *; import shutil; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.spatial import cKDTree
if not os.path.exists('work/body0.npz'): shutil.copy('work/body.npz','work/body0.npz')
B=dict(np.load('work/body0.npz',allow_pickle=True)); v,f=B['v'].astype(float),B['f']; NEAR=.02; TOUCH=.010
# fillers that run steeply into the depth look like rungs or walls from the side: lay them flat at their front end
if 'pt' in B:
    kd_,pt_=B['kd'],B['pt']; dep=lambda X:-(X@RW-CC)[:,2]; body_v=np.zeros(len(v),bool); body_v[f[kd_!=1].ravel()]=True; flat=0
    d=dep(v); p0,_=proj(v); W_=p0*d[:,None]/FX
    for p in np.unique(pt_[kd_==1]):
        F=np.where((pt_==p)&(kd_==1))[0]; i=np.unique(f[F]); q=f[F]; dz=np.ptp(d[q],1); sx=np.sqrt(np.ptp(W_[q][...,0],1)**2+np.ptp(W_[q][...,1],1)**2)+1e-6; a_=np.linalg.norm(np.cross(v[q[:,1]]-v[q[:,0]],v[q[:,2]]-v[q[:,0]]),axis=1); st_=(a_*(dz>1.6*sx)).sum()/a_.sum()
        if st_<.35: continue
        i=i[~body_v[i]]; 
        if not len(i): continue
        t=np.quantile(d[i],.04); s_=1+(t-d[i])*np.where(np.abs(d[i]-t)<.012,0,1)/d[i]; v[i]=((v[i]@RW-CC)*s_[:,None]+CC)@RW.T; flat+=1
    print('steep fillers laid flat',flat)
_,w=np.unique(np.round(v,4),axis=0,return_inverse=True); w=w.ravel(); g=w[f]; n=w.max()+1; e=np.r_[g[:,[0,1]],g[:,[1,2]]]; k,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),directed=False); fl=l[g[:,0]]; vl=l[w]; ar=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)/2; A=np.bincount(fl,ar,minlength=k); main=A.argmax()
order=np.argsort(fl,kind='stable'); st=np.searchsorted(fl[order],np.arange(k+1)); vo=np.argsort(vl,kind='stable'); vs=np.searchsorted(vl[vo],np.arange(k+1)); VI=lambda c:vo[vs[c]:vs[c+1]]; FI=lambda c:order[st[c]:st[c+1]]
def dots(c): q=v[f[FI(c)]]; return np.concatenate([q.reshape(-1,3),q.mean(1),(q[:,0]+q[:,1])/2,(q[:,1]+q[:,2])/2,(q[:,2]+q[:,0])/2])
D={c:dots(c) for c in range(k) if len(FI(c))}; held={main}; left=set(D)-held
pp,zz=proj(v); fi0=ras(pp,zz,f,Q,Q)[1]; T=cKDTree(D[main])
def grow():
    global T
    while True:
        q=[c for c in left if T.query(D[c],distance_upper_bound=NEAR)[0].min()<NEAR]
        if not q: return
        left.difference_update(q); held.update(q); T=cKDTree(np.concatenate([D[c] for c in held]))
grow(); start=len(left); moved=0; big=0; stuck=[]
def clusters(L):
    L=sorted(L,key=lambda c:-A[c]); par={c:c for c in L}
    def fd(c):
        while par[c]!=c: c=par[c]
        return c
    t={c:cKDTree(D[c]) for c in L}
    for i,a in enumerate(L):
        for b in L[i+1:]:
            if fd(a)!=fd(b) and (np.abs(D[a].mean(0)-D[b].mean(0))<np.ptp(D[a],0)/2+np.ptp(D[b],0)/2+NEAR+.05).all() and t[a].query(D[b],distance_upper_bound=NEAR)[0].min()<NEAR: par[fd(b)]=fd(a)
    o={}; [o.setdefault(fd(c),[]).append(c) for c in L]; return sorted(o.values(),key=lambda q:-A[q].sum())
def slide(X,s): q=X@RW-CC; return (q*s+CC)@RW.T
for C_ in clusters(left):
    X=np.concatenate([D[c] for c in C_]); X=X[::max(1,len(X)//1500)]; dm=-(X@RW-CC)[:,2].mean(); best=None
    for a in np.arange(.004,.42,.004):
        for sg in ((1,-1) if a<.14 else (1,)):
            s=1+sg*a/dm
            if T.query(slide(X,s),distance_upper_bound=TOUCH)[0].min()<TOUCH: best=(s,sg*a); break
        if best: break
    if not best: stuck.append((round(float(A[C_].sum()),4),X.mean(0).round(2).tolist())); continue
    for c in C_: i=VI(c); v[i]=slide(v[i],best[0]); D[c]=slide(D[c],best[0])
    moved+=1; big=max(big,abs(best[1])); left.difference_update(C_); held.update(C_); T=cKDTree(np.concatenate([D[c] for c in held]))
pp,zz=proj(v); fi1=ras(pp,zz,f,Q,Q)[1]; print('loose pieces',start,'groups slid until they touch',moved,'farthest %.2f'%big,'no hold found',stuck[:5]); print('drawn spots that now show another piece: %.4f'%((fi0!=fi1)&(fi0>=0)).sum().__truediv__(max(1,(fi0>=0).sum())))
m_=np.linalg.norm(v-np.load('work/body0.npz')['v'],axis=1)>1e-6; s_=np.ones(len(v)); v0_=np.load('work/body0.npz')['v'].astype(float); s_[m_]=((v@RW-CC)[:,2]/(v0_@RW-CC)[:,2])[m_]; B['sl']=s_
if any(q.endswith('.png') for q in (os.listdir('work/pen') if os.path.isdir('work/pen') else [])) and not os.path.exists('work/viewbody.npz'): shutil.copy('work/body0.npz','work/viewbody.npz'); print('the redrawn sides belong to the first body: kept as work/viewbody.npz')
B['v']=v.astype(B['v'].dtype); np.savez('work/body.npz',**B); tick('settled')
