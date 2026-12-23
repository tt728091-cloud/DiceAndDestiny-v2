from glb import *; L=np.load(W+'regent_light.npz'); v,t,uv,I,Wt,r=[L[k] for k in('v','t','uv','I','W','r')]; ns=int(L['nsolid']); S={}
n=vnorm(v,t); rt=r[t[:,0]]
# shade the light model with the real sculpt's smoothness
from scipy.spatial import cKDTree; from pen import sh
M=np.load(W+'regent_mid.npz'); mr=M['r'].astype(int); ms=mr<=9; mn_=M['n'].copy(); T_=M['t'][ms[M['t'][:,0]]]; La=lap(len(mn_),T_); 
for _ in range(5): mn_=mn_*.4+(La@mn_)*.6
s_=r<=9; d_,j_=cKDTree(sh(M['v'][ms],mr[ms])).query(sh(v[s_],r[s_]),k=6); q_=mn_[ms][j_]; w_=(np.einsum('nki,ni->nk',q_,n[s_])>.1)/(d_+.002); nn=(q_*w_[...,None]).sum(1)+n[s_]*1e-3; nn/=np.linalg.norm(nn,axis=1)[:,None]; n[s_]=nn
for nm,m in(('solid',rt<=11),('sheet',rt>11)): S[nm]=weld(v,t[m],uv[m],r,I,Wt,n); print(nm,m.sum(),'tris',len(S[nm]['v']),'verts')
# hair normals: point out from the head/back, so locks shade as one mass
s=S['sheet']; a=dict(); old=L['old']; FPS=15; st=30//FPS
for k in ('idle','walk','attack','hit','rise','death'):
    d=np.load(RW+f'mo_{k}.npz'); f=np.arange(0,len(d['R']),st); a[k]=(d['R'][f][:,old].astype(float),d['P'][f][:,old].astype(float),d['S'][f][:,old].astype(float) if d['S'].ndim==2 else None); print(k,len(d['R']),'->',len(f),d['S'].shape)
write(os.path.dirname(R)+'/gd5/m/regent.glb',S,L['bones'],L['par'],L['head'],a,FPS)
