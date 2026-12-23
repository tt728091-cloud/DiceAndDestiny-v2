from rigk import *
r=Rig(); H=lambda x,y,z:J(x,y,z=z); S_=np.sin; TAU=2*np.pi; Z=np.zeros(3); V=lambda *q:np.array(q,float)
r.bone('root',None,[0,0,0],hold=False)
r.bone('hips','root',H(790,1050,.0),H(780,900,.02),rad=1.4)
r.bone('chest','hips',H(780,900,.02),H(745,600,.10),rad=2.0)
r.bone('head','chest',H(745,590,.10),H(720,270,.20),rad=2.0,zone=[(480,640),(560,470),(570,330),(660,240),(790,240),(900,290),(970,520),(1030,640),(900,585),(850,520),(700,545),(620,560)])
r.bone('orb','chest',H(740,690,.30),H(740,650,.32),rad=1.2,zone=dict(p=[(650,690),(680,620),(740,595),(800,620),(832,690),(800,765),(740,790),(680,765)],z=(.12,9)))
AR=[(310,1090),(310,900),(480,800),(600,800),(780,700),(900,720),(900,900),(790,1010),(720,1100),(400,1110)]
r.bone('lift','chest',H(730,800,.12),H(620,900,.50),rad=1.0,zone=dict(p=AR,z=(.20,9))); r.bone('bowl','lift',H(570,985,.70),H(570,960,.90),rad=2.2,zone=dict(p=AR,z=(.45,9)))
r.rope('pour','bowl',[H(568,1075,.80),H(565,1180,.80),H(563,1290,.80),H(564,1395,.80)],n=4,k=150,sway=.008,loose=.4,rad=1.,zone=dict(p=[(500,1060),(720,1060),(720,1240),(600,1430),(530,1430)],z=(.5,9)))
r.rope('vL','chest',[J(600,620,10),J(480,740,10),J(350,870,10),J(250,1010,10),J(222,1100,5)],n=5,k=120,sway=.018,loose=.5,rad=1.8,zone=[(180,1130),(200,980),(260,650),(560,540),(640,560),(600,760),(420,900),(330,1050),(290,1210),(230,1200)])
r.rope('vR','chest',[J(900,640,10),J(1030,760,10),J(1160,840,10),J(1290,880,8)],n=5,k=120,sway=.018,loose=.5,rad=1.8,zone=[(850,580),(1000,560),(1300,640),(1380,880),(1300,1100),(1100,1100),(1000,980),(880,860)])
r.rope('vB','chest',[H(800,620,-.02),H(880,860,-.18),H(930,1040,-.34)],n=4,k=130,sway=.014,loose=.5,rad=1.8)
TT=dict(T1=[(400,1070),(250,1185),(110,1300),(120,1410),(290,1480),(385,1590),(395,1680),(460,1690)],T2=[(500,1120),(530,1320),(640,1440),(725,1560),(800,1700),(885,1755)],T3=[(590,1300),(620,1440),(650,1540),(690,1600),(670,1660),(690,1735)],T4=[(740,1150),(780,1350),(850,1480),(970,1530),(1008,1610),(950,1668)],
 T5=[(900,1120),(1000,1320),(1160,1410),(1285,1450),(1270,1560),(1185,1650),(1220,1755),(1290,1752)],T6=[(1060,1080),(1230,1220),(1370,1380),(1480,1490),(1640,1530),(1790,1610),(1838,1700),(1765,1745)],T7=[(1250,985),(1380,1095),(1520,1150),(1720,1190),(1880,1270),(1950,1400),(1950,1500),(1890,1555)],T8=[(1120,1150),(1250,1340),(1450,1430),(1580,1480),(1605,1550),(1565,1592)],T9=[(960,1200),(1010,1400),(1070,1490),(1140,1580)])
