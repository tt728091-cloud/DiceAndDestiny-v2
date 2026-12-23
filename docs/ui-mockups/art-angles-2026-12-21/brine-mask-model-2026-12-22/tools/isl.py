"""islands: pieces of see-through cloth that hang on nothing; and what the far side of the heart is made of"""
import sys; sys.path[:0]=['bm','tools']; from tiles import *; from ras import *; import json
q=np.load('work/mesh.npz'); t=np.load('work/tex.npz'); v,uv,f,kd,vm=q['v'],q['uv'],q['f'],q['kd'],q['vm']; al=t['al']; ink=t['ink']; glow=t['glow']; H,W=al.shape; print(v.shape,f.shape,al.shape,np.unique(kd,return_counts=True))
info=json.load(open('../gd6/m/info.json')); print({k:info[k] for k in info if k in('heart','eye')})
h=np.array(info['heart'][:3],float) if 'heart' in info else None
c=v[f].mean(1); n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); ar=np.linalg.norm(n,axis=1)/2; n/=ar[:,None]*2+1e-12
b=np.random.default_rng(0).dirichlet((1,1,1),24); P=np.einsum('kj,fjd->fkd',b,uv[f])*[W,H]; ix=np.clip(P.astype(int),0,[W-1,H-1]); A=(al[ix[...,1],ix[...,0]]>127).mean(1); I=ink[ix[...,1],ix[...,0]].mean(1); G=glow[ix[...,1],ix[...,0]].mean(1)
if h is not None:
    d=np.linalg.norm(c-h,axis=1); m=(d<.22)&(c[:,0]<h[0]+.02)&(kd==0)
    print('near heart left',m.sum()); o=np.where(m)[0]; o=o[np.argsort(-ar[o])][:40]
    for i in o: print(i,'c',np.round(c[i]-h,3),'n',np.round(n[i],2),'area',round(ar[i]*1e4,2),'alpha',A[i].round(2),'ink',int(I[i]),'glow',int(G[i]))
