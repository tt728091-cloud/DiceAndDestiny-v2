"""loose.py : pieces of the finished model that hang in the air: not joined to and not near anything else (run inside a creature's folder)"""
from k import *; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.spatial import cKDTree
b=np.load('work/body.npz'); v,f=b['v'],b['f']; d=np.load('work/drop.npy') if os.path.exists('work/drop.npy') else np.zeros(len(f),bool); h=np.load('work/hold.npy') if os.path.exists('work/hold.npy') else np.full(len(f),-1); g=f[~(d&(h<0))]; r=np.load('work/rig.npz',allow_pickle=True); nm=[str(q) for q in r['names']]
_,w=np.unique(np.round(v,4),axis=0,return_inverse=True); w=w.ravel(); g2=w[g]; n=w.max()+1; e=np.r_[g2[:,[0,1]],g2[:,[1,2]]]; k,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),directed=False); fl=l[g2[:,0]]; ar=np.linalg.norm(np.cross(v[g[:,1]]-v[g[:,0]],v[g[:,2]]-v[g[:,0]]),axis=1)/2; A=np.bincount(fl,ar,minlength=k); main=A.argmax(); pts=lambda c:np.unique(g[fl==c]); C=v[g].mean(1)
big=[c for c in range(k) if A[c]>.0004 and c!=main]; near={}; T=cKDTree(C[np.isin(fl,[main])]); done={main}; left=set(big)
while True:   # a piece is held when it is close to the body or to a held piece
    q=[c for c in left if T.query(v[pts(c)])[0].min()<.02]
    if not q: break
    left-=set(q); done|=set(q); T=cKDTree(C[np.isin(fl,list(done))])
print(len(big),'separate pieces,',len(left),'hang in the air')
for c in sorted(left,key=lambda c:-A[c])[:12]: p=v[pts(c)]; u,_=proj(p); print('  area %.4f'%A[c],'at',p.mean(0).round(2),'drawing x,y',u.mean(0).round(0),'gap %.2f'%T.query(p)[0].min(),'bone',nm[np.bincount(r['I'][pts(c),0]).argmax()],'faces',int((fl==c).sum()))
