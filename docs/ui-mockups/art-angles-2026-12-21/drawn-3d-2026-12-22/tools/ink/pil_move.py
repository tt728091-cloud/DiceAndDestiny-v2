"""Moves for the pilgrim. usage: pil_move.py name"""
from pil_rig import *; from movekit import *; LG=np.load(W+'pil_light.npz'); 
for k,s in eval(str(LG['str_'])).items(): strand(k,s['pts'],s['anchor'],s['kind'])
NM=list(B); assert NM==[str(x) for x in LG['bones']],(NM,LG['bones']); I3=np.eye(3)
from scipy.spatial.transform import Rotation as Q_
def mix(R0,R1,w): a=Q_.from_matrix(R0).as_quat(); b=Q_.from_matrix(R1).as_quat(); b=b*np.where((a*b).sum(1)<0,-1,1)[:,None]; q=a*(1-w[:,None])+b*w[:,None]; return Q_.from_quat(q/np.linalg.norm(q,axis=1)[:,None]).as_matrix()
perp=lambda v,d:nrm(v-d*(v*d).sum(1)[:,None])
KIND=dict(cloak=dict(st=.45,f=(2.3,1.2),z=.42,side=.34,g=2.4,wind=.030),skirt=dict(st=.6,f=(4.2,2.8),z=.55,side=.12,g=1.6,wind=.012),ribbon=dict(st=0.,f=(1.1,.9),z=.30,side=0,g=2.2,wind=.10),beads=dict(st=0.,f=(1.2,1.0),z=.16,side=0,g=5.,wind=.0))
class Clip:
    def __init__(s,T,loop=False): s.T=T; s.loop=loop; n=int(round(T*(3 if loop else 1)*HZ))+1+(0 if loop else 30); s.F=n; s.t=np.arange(n)/HZ-(2*T if loop else .5); s.u=(s.t/T)%1 if loop else s.t; s.l={}; s.o={}; s.Rw={}; s.P={}; s.foot={x:(np.zeros((n,3)),np.zeros(n),np.zeros(n)) for x in 'LR'}; z=np.zeros(n); s.C=np.zeros((n,3)); s.pitch=z; s.yaw=z; s.slide=z; s.g=z; s.sL=z+.38; s.LH=np.zeros((n,3)); s.LR=np.broadcast_to(I3,(n,3,3)); s.W=2*np.pi/ (T if loop else 2.2)
    def r(s,b,x=0,y=0,z=0): f=lambda a:np.broadcast_to(np.asarray(a,float)*D2,(s.F,)); s.l[b]=rot(Z,f(z))@rot(Y,f(y))@rot(X,f(x))@s.l.get(b,I3)
    def m(s,b,x=0,y=0,z=0): s.o[b]=s.o.get(b,0)+np.stack([np.broadcast_to(np.asarray(q,float),(s.F,)) for q in(x,y,z)],1)
    def bc(s,v): return np.broadcast_to(v,(s.F,3))
    def fk(s,b): p=B[b]['p']; I=np.broadcast_to(I3,(s.F,3,3)); Rp,Pp,hp=(s.Rw[p],s.P[p],B[p]['h']) if p else (I,np.zeros((s.F,3)),A(0,0,0)); s.P[b]=Pp+ap(Rp,s.bc(B[b]['h']-hp)+s.o.get(b,0)); s.Rw[b]=Rp@s.l.get(b,I)
    def ik(s,up,lo,end,tgt,pole,Rend):
        h=s.P[up]; r0,r1,r2=B[up]['h'],B[lo]['h'],B[end]['h']; a=np.linalg.norm(r1-r0); b=np.linalg.norm(r2-r1); d=tgt-h; ln=np.linalg.norm(d,axis=1); s.st=max(getattr(s,'st',0),0) ; s.reach=getattr(s,'reach',{}); s.reach[up]=max(s.reach.get(up,0),float((ln/(a+b)).max())); L=np.clip(ln,.05,(a+b)*.998); u=nrm(d); c=(a*a+L*L-b*b)/(2*a*L); po=nrm(pole-u*(pole*u).sum(1)[:,None]); el=h+u*(a*c)[:,None]+po*(a*np.sqrt(np.clip(1-c*c,0,1)))[:,None]; en=h+u*L[:,None]
        def fr(d1,pl): e1=nrm(d1); e3=nrm(np.cross(e1,pl)); return np.stack([e1,np.cross(e3,e1),e3],-1)
        q=nrm(r2-r0); rp=s.bc((r1-r0)-q*((r1-r0)@q)); s.Rw[up]=fr(el-h,po)@np.swapaxes(fr(s.bc(r1-r0),rp),1,2); s.Rw[lo]=fr(en-el,po)@np.swapaxes(fr(s.bc(r2-r1),rp),1,2); s.P[lo]=el; s.P[end]=en; s.Rw[end]=Rend
    def body(s):
        for b in('root',)+tuple(ks): s.fk(b)
        Rr=s.Rw['root']; d=ap(Rr,np.stack([np.sin(s.yaw*D2)*np.sin(s.pitch*D2),-np.cos(s.yaw*D2)*np.sin(s.pitch*D2),np.cos(s.pitch*D2)],1)); C=s.P['root']+ap(Rr,s.bc(HC['R'])+s.C); hR=HC['R'][2]-SPB[2]+s.slide; s.P['spear']=C-d*hR[:,None]; s.Rw['spear']=Rr@align(s.bc(Z),d)
        for sd in 'RL':
            s.fk('clav.'+sd); s.fk('arm.'+sd); m=1 if sd=='L' else -1; WL_=WL*A(m,1,1); cR=s.Rw['chest']; e0=s.P['arm.'+sd]+ap(cR,s.bc(TJ['E.'+sd]-TJ['S.'+sd])); q=nrm(TJ['W.'+sd]-TJ['S.'+sd]); e=TJ['E.'+sd]-TJ['S.'+sd]; po=ap(cR,s.bc(nrm(e-q*(e@q)))+0*C); po=nrm(po+s.o.get('pole.'+sd,0)); G=C if sd=='R' else C+d*s.sL[:,None]; w=np.ones(s.F) if sd=='R' else s.g
            y0=s.bc(HR[sd][:,1]) if sd=='R' else None
            for it in range(3):
                y=perp(e0-G,d); 
                if sd=='R': y=nrm(y*.75+perp(ap(Rr,y0),d)*.25)
                x=np.cross(y,d); F_=np.stack([x,y,d],-1); Rh=F_@HR[sd].T; tg=G+ap(F_,s.bc(WL_))
                if sd=='L':
                    fy=mix(np.broadcast_to(I3,cR.shape),cR,np.full(s.F,.6)); R0=fy@s.LR; W0=s.P['chest']+ap(cR,s.bc(TJ['W.L']-B['chest']['h'])+s.LH); Rh=mix(R0,Rh,w); tg=W0*(1-w)[:,None]+tg*w[:,None]
                s.ik('arm.'+sd,'fore.'+sd,'hand.'+sd,tg,po,Rh); e0=s.P['fore.'+sd]
        for sd in 'LR':
            s.fk('thigh.'+sd); f_='foot.'+sd; h0,k0=B['thigh.'+sd]['h'],B['shin.'+sd]['h']-B['thigh.'+sd]['h']; q0=B[f_]['h']; o,pt,yw=s.foot[sd]; m=1 if sd=='L' else -1; ball=q0+A(.025*m,-.12,-.085); Rf=rot(Z,yw*D2)@rot(X,pt*D2); ank=s.bc(ball)+o+ap(Rf,s.bc(q0-ball)); po=ap(rot(Z,yw*D2),s.bc(A(.10*m,-1,0))); s.ik('thigh.'+sd,'shin.'+sd,f_,s.P['root']+ap(Rr,ank),ap(Rr,po),Rr@Rf)
    def soft(s,kind):
        K_=KIND[kind]; F=s.F; ns=[n for n in STR if STR[n]['kind']==kind]; k=len(STR[ns[0]]['pts']); n=len(ns)*k; pts=np.concatenate([STR[m]['pts'] for m in ns]); an=STR[ns[0]]['anchor']; Tg=np.zeros((F,n,3)); w2=np.zeros(n); cd=np.zeros(n); pin=np.zeros(n,bool); rad=np.zeros(n); ca=[];cb=[];cs=[]; ey=s.Rw[an]
        if an in('spear','hand.L'): yaw=np.broadcast_to(I3,(F,3,3))
        else: f=ap(ey,s.bc(-Y)); yaw=rot(Z,np.arctan2(f[:,0],-f[:,1]))
        for j,m in enumerate(ns):
            P0=STR[m]['pts']; b0=s.P[an]+ap(ey,s.bc(P0[0]-B[an]['h']))
            for i in range(k):
                q=j*k+i; x=i/(k-1); up=ap(yaw,s.bc(P0[i]-P0[0])); st=ap(ey,s.bc(P0[i]-P0[0])); w=K_['st']*(1-x*.8); ph=s.W*s.t; wd=K_['wind']*x*np.stack([.9*np.sin(2*ph+x*2+j)+.5*np.sin(3*ph+j*2.1),.7*np.sin(2*ph+1.3+j*.7),.25*np.sin(3*ph+x*3)],1); Tg[:,q]=b0+up*(1-w)+st*w+wd; 
                if kind=='skirt' and i:   # it rides on the thighs
                    ot=ap(yaw,s.bc(unit((P0[i]-A(0,.02,0))*A(1,1,0)))); add_=np.zeros((F,3))
                    for sd in 'LR':
                        h0,k0=B['thigh.'+sd]['h'],B['thigh.'+sd]['t']; dx=abs(P0[i][0]-(h0[0]+(k0[0]-h0[0])*.5)); pr=float(ss(.21,.07,dx)); mv=s.P['thigh.'+sd]+ap(s.Rw['thigh.'+sd],s.bc(P0[i]-h0))-Tg[:,q]; o_=(mv*ot).sum(1); add_=np.maximum(np.abs(add_),0)*np.sign(add_)+mv*(pr*ss(0,.03,o_)*(1. if pr>0 else 0))[:,None]
                    Tg[:,q]+=add_
                Tg[:,q,2]=np.maximum(Tg[:,q,2],.03); om=2*np.pi*(K_['f'][0]*(1-x)+K_['f'][1]*x); w2[q]=om*om; cd[q]=2*K_['z']*om; rad[q]=.02
                if i: ca.append(q-1); cb.append(q); cs.append(1.)
                if K_['side'] and i: ca.append(q); cb.append(((j+1)%len(ns))*k+i); cs.append(K_['side'])
            pin[j*k]=True
        ca,cb,cs=np.array(ca),np.array(cb),np.array(cs); cl=np.linalg.norm(pts[ca]-pts[cb],axis=1); C=[('chest',B['chest']['h']+A(0,0,-.05),B['neck']['h']+A(0,0,-.10),.155),('hips',B['hips']['h']+A(0,0,-.03),B['spine']['h'],.165)]+[(a+sd,B[a+sd]['h'],B[a+sd]['t'],r) for sd in 'LR' for a,r in(('arm.',.075),('fore.',.055),('thigh.',.105),('shin.',.08))]
        CA=np.stack([s.P[b]+ap(s.Rw[b],s.bc(a-B[b]['h'])) for b,a,e,r in C],1); CE=np.stack([s.P[b]+ap(s.Rw[b],s.bc(e-B[b]['h'])) for b,a,e,r in C],1); CR=np.array([c[3]+(.015 if kind=='cloak' else 0) for c in C]); crw=np.zeros((n,len(C)))
        for c,(b,a,e,r) in enumerate(C): dd=e-a; t=np.clip((pts-a)@dd/(dd@dd),0,1); crw[:,c]=np.linalg.norm(pts-a-t[:,None]*dd,axis=1)*.97
        if kind=='ribbon': crw*=0
        x=sim(Tg.copy(order='C'),w2,cd,pin,ca,cb,cl,cs,CA.copy(order='C'),CE.copy(order='C'),CR,crw,rad,K_['g'],.12,12)
        for j,m in enumerate(ns):
            Q=x[:,j*k:(j+1)*k]; P0=STR[m]['pts']; Rp=yaw if an in('spear','hand.L') else s.Rw[an]
            for i,b in enumerate(STR[m]['bones']): R_=align(ap(Rp,s.bc(P0[i+1]-P0[i])),Q[:,i+1]-Q[:,i])@Rp; s.Rw[b]=R_; s.P[b]=Q[:,i]; Rp=R_
    def save(s,n):
        s.body(); [s.soft(k) for k in KIND]; R_=np.stack([s.Rw[b] for b in NM],1); P=np.stack([s.P[b] for b in NM],1); st=HZ//FPS
        if s.loop: N=int(round(s.T*HZ)); a=2*N; R1,P1=R_[a:a+N+1].copy(),P[a:a+N+1].copy(); w=np.linspace(0,1,N+1)[:,None]; P1+=(P1[0]-P1[-1])[None]*w[...,None]; R_,P=R1,P1
        else: R_,P=R_[30:],P[30:]
        np.savez_compressed(W+'pm_%s.npz'%n,R=R_[::st].astype(np.float32),P=P[::st].astype(np.float32)); print(n,len(R_[::st]),'reach',{k:round(v,2) for k,v in s.reach.items()},'%.0fs'%(time.time()-T0))
