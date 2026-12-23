"""Moves for the giant: the body is posed, hands and feet reach, hair and rags are simulated. usage: apo_move.py name"""
from apo_rig import *; import numba as nb,time; LG=np.load(W+'apo_light.npz')
for i in range(NR): strand('r%d'%i,list(LG['rag'][i]),'hips','rag')
NM=list(B); assert NM==[str(x) for x in LG['bones']]; HZ=60; FPS=15; D2=np.pi/180; X,Y,Z=A(1,0,0),A(0,1,0),A(0,0,1); T0=time.time()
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
class Clip:
    def __init__(s,T,loop=False): s.T=T; s.loop=loop; n=int(round(T*(3 if loop else 1)*HZ))+1+(0 if loop else 30); s.F=n; s.t=np.arange(n)/HZ-(2*T if loop else .5); s.u=(s.t/T)%1 if loop else s.t; s.l={}; s.o={}; s.Rw={}; s.P={}; s.cane=(np.zeros((n,3)),np.broadcast_to(np.eye(3),(n,3,3))); s.foot={x:(np.zeros((n,3)),np.zeros(n)) for x in 'LR'}; s.grip={x:np.ones(n) for x in 'LR'}; s.S={}
    def r(s,b,x=0,y=0,z=0): f=lambda a:np.broadcast_to(np.asarray(a,float)*D2,(s.F,)); s.l[b]=rot(Z,f(z))@rot(Y,f(y))@rot(X,f(x))@s.l.get(b,np.eye(3))
    def m(s,b,x=0,y=0,z=0): s.o[b]=s.o.get(b,0)+np.stack([np.broadcast_to(np.asarray(q,float),(s.F,)) for q in(x,y,z)],1)
    def bc(s,v): return np.broadcast_to(v,(s.F,3))
    def fk(s,b):
        p=B[b]['p']; I=np.broadcast_to(np.eye(3),(s.F,3,3)); Rp,Pp,hp=(s.Rw[p],s.P[p],B[p]['h']) if p else (I,np.zeros((s.F,3)),A(0,0,0)); s.P[b]=Pp+ap(Rp,s.bc(B[b]['h']-hp)+s.o.get(b,0)); s.Rw[b]=Rp@s.l.get(b,I)
    def ik(s,up,lo,end,tgt,pole,Rend):
        h=s.P[up]; r0,r1,r2=B[up]['h'],B[lo]['h'],B[end]['h']; a=np.linalg.norm(r1-r0); b=np.linalg.norm(r2-r1); d=tgt-h; L=np.clip(np.linalg.norm(d,axis=1),.05,(a+b)*.998); u=nrm(d); c=(a*a+L*L-b*b)/(2*a*L); po=nrm(pole-u*(pole*u).sum(1)[:,None]); el=h+u*(a*c)[:,None]+po*(a*np.sqrt(np.clip(1-c*c,0,1)))[:,None]; en=h+u*L[:,None]
        def fr(d1,pl): e1=nrm(d1); e3=nrm(np.cross(e1,pl)); return np.stack([e1,np.cross(e3,e1),e3],-1)
        q=nrm(r2-r0); rp=s.bc((r1-r0)-q*((r1-r0)@q)); s.Rw[up]=fr(el-h,po)@np.swapaxes(fr(s.bc(r1-r0),rp),1,2); s.Rw[lo]=fr(en-el,po)@np.swapaxes(fr(s.bc(r2-r1),rp),1,2); s.P[lo]=el; s.P[end]=en; s.Rw[end]=Rend
    def body(s):
        for b in('root',)+tuple(ks)+('jaw',): s.fk(b)
        s.P['cane']=s.P['root']+ap(s.Rw['root'],B['cane']['h']+s.cane[0]); s.Rw['cane']=s.Rw['root']@s.cane[1]
        for sd in 'LR':
            s.fk('clav.'+sd); s.fk('arm.'+sd); W0=B['hand.'+sd]['h']; g=s.grip[sd][:,None]; tg=s.P['cane']+ap(s.Rw['cane'],s.bc(W0-B['cane']['h'])); Rh=s.Rw['cane']; q=nrm(W0-B['arm.'+sd]['h']); e=B['fore.'+sd]['h']-B['arm.'+sd]['h']; po=e-q*(e@q)
            fr=s.P['chest']+ap(s.Rw['chest'],s.bc(W0-B['chest']['h'])+s.o.get('hand.'+sd,0)); tg=tg*g+fr*(1-g); s.ik('arm.'+sd,'fore.'+sd,'hand.'+sd,tg,ap(s.Rw['chest'],s.bc(nrm(po))),Rh@s.l.get('hand.'+sd,np.broadcast_to(np.eye(3),(s.F,3,3))))
            for f in FN: s.fk(f+'1.'+sd); s.fk(f+'2.'+sd)
            s.fk('thigh.'+sd); f_='foot.'+sd; h0,k0=B['thigh.'+sd]['h'],B['shin.'+sd]['h']-B['thigh.'+sd]['h']; q0=B[f_]['h']; u=nrm(q0-h0); po=nrm(k0-u*(k0@u)); o,pt=s.foot[sd]; ball=q0+A(0,-.22,-.12); Rf=rot(X,pt*D2); ank=s.bc(ball)+o+ap(Rf,s.bc(q0-ball)); s.ik('thigh.'+sd,'shin.'+sd,f_,s.P['root']+ap(s.Rw['root'],ank),ap(s.Rw['root'],s.bc(po*.6+A(0,-.55,0))),s.Rw['root']@Rf)
    def soft(s,kind):
        F=s.F; ns=[n for n in STR if STR[n]['kind']==kind]; k=len(STR[ns[0]]['pts']); n=len(ns)*k; pts=np.concatenate([STR[m]['pts'] for m in ns]); an=STR[ns[0]]['anchor']; Tg=np.zeros((F,n,3)); hair=kind=='hair'; w2=np.zeros(n); cd=np.zeros(n); pin=np.zeros(n,bool); rad=np.zeros(n); ca=[];cb=[];cs=[]
        ey=s.Rw[an]; f=ap(ey,s.bc(-Y)); yaw=rot(Z,np.arctan2(f[:,0],-f[:,1]))
        for j,m in enumerate(ns):
            P0=STR[m]['pts']; b0=s.P[an]+ap(ey,s.bc(P0[0]-B[an]['h']))
            for i in range(k):
                q=j*k+i; x=i/(k-1); up=ap(yaw,s.bc(P0[i]-P0[0])); st=ap(ey,s.bc(P0[i]-P0[0])); w=(.30 if hair else .55)*(1-x); Tg[:,q]=b0+up*(1-w)+st*w; Tg[:,q,2]=np.maximum(Tg[:,q,2],.05); om=2*np.pi*((1.5-.95*x) if hair else (2.6-1.2*x)); w2[q]=om*om; cd[q]=2*(.30 if hair else .38)*om; rad[q]=(.12 if i==k-1 else .05) if hair else .02
                if i: ca.append(q-1); cb.append(q); cs.append(1.)
                if (j+1<len(ns) or not hair) and i: ca.append(q); cb.append(((j+1)%len(ns))*k+i); cs.append(.16 if hair else .30)
            pin[j*k]=True
        ca,cb,cs=np.array(ca),np.array(cb),np.array(cs); cl=np.linalg.norm(pts[ca]-pts[cb],axis=1); C=[('head',HC-A(0,0,.05),HC+A(0,0,.02),.145),('chest',B['chest']['h']+A(0,0,-.12),B['neck']['h']+A(0,0,-.10),.15),('spine',B['hips']['h'],B['spine2']['h'],.13)]+[(a+sd,B[a+sd]['h'],B[a+sd]['t'],r) for sd in 'LR' for a,r in(('arm.',.07),('fore.',.05),('hand.',.05),('thigh.',.095),('shin.',.07))]+[('cane',CB,CT,.03)]
        CA=np.stack([s.P[b]+ap(s.Rw[b],s.bc(a-B[b]['h'])) for b,a,e,r in C],1); CE=np.stack([s.P[b]+ap(s.Rw[b],s.bc(e-B[b]['h'])) for b,a,e,r in C],1); CR=np.array([c[3] for c in C]); crw=np.zeros((n,len(C)))
        for c,(b,a,e,r) in enumerate(C): d=e-a; t=np.clip((pts-a)@d/(d@d),0,1); crw[:,c]=np.linalg.norm(pts-a-t[:,None]*d,axis=1)*.95
        x=sim(Tg.copy(order='C'),w2,cd,pin,ca,cb,cl,cs,CA.copy(order='C'),CE.copy(order='C'),CR,crw,rad,3.0 if hair else 2.,.12,14)
        for j,m in enumerate(ns):
            Q=x[:,j*k:(j+1)*k]; P0=STR[m]['pts']; Rp=yaw if hair else s.Rw[an]
            for i,b in enumerate(STR[m]['bones']):
                R_=align(ap(Rp,s.bc(P0[i+1]-P0[i])),Q[:,i+1]-Q[:,i])@Rp
                if hair and i>=k-3:  # what lies on the floor stays flat
                    w=ss(.55,.12,Q[:,i+1,2])[:,None,None]*(1. if i==k-2 else .5); M=R_*(1-w)+yaw*w; U,_,V_=np.linalg.svd(M); R_=U@V_
                s.Rw[b]=R_; s.P[b]=Q[:,i]; Rp=R_
                if hair and i==k-2: w=ss(.42,.20,Q[:,i+1,2]); s.S[b]=.22+.78*w; q_=Q[:,i].copy(); q_[:,2]=q_[:,2]*(1-w)+P0[i][2]*w; s.P[b]=q_
    def save(s,n):
        s.body(); s.soft('hair'); s.soft('rag'); R_=np.stack([s.Rw[b] for b in NM],1); P=np.stack([s.P[b] for b in NM],1); Sc=np.stack([s.S.get(b,np.ones(s.F)) for b in NM],1); st=HZ//FPS
        if s.loop:
            N=int(round(s.T*HZ)); a=2*N; R1,P1=R_[a:a+N+1].copy(),P[a:a+N+1].copy(); w=np.linspace(0,1,N+1)[:,None]; P1+=(P1[0]-P1[-1])[None]*w[...,None]; R_,P=R1,P1; Sc=Sc[a:a+N+1]
        else: R_,P,Sc=R_[30:],P[30:],Sc[30:]
        R_,P,Sc=R_[::st],P[::st],Sc[::st]; np.savez_compressed(W+'am_%s.npz'%n,R=R_.astype(np.float32),P=P.astype(np.float32),S=Sc.astype(np.float32)); print(n,len(R_),'%.0fs'%(time.time()-T0))
