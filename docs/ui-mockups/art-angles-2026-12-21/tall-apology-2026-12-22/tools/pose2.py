"""bend and stretch each limb so its joints sit on the drawn ones -> work/body2.npz (v,f,W,joints)"""
import sys,json,time; sys.path.insert(0,'tools'); from cam import *; from ras import *; import fast_simplification as fs, cv2; from scipy import sparse; from PIL import Image
T0=time.time(); J=json.load(open('work/j_hits.json')); ex=dict(a.split('=') for a in sys.argv[1:] if '=' in a)
DM=dict(pelvis=9.17,waist=9.06,chest=8.95,neck=8.82,skull=8.73,headend=8.73,shN=8.65,elN=8.69,wrN=8.615,knN_=8.60,tipN=8.69,shF=9.05,elF=9.20,wrF=9.11,knF_=9.19,tipF=9.26,hipN=9.08,kneeN=8.77,ankN=9.04,toeN=8.99,hipF=9.36,kneeF=9.26,ankF=9.42,toeF=9.37)
SH=-.13; XT=dict(kneeN=-.03,ankN=-.06,toeN=-.08,elF=-.17,wrF=-.38,knF_=-.59,tipF=-.67)
BN=[('pelvis','waist',.17),('waist','chest',.17),('chest','neck',.17),('neck','skull',.12),('skull','headend',.13),('shN','elN',.075),('elN','wrN',.05),('wrN','knN_',.045),('knN_','tipN',.04),('shF','elF',.075),('elF','wrF',.05),('wrF','knF_',.045),('knF_','tipF',.04),('hipN','kneeN',.10),('kneeN','ankN',.065),('ankN','toeN',.055),('hipF','kneeF',.10),('kneeF','ankF',.065),('ankF','toeF',.055)]
d=np.load('work/body1.npz'); v,f=fs.simplify(d['v'].astype(np.float32),d['f'].astype(np.int32),target_count=260000,agg=2); v=v.astype(float); print('mid',v.shape,round(time.time()-T0,1))
Pm={k:unproj(np.array(J[k]['m'],float),DM[k]) for k in DM}; Po={k:unproj(np.array(J[k]['o'],float),DM[k]+SH+XT.get(k,0)) for k in DM}
def sd(p,a,b): e=b-a; t=np.clip((p-a)@e/(e@e),0,1); return np.linalg.norm(p-a-t[:,None]*e,axis=1)
S_=np.stack([sd(v,Pm[a],Pm[b])/r for a,b,r in BN],1); W=np.exp(-3.2*(S_-S_.min(1,keepdims=True))*np.maximum(1,S_.min(1,keepdims=True)**-0.3)); W/=W.sum(1,keepdims=True)
# limbs that only touch are not joined: cut them apart and close the holes
GR=np.array([0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,4,4,4]); PT=np.array([0,0,0,0,0,0,1,1,1,0,1,1,1,0,1,1,0,1,1]); B_=S_.copy(); B_[:,11:13]*=.62; nb=B_.argmin(1)
e0=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]; e0=np.r_[e0,e0[:,::-1]]
for _ in range(6):   # tidy the labels a little
    H=sparse.coo_matrix((np.ones(len(e0)),(e0[:,0],nb[e0[:,1]])),(len(v),len(BN))).tocsr(); nb=np.asarray(H.argmax(1)).ravel()
g_,p_=GR[nb],PT[nb]; bad=lambda a,b:(g_[a]!=g_[b])&~(((g_[a]==0)&(p_[b]==0))|((g_[b]==0)&(p_[a]==0))|((g_[a]==0)&(g_[b]==0)))
cut=bad(f[:,0],f[:,1])|bad(f[:,1],f[:,2])|bad(f[:,0],f[:,2]); print('cut',cut.sum()); f=f[~cut]
from scipy.sparse.csgraph import connected_components
def comp(f): _,l=connected_components(sparse.coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(len(v),len(v))),directed=False); return l
l=comp(f); c=np.bincount(l[f[:,0]]); f=f[c[l[f[:,0]]]>1500]
import collections
he=set(map(tuple,np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]].tolist())); nx={b:a for a,b in he if (b,a) not in he}; seen=set(); add=[]; vv=list(v); 
for s0 in list(nx):
    if s0 in seen: continue
    lo=[s0]; seen.add(s0); q=nx[s0]
    while q!=s0 and q in nx and q not in seen and len(lo)<4000: lo.append(q); seen.add(q); q=nx[q]
    if q==s0 and len(lo)>=3: ci=len(vv); vv.append(np.mean([v[i] for i in lo],0)); add+=[(lo[i],lo[(i+1)%len(lo)],ci) for i in range(len(lo))]; nb=np.append(nb,nb[lo[0]])