v3=lambda *a:np.stack(np.broadcast_arrays(*[np.asarray(q,float) for q in a]),1)
def idle():
    c=Clip(4.0,True); a=2*np.pi*c.u; s1,c1,s2=np.sin(a),np.cos(a),np.sin(2*a+.6); z=0*a; c.m('hips',-.014+.008*s1,.004*s2,-.014+.004*np.cos(2*a)); c.r('hips',0,.8*s1,4+1.2*c1); c.r('spine',1.5+.8*np.sin(2*a)); c.r('chest',2+1.3*np.sin(2*a+.5),0,-3+1.5*s1); c.r('neck',4+1.0*np.sin(2*a+1)); c.r('head',6+1.5*np.sin(a+.4),1.2*s1,-6+5*np.sin(a+1.1)); c.C=v3(z,z,.004*s2); c.pitch=2+.8*s1; c.yaw=30*c1; c.LH=v3(.01*s1,.012*c1,.01*s2); c.LR=rot(X,(4*s1)*D2); c.foot={'L':(v3(z+.015,z-.05,z),z,z+14),'R':(v3(z-.01,z+.03,z),z,z-20)}; c.save('idle')
def walk():
    c=Clip(1.2,True); u=c.u; st=.60; am=.17; a=2*np.pi*u; z=0*u
    def step(ph,lift): v=(u+ph)%1; sw=np.clip((v-st)/(1-st),0,1); e=sw*sw*(3-2*sw); y=np.where(v<st,-am+2*am*v/st,am-2*am*e); return y,lift*np.sin(np.pi*sw)**1.2*(v>st),sw,v
    for sd,ph in(('L',0.),('R',.5)): y,zz,sw,v=step(ph,.085); pt=np.where(v<st,-24*ss(st-.20,st,v),-24*(1-ss(0,.45,sw))+12*np.sin(np.pi*np.clip(sw*1.2-.2,0,1))); m=1 if sd=='L' else -1; c.foot[sd]=(v3(z-.055*m,y-.02,zz),pt,z+4*m)
    y,zz,sw,v=step(.02,.05); c.C=v3(z+.02,y*.55-.03,zz*.8+.02); c.pitch=6*np.sin(a+.4)+4; c.yaw=z; c.m('hips',-.016*np.sin(a+.4),0,-.030+.016*np.cos(2*a+.7)); c.r('hips',2,2.5*np.sin(a+.4),6*np.cos(a)); c.r('spine',4+1.*np.sin(2*a),-1.5*np.sin(a+.4)); c.r('chest',4+1.5*np.sin(2*a+.6),-1.5*np.sin(a+.2),-10*np.cos(a)); c.r('neck',5); c.r('head',3+1.5*np.sin(2*a+1.6),0,4*np.cos(a)); c.LH=v3(-.02+z,.11*np.cos(a)-.03,.02+.015*np.sin(a)); c.LR=rot(X,-14*np.cos(a)*D2); c.save('walk')