def idle():
    c=Clip(4.8,True); a=2*np.pi*c.u; s1,c1,s2=np.sin(a),np.cos(a),np.sin(2*a+.6); c.m('hips',.016*s1,.010*s2,-.012+.010*np.cos(2*a)); c.r('hips',.8*s2,1.0*s1,1.2*c1); c.r('spine',1.0*np.sin(2*a)); c.r('spine2',1.4*np.sin(2*a+.3),-.8*s1); c.r('chest',1.6*np.sin(2*a+.6),0,1.6*s1); c.r('neck',2.2*np.sin(a+1),2.0*c1,0); c.r('head',3.*np.sin(a+.4),3.0*np.sin(a+1.6),2.5*c1); c.r('jaw',2.5+2.5*np.sin(2*a+1)); [c.r(f+'1.L',3*np.sin(a*2+i)) for i,f in enumerate(FN[:4])]; c.cane=(c.cane[0],rot(X,.6*D2*s1)@rot(Y,.5*D2*c1)); c.save('idle')
def walk():
    c=Clip(2.4,True); u=c.u; st=.62; am=.21; a=2*np.pi*u
    def step(ph,lift): v=(u+ph)%1; sw=np.clip((v-st)/(1-st),0,1); e=sw*sw*(3-2*sw); y=np.where(v<st,-am+2*am*v/st,am-2*am*e); return y,lift*np.sin(np.pi*sw)**1.3*(v>st),sw,v
    for sd,ph,b in(('L',0.,.30-.46),('R',.5,.30-.13)):
        y,z,sw,v=step(ph,.13); pt=np.where(v<st,-26*ss(st-.20,st,v),-26*(1-ss(0,.45,sw))+14*np.sin(np.pi*np.clip(sw*1.2-.2,0,1))); c.foot[sd]=(np.stack([0*y,y+b,z],1),pt)
    y,z,sw,v=step(.06,.10); c.cane=(np.stack([0*y,y*.85-.03,z],1),rot(X,(9*np.where(v<st,.5-v/st,sw-.5)*1.4)*D2)); c.m('hips',-.045*np.sin(a+.4),.0,-.045+.030*np.cos(2*a+.7)); c.r('hips',-2,3.5*np.sin(a+.4),5*np.cos(a)); c.r('spine',2*np.sin(2*a),-2*np.sin(a+.4)); c.r('chest',2.5*np.sin(2*a+.6),-2.5*np.sin(a+.2),-6*np.cos(a)); c.r('neck',4*np.sin(2*a+1.0)); c.r('head',5*np.sin(2*a+1.6),4*np.sin(a+1),3*np.cos(a)); c.r('jaw',3); c.save('walk')
