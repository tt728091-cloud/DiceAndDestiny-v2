"""sole.py : tilt and floor line for a creature that lies on a flat sole (floor.py is for feet). Tries every tilt and sees where most of the underside touches one level"""
from k import *; import sys
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
d=np.load('work/%s.npz'%(sys.argv[1] if len(sys.argv)>1 else 'fit')); V,f=d['v'],d['f']; n,l=cc(coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(len(V),len(V))),directed=False); c=np.bincount(l); keep=np.zeros(len(V),bool)
for k in np.where(c>=30)[0]:
    q=l==k; keep|=q if np.linalg.norm(V[q].max(0)-V[q].min(0))>.25 else False
V=V[keep]; print('points',len(V),'now tilt',TILT,'ground',cfg.GROUND); best=[]
for tl in np.arange(-6,30,1.):
    a=np.radians(tl); R=np.array([[1,0,0],[0,np.cos(a),np.sin(a)],[0,-np.sin(a),np.cos(a)]]); X=V@R.T; g=np.floor(X[:,[0,2]]/.07).astype(int); _,i=np.unique(g,axis=0,return_inverse=True); i=i.ravel(); m=np.full(i.max()+1,9.); np.minimum.at(m,i,X[:,1]); h=np.histogram(m,bins=np.arange(-1.5,1.5,.03)); k=h[0].argmax(); lv=np.median(m[(m>=h[1][k]-.015)&(m<h[1][k]+.045)]); best.append((int(((m>lv-.03)&(m<lv+.03)).sum()),tl,round(float(lv),3),round(float(np.quantile(m,.02)),3)))
for q in sorted(best)[::-1][:8]: print('cells on one level %d  tilt %d  level %.3f  lowest %.3f'%q)