def stance(c,k,th=None):
    """k: 0 = standing with the spear upright, 1 = low guard with both hands; th: thrust"""
    z=0*k; th=z if th is None else th; tp=np.clip(th,0,1); bk=np.clip(-th,0,1); c.pitch=2+90*k-4*tp+3*bk; c.yaw=30*(1-k)+z+(6-3*tp)*k; c.slide=-.50*k; c.C=v3((.075+.06*tp-.02*bk)*k,(.235-.44*tp+.09*bk)*k,(-.055+.12*tp+.0*bk)*k); c.g=ss(.55,.92,k); c.sL=.44-.16*tp+.03*bk+0*k
    c.m('hips',-.01*k,(-.02-.26*tp+.05*bk)*k,(-.085-.09*tp-.015*bk)*k-.012); c.r('hips',(4+5*tp)*k,0,(-26+10*tp-6*bk)*k); c.r('spine',(6+5*tp-2*bk)*k,0,(-8+8*tp-3*bk)*k); c.r('chest',(6+7*tp-3*bk)*k,0,(-13+22*tp-5*bk)*k); c.r('neck',(2-4*tp)*k,0,14*k-12*tp*k); c.r('head',4-6*k-10*tp*k,0,(25-24*tp+10*bk)*k); return z
def feet(c,k,tp,t0=None,lz=0,rz=0): z=0*k; c.foot={'L':(v3(z+.01*k,-.05-.17*k-.27*tp,lz+z),-6*(lz>0)*z,14-10*k),'R':(v3(z-.03*k,.03+.15*k,rz+z),-26*tp,-20-32*k)}
def ready():
    c=Clip(2.4,True); a=2*np.pi*c.u; k=0*a+1; stance(c,k,.06*np.sin(a)-.04); c.m('hips',0,0,.010*np.sin(2*a)); c.r('chest',1.5*np.sin(2*a+.5)); c.r('head',0,0,3*np.sin(a+1)); c.pitch=c.pitch+1.5*np.sin(a+.6); feet(c,k,0*k); c.save('ready')
