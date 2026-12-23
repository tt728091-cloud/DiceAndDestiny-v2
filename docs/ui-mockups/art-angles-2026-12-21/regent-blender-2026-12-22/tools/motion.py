"""Moves the Regent. Body and limbs are keyed + IK; tentacles, robes, chains and kelp are simulated. -> work/mo_<name>.npz
usage: motion.py name..."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rig import *; import numba as nb, time
HZ=120; KEY=30; D2=np.pi/180; X,Y,Z=A(1,0,0),A(0,1,0),A(0,0,1)
def rot(ax,a):
    a=np.atleast_1d(np.asarray(a,float)); ax=np.asarray(ax,float); ax=ax/np.linalg.norm(ax,axis=-1,keepdims=True); ax=np.broadcast_to(ax,(len(a),3)); c,s=np.cos(a),np.sin(a); x,y,z=ax.T; C=1-c; return np.stack([c+x*x*C,x*y*C-z*s,x*z*C+y*s,y*x*C+z*s,c+y*y*C,y*z*C-x*s,z*x*C-y*s,z*y*C+x*s,c+z*z*C],1).reshape(-1,3,3)
def eul(x=0,y=0,z=0,F=1): f=lambda a:np.broadcast_to(np.asarray(a,float)*D2,(F,)); return rot(Z,f(z))@rot(Y,f(y))@rot(X,f(x))
ap=lambda M,v:np.einsum('...ij,...j->...i',M,v)
nrm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def align(a,b):  # least rotation taking a to b (F,3)
    a,b=nrm(a),nrm(b); v=np.cross(a,b); c=(a*b).sum(-1); s=np.linalg.norm(v,axis=-1); ax=np.where(s[:,None]>1e-9,v/np.maximum(s,1e-9)[:,None],X); return rot(ax,np.arctan2(s,c))
def key(t,ks,p=1.):  # smooth keys [(time,value)]
    k=np.array([x[0] for x in ks]); v=np.array([np.atleast_1d(x[1]) for x in ks],float); i=np.clip(np.searchsorted(k,t,'right')-1,0,len(k)-2); u=np.clip((t-k[i])/(k[i+1]-k[i]),0,1); 
    e=np.array([x[2] if len(x)>2 else 0. for x in ks])[i+1]; u=np.where(e>0,u**(1+e),np.where(e<0,1-(1-u)**(1-e),u*u*u*(u*(6*u-15)+10))); r=v[i]+(v[i+1]-v[i])*u[:,None]; return r[:,0] if r.shape[1]==1 else r
def per(t,T,seed,h=(1,2,3)):
    g=np.random.default_rng(seed); return sum(g.uniform(.6,1)/k**.8*np.sin(2*np.pi*k*t/T+g.uniform(0,6.28)) for k in h)
@nb.njit(cache=True,fastmath=True)
def sim(Tg,X0,w2,cd,vf,g,pin,ca,cb,cl,cs,CA,CB,cr,rad,ground,gy,KP,KW,fr,iters,acc):
    F,n=Tg.shape[:2]; nk=CA.shape[1]; dt=1./120; x=X0.copy(); v=np.zeros((n,3)); out=np.zeros((F,n,3))
    for f in range(F):
        p=x.copy()
        for i in range(n):
            if pin[i]: x[i]=Tg[f,i]; continue
            for k in range(3):
                tv=(Tg[f,i,k]-Tg[f-1,i,k])/dt if f>0 else 0.; v[i,k]+=dt*(w2[i]*(Tg[f,i,k]-x[i,k])-cd[i]*(v[i,k]-vf[i]*tv)+acc[f,i,k]); 
            v[i,2]-=dt*g[i]; x[i]+=v[i]*dt
        for it in range(iters):
            for c in range(len(ca)):
                a,b=ca[c],cb[c]; d=x[b]-x[a]; L=np.sqrt((d*d).sum())+1e-9; q=(L-cl[c])/L*cs[c]
                if cs[c]<.99 and L<cl[c]: q*=.35
                wa=0. if pin[a] else 1.; wb=0. if pin[b] else 1.
                if wa+wb==0: continue
                x[a]+=d*q*wa/(wa+wb); x[b]-=d*q*wb/(wa+wb)
            for i in range(n):
                if pin[i]: continue
                if KW[f,i]>0: x[i]+=(KP[f,i]-x[i])*KW[f,i]
                for k in range(nk):
                    if cr[i,k]<=0: continue
                    a=CA[f,k]; d=CB[f,k]-a; t=((x[i]-a)*d).sum()/((d*d).sum()+1e-9); t=min(1.,max(0.,t)); q=x[i]-a-d*t; L=np.sqrt((q*q).sum())+1e-9
                    if L<cr[i,k]: x[i]+=q/L*(cr[i,k]-L)*.8
                if ground[f]>=0. and x[i,2]<rad[i]:  # ground: -1 none, 0 solid floor, >0 radius of the hole he comes through
                    q0=np.sqrt(x[i,0]**2+x[i,1]**2)
                    if ground[f]==0. or q0>=ground[f]:
                        if ground[f]>0. and rad[i]-x[i,2]>.28: x[i,0]*=ground[f]/q0; x[i,1]*=ground[f]/q0
                        else: x[i,2]=rad[i]
        for i in range(n):
            v[i]=(x[i]-p[i])/dt
            if ground[f]>=0. and x[i,2]<rad[i]+.004 and x[i,2]>rad[i]-.004 and fr>0: v[i,0]*=1-fr; v[i,1]+=(gy-v[i,1])*fr
            s=np.sqrt((v[i]*v[i]).sum()); 
            if s>14.: v[i]*=14./s
        out[f]=x
    return out
class Clip:
    def __init__(s,T,pre=0.,loop=0):
        s.T=T; s.loop=loop; s.pre=T*loop if loop else pre; n=int(round((s.pre+T)*HZ))+1; s.t=np.arange(n)/HZ-s.pre; s.F=n; s.l={}; s.o={}; s.P={}; s.Rw={}; s.gy=0.; s.ground=np.zeros(n); s.pinw={}; s.foot={}; s.amp={}; s.spd={}; s.keys={}; s.step={}; s.bowl=None; s.scale=None; s.wind=0.
        s.tt=s.t%T if loop else s.t
    def r(s,b,x=0,y=0,z=0): s.l[b]=eul(x,y,z,s.F)@s.l.get(b,np.broadcast_to(np.eye(3),(s.F,3,3)))
    def m(s,b,x=0,y=0,z=0): s.o[b]=s.o.get(b,np.zeros((s.F,3)))+np.stack([np.broadcast_to(np.asarray(q,float),(s.F,)) for q in(x,y,z)],1)
    def fk(s,b):
        p=B[b]['p']; I=np.broadcast_to(np.eye(3),(s.F,3,3)); Rp,Pp,hp=(s.Rw[p],s.P[p],B[p]['h']) if p else (I,np.zeros((s.F,3)),A(0,0,0)); s.P[b]=Pp+ap(Rp,np.broadcast_to(B[b]['h']-hp,(s.F,3))+s.o.get(b,0)); s.Rw[b]=Rp@s.l.get(b,I)
    def ik(s,up,lo,end,tgt,pole,Rend):
        h=s.P[up]; a=np.linalg.norm(B[lo]['h']-B[up]['h']); b=np.linalg.norm(B[end]['h']-B[lo]['h']); d=tgt-h; L=np.clip(np.linalg.norm(d,axis=1),.05,(a+b)*.9995); u=nrm(d); c=(a*a+L*L-b*b)/(2*a*L); po=pole-u*(pole*u).sum(1)[:,None]; po=nrm(po); el=h+u*(a*c)[:,None]+po*(a*np.sqrt(np.clip(1-c*c,0,1)))[:,None]; en=h+u*L[:,None]
        def fr(d1,pl): e1=nrm(d1); e3=nrm(np.cross(e1,pl)); return np.stack([e1,np.cross(e3,e1),e3],-1)
        r0,r1,r2=B[up]['h'],B[lo]['h'],B[end]['h']; q=nrm(r2-r0); rp=(r1-r0)-q*((r1-r0)@q); rp=np.broadcast_to(rp,(s.F,3))
        s.Rw[up]=fr(el-h,po)@np.swapaxes(fr(np.broadcast_to(r1-r0,(s.F,3)),rp),1,2); s.Rw[lo]=fr(en-el,po)@np.swapaxes(fr(np.broadcast_to(r2-r1,(s.F,3)),rp),1,2); s.P[lo]=el; s.P[end]=en; s.Rw[end]=Rend
    def body(s):
        F=s.F; bc=lambda v:np.broadcast_to(v,(F,3))
        for b in('root','hips','spine','chest','neck','neck2','head','jaw','orb'): s.fk(b)
        # bowl: carried by the chest, but kept level like a full cup
        c0=B['chest']['h']; f=s.bowl if s.bowl is not None else np.ones(F); follow=s.P['chest']+ap(s.Rw['chest'],bc(BOWL-c0)); rest=s.P['root']+ap(s.Rw['root'],bc(BOWL)); s.P['bowl']=rest+(follow-rest)*(.55*f)[:,None]+ap(s.Rw['root'],s.o.get('bowl',np.zeros((F,3)))); s.Rw['bowl']=s.Rw['root']@s.l.get('bowl',np.broadcast_to(np.eye(3),(F,3,3)))
        for sd in'LR':
            for b in('clav.','arm.'): s.fk(b+sd)
            h='hand.'+sd; rel=s.foot.get(h); W0=B[h]['h']; tg=s.P['bowl']+ap(s.Rw['bowl'],bc(W0-BOWL)); Rh=s.Rw['bowl']
            if rel is not None: k,pt,Rf=rel; tg=tg+(pt-tg)*k[:,None]; Rh=Rh@rot(X,k*Rf*D2)
            q=nrm(W0-B['arm.'+sd]['h']); e=B['fore.'+sd]['h']-B['arm.'+sd]['h']; po=e-q*(e@q); s.ik('arm.'+sd,'fore.'+sd,h,tg,ap(s.Rw['chest'],bc(po)),Rh)
            for fi in J['fingers']:
                n=0
                while '%s%d.%s'%(fi,n+1,sd) in B: n+=1
                for i in range(1,n+1): s.fk('%s%d.%s'%(fi,i,sd))
            s.fk('thigh.'+sd); f_='foot.'+sd; q=B[f_]['h']; o,pt=s.foot.get(f_,(np.zeros((F,3)),np.zeros(F))); hp=B['thigh.'+sd]['h']; kn=B['shin.'+sd]['h']-hp; u=nrm(q-hp); po=kn-u*(kn@u); s.ik('thigh.'+sd,'shin.'+sd,f_,s.P['root']+ap(s.Rw['root'],q+o),ap(s.Rw['root'],bc(nrm(po)*.5+A(0,-.6,0))),s.Rw['root']@rot(X,pt*D2))
    def strandpose(s,n,Q,Ra):
        S_=STR[n]; Rp=Ra; P0=S_['pts']; 
        for i,b in enumerate(S_['bones']): rd=P0[i+1]-P0[i]; Rp=align(ap(Rp,np.broadcast_to(rd,(s.F,3))),Q[:,i+1]-Q[:,i])@Rp; s.Rw[b]=Rp
        p=s.P[S_['anchor']]+ap(Ra,np.broadcast_to(P0[0]-B[S_['anchor']]['h'],(s.F,3)))
        for i,b in enumerate(S_['bones']): s.P[b]=p; p=p+ap(s.Rw[b],np.broadcast_to(P0[i+1]-P0[i],(s.F,3)))
    def base(s,n): a=STR[n]['anchor']; return s.P[a]+ap(s.Rw[a],np.broadcast_to(STR[n]['pts'][0]-B[a]['h'],(s.F,3))),s.Rw[a]
    def tentacles(s):
        F=s.F
        for qi,n in enumerate([k for k in STR if STR[k]['kind']=='root']):
            S_=STR[n]; P0=S_['pts']; N=len(P0)-1; d0=nrm(np.diff(P0,axis=0)); L=np.linalg.norm(np.diff(P0,axis=0),axis=1); b0,Ra=s.base(n); am=s.amp.get(n,1.); sp=s.spd.get(n,1); C=np.broadcast_to(np.eye(3),(F,3,3)); dirs=[]; g=np.random.default_rng(qi+5); ph=g.uniform(0,6.28,4); T_=s.T
            for i in range(N):
                u=nrm(np.cross(d0[i],Z) if abs(d0[i][2])<.95 else np.cross(d0[i],X)); w=np.cross(d0[i],u); e=np.clip((i-.6)/(N-1),0,1)**.8
                a1=e*am*D2*(5.2*np.sin(2*np.pi*sp*s.t/T_-i*.62+ph[0])+3.4*np.sin(2*np.pi*(sp+1)*s.t/T_-i*.85+ph[1])); a2=e*am*D2*(4.6*np.sin(2*np.pi*sp*s.t/T_-i*.55+ph[2])+3.0*np.sin(2*np.pi*(sp+2)*s.t/T_-i*.9+ph[3])); C=C@rot(u,a1)@rot(w,a2); dirs.append(ap(C,np.broadcast_to(d0[i],(F,3))))
            Dn=np.stack(dirs,1); Dn=np.einsum('fij,fnj->fni',Ra,Dn)
            for w,shape,lag,space in s.keys.get(n,[]):  # w(t) weight, control points
                cp=np.array([P0[0]]+[A(*x) for x in shape]); from scipy.interpolate import CubicSpline as CS
                q=np.r_[0,np.cumsum(np.linalg.norm(np.diff(cp,axis=0),axis=1))]; c=CS(q,cp); uu=np.linspace(0,q[-1],400); pp=c(uu); al=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pp,axis=0),axis=1))]; cl=np.r_[0,np.cumsum(L)]; cl=cl*min(1,al[-1]/cl[-1]) if al[-1]<cl[-1]*1.0 else cl; kp=np.stack([np.interp(cl,al,pp[:,k]) for k in range(3)],1); kd=nrm(np.diff(kp,axis=0)); kd=np.einsum('fij,nj->fni',Ra if space=='b' else s.Rw['root'],kd)
                ww=np.stack([w(s.tt-lag*i/N) for i in range(N)],1)[...,None]; Dn=nrm(Dn*(1-ww)+kd*ww+1e-6)
            Tg=np.concatenate([b0[:,None],b0[:,None]+np.cumsum(Dn*L[None,:,None],1)],1); r=np.interp(np.linspace(0,1,N+1),np.linspace(0,1,len(SP[n[1:]]['r'])),SP[n[1:]]['r']) if isinstance(SP[n[1:]]['r'],list) else np.linspace(SP[n[1:]]['r'],.008,N+1); r=np.maximum(r*.92,.01); r=np.minimum(r,np.maximum(P0[:,2],.008))
            KP=np.zeros((F,N+1,3)); KW=np.zeros((F,N+1))
            if n in s.step:
                gi,off,wt=s.step[n]; ww=np.clip(np.arange(N+1)/gi,0,1); ww=ww*ww*(3-2*ww); Tg=Tg+off[:,None]*ww[None,:,None]; KP[:,gi]=s.P['root']*A(1,1,0)+P0[gi]*A(1,1,0)+off+A(0,0,r[gi]); KW[:,gi]=wt
            if n in s.pinw: gi,pos,wt=s.pinw[n]; KP[:,gi]=A(pos[0],pos[1],r[gi]+.004); KW[:,gi]=np.maximum(KW[:,gi],wt)
            om=2*np.pi*np.linspace(4.,1.7,N+1)*s.spr if hasattr(s,'spr') else 2*np.pi*np.linspace(4.,1.7,N+1); w2=om**2; cd=2*.62*om; pin=np.zeros(N+1,bool); pin[:2]=True; ca=np.arange(N); cr=np.zeros((N+1,1)); out=sim(Tg,Tg[0].copy(),w2,cd,np.full(N+1,.8),np.zeros(N+1),pin,ca,ca+1,L,np.ones(N),np.zeros((F,1,3)),np.zeros((F,1,3)),cr,r,s.ground,s.gy,KP,KW,.0 if n in s.step else .25,24,np.zeros((F,N+1,3))); s.strandpose(n,out,Ra)
    def caps(s):
        q=lambda b,o=0:s.P[b]; e=lambda b,off:s.P[b]+ap(s.Rw[b],np.broadcast_to(off,(s.F,3))); C=[('hips',A(0,0,-.05),'chest',A(0,0,.25),.17,)]; o=[(e('hips',A(0,0,-.06)),e('chest',A(0,0,.28)),.17,B['hips']['h']+A(0,0,-.06),B['chest']['h']+A(0,0,.28)),(e('neck',A(0,0,0)),e('head',A(0,0,.2)),.14,B['neck']['h'],B['head']['h']+A(0,0,.2))]
        for sd in'LR':
            for a,b,r in(('thigh.','shin.',.115),('shin.','foot.',.080),('arm.','fore.',.080),('fore.','hand.',.062)): o.append((s.P[a+sd],s.P[b+sd],r,B[a+sd]['h'],B[b+sd]['h']))
        return o
    def cloth(s,kind):
        F=s.F; ns=[n for n in STR if STR[n]['kind']==kind]; pts=np.concatenate([STR[n]['pts'] for n in ns]); st=np.cumsum([0]+[len(STR[n]['pts']) for n in ns]); n=len(pts); Tg=np.zeros((F,n,3)); w2=np.zeros(n); cd=np.zeros(n); pin=np.zeros(n,bool); ca=[];cb=[];cs=[]; grav=np.zeros(n); vf=np.full(n,.25); par=dict(cape=(1.9,.62,.30,.35),gown=(2.1,.70,.32,.30),kelp=(2.6,1.0,.22,.10),chain=(0,0,.12,0))[kind]
        for j,m in enumerate(ns):
            b0,Ra=s.base(m); a,z=st[j],st[j+1]; k=z-a; P0=STR[m]['pts']; Rr=s.Rw['root']; yaw=Rr@align(ap(Rr,np.broadcast_to(Z,(F,3))),ap(Rr,np.broadcast_to(Z,(F,3)))); U=ap(Ra,np.broadcast_to(Z,(F,3))); tilt=align(U,np.broadcast_to(Z,(F,3))); up=tilt@Ra  # turns with the body, hangs by weight
            for i in range(k):
                f=par[3]*(1-i/k); tr_=ap(Ra,np.broadcast_to(P0[i]-P0[0],(F,3)))*f+ap(up,np.broadcast_to(P0[i]-P0[0],(F,3)))*(1-f); Tg[:,a+i]=b0+tr_; x=i/max(k-1,1); hz=par[0]+(par[1]-par[0])*x**.6; om=2*np.pi*hz; w2[a+i]=om*om; cd[a+i]=2*par[2]*om
                if kind=='chain': w2[a+i]=0; cd[a+i]=1.1; grav[a+i]=9.8; vf[a+i]=.15
                if i: ca.append(a+i-1); cb.append(a+i); cs.append(1.)
            pin[a]=True
            if kind in('cape','gown') and (j+1<len(ns) or kind=='gown'):
                q=(j+1)%len(ns); 
                for i in range(1,min(k,st[q+1]-st[q])): ca.append(a+i); cb.append(st[q]+i); cs.append(.30)
        ca=np.array(ca);cb=np.array(cb);cl=np.linalg.norm(pts[ca]-pts[cb],axis=1); cp=s.caps(); CA=np.stack([c[0] for c in cp],1); CB=np.stack([c[1] for c in cp],1); cr=np.zeros((n,len(cp)))
        for k,c in enumerate(cp): d=c[4]-c[3]; t=np.clip(((pts-c[3])@d)/(d@d),0,1); D_=np.linalg.norm(pts-c[3]-t[:,None]*d,axis=1); cr[:,k]=np.minimum(D_*.96,c[2]+.02)
        if kind=='chain': cr*=.9
        g=np.random.default_rng(3); acc=np.zeros((F,n,3)); hh=np.clip((pts[:,2].max()-pts[:,2])/1.2,0,1); 
        for k,am in((0,.9),(1,.9)): 
            for c in range(3): acc[:,:,k]+=am*hh*np.sin(2*np.pi*(c+2)*s.t/s.T*max(1,round(s.T/4))*.5*2/2+g.uniform(0,6.28)+pts[:,0]*2.+pts[:,1]*3+k)[...,None][:,:,None][:,:,0] if False else am*hh[None]*np.sin(2*np.pi*(c+1)*s.t[:,None]/s.T+g.uniform(0,6.28)+(pts[:,0]*2.+pts[:,2]*2.5)[None])/(c+1)
        acc[:,:,1]+=s.wind*hh
        rad=np.minimum(np.full(n,.012),pts[:,2]); out=sim(Tg,Tg[0].copy(),w2,cd,vf,grav,pin,ca.astype(np.int64),cb.astype(np.int64),cl,np.array(cs),CA,CB,cr,rad,s.ground,s.gy,np.zeros((F,n,3)),np.zeros((F,n)),.3,16,acc)
        for j,m in enumerate(ns): s.strandpose(m,out[:,st[j]:st[j+1]],s.base(m)[1])
    def run(s):
        s.body(); s.tentacles(); s.cloth('cape'); s.cloth('gown'); s.cloth('kelp'); s.cloth('chain')
    def save(s,name):
        i0=int(round(s.pre*HZ)); st=HZ//KEY; idx=np.arange(i0,s.F,st); Rw=np.stack([s.Rw[b][idx] for b in NAMES],1); P=np.stack([s.P[b][idx] for b in NAMES],1); err=0
        if s.loop:  # close the loop exactly
            j0=idx-i0+i0-int(round(s.T*HZ)); a=np.stack([s.Rw[b][j0] for b in NAMES],1); ap_=np.stack([s.P[b][j0] for b in NAMES],1); err=np.abs(ap_[0]-P[0]).max(); n=len(idx); w=np.clip((np.arange(n)-(n-13))/12,0,1); w=(w*w*(3-2*w)); M=Rw*(1-w)[:,None,None,None]+a*w[:,None,None,None]; U_,_,Vt=np.linalg.svd(M); Rw=U_@Vt; P=P*(1-w)[:,None,None]+ap_*w[:,None,None]; Rw[-1]=Rw[0]; P[-1]=P[0]
        sc=np.ones((len(idx),len(NAMES)),np.float32); 
        if s.scale is not None: sc[:,IX['orb']]=s.scale[idx]
        np.savez(W+f'mo_{name}.npz',R=Rw.astype(np.float32),P=P.astype(np.float32),S=sc,loop=bool(s.loop),T=s.T); g=P[:,:,2]; print('%-7s %3d keys  loop gap %.4f m  lowest %.3f  widest %.2f'%(name,len(idx),err,g[:,1:].min(),np.abs(P[...,0]).max()),flush=True)
def fingers(c,amp=1.,T=None):
    T=T or c.T
    for sd in'LR':
        for k,f in enumerate(J['fingers']):
            p=[A(*x)*(A(1,1,1) if sd=='L' else M) for x in J['fingers'][f]]; ax=np.cross(p[1]-p[0],p[2]-p[1]); ax=nrm(ax) if np.linalg.norm(ax)>1e-6 else X; w=2*np.pi/T; h=max(1,round(T/2.7)); a=amp*(3.*np.sin(w*h*c.t-k*.75+(sd=='R')*1.9)+3.5*np.clip(np.sin(w*h*c.t-k*.75+(sd=='R')*1.9),.55,1)*2-3.8)
            i=1
            while '%s%d.%s'%(f,i,sd) in B: n='%s%d.%s'%(f,i,sd); c.l[n]=rot(ax,a*D2*(-.8 if i==1 else .7)); i+=1
def breathe(c,T,k=1.):
    b=np.sin(2*np.pi*c.t/T); b2=np.sin(2*np.pi*c.t/T-.5); c.m('hips',z=-.010-.007*b*k); c.r('spine',x=-1.3*b*k); c.r('chest',x=-2.1*b2*k); c.r('neck',x=1.6*b2*k)
    for sd,q in(('L',1),('R',-1)): c.r('clav.'+sd,y=-2.2*q*b2*k)
    c.m('bowl',z=.007*b2*k,y=-.004*b2*k)
def idle_layer(c,T=8.,k=1.):
    t=c.t; w=2*np.pi/T; breathe(c,T/2,k); c.m('hips',x=.016*k*np.sin(w*t),y=.010*k*np.sin(w*t+1.)); c.r('hips',y=1.1*k*np.sin(w*t+.2),z=1.8*k*np.sin(w*t+.7)); c.r('chest',z=-1.4*k*np.sin(w*t+.4),y=-1.2*k*np.sin(w*t+.3)); c.r('bowl',x=1.1*k*np.sin(2*w*t+.5),y=1.3*k*np.sin(w*t+1.1)); c.m('bowl',x=.007*k*np.sin(w*t+.6))
    c.r('jaw',x=k*(1.3*np.sin(2*w*t+.4)+.7*per(t,T,4,(5,8,13)))); c.r('orb',x=4*k*per(t,T,8,(1,3)),z=8*k*per(t,T,9,(1,2)))
def idle(T=8.):
    c=Clip(T,loop=2); idle_layer(c,T); s=c.tt; yaw=key(s,[(0,-4),(1.6,-15),(3.1,-13),(3.26,9,-1),(5.0,13),(6.4,6),(6.52,-1,-1),(8,-4)]); tilt=key(s,[(0,2),(1.8,9),(3.1,8),(3.24,-6,-1),(5.2,-10),(6.4,-4),(6.55,3,-1),(8,2)]); nod=key(s,[(0,3),(2.2,6),(3.12,5),(3.25,-3,-1),(5.4,1),(8,3)]); c.r('neck2',y=tilt*.35,z=yaw*.35,x=nod*.4); c.r('head',x=nod*.6,y=tilt*.65,z=yaw*.65); c.r('orb',z=key(s,[(0,0),(1.2,0),(1.3,16,-1),(2.8,14),(2.9,-14,-1),(4.6,-12),(4.72,6,-1),(7,2),(8,0)])); fingers(c); c.scale=1+.02*np.sin(2*np.pi*c.t/2.); c.run(); c.save('idle')
def walk(T=2.4,v=.48):
    c=Clip(T,loop=4); t=c.t; ph=c.tt/T; w=2*np.pi/T; c.gy=v; ST=.62
    def step(p,st,lift,toe,back=0.):
        p=p%1.; d=v*T*st; u=(p-st)/(1-st); uu=np.clip(u,0,1); e=uu*uu*(3-2*uu); y=np.where(p<st,-d/2+v*T*p,d/2-d*e-.10*np.sin(np.pi*uu)*0); z=np.where(p<st,0,lift*np.sin(np.pi*uu)**1.0); roll=np.where(p<st,toe*np.clip((p-st*.72)/(st*.28),0,1)**1.6,toe*(1-uu)**1.3-9*np.sin(np.pi*uu)**2); return y+back,z,roll
    for sd,o,lift,toe in(('L',0.,.10,30.),('R',.5,.045,38.)): y,z,r=step(ph+o,ST,lift,toe); c.foot['foot.'+sd]=(np.stack([np.zeros(c.F),y,z+.17*np.sin(np.clip(r,0,60)*D2)],1),r)
    lurch=np.sin(2*w*t+.6); c.m('hips',x=.045*np.sin(w*t-.5),y=.030*np.sin(2*w*t+.3)-.01,z=-.055+.020*np.cos(2*w*t-.5)+.016*np.sin(w*t)); c.r('hips',x=4,y=3.0*np.sin(w*t-.3),z=-7*np.cos(w*t)); c.r('spine',x=5+1.6*lurch,y=-2.2*np.sin(w*t-.4),z=3*np.cos(w*t)); c.r('chest',x=5+2.*np.sin(2*w*t+.1),y=-2.5*np.sin(w*t-.6),z=6*np.cos(w*t-.2)); c.r('neck',x=-3); c.r('neck2',x=-4-2.*np.sin(2*w*t-.5),y=3*np.sin(w*t-1.),z=-3*np.cos(w*t-.4)); c.r('head',x=-4+3.*np.sin(2*w*t-.9),y=5*np.sin(w*t-1.2),z=-3*np.cos(w*t-.6)); c.r('jaw',x=2+2.*np.sin(2*w*t-1.)); c.m('bowl',y=-.02+.018*np.sin(2*w*t),z=-.030+.016*np.cos(2*w*t-1.),x=.02*np.sin(w*t-.8)); c.r('bowl',x=2.5*np.sin(2*w*t-.6),y=3*np.sin(w*t-1.)); c.r('orb',z=10*np.sin(w*t),x=4)
    for n,o,gi in(('tL2',.12,8),('tR2',.62,7),('tL3',.70,6),('tR3',.20,6)):
        P0=STR[n]['pts'][gi]; st=.70; y,z,_=step(ph+o,st,.34,0); f=((ph+o)%1.); pl=np.clip(np.minimum((f-.0)/.04,(st-f)/.05),0,1)*(f<st); c.step[n]=(gi,np.stack([np.where(P0[0]>0,1,-1)*(-.05+.10*np.sin(np.pi*np.clip((f-st)/(1-st),0,1))),y-.05,z],1),pl*.55+.012*(1-pl)); c.amp[n]=.45
    for n in('tL1','tR1','tL4','tR4'): c.amp[n]=1.5
    c.spd={'tL1':1,'tR1':1,'tL4':1,'tR4':1}; c.wind=1.1; fingers(c,.7); c.scale=1+.02*np.sin(w*t); c.run(); c.save('walk')
bell=lambda a,b,c_,d:lambda t:key(t,[(a-1,0),(a,0),(b,1),(c_,1),(d,0),(d+1,0)])
def attack(T=2.8):
    c=Clip(T,pre=2.5); t=c.t; en=1-key(t,[(-3,0),(0,0),(.4,.7),(2.0,.6),(2.8,0),(4,0)]); idle_layer(c,8.,1.); K=lambda *k:key(t,[(-3,k[0][1])]+list(k)+[(4,k[-1][1])])
    lean=K((0,0),(.62,-13),(.74,-14),(.90,24,-1.5),(1.45,20),(2.5,0)); c.r('hips',x=lean*.25); c.r('spine',x=lean*.35); c.r('chest',x=lean*.55,z=K((0,0),(.62,7),(.90,-6,-1.5),(1.5,-3),(2.4,0))); c.m('hips',y=K((0,0),(.62,.13),(.74,.14),(.90,-.24,-1.5),(1.5,-.20),(2.5,0)),z=K((0,0),(.62,-.09),(.90,-.05),(1.5,-.06),(2.5,0)))
    sh=K((0,0),(.85,0),(.95,1),(1.35,1),(1.6,0)); jit=lambda s_,a:a*sh*np.sin(2*np.pi*17*t+s_)*(.6+.4*np.sin(2*np.pi*5.3*t+s_*2))
    c.r('neck',x=K((0,0),(.62,-6),(.90,-14,-1),(1.5,-10),(2.4,0))); c.r('neck2',x=K((0,3),(.62,-9),(.90,-9,-1),(1.5,-7),(2.4,3)),z=jit(1,1.3)); c.r('head',x=K((0,2),(.62,-13),(.90,-10,-1),(1.5,-8),(2.4,2))+jit(0,1.6),y=K((0,1),(.62,9),(.86,-3,-1),(2.4,1))+jit(2,1.5),z=-3); c.r('jaw',x=K((0,0),(.60,-5),(.74,-4),(.86,23,-1.5),(1.40,20),(2.1,0))+jit(3,1.4)); c.m('orb',y=K((0,0),(.74,.012),(.88,-.045,-1.5),(1.4,-.035),(2.1,0))); c.r('orb',z=-2)
    c.m('bowl',y=K((0,0),(.62,.03),(.90,-.10,-1.5),(1.5,-.07),(2.4,0)),z=K((0,0),(.62,-.07),(.90,.08,-1.5),(1.5,.03),(2.5,0))); c.r('bowl',x=K((0,0),(.62,-5),(.90,9,-1.5),(1.2,-4),(1.6,2),(2.4,0)))
    A1,A2=.66,.80  # wind-up holds, then the lash
    up=lambda t_:key(t_,[(-3,0),(0,0),(.55,1),(A2,1),(.98,0,-1),(4,0)]); hit=lambda t_:key(t_,[(-3,0),(A2-.03,0),(.99,1,-1.),(1.42,1),(2.45,0),(4,0)])
    m=lambda p:[(-x,y,z) for x,y,z in p]; o1=[(.45,.42,1.75),(.95,.62,2.15),(1.25,.30,2.70),(1.10,-.20,2.95),(.80,-.35,2.75)]; o4=[(.28,.50,2.10),(.62,.72,2.65),(.72,.35,3.15),(.50,-.10,3.25),(.35,-.25,3.00)]; h1=[(.46,.02,1.72),(.62,-.60,1.52),(.42,-1.25,1.12),(.16,-1.80,.72),(.0,-2.25,.40)]; h4=[(.25,.0,2.30),(.40,-.55,2.42),(.30,-1.15,1.95),(.12,-1.65,1.25),(.0,-2.05,.55)]
    for n,o,h in(('tL1',o1,h1),('tR1',m(o1),m([(x*.95,y,z*1.0) for x,y,z in h1])),('tL4',o4,h4),('tR4',m(o4),m(h4))): d=.03*(n in('tR1','tL4')); c.keys[n]=[((lambda f,d_:lambda q:f(q-d_))(up,d),o,.10,'r'),((lambda f,d_:lambda q:f(q-d_))(hit,d),h,.13,'r')]
    c.bowl=1+.45*K((0,0),(.7,1),(1.6,1),(2.5,0)); c.spr=2.6; fingers(c,.6,8.); c.scale=K((0,1.),(.70,.93),(.90,1.10,-1),(1.4,1.08),(2.2,1.)); c.run(); c.save('attack')
def hit(T=1.1):
    c=Clip(T,pre=2.5); t=c.t; idle_layer(c,8.); K=lambda *k:key(t,[(-3,k[0][1])]+list(k)+[(4,k[-1][1])]); q=K((0,0),(.09,1,-1.5),(.30,.55),(1.0,0)); c.r('hips',x=-6*q,z=10*q); c.m('hips',y=.13*q,z=-.05*q); c.r('spine',x=-9*q,z=6*q); c.r('chest',x=-13*q,y=6*q,z=8*q); c.r('neck',x=10*q); c.r('neck2',x=K((0,3),(.08,12,-1),(.22,-14),(.5,4),(1.,3)),y=-8*q); c.r('head',x=K((0,2),(.10,14,-1),(.25,-16),(.55,5),(1.,2)),y=-14*q,z=-12*q); c.r('jaw',x=K((0,0),(.12,-7,-1),(.28,12),(.8,0))); c.r('bowl',x=-9*q,y=10*q); c.m('bowl',y=.05*q,z=-.03*q)
    m=lambda p:[(-x,y,z) for x,y,z in p]; f=lambda t_:key(t_,[(-3,0),(0,0),(.16,.75,-1),(.45,.4),(1.05,0),(4,0)])
    for n in('tL1','tR1','tL4','tR4'): s=[(.5,.45,1.6),(.95,.75,1.5),(1.3,.65,1.2),(1.45,.3,.95)] if n[2]=='1' else [(.35,.55,2.0),(.75,.95,2.3),(1.2,1.0,2.3),(1.45,.7,2.0)]; c.keys[n]=[(f,s if n[1]=='L' else m(s),.12,'r')]
    c.spr=1.5; fingers(c,.6,8.); c.run(); c.save('hit')
def rise(T=5.2):
    c=Clip(T,pre=1.5); t=c.t; K=lambda *k:key(t,[(-3,k[0][1])]+list(k)+[(9,k[-1][1])]); idle_layer(c,8.); z=K((0,-3.55),(.9,-2.85),(1.75,-2.80),(2.05,-2.86),(2.55,-1.72),(2.85,-1.80),(3.10,-1.86),(3.62,-.10,.35),(3.85,.03),(4.3,0)); c.m('root',z=z); lean=K((0,4),(1.9,8),(2.5,26),(2.95,20),(3.5,32),(3.95,16),(4.7,0)); c.r('spine',x=lean*.4,z=K((2.0,0),(2.5,7),(3.1,-6),(3.7,3),(4.4,0))); c.r('chest',x=lean*.6,y=K((2.0,0),(2.5,6),(3.1,-5),(4.2,0))); c.r('neck',x=lean*.25); c.r('neck2',x=K((0,14),(3.5,20),(4.05,18),(4.24,-7,-1),(5.0,3))); c.r('head',x=K((0,18),(3.5,22),(4.05,20),(4.22,-10,-1),(5.0,2)),y=K((0,8),(3.9,12),(4.25,-6,-1),(5,1)),z=K((3.9,0),(4.05,-6),(4.25,3,-1),(5,0))); c.r('jaw',x=K((0,-6),(4.05,-6),(4.27,12,-1),(4.9,0))); c.m('bowl',z=K((0,-.12),(3.6,-.12),(4.6,0)),y=K((0,.05),(3.6,.05),(4.6,0)))
    c.ground=K((0,1.0),(3.9,1.0),(4.5,.0)); c.ground[c.ground<.05]=0.
    order=dict(tL4=(62,0),tR2=(205,.16),tL2=(-8,.30),tR4=(118,.40),tL1=(28,.52),tR3=(238,.22),tR1=(172,.62),tL3=(-52,.46))  # where round the hole each one slams down, and when
    for i,(n,(a,d)) in enumerate(order.items()):
        a=np.radians(a); u=lambda r,z_,b=0.:(r*np.cos(a+b),-r*np.sin(a+b),z_); g=np.random.default_rng(i+3); q=g.uniform(-.5,.5)
        coil=[u(.22,1.75),u(.42,1.95,.5),u(.45,1.65,1.1),u(.30,1.45,1.8)]; up=[u(.24,2.15,q),u(.50,2.85,-q),u(.36,3.35,q*.6),u(.62,3.80,-q),u(.95,3.72,0)]
        pl1=[u(.30,2.15),u(.66,2.90),u(.98,3.22),u(1.30,2.92),u(1.62,2.84,.25)]; pl2=[u(.40,1.90),u(.82,2.12),u(1.12,2.08),u(1.38,1.82),u(1.66,1.78,.25)]
        w=lambda t0,t1,e=0.:(lambda t_:key(t_,[(-3,1),(t0,1),(t1,0,e),(9,0)])); c.keys[n]=[(w(3.12,3.78),pl2,.05,'r'),(w(2.02,2.55),pl1,.05,'r'),(w(1.22+d*.55,1.44+d*.55,1.2),up,.10,'r'),(w(.12+d,.48+d,-.6),coil,.18,'r')]; c.amp[n]=.6
        s0=1.44+d*.55; c.pinw[n]=(8,(1.42*np.cos(a),-1.42*np.sin(a)),np.clip((t-s0)/.06,0,1)*np.clip((3.30-t)/.25,0,1)*.6)
    c.spr=2.3; fingers(c,.6,8.); c.scale=K((0,.9),(4.05,.92),(4.3,1.10,-1),(5.,1.)); c.run(); c.save('rise')
def death(T=5.0):
    c=Clip(T,pre=2.5); t=c.t; K=lambda *k:key(t,[(-3,k[0][1])]+list(k)+[(9,k[-1][1])]); idle_layer(c,8.); q=K((0,0),(.10,1,-1.5),(.45,.5),(.9,0))
    c.r('hips',x=K((0,0),(.1,-7,-1),(.8,2),(1.7,12),(5,16)),z=8*q); c.m('hips',y=K((0,0),(.12,.12,-1),(.9,.02),(1.6,-.02),(5,-.02)),z=K((0,0),(.12,-.05),(.75,-.10),(1.35,-.58,.8),(1.5,-.54),(1.8,-.57),(5,-.60))); c.r('spine',x=K((0,0),(.1,-10,-1),(.8,4),(1.6,17),(3,22))); c.r('chest',x=K((0,0),(.1,-14,-1),(.8,6),(1.6,20),(3,27)),z=9*q); c.r('neck',x=K((0,0),(1.0,-4),(1.7,10),(2.4,14))); c.r('neck2',x=K((0,3),(.1,-14,-1),(.7,-10),(1.7,15),(2.4,18))); c.r('head',x=K((0,2),(.1,-18,-1),(.8,-14),(1.7,16),(2.4,22)),y=K((0,1),(.1,-16,-1),(.8,8),(2.2,14))); c.r('jaw',x=K((0,0),(.12,20,-1),(.8,14),(1.5,4),(2.2,8)))
    c.m('bowl',z=K((0,0),(.8,-.10),(1.35,-.62,.8),(1.5,-.58),(2.,-.64)),y=K((0,0),(.8,0),(1.6,-.12),(2.,-.14))); c.r('bowl',x=K((0,0),(.1,-10,-1),(.8,4),(1.5,16),(2.0,12)),y=K((0,0),(.8,4),(1.6,-13),(2.2,-10)))
    for sd in'LR': c.foot['foot.'+sd]=(np.stack([np.zeros(c.F),K((0,0),(.8,0),(1.4,.30),(5,.30)),K((0,0),(.8,0),(1.4,.05),(5,.05))],1),K((0,0),(.8,0),(1.4,62),(5,62)))
    c.m('root',z=K((0,0),(2.5,0),(2.9,-.06),(4.9,-3.4,.5))); f1=lambda t_:key(t_,[(-3,0),(0,0),(.22,.8,-1),(.65,.5),(1.05,0),(9,0)]); f2=lambda t_:key(t_,[(-3,0),(.7,0),(1.7,1),(9,1)]); m=lambda p:[(-x,y,z) for x,y,z in p]
    for i,n in enumerate(k for k in STR if STR[k]['kind']=='root' and k!='tLeg'):
        L=n[1]=='L'; s=[(.5,.5,1.9),(1.0,.8,2.1),(1.5,.7,1.9),(1.7,.3,1.5)]; h=dict(zip('1234',([(.42,.25,1.75),(.66,-.12,1.55),(.45,-.55,1.25),(.10,-.62,1.10),(-.02,-.40,1.05)],[(.45,.30,1.45),(.80,.0,1.15),(.68,-.50,.95),(.25,-.70,.85),(.05,-.55,.8)],[(.30,.42,1.35),(.62,.30,1.0),(.70,-.2,.8),(.4,-.6,.75),(.1,-.6,.75)],[(.28,.30,2.05),(.55,.0,2.10),(.42,-.42,1.85),(.10,-.55,1.55),(-.05,-.40,1.4)])))[n[2]]; ls=[(f2,h if L else m(h),.25,'r')]
        if n[2] in'14': ls=[(f1,s if L else m(s),.12,'r')]+ls
        c.keys[n]=ls; c.amp[n]=1.
    c.ground=K((2.2,0.),(2.8,1.0)); c.ground[c.ground<.05]=0.; c.spr=1.2; fingers(c,.5,8.); c.scale=K((0,1.),(.12,1.12,-1),(1.0,.9),(5,.9)); c.run(); c.save('death')
if __name__=='__main__':
    for n in sys.argv[1:]: t0=time.time(); globals()[n](); print('   %.0fs'%(time.time()-t0),flush=True)
