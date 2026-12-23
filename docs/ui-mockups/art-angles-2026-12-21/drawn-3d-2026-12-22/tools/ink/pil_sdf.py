"""The pilgrim, solid shapes: the free body wrapped in a skin of cloth, and two gripping fists. -> work/pil_a.npz"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sdf import *; W=R+'/work/'; d=np.load(W+'body1.npz'); v,t=d['rest'].astype(np.float32),d['t'].astype(np.int32)
a,b=close(v,t,.030,.004,.0025); print('cloth',len(b),a.min(0),a.max(0)); O=dict(cv=a,ct=b)
# fist round a shaft along z; fingers to -y, wrist to +y, back of the hand to +x (left hand)
r=.0135; L=[]; n=26
def slab(P,rx,rz,m=28):  # flattened tube: section radius rx across x, rz along z
    P=np.asarray(P,float); th=np.linspace(0,2*np.pi,m,endpoint=False); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; Z=np.array([0,0,1.]); X=np.cross(T,Z); X/=np.linalg.norm(X,axis=1)[:,None]; c,s=np.cos(th),np.sin(th); e=.62; c=np.sign(c)*np.abs(c)**e; s=np.sign(s)*np.abs(s)**e; V=P[:,None]+X[:,None]*(np.asarray(rx)[:,None]*c)[...,None]+Z*(np.asarray(rz)[:,None]*s)[...,None]; k=len(P); i=np.arange(k-1)[:,None]*m; j=np.arange(m)[None]; q=np.stack([i+j,i+(j+1)%m,i+m+(j+1)%m,i+m+j],-1).reshape(-1,4); tt=np.concatenate([q[:,:3],q[:,[0,2,3]]]); V=V.reshape(-1,3); c0=len(V); V=np.concatenate([V,P[:1],P[-1:]]); jj=np.arange(m); tt=np.concatenate([tt,np.stack([np.full(m,c0),(jj+1)%m,jj],1),np.stack([np.full(m,c0+1),(k-1)*m+jj,(k-1)*m+(jj+1)%m],1)]); return fixdir(V.astype(np.float32),tt.astype(np.int32))
P=spline([(.030,-.040,0),(.030,-.012,0),(.029,.022,0),(.022,.056,0),(.018,.090,0)],24); u=np.linspace(0,1,24); L.append(slab(P,np.interp(u,[0,.3,.7,1],[.012,.0135,.0155,.017]),np.interp(u,[0,.35,.7,1],[.036,.039,.030,.022])))
F_=[]
for z,rf,k in((.0300,.0088,1.0),(.0105,.0094,1.05),(-.0090,.0088,1.02),(-.0275,.0077,.94)):
    R_=r+rf*.95; th=np.radians([-62,-100,-140,-185,-228]); Q=[(.031,-.041,z*1.05)]+[((R_+.003*(i==0))*np.cos(x),(R_+.003*(i==0))*np.sin(x)-.0*i,z*.96) for i,x in enumerate(th)]; q=spline(Q,34); s=np.linspace(0,1,34); rr=rf*(1.12-.16*s+.10*np.exp(-((s-.30)/.07)**2)+.08*np.exp(-((s-.66)/.06)**2))*k; rr[-3:]*=(.93,.78,.5); F_.append(tube(q,rr,18)); kn=sphere(Q[0],rf*1.28,14); F_.append(kn)
q=spline([(.022,.050,.026),(.010,.040,.040),(-.008,.033,.047),(-.024,.018,.045),(-.030,.000,.041)],30); s=np.linspace(0,1,30); rr=np.interp(s,[0,.3,.7,1],[.0140,.0118,.0102,.0080]); rr[-3:]*=(.93,.8,.5); F_.append(tube(q,rr,18)); F_.append(sphere((.022,.034,.020),.0165,18))
h=union(L+F_,.0011); h=close(*h,.0022,.0003,.0011); O['hv'],O['ht']=h; print('fist',len(h[1]),h[0].min(0),h[0].max(0)); np.savez(W+'pil_a.npz',**O)