def attack():
    c=Clip(3.2); t=c.t; w=key(t,(0,0),(.95,1),(1.12,1),(1.34,-1,1.2),(1.9,-1),(3.0,0)); up=np.clip(w,0,1); dn=np.clip(-w,0,1); sh_=dn*np.exp(-np.clip(t-1.34,0,9)*5)*np.sin(np.clip(t-1.34,0,9)*38)
    c.m('hips',0,.10*up-.20*dn,.03*up-.20*dn+.012*sh_); c.r('hips',-10*up+12*dn); c.r('spine',-13*up+8*dn); c.r('spine2',-13*up+9*dn); c.r('chest',-12*up+10*dn+2*sh_,0,8*up-6*dn); c.r('neck',-22*up-8*dn+3*sh_); c.r('head',-20*up-14*dn+4*sh_,6*up); c.r('jaw',3+16*up+22*dn)
    f=np.stack([0*t,.10*up-.34*dn,.52*up**1.2-.0*dn],1); c.cane=(f,rot(X,(-34*up+16*dn)*D2)); L=key(t,(0,0),(1.05,0),(1.32,1),(2.2,1),(2.8,0)); lz=np.sin(np.pi*np.clip((t-1.05)/.27,0,1))+np.sin(np.pi*np.clip((t-2.2)/.6,0,1)); c.foot['R']=(np.stack([0*t,-.24*L,.10*lz],1),-6*lz); c.foot['L']=(np.zeros((c.F,3)),-24*dn-6*up); c.save('attack')
