"""Ink the Drowned Regent. usage: ink_r.py size"""
from pen import *; N=int(sys.argv[1]) if len(sys.argv)>1 else 2048; K=float(sys.argv[2]) if len(sys.argv)>2 else 1.
LG=np.load(W+'regent_light.npz'); MD=np.load(W+'regent_mid.npz'); V,T,UV,RR,G_=LG['v'],LG['t'],LG['uv'],LG['r'],LG['g']; RC=eval(str(LG['rc'])); mv,mt,mn,mr=MD['v'],MD['t'],MD['n'],MD['r'].astype(int); say('loaded')
rt=RR[T[:,0]]; draw=rt<=13; ti=np.where(draw)[0]; tid=np.full((N,N),-1,np.int32); ba=np.full((N,N,4),-9.,np.float32); raster(UV[ti].astype(np.float64),N,tid,ba); m=tid>=0; ty,tx=np.where(m); f=ti[tid[m]]; b=ba[m][:,:3]; VN=vnorm(V,T); tp=(V[T[f]]*b[...,None]).sum(1); tn=(VN[T[f]]*b[...,None]).sum(1); tn/=np.maximum(np.linalg.norm(tn,axis=1),1e-9)[:,None]; tg=(G_[T[f]]*b).sum(1); tr_=rt[f]
SH={12:('cape',3.4558,1.8800348),13:('gown',1.8849556,1.0675316)}
tq=tp.copy()
for k,(n_,circ,lm) in SH.items():
    q=tr_==k; x0,y0,w,h=RC[n_]; a=((tx[q]+.5)/N-x0)/w; b_=((ty[q]+.5)/N-y0)/h; u,l=(a,b_) if n_=='cape' else (b_,a); tq[q]=np.c_[u*circ,np.zeros(q.sum()),-l*lm]
say('texels',len(tp))
pr=MD['pr']; fl=np.zeros_like(mv); wp=np.array([.45,.2,1,1,1,1,.7,3.,1.6,1,1,1,.55,.5])[mr]
fl=flow(mv,mt,mn,pr*1.,wp,12); q=mr>=12; fl[q]=pr[q]; say('flow')
pen=Pen(mv,mt,mn,mr)
dens=np.array([1.,.8,.5,.7,.55,.5,.85,.9,1.,.6,.7,1.2,1.15,1.05])[mr]
hd=(mr==0)&(mv[:,2]>2.0)&(np.abs(mv[:,0])<.2); dens=np.where(hd,.62,dens); ha=(mr==0)&(mr==0)&(np.linalg.norm(mv-A(0,-.6,1.25),axis=1)<.36); dens=np.where(ha,.75,dens)
s1=pen.strokes(fl,[(.0190,.03,.20,2.2,8,44),(.0115,.16,.40,2.0,6,38),(.0072,.36,.62,1.8,5,30),(.0048,.58,.84,1.6,4,20)],dens=dens,K=K)
an=np.radians(58); fx=fl*np.cos(an)+np.cross(mn,fl)*np.sin(an); s2=pen.strokes(fx,[(.0100,.56,.76,1.8,4,16),(.0062,.72,.94,1.6,3,12)],dens=dens,K=K); say('strokes')
wd=np.array([.0021,.0019,.0012,.0016,.0012,.0012,.0018,.0019,.0023,.0015,.0013,.002,.0026,.0025])
W1=lambda st,i:K*wd[st['r'][i]]*np.clip(st['ln'][i]/(.07*K),.50,1.35)
tn_=tn.copy(); tn_[tr_>=12]=(0,-1,0);  T1=threshold(tq,tn_,tr_,s1,W1,.62,P=K); say('T1'); T2=threshold(tq,tn_,tr_,s2,lambda st,i:W1(st,i)*.75,.5,P=K); say('T2')
# creases and edges from the sculpt itself
g=np.random.default_rng(0); hv,hc,hr=MD['hv'],MD['hc'],MD['hr'].astype(int); big=np.isin(hr,(0,1,6,7,8)); q=np.where(~big|(g.random(len(hv))<.42))[0]; kt=cKDTree(sh(hv[q],hr[q])); d,i=kt.query(sh(tq,tr_),k=3,workers=-1); c=hc[q][i].mean(1); say('detail')
np.savez(W+'regent_tex_%d.npz'%N,N=N,K=K,m=m,tp=tp.astype(np.float32),tn=tn.astype(np.float32),tr=tr_.astype(np.int8),tg=tg.astype(np.float32),T1=T1,T2=T2,c=c.astype(np.float32),f=f); say('saved')