v=np.array(vv); f=np.r_[f,np.array(add,np.int64).reshape(-1,3)] if add else f; print('caps',len(add)); u,i=np.unique(f,return_inverse=True); v=v[u]; nb=nb[u]; f=i.reshape(-1,3)
S_=np.stack([sd(v,Pm[a],Pm[b])/r for a,b,r in BN],1); S_=S_+np.where((GR[None]!=GR[nb][:,None])&~((GR[None]==0)|(GR[nb][:,None]==0)),50,0)+np.where((GR[None]==0)&(PT[nb][:,None]==1)|(GR[nb][:,None]==0)&(PT[None]==1),50,0); W=np.exp(-3.2*(S_-S_.min(1,keepdims=True))); W/=W.sum(1,keepdims=True)
# a gaunt, plain pelvis: long smoothing between the hips
e=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]; M0=sparse.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(len(v),len(v))).tocsr(); M0.data[:]=1; M0=sparse.diags(1/np.asarray(M0.sum(1)).ravel())@M0
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
hc=(Pm['hipN']+Pm['hipF'])/2; ax=Pm['hipN']-Pm['hipF']; hw=np.linalg.norm(ax)/2; ax/=2*hw; r=v-hc; side=abs(r@ax); rad=np.linalg.norm(r-(r@ax)[:,None]*ax,axis=1); front=proj(v); vis=np.zeros(len(v)); 
k=ss(hw*1.05,hw*.55,side)*ss(.36,.22,rad)*(GR[nb]!=1)*(GR[nb]!=2); k=np.where(k>0,k,0); v0=v.copy()
for _ in range(420): v=v+(k*.9)[:,None]*(M0@v-v)
for _ in range(20): v=M0@v*.0+v
print('pelvis moved',np.linalg.norm(v-v0,axis=1).max().round(3),(k>.5).sum())
e=np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]; M=sparse.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(len(v),len(v))).tocsr(); M.data[:]=1; M=sparse.diags(1/np.asarray(M.sum(1)).ravel())@M
for _ in range(60): W=.3*W+.7*(M@W)
def tf(a,b,a2,b2):
    u,w=b-a,b2-a2; L,L2=np.linalg.norm(u),np.linalg.norm(w); u/=L; w/=L2; c=u@w; x=np.cross(u,w); K=np.array([[0,-x[2],x[1]],[x[2],0,-x[0]],[-x[1],x[0],0]]); R=np.eye(3)+K+K@K/(1+c); A=np.eye(3)+(L2/L-1)*np.outer(u,u); return R@A,a2-R@A@a
V=np.zeros_like(v)
for i,(a,b,r) in enumerate(BN): A,t=tf(Pm[a],Pm[b],Po[a],Po[b]); V+=W[:,i:i+1]*(v@A.T+t); print(a,b,'stretch %.2f'%(np.linalg.norm(Po[b]-Po[a])/np.linalg.norm(Pm[b]-Pm[a])),end='; ')
np.savez('work/body2.npz',v=V.astype(np.float32),f=f.astype(np.int32),W=W.astype(np.float32),names=np.array([a for a,_,_ in BN]),J=np.array([Po[k] for k in DM]),Jn=np.array(list(DM)))
def show(V,f,out):
    p,z=proj(V); zb,fi,_=ras(p,z,f,1280,1024); n=fnorm(V,f); a=np.where(fi>=0,30+215*np.clip(abs(n[fi]@np.array([-.45,.55,.7])),0,1),0).clip(0,255).astype(np.uint8); g=np.asarray(Image.open('../art/01-hollow-dark-1-new.png').convert('L')); bm=np.asarray(Image.open('work/body_mask.png'))>0; s=fi>=0; x=np.dstack([s*255,bm*255,bm*0]).astype(np.uint8); Image.fromarray(np.hstack([np.dstack([a,g,g]),x])[120:1120,190:].copy()).save(out); print('overlap',round((s&bm).sum()/(s|bm).sum(),3))
show(V,f,'shot/p2.png'); b=V[V[:,1]<.12]; print('lowest y',V[:,1].min().round(3),round(time.time()-T0,1))