def attack():
    c=Clip(2.6); t=c.t; k=key(t,(0,0),(.55,1),(1.80,1),(2.5,0)); th=key(t,(0,0),(.45,0),(.80,-1),(.90,-1),(1.04,1,1.3),(1.42,.96),(1.85,0),(2.6,0)); sh_=np.exp(-np.clip(t-1.04,0,9)*9)*np.sin(np.clip(t-1.04,0,9)*48)*(t>1.04); stance(c,k,th); tp=np.clip(th,0,1); c.r('chest',1.5*sh_); c.pitch=c.pitch+1.6*sh_; hop=lambda a,b:np.sin(np.pi*np.clip((t-a)/(b-a),0,1)); feet(c,k,tp,None,.05*hop(.12,.5)+.045*hop(.90,1.04)+.05*hop(1.42,1.85)+.045*hop(2.0,2.45),.04*hop(.25,.6)+.04*hop(1.9,2.4)); c.save('attack')
def hit():
    c=Clip(1.2); t=c.t; w=key(t,(0,0),(.09,1,-1),(.28,.85),(1.1,0)); q=np.exp(-np.clip(t-.09,0,9)*5)*np.sin(np.clip(t-.09,0,9)*30)*(t>.09); z=0*t; c.m('hips',.02*w,.10*w,-.05*w-.012); c.r('hips',-6*w,3*w,4+10*w); c.r('spine',1.5-9*w); c.r('chest',2-13*w+3*q,4*w,-3+14*w); c.r('neck',4-12*w+4*q); c.r('head',6-18*w+6*q,-8*w,-6+18*w); c.C=v3(-.03*w,.05*w,.03*w); c.pitch=2-13*w+3*q; c.yaw=30+z; c.LH=v3(.10*w,-.10*w,.12*w); c.LR=rot(X,-30*w*D2); hop=np.sin(np.pi*np.clip(t/.2,0,1))+np.sin(np.pi*np.clip((t-.8)/.3,0,1)); c.foot={'L':(v3(z+.015,z-.05,z),-14*w,z+14),'R':(v3(z-.01,.03+.17*w,.04*hop),-8*w,z-20)}; c.save('hit')
if __name__=='__main__': globals()[sys.argv[1]]()
