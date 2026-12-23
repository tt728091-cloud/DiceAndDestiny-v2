"""Shared: rotations, keys and the cloth/hair simulation."""
from k import *; import numba as nb,time
HZ=60; FPS=15; D2=np.pi/180; X,Y,Z=A(1,0,0),A(0,1,0),A(0,0,1); T0=time.time()
def rot(ax,a):
    a=np.atleast_1d(np.asarray(a,float)); ax=np.asarray(ax,float); ax=ax/np.maximum(np.linalg.norm(ax,axis=-1,keepdims=True),1e-12); ax=np.broadcast_to(ax,(len(a),3)); c,s=np.cos(a),np.sin(a); x,y,z=ax.T; C=1-c; return np.stack([c+x*x*C,x*y*C-z*s,x*z*C+y*s,y*x*C+z*s,c+y*y*C,y*z*C-x*s,z*x*C-y*s,z*y*C+x*s,c+z*z*C],1).reshape(-1,3,3)
ap=lambda M,v:np.einsum('...ij,...j->...i',M,v); nrm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def align(a,b): a,b=nrm(a),nrm(b); v=np.cross(a,b); c=(a*b).sum(-1); s=np.linalg.norm(v,axis=-1); ax=np.where(s[:,None]>1e-9,v/np.maximum(s,1e-9)[:,None],X); return rot(ax,np.arctan2(s,c))
def key(t,*ks):  # (time,value[,ease]) ease>0 starts slow, <0 ends slow
    k=np.array([x[0] for x in ks],float); v=np.array([np.atleast_1d(x[1]) for x in ks],float); i=np.clip(np.searchsorted(k,t,'right')-1,0,len(k)-2); u=np.clip((t-k[i])/(k[i+1]-k[i]),0,1); e=np.array([x[2] if len(x)>2 else 0. for x in ks])[i+1]; u=np.where(e>0,u**(1+e),np.where(e<0,1-(1-u)**(1-e),u*u*u*(u*(6*u-15)+10))); r=v[i]+(v[i+1]-v[i])*u[:,None]; return r[:,0] if r.shape[1]==1 else r
@nb.njit(cache=True,fastmath=True)
def sim(Tg,w2,cd,pin,ca,cb,cl,cs,CA,CB,CR,crw,rad,g,fr,it):
    F,n=Tg.shape[:2]; dt=1./60/3; x=Tg[0].copy(); v=np.zeros((n,3)); out=np.zeros((F,n,3))
    for f in range(F):
        for sub in range(3):
            p=x.copy()
            for i in range(n):
                if pin[i]: x[i]=(Tg[f-1,i] if f>0 else Tg[f,i])+(Tg[f,i]-(Tg[f-1,i] if f>0 else Tg[f,i]))*(sub+1)/3; continue
                for k in range(3): v[i,k]+=dt*(w2[i]*(Tg[f,i,k]-x[i,k])-cd[i]*v[i,k])
                v[i,2]-=dt*g; x[i]+=v[i]*dt
            for q in range(it):
                for c in range(len(ca)):
                    a,b=ca[c],cb[c]; d=x[b]-x[a]; L=np.sqrt((d*d).sum())+1e-9; m=(L-cl[c])/L*cs[c]; wa=0. if pin[a] else 1.; wb=0. if pin[b] else 1.
                    if wa+wb==0: continue
                    x[a]+=d*m*wa/(wa+wb); x[b]-=d*m*wb/(wa+wb)
                for i in range(n):
                    if pin[i]: continue
                    for k in range(CA.shape[1]):
                        R_=min(CR[k],crw[i,k]); 
                        if R_<=0: continue
                        a=CA[f,k]; d=CB[f,k]-a; t=((x[i]-a)*d).sum()/((d*d).sum()+1e-9); t=min(1.,max(0.,t)); o=x[i]-a-d*t; L=np.sqrt((o*o).sum())+1e-9
                        if L<R_: x[i]+=o/L*(R_-L)
                    if x[i,2]<rad[i]: x[i,2]=rad[i]
            for i in range(n):
                v[i]=(x[i]-p[i])/dt
                if x[i,2]<rad[i]+.003: v[i,0]*=1-fr; v[i,1]*=1-fr
                s=np.sqrt((v[i]*v[i]).sum())
                if s>9.: v[i]*=9./s
        out[f]=x
    return out
