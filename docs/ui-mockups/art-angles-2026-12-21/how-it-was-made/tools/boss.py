"""The Sum: every piece you ever lost, holding on to each other"""
import sys,random; sys.path.insert(0,'tools')
import numpy as np
from battle import *
r=np.random.default_rng(11); rd=random.Random(5)
H6=['wanderer','smith','reader','ashwidow','venom','curse']
WHT=[white(h) for h in H6]+[white(h+'-strike') for h in H6]+[h+'-hollow' for h in H6]
OTH=[white(n) for n in ('choir','thimble','moth','coatfive','bear','door','fiddler','skep','scale','tusk','warden','pipjaw')]
COL=[h+'-chip' for h in H6]
def unit(v): return v/(np.linalg.norm(v)+1e-9)
def frame(p,nrm,up,h,flip):
    """front (-y) looks along nrm, up follows the limb"""
    n=unit(np.array([nrm[0]*.75,min(nrm[1],-.35),nrm[2]*.55])); u=np.array(up)-n*np.dot(up,n); u=unit(u if np.linalg.norm(u)>.05 else np.array([0,0,1.])); y=-n; x=np.cross(y,u); m=np.eye(4); m[:3,0]=x*h*(-1 if flip else 1); m[:3,1]=y*h; m[:3,2]=u*h; m[:3,3]=np.array(p)-m[:3,2]*.5; return m.tolist()
def ell(c,rad,n,up,h,skip=None,g=.4):
    out=[]; k=0
    while len(out)<n and k<n*50:
        k+=1; d=unit(r.normal(size=3))
        if d[1]>.2 or d[2]<-.8 or (skip and skip(d)): continue
        p=np.array(c)+d*np.array(rad); nr=unit(d/np.array(rad))
        if any(np.linalg.norm(p-q[0])<h*g for q in out): continue
        out.append((p,nr,up(d) if callable(up) else up,h*r.uniform(.85,1.2)))
    return out
def limb(a,b,ra,rb,n,h,g=.4):
    a,b=np.array(a,float),np.array(b,float); ax=unit(b-a); e1=unit(np.cross(ax,[0,1,.2])); e2=np.cross(ax,e1); out=[]; k=0
    while len(out)<n and k<n*50:
        k+=1; t=r.uniform(-.05,1.05); w=r.uniform(0,2*np.pi); d=e1*np.cos(w)+e2*np.sin(w)
        if d[1]>.3: continue
        p=a+(b-a)*t+d*(ra+(rb-ra)*t)
        if any(np.linalg.norm(p-q[0])<h*g for q in out): continue
        out.append((p,d,-ax+r.normal(size=3)*.28,h*r.uniform(.85,1.15)))
    return out
def boss(cx=0,cy=1.6,S=1.,anim=None):
    P=[]; core=[]; jit=.26
    def add(g,q): P.extend((g,)+t for t in q)
    add('body',ell((0,1.7,2.3),(2.0,1.3,2.0),190,lambda d: np.array([-d[0]*.5,0,1.])+r.normal(size=3)*jit,.72))
    add('body',ell((0,1.2,4.0),(2.75,1.25,1.25),240,lambda d: np.array([-d[0]*1.1,0,.75])+r.normal(size=3)*jit,.72))
    mouth=lambda d: abs(d[0])<.42 and -.72<d[2]<.02 and d[1]<-.35
    add('head',ell((0,-.75,3.45),(.95,.9,1.15),95,lambda d: np.array([-d[0]*.8,0,1.])+r.normal(size=3)*.2,.5,mouth))
    core+=[[[0,1.8,2.2],[1.75,1.05,1.85],'body'],[[0,1.3,3.95],[2.5,1.02,1.05],'body'],[[0,-.62,3.45],[.78,.72,.98],'head']]; piv={'body':(0,1.7,2.),'head':(0,.3,3.9)}
    for s,g in ((-1,'armL'),(1,'armR')):
        sh=(s*2.65,.6,4.0); el=(s*3.75,-.35,2.2); ha=(s*3.1,-1.7,.5); piv[g]=sh
        add(g,ell(sh,(.95,.9,.95),40,lambda d: np.array([-d[0],0,.8])+r.normal(size=3)*jit,.66)); add(g,limb(sh,el,.82,.62,95,.66)); add(g,limb(el,ha,.6,.44,85,.6))
        for i in range(4):
            b=(ha[0]+(i-1.5)*.3,ha[1]-.05,.42); e=(ha[0]+(i-1.5)*.5,ha[1]-1.0,.1); add(g,limb(b,e,.17,.1,9,.42,.3))
        core.append([list(sh),[.72,.68,.72],g])
        for a,b,q in ((sh,el,.6),(el,ha,.42)):
            for t in np.linspace(0,1,8): core.append([[a[j]+(b[j]-a[j])*t for j in range(3)],[q]*3,g])
        add('body',limb((s*1.2,.9,1.6),(s*1.9,-.4,.25),.7,.5,55,.62)); core+=[[[s*1.4,.7,1.1],[.55,.55,.7],'body'],[[s*1.75,0,.5],[.4,.4,.5],'body']]
    it=[]; o=np.array([cx,cy,0])
    for g,p,n,u,h in P:
        k=r.random(); nm=rd.choice(COL) if k<.075 else rd.choice(OTH) if k<.14 else rd.choice(WHT); it.append(dict(n=nm,g=g,m=frame(np.array(p)*S+o,n,u,h*S,r.random()<.5)))
    core=[[(np.array(c[0])*S+o).tolist(),[v*S for v in c[1]],c[2]] for c in core]; print(len(it),'pieces')
    return dict(items=it,core=core,mesh_n=110,emit=.1,groups={g:dict(pivot=(np.array(v)*S+o).tolist(),anim=(anim or {}).get(g,[])) for g,v in piv.items()})