for n,p in TT.items(): r.rope(n,'hips',[J(x,y,6) for x,y in p],n=7 if len(p)>6 else 6,k=62,sway=.045,loose=.62,rad=1.5)
r.rope('b1','hips',[H(840,1000,-.25),H(850,1200,-.38),H(860,1350,-.45)],n=4,k=80,sway=.03,loose=.55,rad=1.6)
for n,p in dict(s1=[(420,1090),(440,1250),(475,1385)],s2=[(600,1130),(640,1280),(690,1405)],s3=[(960,1110),(1060,1270),(1200,1380)]).items(): r.rope(n,'hips',[J(x,y,5) for x,y in p],n=4,k=110,sway=.02,loose=.5,rad=1.2)
for n,p,b_ in(('q1',[(378,1035),(366,1200),(366,1340),(366,1490)],'chest'),('q2',[(521,1150),(518,1320),(515,1470),(515,1688)],'hips'),('q3',[(757,1195),(756,1340),(756,1460),(760,1580)],'hips'),('q4',[(840,940),(841,1100),(842,1240),(848,1368)],'lift'),('q5',[(926,1035),(925,1230),(924,1400),(923,1645)],'chest')): z=dict(q1=.30,q2=.33,q3=.36,q4=.52,q5=.52)[n]; r.rope(n,b_,[H(x,y,z) for x,y in p],n=4,k=50,sway=.012,loose=.35,hold=False)
r.done(); W=r.weights(shells=dict(c1='q1',c2='q2',c3='q3',c4='q4',c5='q5',c6='T6.2',c7='T7.2'))
def wave(T_,amp,back=0.,n=1,open_=None):
    """a slow wave runs down every tentacle; back = how far they trail; open_ = how far they fan out"""
    def fn(tt,G,sl,P,R):
        for j,(k_,s_) in enumerate(sl.items()):
            if not k_.startswith(('T','b')): continue
            m=s_.stop-s_.start; x=np.linspace(0,1,m); w=TAU*n*tt[:,None]/T_-4.2*x+j*1.7; G[:,s_]+=np.stack([amp*x**1.2*S_(w),amp*.55*x**1.2*S_(w*1+1.1),-back*x**1.3+amp*.8*x**1.2*np.cos(w)],2)
            if open_ is not None: o=np.array([open_(t) for t in tt])[:,None]; d=G[:1,s_]-G[:1,s_.start:s_.start+1]; G[:,s_]+=np.stack([d[...,0]*o*.35,x*o*.16*np.ones_like(d[...,0]),x*o*.42],2)
        return G
    return fn
def idle(t,p):
    w=TAU/6; b=S_(w*2*t); p.move('root',UP*(.030*S_(w*t)+.008*b)+RI*.015*S_(w*t+1.2)); p.turn('hips',ax(1.2*S_(w*t+.4),1.5*S_(w*t),1.*S_(w*t+1.2))); p.turn('chest',ax(1.2*b,1.*S_(w*t+.5),0)); p.turn('head',ax(2*S_(w*t-.6),3.5*S_(w*t+.2),2.5*S_(w*t+1.))); p.turn('lift',ax(-1.6*S_(w*2*t-.5),0,.8*S_(w*t))); p.turn('bowl',ax(1.2*S_(w*2*t),0,1.4*S_(w*t+.8)))
Tw=3.0
def walk(t,p):
    w=TAU/Tw; p.move('root',UP*(.02+.045*S_(w*t))+RI*.04*S_(w*t+1.)+FW*.02*S_(w*t+2)); p.turn('hips',ax(7+2.5*S_(w*t+.9),2.5*S_(w*t),2.5*S_(w*t+1.))); p.turn('chest',ax(2+1.8*S_(w*t+.4),-2*S_(w*t),-1.*S_(w*t))); p.turn('head',ax(-6-2.5*S_(w*t),2*S_(w*t+.5),-2*S_(w*t+.8))); p.turn('lift',ax(-6-2.5*S_(w*t-.4),0,1.5*S_(w*t))); p.turn('bowl',ax(-3+2*S_(w*t-.8),0,-1.5*S_(w*t+.4)))
