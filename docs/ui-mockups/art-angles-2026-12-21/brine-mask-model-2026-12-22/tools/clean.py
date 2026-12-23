"""drop walls and crumbs, stand it upright. clean.py ck.npz out.npz"""
import sys; sys.path.insert(0,'tools'); from ras import *; from scipy import sparse; from scipy.sparse.csgraph import connected_components
d=np.load(sys.argv[1]); v=d['vertices'].astype(float); f=d['faces'].astype(np.int64)
_,i=np.unique(np.round(v*20000).astype(np.int64),axis=0,return_index=True); _,inv=np.unique(np.round(v*20000).astype(np.int64),axis=0,return_inverse=True); v=v[i]; f=inv.ravel()[f]; f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
n=fnorm(v,f); c=v[f].mean(1); wall=np.zeros(len(f),bool)
for ax in range(3):
    fl=abs(n[:,ax])>.995; h,e=np.histogram(c[fl,ax],600,(-.5,.5)); 
    for k in np.where(h>2500)[0]:
        s=fl&(c[:,ax]>=e[k]-.003)&(c[:,ax]<=e[k+1]+.003); o=[a for a in range(3) if a!=ax]; ex=np.ptp(c[s][:,o],axis=0); print('axis',ax,'at',e[k].round(3),h[k],ex.round(2)); 
        if ex.min()>.6: wall|=s
f=f[~wall]; nc,l=connected_components(sparse.coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(len(v),len(v))),directed=False); cc=np.bincount(l[f[:,0]],minlength=nc); o=np.argsort(-cc)[:8]; print('pieces',cc[o])
for k in o[:6]: w=v[l==k]; print(k,cc[k],w.min(0).round(2),w.max(0).round(2))
keep=np.isin(l[f[:,0]],np.where(cc>cc.max()*.02)[0]); f=f[keep]; u,i=np.unique(f,return_inverse=True); v=v[u]; f=i.reshape(-1,3); v=np.stack([v[:,0],v[:,2],-v[:,1]],1); print(v.shape,f.shape,v.min(0).round(3),v.max(0).round(3)); np.savez(sys.argv[2],v=v,f=f)
