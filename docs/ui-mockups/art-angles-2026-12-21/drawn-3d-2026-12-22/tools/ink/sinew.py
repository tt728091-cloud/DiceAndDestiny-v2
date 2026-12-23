"""Pull long sinews along every limb of the giant, the way the drawing has them. -> work/apo_hi.npz (v,t,flow)"""
from pen import *; from fig import *; import json, fast_simplification as fs
d=np.load(W+'skin.npz'); v,t=d['v'].astype(float),d['t'].astype(np.int64)
# loose crumbs out
from scipy.sparse.csgraph import connected_components
nc,l=connected_components(sparse.coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),(len(v),len(v))),directed=False); c=np.bincount(l); print('pieces',nc,np.sort(c)[::-1][:6]); k=l==c.argmax(); m=k[t[:,0]]; u,i=np.unique(t[m],return_inverse=True); v,t=v[u],i.reshape(-1,3)
J=json.load(open(W+'joints.json')); T_={k:A(*x) for k,x in J['T'].items()}
SEG=[]   # a, b
Uu=np.linspace(.86,1.60,16); P=np.c_[np.zeros(16),cs(Uu)]; SEG+=[(P[i],P[i+1]) for i in range(15)]
for s in 'LR':
    g=lambda n:T_[n+'.'+s]; SEG+=[(g('S'),g('E')),(g('E'),g('W')),(g('H'),g('K')),(g('K'),g('N')),(g('N'),g('N')+A(0,-.30,-.12))]
    for f,q in J['F'][s].items(): q=[A(*x) for x in q]; SEG+=list(zip(q[:-1],q[1:]))
def axis(p):
    o=np.zeros_like(p); 
    for a,b in SEG:
        e=b-a; x=np.clip((p-a)@e/(e@e),-.05,1.05); r=np.linalg.norm(p-a-x[:,None]*e,axis=1); w=np.exp(-r/.022)+1e-12; o+=w[:,None]*e/np.linalg.norm(e)
    return o/np.maximum(np.linalg.norm(o,axis=1),1e-9)[:,None]
if __name__=='__main__':
    # flow on a smaller copy
    a,b=fs.simplify(v.astype(np.float32),t.astype(np.int32),target_count=90000,agg=3); a=np.asarray(a,float); b=np.asarray(b,int); na=vnorm(a,b); f=flow(a,b,na,axis(a),np.full(len(a),1.3),14); say('flow'); tr=cKDTree(a); dd,j=tr.query(v,k=3); s=np.sign((f[j]*f[j][:,:1]).sum(2)); F=(f[j]*s[...,None]).sum(1); n=vnorm(v,t); F-=n*(F*n).sum(1)[:,None]; F/=np.maximum(np.linalg.norm(F,axis=1),1e-9)[:,None]
    e=np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]; e=np.r_[e,e[:,::-1]]; q=v[e[:,1]]-v[e[:,0]]; L=np.linalg.norm(q,axis=1)+1e-9; cz=np.abs((q*F[e[:,0]]).sum(1))/L; w=cz**10+.004; M=sparse.coo_matrix((w,(e[:,0],e[:,1])),(len(v),len(v))).tocsr(); r=np.asarray(M.sum(1)).ravel(); M=sparse.diags(1/r)@M; Li=lap(len(v),t)
    g=np.random.default_rng(3); H=np.zeros(len(v))
    for pre,it,am in((9,420,1.),(2,160,.42)):
        x=g.standard_normal(len(v)); 
        for _ in range(pre): x=Li@x
        for _ in range(it): x=M@x
        y=x.copy()
        for _ in range(pre*7): y=Li@y
        x=x-y; x/=x.std()+1e-9; H+=am*(1-np.abs(np.clip(x,-2.2,2.2))*.9)  # sharp cords, soft valleys
    say('sinew'); H=(H-H.mean())/H.std()
    hd=ss(-.40,-.52,v[:,1])*(v[:,2]>1.6); hand=np.zeros(len(v))
    for s in 'LR': hand=np.maximum(hand,ss(.24,.12,np.linalg.norm(v-(T_['W.'+s]+A(.03,-.1,-.14)),axis=1)))
    am=.0052*(1-.72*hd)*(1-.62*hand)*np.where(v[:,2]<.16,.5,1); v2=v+n*(np.clip(H,-2,2)*am)[:,None]; v2=smooth(v2,Li,1,.4); np.savez(W+'apo_hi.npz',v=v2.astype(np.float32),t=t.astype(np.int32),flow=F.astype(np.float32),sin=H.astype(np.float32)); say('saved',len(v2),len(t))