def hit():
    c=Clip(1.5); t=c.t; w=key(t,(0,0),(.10,1,-1),(.30,.85),(1.3,0)); q=np.exp(-np.clip(t-.1,0,9)*4)*np.sin(np.clip(t-.1,0,9)*24)*(t>.1)
    c.m('hips',.02*w,.13*w,-.07*w); c.r('hips',-9*w,3*w,6*w); c.r('spine',-7*w); c.r('spine2',-8*w,0,5*w); c.r('chest',-10*w+3*q,4*w,10*w); c.r('neck',-16*w+5*q); c.r('head',-26*w+8*q,-14*w,16*w); c.r('jaw',3+22*w); c.cane=(np.stack([0*t,.06*w,.03*w],1),rot(X,-9*w*D2)@rot(Y,5*w*D2)); L=key(t,(0,0),(.18,1),(.9,1),(1.3,0)); lz=np.sin(np.pi*np.clip(t/.18,0,1))+np.sin(np.pi*np.clip((t-.9)/.4,0,1)); c.foot['L']=(np.stack([0*t,.16*L,.06*lz],1),-10*lz); c.save('hit')
def rise():
    c=Clip(5.2); t=c.t; w=key(t,(0,0),(1.9,1),(3.5,1),(5.0,0)); tr=np.sin(t*31)*ss(1.6,2.0,t)*ss(3.7,3.3,t); c.m('hips',0,-.03*w,.05*w); c.r('hips',-9*w); c.r('spine',-13*w); c.r('spine2',-14*w); c.r('chest',-15*w+.6*tr,0,4*w); c.r('neck',-30*w+.8*tr); c.r('head',-42*w+1.2*tr,9*np.sin(t*1.7)*w,-6*w); c.r('jaw',2+30*key(t,(0,0),(1.7,0),(2.3,1),(3.4,1),(4.1,0))+1.5*tr); c.cane=(np.stack([0*t,.03*w,0*t],1),rot(X,-5*w*D2)); c.save('rise')
def death():
    c=Clip(4.4); t=c.t; k1=key(t,(0,0),(.35,-.12),(1.25,1,1.),(4.4,1)); k=np.clip(k1,0,1); b=np.clip(-k1/.12,0,1)*(t<.6); f=key(t,(0,0),(1.5,0),(2.5,1,1.1),(4.4,1)); q=np.exp(-np.clip(t-2.5,0,9)*4)*np.sin(np.clip(t-2.5,0,9)*20)*(t>2.5)
    c.m('hips',.0,.10*k+.03*f,-.80*k-.13*f+.012*q); c.r('hips',-4*b-10*k+26*f,0,4*k); c.r('spine',-4*b-6*k+13*f); c.r('spine2',-5*b-4*k+12*f); c.r('chest',-6*b+10*f+2*q,0,-6*k); c.r('neck',-10*b-8*k+8*f); c.r('head',-14*b+6*k-24*f,8*f,-10*k); c.r('jaw',4+20*b+16*k-6*f)
    c.foot['L']=(np.stack([.03*k,.06*k,0*t],1),-52*k); c.foot['R']=(np.stack([-.03*k,.30*k,.09*np.sin(np.pi*np.clip((t-.5)/.7,0,1))],1),-52*k); c.cane=(np.stack([0*t,-.05*k-.10*f,.0*t],1),rot(X,(6*k+20*f)*D2)@rot(Y,8*f*D2)); c.save('death')
globals()[sys.argv[1]]()