def attack(t,p):
    # lifts the bowl until the orb burns, leans in, and throws the drowned light over whoever stands there
    c=lambda *k:cur(t,*k)
    p.move('root',c((0,Z),(.95,UP*.12-FW*.12),(1.22,UP*.02+FW*.26),(1.7,UP*.02+FW*.24),(3.4,Z))); p.turn('hips',c((0,Z),(.95,ax(-10,0,0)),(1.22,ax(16,0,0)),(1.7,ax(13,0,0)),(3.4,Z))); p.turn('chest',c((0,Z),(.95,ax(-12,0,0)),(1.22,ax(12,0,0)),(1.7,ax(10,0,0)),(3.4,Z))); p.turn('head',c((0,Z),(.95,ax(-14,0,0)),(1.25,ax(4,0,0)),(1.7,ax(-4,0,0)),(3.4,Z)))
    p.turn('lift',c((0,Z),(.95,ax(-40,0,0)),(1.12,ax(-34,0,0)),(1.28,ax(-8,0,0)),(1.7,ax(-10,0,0)),(2.6,ax(-4,0,0)),(3.4,Z))); p.turn('bowl',c((0,Z),(.95,ax(16,0,0)),(1.12,ax(10,0,0)),(1.28,ax(62,0,0)),(1.75,ax(58,0,0)),(2.6,ax(6,0,0)),(3.4,Z))); k=float(c((0,1.),(.95,1.22),(1.3,1.12),(2.6,1.),(3.4,1.))); p.s['orb']=np.ones(3)*k
def hurt(t,p):
    c=lambda *k:cur(t,*k); p.move('root',c((0,Z),(.11,-FW*.16+UP*.04),(.4,-FW*.12-UP*.03),(.95,FW*.02),(1.6,Z))); p.turn('hips',c((0,Z),(.11,ax(-10,10,6)),(.42,ax(4,5,3)),(.95,ax(3,0,0)),(1.6,Z))); p.turn('chest',c((0,Z),(.11,ax(-13,12,6)),(.42,ax(8,4,-2)),(.95,ax(2,0,0)),(1.6,Z))); p.turn('head',c((0,Z),(.13,ax(-20,16,14)),(.45,ax(12,4,-8)),(1.,ax(-4,0,2)),(1.6,Z))); p.turn('lift',c((0,Z),(.13,ax(-16,-8,-8)),(.45,ax(10,0,4)),(1.,ax(-3,0,0)),(1.6,Z))); p.turn('bowl',c((0,Z),(.15,ax(-14,0,-20)),(.45,ax(12,0,14)),(.95,ax(-4,0,-5)),(1.6,Z)))
def death(t,p):
    # the light goes out, the bowl tips and is let go, she settles like wet cloth and the helmet drops last
    c=lambda *k:cur(t,*k); jt=(.1<t<1.2)*ax(S_(t*41),S_(t*35+1),S_(t*49))*.9
    p.move('root',c((0,Z),(.25,-FW*.08+UP*.10),(1.1,UP*.03),(2.4,-UP*.56+FW*.02),(2.6,-UP*.535+FW*.02),(2.9,-UP*.565+FW*.02),(5.4,-UP*.57+FW*.02))); p.turn('hips',c((0,Z),(.25,ax(-9,-6,-5)),(1.1,ax(2,0,2)),(2.4,ax(6,4,8)),(5.4,ax(7,4,8)))+jt); p.turn('chest',c((0,Z),(.25,ax(-13,-8,-4)),(1.1,ax(8,0,2)),(2.4,ax(20,6,10)),(3.0,ax(27,7,13)),(5.4,ax(29,7,13)))+jt)
    p.turn('head',c((0,Z),(.25,ax(-20,-10,-10)),(1.1,ax(8,0,6)),(2.4,ax(8,2,6)),(3.0,ax(30,8,22)),(3.25,ax(25,7,19)),(3.6,ax(30,8,22)),(5.4,ax(30,8,22)))); p.turn('lift',c((0,Z),(.25,ax(-18,0,4)),(1.1,ax(4,0,0)),(1.9,ax(4,0,0)),(2.5,ax(-24,0,-4)),(2.9,ax(-28,0,-4)),(5.4,ax(-29,0,-4)))); p.turn('bowl',c((0,Z),(.25,ax(-10,0,10)),(1.0,ax(10,0,-6)),(1.8,ax(48,0,-12)),(2.5,ax(4,0,10)),(2.9,ax(-8,0,14)),(5.4,ax(-8,0,14)))); k=float(c((0,1.),(.25,1.15),(2.0,.92),(5.4,.88))); p.s['orb']=np.ones(3)*k