HS=(('wanderer-back',5.1,8.3),('smith-back',6.6,8.6),('ashwidow-back',8.2,8.2))
def cfgb(cam,heroes=HS,anim=None,S=1.35,cy=3.3,hh=1.05,hl=(),**x):
    C,R=13,10; return {**W,**HC,'broken':.4,'seed':9,'cols':C,'rows':R,'res':[1920,1080],'engine':'EEVEE','samples':64,'glow':1.1,'figures':[f(n,x_,y_,hh,**(k[0] if k else {})) for n,x_,y_,*k in heroes],'swarm':boss(0,cy,S,anim),'hl':list(hl),'camera':[[1,*cam],[90,*cam]] if not isinstance(cam[0],list) else cam,'video':False,'frame_no':30,'key':5200,'fill':230,'rimlight':420,'rim_col':(.45,.6,.85),**x}
def film():
    z0=-11; up=lambda f0,f1,sway: [[1,[0,1.5,z0],[0,0,0]],[f0,[0,1.5,z0],[0,0,0]],[f1,[0,0,.25],[-4,sway,0]],[f1+14,[0,0,0],[0,0,0]],[250,[0,.1,-.1],[1,sway*.3,0]],[336,[0,-.15,0],[-2,0,0]]]
    # hands first: up out of the dark, over the edge, down on the stone
    arm=lambda f0,s: [[1,[0,0,z0],[-60,0,0]],[f0-26,[0,0,-7],[-70,0,s*6]],[f0-8,[0,-.2,1.6],[-34,0,s*4]],[f0,[0,-.25,-.02],[0,0,0]],[f0+5,[0,-.25,.06],[-1,0,0]],[f0+10,[0,-.25,0],[0,0,0]],[250,[0,-.2,0],[0,0,0]],[336,[0,-.35,0],[2,0,0]]]
    an=dict(armL=arm(62,-1),armR=arm(98,1),body=up(92,168,3),head=[[1,[0,1.5,z0],[20,0,0]],[104,[0,1.5,z0],[20,0,0]],[180,[0,.1,.1],[26,0,0]],[214,[0,-.1,.25],[-14,0,0]],[232,[0,-.1,.2],[-10,0,3]],[336,[0,-.55,-.15],[-4,0,-3]]])
    back=lambda f0,d,k: [[1,[0,0,0],[0,0,0]],[f0,[0,0,0],[0,0,0]],[f0+4,[0,.06,.12],[6,0,0]],[f0+9,[0,.1,0],[0,0,0]],[206+k*5,[0,.1,0],[0,0,0]],[212+k*5,[d,.5,.2],[8,0,0]],[220+k*5,[d,.7,0],[0,0,0]],[336,[d,.7,0],[0,0,0]]]
    hs=[(n,x,y,dict(anim=back(62,dx,k))) for k,((n,x,y),dx) in enumerate(zip(HS,(-.15,0,.15)))]
    cam=[[1,-5,8,12,[0,-2.6,1.0]],[60,-4,8,14.5,[0,-2.0,1.35]],[64,-3.6,7.4,14.2,[.06,-2.0,1.2]],[70,-4,8,14.5,[0,-2.0,1.35]],[97,-3,8.5,18.5,[0,-1.4,1.9]],[100,-2.6,7.9,18.3,[-.06,-1.4,1.75]],[106,-3,8.5,18.5,[0,-1.4,1.9]],[180,1,9.5,28.5,[0,-.2,2.95]],[250,3,10,30,[0,-.2,3.0]],[336,6,11,25.5,[0,-.6,2.75]]]
    s=1.35; hand=lambda sg: [sg*3.1*s,3.3-2.5*s]
    fl=[dict(pos=[hand(-1)[0]+6.5,5-hand(-1)[1]],f=62,dir=[.1,-.5],h=.4,n=60),dict(pos=[hand(1)[0]+6.5,5-hand(1)[1]],f=98,dir=[-.1,-.5],h=.4,n=60)]
    return cfgb(cam,hs,an,res=[1280,720],samples=32,video=True,flakes=fl)
LEN_=336
if __name__=='__main__':
    a=sys.argv[1] if len(sys.argv)>1 else 'still'
    if a=='still':
        blue=[[x,y] for x in range(13) for y in range(10) if 0<abs(x-6)+abs(y-8)<=2 and y<10 and (x,y) not in {(5,8),(8,8)}]; red=[[x,y] for x in (2,3,9,10) for y in (6,7)]
        render('boss_sum',**cfgb([-5,13,31,[0,-.2,2.95]])); render('boss_sum_grid',**cfgb([-12,27,33,[0,-.2,2.35]],hl=[dict(tiles=blue,color='blue',**{'from':2,'to':90}),dict(tiles=red,color='red',**{'from':2,'to':90})]))
    elif a.startswith('s'): fr=int(a[1:]); render(f'bossf_{fr}',**{**film(),'video':False,'frame_no':fr})
    else:
        k=int(a); cuts=[1+LEN_*i//k for i in range(k+1)]; F_=film(); list(T(k).map(lambda i: render(f'bossv_{i}',**{**F_,'range':[cuts[i],cuts[i+1]-1]}),range(k)))
