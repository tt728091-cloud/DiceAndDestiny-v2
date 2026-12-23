from glb import *; from pen import sh; from scipy.spatial import cKDTree; L=np.load(W+'apo_light.npz'); v,t,uv,I,Wt,r=[L[k] for k in('v','t','uv','I','W','r')]; n=vnorm(v,t); rt=r[t[:,0]]; S={}
M=np.load(W+'apo_mid.npz'); mr=M['r'].astype(int); ms=mr<=9; mn_=M['n'].copy(); T_=M['t'][ms[M['t'][:,0]]]; La=lap(len(mn_),T_)
for _ in range(4): mn_=mn_*.4+(La@mn_)*.6
s_=r==0; d_,j_=cKDTree(M['v'][mr==0]).query(v[s_],k=6); q_=mn_[mr==0][j_]; w_=(np.einsum('nki,ni->nk',q_,n[s_])>.1)/(d_+.002); nn=(q_*w_[...,None]).sum(1)+n[s_]*1e-3; n[s_]=nn/np.linalg.norm(nn,axis=1)[:,None]
h=r==14; c=np.array([0,-.72,1.5]); o=(v[h]-c)*A(1,1,.0)+A(0,0,1)*np.clip(v[h][:,2:]-1.6,0,1)*1.2; o/=np.maximum(np.linalg.norm(o,axis=1),1e-6)[:,None]; bk=ss(-.52,-.40,v[h][:,1])[:,None] if 'ss' in globals() else 0
from pen import ss; bk=(ss(-.50,-.38,v[h][:,1])*(v[h][:,2]>.9))[:,None]; j=cKDTree(v[s_]).query(v[h])[1]; o=o*(1-bk)+n[s_][j]*bk; n[h]=o/np.maximum(np.linalg.norm(o,axis=1),1e-6)[:,None]
for nm,m in(('solid',rt<=11),('sheet',rt>11)): S[nm]=weld(v,t[m],uv[m],r,I,Wt,n)
a={}; FPS=15
for k in ('idle','walk','attack','hit','rise','death','lift'):
    p=W+'am_%s.npz'%k
    if os.path.exists(p): d=np.load(p); a[k]=(d['R'].astype(float),d['P'].astype(float),d['S'].astype(float))
if not a: nb=len(L['bones']); a['idle']=(np.tile(np.eye(3),(2,nb,1,1)),np.tile(L['head'],(2,1,1)),None)
write(os.path.dirname(R)+'/gd5/m/apology.glb',S,L['bones'],L['par'],L['head'],a,FPS)