g_=lambda t:float(np.interp(t,[1.1,2.],[0,4.5])); st=lambda t:float(np.interp(t,[1.1,2.],[1,.10])); we=lambda t:float(np.interp(t,[2.4,4.],[0,5.])); OUT={}
OUT['idle']=play(r,6.,idle,loop=True,goal=wave(6.,.05,n=2)); OUT['walk']=play(r,Tw,walk,loop=True,floor=.012,goal=wave(Tw,.085,back=.16)); OUT['attack']=play(r,3.4,attack,floor=.012,goal=wave(3.,.05,open_=lambda t:float(cur(t,(0,0.),(.95,-.45),(1.25,1.),(1.8,.8),(3.2,0.))))); OUT['hurt']=play(r,1.7,hurt,floor=.012,goal=wave(3.,.04)); OUT['death']=play(r,5.4,death,grav=g_,stiff=st,wet=we,floor=.02,goal=wave(3.,.04))
bw=H(570,955,.86); orb=H(740,690,.42); tone=[.36,.55,.30]
fx=[dict(type='burst',bone='orb',at=orb,size=.62,tone_a=[.10,.34,.10],tone_b=[.70,.92,.50],keys=dict(attack=[[0,0],[.35,0],[.95,1.],[1.25,1.2],[1.5,.3],[1.7,0]],death=[[0,0],[.1,0],[.25,.7],[.6,0]])),
 dict(type='puff',move='attack',n=300,t0=1.12,t1=1.58,life=1.0,bone='bowl',at=bw,dir=[.06,.30,1.],speed=3.5,spread=.40,rise=-1.0,size=.018,seed=1,wet=1,tone=[.25,.37,.21]),
 dict(type='puff',move='attack',n=44,t0=1.12,t1=1.65,life=1.2,bone='bowl',at=bw,dir=[.06,.36,1.],speed=3.6,spread=.5,rise=-.75,size=.11,dots=1,seed=4,tone=[.32,.46,.26]),
 dict(type='puff',move='hurt',n=16,t0=.04,t1=.16,life=.9,bone='bowl',at=bw,dir=[.1,.9,.4],speed=1.4,spread=.6,rise=-1.1,size=.09,dots=1,seed=6,tone=[.32,.46,.26]),
 dict(type='puff',move='death',n=22,t0=1.45,t1=2.5,life=1.4,bone='bowl',at=bw,dir=[0,.1,.6],speed=.9,spread=.5,rise=-.9,size=.13,dots=1,seed=8,tone=[.28,.40,.23])]
save(r,OUT,dict(step=[0,0,.26],close=[float(H(740,760,0)[0]),float(H(740,760,0)[1])],fx=fx,glow=dict(attack=[[0,0],[.95,1.],[1.4,1.],[2.6,0]],hurt=[[0,0],[.08,.6],[.25,-.6],[.6,-.3],[1.4,0]],death=[[0,0],[.2,.8],[.7,-.1],[1.0,.25],[1.9,-1.],[5.4,-1.]]),pulse=.16,glow_a=[.075,.27,.075],glow_b=[.62,.86,.40],wide=False))
film(r,OUT,moves=['walk','attack','hurt','death'],times=dict(walk=[0,.5,1.,1.5,2.,2.5],attack=[.5,.95,1.15,1.35,1.7,2.4],hurt=[.05,.13,.3,.5,.9,1.3],death=[.25,1.2,1.8,2.4,3.0,5.3]),cam=(-24,6)); tick('looked')
