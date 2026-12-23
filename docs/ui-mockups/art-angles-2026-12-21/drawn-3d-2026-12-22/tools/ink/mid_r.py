"""Everything the pen needs to know about the Regent's real sculpted shape. -> work/regent_mid.npz"""
from k import *; import fast_simplification as fs, json,time; from scipy.spatial import cKDTree
sys.path.insert(0,os.path.dirname(R)+'/regent/tools'); import rig
T0=time.time(); LG=np.load(W+'regent_light.npz'); CM=np.array(json.load(open(RW+'crown_m.json'))); BM=np.eye(4); BM[:3,3]=(0,-.60,1.265); D=np.load(W+'regent_parts.npz')
OUT=[]
def lines(v,t,it):
    """how deep in a crease (+) or on an edge (-) each point is, fine and broad, in units of its own spread"""
    L=lap(len(v),t); r=[]; x=v.copy(); n=vnorm(v,t); prev=v
    for k in it: x=smooth(x,L,k,.6); d=((x-prev)*n).sum(1); prev=x; r.append(d/(np.std(d)+1e-9))
    return np.stack(r,1),L
def add(v,t,reg,n,prior,it=(4,26)):
    v=v.astype(float); t=np.asarray(t,int); c,_=lines(v,t,it)
    a,b=fs.simplify(v.astype(np.float32),t.astype(np.int32),target_count=n,agg=3) if len(t)>n else (v,t)
    a=np.asarray(a,float); b=np.asarray(b,int); tr=cKDTree(v); d,j=tr.query(a,k=1,workers=-1); OUT.append(dict(v=a,t=b,n=vnorm(a,b),r=np.full(len(a),reg),pr=prior(a),hv=v,hc=c,hn=vnorm(v,t))); print(reg,len(v),'->',len(a),'%.0fs'%(time.time()-T0),flush=True)
g=lambda n,M=None:(lambda d:(d['v'].astype(float) if M is None else d['v'].astype(float)@M[:3,:3].T+M[:3,3],d['t']))(np.load(RW+n+'.npz'))
bd=rig.B; 
def limbs(p):
    ks=[k for k in bd if k.split('.')[0] in('hips','spine','chest','neck','neck2','arm','fore','hand','thigh','shin','foot') or k[:-3] in('index','middle','ring','little','thumb')]; best=np.full(len(p),9.); o=np.zeros_like(p); W_=np.zeros(len(p))
    for k in ks:
        a,b=bd[k]['h'],bd[k]['t']; d=b-a; x=np.clip((p-a)@d/(d@d),-.1,1.1); r=np.linalg.norm(p-a-x[:,None]*d,axis=1); w=np.exp(-r/.03); u=d/np.linalg.norm(d); u=u*(-1 if u[2]>0 else 1); o+=w[:,None]*u; W_+=w
    o/=np.maximum(np.linalg.norm(o,axis=1),1e-9)[:,None]; h=(p[:,2]>2.0)&(np.abs(p[:,0])<.2); o[h]=(0,-.15,-1); return o
def tent(p):
    o=np.zeros_like(p); best=np.full(len(p),9.); c=np.zeros_like(p)
    for s in rig.STR.values():
        if s['kind']!='root': continue
        q=s['pts']
        for i in range(len(q)-1): d=q[i+1]-q[i]; x=np.clip((p-q[i])@d/(d@d),0,1); f=q[i]+x[:,None]*d; r=np.linalg.norm(p-f,axis=1); m=r<best; best=np.where(m,r,best); o[m]=d/np.linalg.norm(d); c[m]=f[m]
    ra=p-c; ra/=np.maximum(np.linalg.norm(ra,axis=1),1e-9)[:,None]; tw=np.cross(o,ra); return o*np.cos(.42)+tw*np.sin(.42)
down=lambda p:np.tile(A(0,0,-1),(len(p),1))
def rings(c): return lambda p:(lambda q:np.c_[-q[:,1],q[:,0],0*q[:,0]]/np.maximum(np.hypot(q[:,0],q[:,1]),1e-6)[:,None])(p-c)
add(*g('skin'),0,150000,limbs); add(*g('meat'),1,60000,rings(A(0,-.05,1.5))); add(*g('eyes'),2,4000,down); add(*g('bones'),3,14000,limbs); add(*g('teeth'),4,12000,down); add(*g('claws'),5,9000,limbs)
add(*g('crown',CM),6,60000,down); add(*g('bowl',BM),7,40000,rings(A(0,-.6,1.27))); add(*g('roots'),8,190000,tent)
v,t=D['orn|v'],D['orn|t']; add(v,t,9,10**9,down,(1,3))
def flat(d,k,cc):
    """cloth is drawn laid out flat: x round the body, z down the length"""
    U=d['vuv'].astype(float); circ=float(d['circ']); lm=U[:,1].max(); st=.008; a,b=np.arange(-.02,circ+.02,st),np.arange(-.02,lm+.02,st); X,Z=np.meshgrid(a,b,indexing='ij'); v=np.c_[X.ravel(),np.zeros(X.size),-Z.ravel()]; ids=np.arange(X.size).reshape(X.shape); p,q,r,s=ids[:-1,:-1].ravel(),ids[1:,:-1].ravel(),ids[1:,1:].ravel(),ids[:-1,1:].ravel(); t=np.r_[np.c_[p,q,r],np.c_[p,r,s]]; _,j=cKDTree(U).query(np.c_[X.ravel(),Z.ravel()],k=3); c=cc[j].mean(1); g=np.random.default_rng(k); w=.10*np.sin(X*7+np.sin(Z*2.2+X*3)*1.3)+.07*np.sin(X*19+Z*4.1); C=c[:,1].reshape(X.shape); gx=np.gradient(C,axis=0); gz=np.gradient(C,axis=1); 
    pr=np.c_[w.ravel(),np.zeros(X.size),-np.ones(X.size)]; n=np.tile(A(0,-1,0),(len(v),1)); OUT.append(dict(v=v,t=t,n=n,r=np.full(len(v),k),pr=pr/np.linalg.norm(pr,axis=1)[:,None],hv=v,hc=c,hn=n)); print(k,'flat',len(v))
r=LG['r']; T=LG['t'][:int(LG['nsolid'])]
for k in(10,11): m=r[T[:,0]]==k; u,i=np.unique(T[m],return_inverse=True); add(LG['v'][u],i.reshape(-1,3),k,10**9,rings(LG['orb']) if k==10 else rings(A(0,-.6,1.38)),(1,2))
for n,k in(('cape',12),('gown',13)): d=np.load(RW+n+'_hi.npz'); q=d['q']; cc,_=lines(d['v'].astype(float),np.concatenate([q[:,:3],q[:,[0,2,3]]]),(16,110)); flat(d,k,cc)
o={}
o['v'],o['t']=join([(x['v'],x['t']) for x in OUT]); [o.__setitem__(k,np.concatenate([x[k] for x in OUT])) for k in('n','r','pr')]; o['hv']=np.concatenate([x['hv'] for x in OUT]).astype(np.float32); o['hc']=np.concatenate([x['hc'] for x in OUT]).astype(np.float32); o['hr']=np.concatenate([np.full(len(x['hv']),x['r'][0]) for x in OUT]).astype(np.int8)
np.savez(W+'regent_mid.npz',**o); print('MID',len(o['v']),len(o['hv']),'%.0fs'%(time.time()-T0))
