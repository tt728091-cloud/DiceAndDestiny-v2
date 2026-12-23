"""What the pen must know about the pilgrim's real shape. -> work/pil_mid.npz"""
from pen import *; import fast_simplification as fs; from pil_light import P as LP,PT,CX,SX,H,grid,HC,HR,TJ,BJ,armw,SPB; OUT=[]
def lines(v,t,it):
    L=lap(len(v),t); r=[]; x=v.copy(); n=vnorm(v,t); prev=v
    for k in it: x=smooth(x,L,k,.6); d=((x-prev)*n).sum(1); prev=x; r.append(d/(np.std(d)+1e-9))
    return np.stack(r,1)
nz=lambda x:x/np.maximum(np.linalg.norm(x,axis=1),1e-9)[:,None]
for p in PT:
    v,t,r,q=p['v'].astype(float),p['t'].astype(int),p['r'],p['rest'].astype(float); big=len(t)>30000; c=lines(v,t,(6,40) if big else (2,6)); a,b=v,t
    if big: a,b=fs.simplify(v.astype(np.float32),t.astype(np.int32),target_count=150000 if p['k']=='body' else 24000,agg=3); a,b=np.asarray(a,float),np.asarray(b,int)
    j=cKDTree(v).query(a)[1]; rr=r[j]; n=vnorm(a,b); ax=np.tile(A(0,0,-1.),(len(a),1))
    if p['k']=='body':
        for sd in 'LR':
            m=(p['wa'][j]>.5)&(q[j][:,0]*(1 if sd=='L' else -1)>0); k,f,_=armw(q[j],sd); d1=TJ['E.'+sd]-TJ['S.'+sd]; d2=TJ['W.'+sd]-TJ['E.'+sd]; ax[m]=nz(d1/np.linalg.norm(d1)*(1-f[:,None])+d2/np.linalg.norm(d2)*f[:,None])[m]
        w=(rr==2)|(rr==5)&(a[:,2]>.10); ax[w]=np.cross(n[w],ax[w])+ax[w]*.18     # wound cloth and boot shafts: round the limb
        ft=(rr==5)&(a[:,2]<=.10); ax[ft]=A(0,-1,-.4)
    elif p['k'].startswith('hand'): ax[:]=-HR[p['k'][-1]][:,1]
    elif p['k']=='spear' and r[0]==2: ax=np.cross(n,A(0,0,1.))
    elif p['k']=='hips' and r[0]==6: ax=np.cross(n,A(0,0,1.))
    elif r[0]==9 and p['k']=='spear': ax=np.c_[np.sign(a[:,0]-SPB[0])*.8,0*a[:,0],-1+0*a[:,0]]
    elif p['k']=='face': ax=np.cross(n,A(0,0,1.))
    ax=ax-n*(ax*n).sum(1)[:,None]; OUT.append(dict(v=a,t=b,n=n,r=rr,pr=nz(ax),hv=v,hc=c,hr=r))
def sheet_(G,rel,reg,st=1):
    X=G[::st,::st].astype(float); nu,nl=X.shape[0]-1,X.shape[1]-1; v=X.reshape(-1,3); t=grid(nu,nl); n=vnorm(v,t); o=v*A(1,1,0); s=np.sign((n*nz(o)).sum()); t=t if s>0 else t[:,::-1]; n=n*s; d=np.gradient(X,axis=1).reshape(-1,3); R_=rel[::st,::st].astype(float); c1=-(R_-np.roll(R_,3,0)/2-np.roll(R_,-3,0)/2); c2=-R_; k=np.stack([c1/c1.std(),c2/c2.std()],-1).reshape(-1,2); OUT.append(dict(v=v,t=t,n=n,r=np.full(len(v),reg),pr=nz(d+1e-9),hv=v,hc=k,hr=np.full(len(v),reg)))
sheet_(CX,H['Crel'],12); sheet_(SX,H['Srel'],13)
o={}; o['v'],o['t']=join([(x['v'],x['t']) for x in OUT]); [o.__setitem__(k,np.concatenate([x[k] for x in OUT])) for k in('n','r','pr')]; o['hv']=np.concatenate([x['hv'] for x in OUT]).astype(np.float32); o['hc']=np.concatenate([x['hc'] for x in OUT]).astype(np.float32); o['hr']=np.concatenate([x['hr'] for x in OUT]).astype(np.int8); np.savez(W+'pil_mid.npz',**o); say('mid',len(o['v']),len(o['hv']))
