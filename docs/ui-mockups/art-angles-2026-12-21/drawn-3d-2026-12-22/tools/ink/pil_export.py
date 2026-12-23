from glb import *; from pen import ss; from scipy.spatial import cKDTree; L=np.load(W+'pil_light.npz'); v,t,uv,I,Wt,r=[L[k] for k in('v','t','uv','I','W','r')]; n=vnorm(v,t); rt=r[t[:,0]]; ns=int(L['nsolid']); S={}
M=np.load(W+'pil_mid.npz'); mr=M['r'].astype(int); vs=np.zeros(len(v),bool); vs[t[:ns].ravel()]=True
for reg in np.unique(r):
    s_=vs&(r==reg) if reg<12 else (~vs)&(r==reg); q=mr==reg
    if not s_.any() or not q.any(): continue
    d_,j_=cKDTree(M['v'][q]).query(v[s_],k=6); q_=M['n'][q][j_]; w_=(np.einsum('nki,ni->nk',q_,n[s_])>.1)/(d_+.004); nn=(q_*w_[...,None]).sum(1)+n[s_]*1e-2; n[s_]=nn/np.linalg.norm(nn,axis=1)[:,None]
for nm,m in(('solid',np.arange(len(t))<ns),('sheet',np.arange(len(t))>=ns)): S[nm]=weld(v,t[m],uv[m],r,I,Wt,n)
a={}; FPS=15
for k in ('idle','walk','attack','hit','ready'):
    p=W+'pm_%s.npz'%k
    if os.path.exists(p): d=np.load(p); a[k]=(d['R'].astype(float),d['P'].astype(float),None)
if not a: nb=len(L['bones']); a['idle']=(np.tile(np.eye(3),(2,nb,1,1)),np.tile(L['head'],(2,1,1)),None)
write(os.path.dirname(R)+'/gd5/m/pilgrim.glb',S,L['bones'],L['par'],L['head'],a,FPS)
