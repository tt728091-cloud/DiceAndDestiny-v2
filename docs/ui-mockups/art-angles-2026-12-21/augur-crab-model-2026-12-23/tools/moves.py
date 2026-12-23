from rigk import *
_p=proj(v)[0]
FACE=np.radians(-38.); FW=np.array([np.sin(FACE),0,np.cos(FACE)]); RI=np.array([np.cos(FACE),0,-np.sin(FACE)]); ax=lambda f=0,t=0,r=0:RI*f+UP*t+FW*r   # its pearl looks to the lower left of the drawing
r=Rig(); H=lambda x,y,z:J(x,y,z=z); S_=np.sin; TAU=2*np.pi; Z=np.zeros(3); V=lambda *q:np.array(q,float); r.nodrop=1
bx=v[(_p[:,0]>900)&(_p[:,0]<1350)&(_p[:,1]>850)&(_p[:,1]<1100)&(vk==0)]; zc=float((np.quantile(bx[:,2],.03)+np.quantile(bx[:,2],.97))/2); CB=H(1080,1020,zc); print('middle of the crab',CB.round(2),'depth from',np.quantile(bx[:,2],[.03,.97]).round(2))
r.bone('root',None,[0,0,0],hold=False); r.bone('body','root',CB,H(1090,930,zc),rad=4.)
BOWL=[(560,600),(610,480),(780,370),(900,330),(1060,390),(1080,240),(1260,185),(1620,185),(1750,300),(1755,400),(1720,560),(1650,720),(1560,820),(1400,850),(1230,840),(1100,810),(900,740),(700,700),(600,700)]
bw=v[(vk==0)&(_p[:,0]>560)&(_p[:,0]<1750)&(_p[:,1]>190)&(_p[:,1]<640)]; zb_=float((np.quantile(bw[:,2],.03)+np.quantile(bw[:,2],.97))/2); BB=H(1140,860,(zc+zb_)/2); r.bone('bowl','body',BB,H(1140,500,zb_),rad=5.,zone=BOWL)
HD=[(560,860),(640,820),(840,840),(960,930),(1030,1060),(960,1140),(840,1290),(700,1260),(600,1160),(500,1010),(540,900)]
r.bone('head','body',J(830,1040,190),J(760,1040,40),rad=1.8,zone=HD); r.bone('pearl','head',J(791,1084,70),J(791,1084,8),rad=2.4,zone=[(720,1084),(745,1015),(791,995),(840,1015),(862,1084),(840,1155),(791,1175),(745,1155)])
EY=dict(e1=((560,935),(530,850),[(500,820),(560,820),(580,880),(585,940),(540,945),(505,880)]),e2=((690,960),(674,870),[(630,840),(710,840),(725,950),(690,975),(660,950)]),e3=((545,965),(480,945),[(455,920),(500,920),(560,945),(555,985),(490,1000),(455,980)]))
for n,(a,b_,z_) in EY.items(): r.bone(n,'head',J(*a,22),J(*b_,22),rad=.8,zone=z_)
LG={}
def leg(n,hip,kn,an,toe,z1,z2,z3,dc=40,hz=None):
    h,k,a,t=(J(*hip,dc) if hz is None else J(*hip,z=hz)),J(*kn,dc),J(*an,dc*.7),J(*toe,4); r.bone(n+'f','body',h,k,rad=1.2,zone=z1); r.bone(n+'t',n+'f',k,a,rad=1.3,zone=z2); r.bone(n+'e',n+'t',a,t,rad=1.3,zone=z3); LG[n]=(h,k,a,t)
leg('A',(620,1130),(320,1105),(265,1450),(500,1578),[(640,1050),(650,1200),(540,1245),(480,1235),(400,1210),(380,1090),(420,1075),(540,1040)],[(150,1490),(150,1230),(200,1090),(260,1045),(340,1035),(440,1090),(445,1400),(390,1430),(350,1400),(340,1450),(230,1470)],[(205,1400),(350,1380),(365,1500),(525,1550),(525,1590),(400,1620),(250,1550)])
leg('B',(1000,1130),(960,1300),(745,1570),(830,1853),[(880,1110),(1060,1100),(1080,1260),(1080,1420),(1040,1420),(900,1320),(860,1290)],[(870,1270),(1040,1280),(1080,1400),(1080,1700),(880,1720),(860,1660),(800,1690),(670,1560),(700,1440),(760,1360)],[(675,1520),(790,1560),(790,1680),(770,1740),(850,1860),(800,1860),(680,1740),(650,1620)])
leg('C',(1400,1190),(1650,1190),(1845,1560),(1770,1790),[(1390,1080),(1480,1130),(1620,1100),(1700,1110),(1710,1290),(1600,1290),(1420,1275),(1375,1200)],[(1600,1090),(1720,1095),(1850,1230),(1915,1500),(1918,1595),(1800,1575),(1760,1490),(1690,1450),(1640,1300)],[(1790,1530),(1918,1530),(1905,1650),(1790,1800),(1755,1800),(1795,1680)])
leg('D',(700,1200),(615,1300),(580,1420),(615,1532),[(600,1190),(720,1170),(740,1230),(640,1330),(580,1310)],[(560,1280),(660,1290),(640,1420),(545,1430),(545,1340)],[(540,1390),(630,1390),(625,1545),(605,1540)],dc=26)
leg('E',(1470,1250),(1480,1370),(1550,1500),(1571,1640),[(1400,1250),(1560,1250),(1540,1370),(1440,1400),(1420,1330)],[(1440,1340),(1540,1340),(1590,1500),(1520,1530),(1460,1440)],[(1510,1470),(1580,1480),(1580,1645),(1560,1640)],dc=26)
def back(n,h,k,a,t,poly,zr):
    """a leg nobody drew: it stands behind the body, places in the room itself"""
    h,k,a,t=[np.array(q,float) for q in (h,k,a,t)]; z_=dict(p=poly,z=zr); r.bone(n+'f','body',h,k,rad=1.1,zone=z_); r.bone(n+'t',n+'f',k,a,rad=1.2,zone=z_); r.bone(n+'e',n+'t',a,t,rad=1.2,zone=z_); LG[n]=(h,k,a,t)
back('F',(-.05,.55,-.46),(-.08,.38,-.56),(-.11,.21,-.67),(-.16,.02,-.75),[(820,1080),(1060,1080),(1060,1440),(820,1440)],(-.86,-.50))
back('G',(-.11,.60,-.78),(-.08,.47,-.96),(-.07,.22,-1.11),(.05,0.,-1.12),[(780,900),(1140,900),(1140,1380),(780,1380)],(-1.3,-.88))
back('H',(-.34,.56,-.70),(-.54,.45,-.76),(-.55,.28,-.83),(-.51,.06,-.98),[(400,880),(720,880),(720,1380),(400,1380)],(-1.1,-.60))
ro=lambda n,p,P,nn=4,k=110,d=5,**q: r.rope(n,p,[J(x,y,d) for x,y in P],n=nn,k=k,sway=.014,loose=.55,**q)
ro('ch1','bowl',[(1742,430),(1745,600),(1750,730),(1753,930)],nn=5,k=80,d=3,rad=.8,zone=[(1715,455),(1775,455),(1790,640),(1815,700),(1810,950),(1700,950),(1690,740),(1715,640)])
ro('ch2','bowl',[(1268,740),(1270,840),(1274,975),(1273,1060)],nn=5,k=80,d=3,rad=.8,zone=[(1225,775),(1320,775),(1328,1000),(1290,1078),(1250,1078),(1222,1000)])
ro('ch3','bowl',[(1668,640),(1665,850),(1662,1035)],k=90,d=3,rad=.7,zone=[(1645,660),(1690,660),(1688,1045),(1640,1045)])
ro('k1','body',[(1100,880),(1110,1050),(1110,1200)],zone=[(1010,870),(1190,900),(1180,1210),(1060,1120)]); ro('k2','body',[(1250,1090),(1240,1300),(1230,1500)],zone=[(1190,1100),(1300,1100),(1310,1550),(1205,1510)])
ro('k3','body',[(1370,1080),(1380,1400),(1386,1745)],nn=5,zone=[(1312,1080),(1440,1100),(1455,1545),(1392,1755),(1325,1620)]); ro('k4','bowl',[(1560,830),(1555,930),(1575,1035)],zone=[(1470,840),(1640,790),(1615,1065),(1500,1055)])
r.rope('k5','body',[(.36,.55,-.33),(.34,.30,-.39),(.30,0.,-.45)],n=4,k=110,sway=.014,loose=.55,zone=dict(p=[(1200,1060),(1480,1060),(1480,1580),(1200,1580)],z=(-.62,-.24)))
ro('b1','Bt',[(950,1400),(940,1600),(942,1790)],zone=[(885,1395),(1000,1405),(1000,1600),(955,1800),(890,1710)]); ro('b2','Bt',[(1035,1360),(1040,1520),(1028,1690)],zone=[(1002,1340),(1085,1340),(1085,1510),(1035,1705),(1002,1600)])
ro('a1','At',[(180,1290),(178,1380),(198,1465)],nn=3,zone=[(155,1260),(200,1260),(215,1475),(180,1485)]); ro('a2','At',[(420,1230),(420,1330),(388,1412)],nn=3,zone=[(395,1230),(445,1230),(435,1385),(382,1425)])
def stiff(W,s):
    """fired clay does not bend: the bowl, its water and its patches belong to the bowl alone"""
    b_=np.where(vk==0)[0]; q=np.zeros((Q,Q),np.uint8); cv2.fillPoly(q,[np.array(BOWL,np.int32)],1); i=b_[W[b_][:,s.ix['bowl']]>.45]; W[i]=0; W[i,s.ix['bowl']]=1; print('stiff in the bowl',len(i))
r.done(); W=r.weights(fix=[stiff]); out={n:(lambda d:d/np.linalg.norm(d))((LG[n][2]-CB)*np.array([1,0,1])) for n in LG}
def leg_to(p,n,to,ra=None,k=.6):
    h,kk,a,t=LG[n]; p.reach(n+'f',n+'t',n+'e',a+to,UP*k+out[n],1.); p.world(n+'e',Z if ra is None else ra)
def eyes(p,t,w,a=1.):
    for i,n in enumerate(EY): p.turn(n,ax(5*S_(w*t+i*2.1),0,8*S_(w*t*2+i*1.7))*a)
PH=dict(A=0.,E=.12,C=.5,D=.62,B=.32,F=.75,G=.25,H=.9)
Tw=1.8; ST=.34; du=.66; SI=(-RI*.86+FW*.51)   # crabs go sideways
def step(ph,t):
    x=(t/Tw+ph)%1.
    if x<du: return SI*ST*(.5-x/du),0.
    a=(x-du)/(1-du); e=a*a*(3-2*a); return SI*ST*(-.5+e)+UP*.13*S_(np.pi*a),S_(np.pi*a)
def idle(t,p):
    # it keeps its water level: the body shifts underneath, the bowl hardly moves; the three knobs look about one by one
    w=TAU/6; b=S_(w*2*t); p.move('body',UP*(-.012+.012*b)+RI*.022*S_(w*t)); bt=ax(1.6*S_(w*2*t+.6),1.2*S_(w*t),2.4*S_(w*t)); p.turn('body',bt); p.turn('bowl',-bt*.8); p.turn('head',ax(-1.5*b,3*S_(w*t+.8),0)); p.s['pearl']=np.ones(3)*(1+.025*b); eyes(p,t,w); [leg_to(p,n,Z) for n in LG]
def walk(t,p):
    w=TAU/Tw; bt=ax(1.6*S_(2*w*t),2.*S_(w*t),3.*S_(2*w*t+1.)); p.move('body',UP*(-.055+.016*S_(2*w*t+.6))+FW*.014*S_(w*t)); p.turn('body',bt); p.turn('bowl',-bt*.6+ax(1.2*S_(2*w*t-1.2),0,2.*S_(2*w*t-.9))); p.turn('head',ax(-1.5*S_(2*w*t),-6,0)); eyes(p,t,w,1.4)
    for n in LG: to,l=step(PH[n],t); leg_to(p,n,to,ax(0,0,0)+ax(-10*l,0,0))
def attack(t,p):
    # it reads the water first: rings run over the bowl, the pearl lights, all three knobs look down into it. Then it knows where you will stand, and both claws hook shut exactly there and drag
    c=lambda *k:cur(t,*k); p.move('body',c((0,Z),(.75,-UP*.10-FW*.08),(1.10,UP*.03-FW*.14),(1.32,-UP*.09+FW*.24),(1.5,-UP*.10+FW*.24),(2.0,-UP*.10-FW*.02),(3.4,Z))); bt=c((0,Z),(.75,ax(-5,0,0)),(1.10,ax(-15,0,0)),(1.32,ax(13,0,0)),(1.5,ax(12,0,0)),(2.0,ax(-3,0,0)),(3.4,Z)); p.turn('body',bt); p.turn('bowl',-bt*.55+c((0,Z),(1.32,ax(6,0,0)),(1.5,ax(-4,0,0)),(1.8,ax(3,0,0)),(3.4,Z))); p.turn('head',c((0,Z),(.6,ax(-9,0,0)),(1.1,ax(-6,0,0)),(1.32,ax(8,0,0)),(3.4,Z)))
    for i,n in enumerate(EY): p.turn(n,c((0,Z),(.35,ax(-26,0,0)),(1.05,ax(-24,0,0)),(1.25,ax(22,0,0)),(1.7,ax(14,0,0)),(3.4,Z)))
    p.s['pearl']=np.ones(3)*float(c((0,1.),(.9,1.12),(1.3,1.),(3.4,1.)))
    leg_to(p,'A',c((0,Z),(.55,Z),(1.05,UP*.52+FW*.22-RI*.16),(1.14,UP*.54+FW*.26-RI*.16),(1.32,UP*.08+FW*.42+RI*.20),(1.5,UP*.03+FW*.40+RI*.26),(1.95,UP*.02+FW*.10+RI*.10),(2.5,UP*.05),(3.0,Z)),c((0,Z),(.55,Z),(1.05,ax(-48,20,0)),(1.32,ax(24,-34,0)),(1.95,ax(16,-26,0)),(2.6,Z),(3.4,Z)))
    leg_to(p,'B',c((0,Z),(.62,Z),(1.10,UP*.50+FW*.14+RI*.16),(1.18,UP*.52+FW*.18+RI*.16),(1.36,UP*.06+FW*.28-RI*.14),(1.54,UP*.02+FW*.27-RI*.18),(2.0,UP*.01+FW*.04-RI*.06),(2.6,UP*.05),(3.1,Z)),c((0,Z),(.62,Z),(1.10,ax(-46,-20,0)),(1.36,ax(24,30,0)),(2.0,ax(14,22,0)),(2.7,Z),(3.4,Z))); [leg_to(p,n,Z) for n in 'CDEFGH']
def hurt(t,p):
    # the blow lands on the bowl: it rocks and slops over, the crab ducks under it and pulls its knobs in
    c=lambda *k:cur(t,*k); p.move('body',c((0,Z),(.12,-FW*.13-UP*.02),(.38,-FW*.10-UP*.16),(.9,-UP*.05),(1.7,Z))); p.turn('body',c((0,Z),(.12,ax(-10,6,6)),(.38,ax(6,2,-5)),(.8,ax(-1,0,2)),(1.7,Z))); q=np.exp(-max(t-.05,0)*2.6)*(t>.05)*min(1,(1.7-t)/.3); p.turn('bowl',ax(-11,0,9)*q*np.cos((t-.12)*13)); p.turn('head',c((0,Z),(.14,ax(-10,8,0)),(.4,ax(12,0,0)),(1.,ax(8,0,0)),(1.7,Z)))
    e=float(c((0,0.),(.10,1.),(.75,1.),(1.25,0.),(1.7,0.)))
    for i,n in enumerate(EY): p.s[n]=np.ones(3)*(1-.45*e); p.turn(n,ax(18*e,0,(14 if i else -14)*e))
    for n,d in zip('ABC',(.0,.04,.08)): leg_to(p,n,c((0,Z),(.03+d,Z),(.16+d,-FW*.09+UP*.12),(.32+d,-FW*.10),(1.0+d,-FW*.10),(1.16+d,-FW*.05+UP*.05),(1.34+d,Z)))
    [leg_to(p,n,Z) for n in 'DEFGH']
def death(t,p):
    # the pearl goes blind; the legs give, the bowl it kept level all its life tips over and runs out; the claws curl in under it
    c=lambda *k:cur(t,*k); jt=(.1<t<.9)*ax(S_(t*43),0,S_(t*51))*1.; p.move('body',c((0,Z),(.2,-FW*.07+UP*.03),(.8,-UP*.10),(1.4,-UP*.30-RI*.03),(2.0,-UP*DR+FW*.03),(2.13,-UP*(DR-.025)+FW*.03),(2.26,-UP*DR+FW*.03),(5.6,-UP*DR+FW*.03))); p.turn('body',c((0,Z),(.2,ax(-8,5,3)),(.8,ax(4,0,-6)),(1.4,ax(9,-3,7)),(2.0,ax(12,-4,2)),(5.6,ax(13,-4,2)))+jt)
    p.turn('bowl',c((0,Z),(.2,ax(-8,0,7)),(.8,ax(2,0,-9)),(1.4,ax(3,0,6)),(2.05,ax(16,0,4)),(2.5,ax(25,0,6)),(2.75,ax(21,0,5)),(3.05,ax(24,0,6)),(5.6,ax(24,0,6)))); p.turn('head',c((0,Z),(.2,ax(-14,8,0)),(1.,ax(4,0,0)),(2.1,ax(12,0,4)),(5.6,ax(14,0,5))))
    for i,n in enumerate(EY): p.turn(n,c((0,Z),(.2,ax(-20,0,10)),(1.0+.2*i,Z),(2.2+.2*i,ax(34,0,(-16,18,-20)[i])),(5.6,ax(36,0,(-16,18,-20)[i]))))
    p.s['pearl']=np.ones(3)*float(c((0,1.),(.15,1.10),(1.,1.),(2.8,.90),(5.6,.88)))
    for n,a_ in dict(C=.75,G=.85,A=.95,D=1.0,F=1.05,B=1.1,H=1.15,E=1.2).items(): q=float(c((0,0.),(a_,0.),(a_+.95,1.),(5.6,1.))); k_=float(c((0,0.),(2.2,0.),(3.6,1.),(5.6,1.))); leg_to(p,n,out[n]*(.12*q-.16*k_)+UP*(.05*k_*(n in 'ABC')),np.cross(UP,-out[n])*-22*k_*(n in 'ABC'))
low=float(np.quantile(v[W[:,r.ix['body']]>.8][:,1],.01)); DR=max(low-.03,.1); print('crab above the floor',round(low,2))
OUT={}; g_=lambda t:float(np.interp(t,[1.0,1.6],[0,5.])); st=lambda t:float(np.interp(t,[1.0,1.8],[1,.14])); we=lambda t:float(np.interp(t,[2.6,4.],[0,5.]))
OUT['idle']=play(r,6.,idle,loop=True); OUT['walk']=play(r,Tw,walk,loop=True,floor=.012); OUT['attack']=play(r,3.5,attack,floor=.012); OUT['hurt']=play(r,1.8,hurt,floor=.012); OUT['death']=play(r,5.6,death,grav=g_,stiff=st,wet=we,floor=.02)
sea=[.34,.44,.38]; wa=J(1080,625,-4); rim=[J(x,y,-3) for x,y in((760,660),(900,690),(1050,690),(1200,680),(1330,640))]; fw=lambda a,b_:(FW*a+UP*b_).tolist()
fx=[dict(type='ring',bone='bowl',at=wa,size=.34,flat=1,waves=3,tone=[.45,.70,.55],keys=dict(attack=[[0,0],[.12,1.],[1.0,1.],[1.25,0]],hurt=[[0,0],[.05,1.],[.8,.6],[1.2,0]],death=[[0,0],[.1,1.],[.9,.5],[1.3,0]]),age=dict(attack=[[0,0],[.1,.02],[1.2,1.25]],hurt=[[0,0],[.05,.02],[1.1,1.25]],death=[[0,0],[.1,.02],[1.3,1.25]])),
 dict(type='puff',move='attack',n=70,t0=1.26,t1=1.42,life=.9,ats=rim,at=wa,bone='bowl',dir=fw(.9,.55),speed=1.7,spread=.6,rise=-1.4,size=.014,seed=2,wet=1,tone=sea),dict(type='puff',move='attack',n=10,t0=1.32,t1=1.42,life=.9,ats=[LG['A'][3]+FW*.40+RI*.24,LG['B'][3]+FW*.27-RI*.16],at=LG['B'][3],bone='root',dir=[0,.25,.3],speed=.8,spread=.8,rise=-.1,size=.09,seed=3,tone=[.40,.38,.33]),
 dict(type='puff',move='hurt',n=110,t0=.04,t1=.45,life=.9,ats=rim,at=wa,bone='bowl',dir=fw(.5,.8),speed=1.5,spread=.8,rise=-1.4,size=.015,seed=5,wet=1,tone=sea),
 dict(type='puff',move='death',n=190,t0=1.85,t1=3.4,life=.95,ats=rim[:3],at=wa,bone='bowl',dir=fw(.75,.12),speed=.8,spread=.30,rise=-1.4,size=.017,seed=8,wet=1,tone=sea),dict(type='puff',move='death',n=14,t0=1.95,t1=2.1,life=1.3,at=[0,.05,.1],bone='root',dir=[0,.25,.2],speed=1.1,spread=1.1,rise=-.05,size=.14,seed=6,tone=[.40,.38,.33])]
save(r,OUT,dict(step=(ST/(du*Tw)*SI),close=[float(H(780,1000,0)[0]),float(H(780,1000,0)[1])],fx=fx,pulse=.16,glow=dict(attack=[[0,0.],[.8,1.],[1.3,1.],[1.8,.2],[3.3,0.]],hurt=[[0,0.],[.08,.7],[.3,-.3],[.9,-.2],[1.4,0.]],death=[[0,0.],[.15,.9],[.6,.1],[.95,.5],[1.6,.0],[2.4,-1.],[5.6,-1.]])))
film(r,OUT,moves=['walk','attack','hurt','death'],times=dict(walk=[0,.3,.6,.9,1.2,1.5],attack=[.5,1.0,1.18,1.33,1.6,2.1],hurt=[.05,.12,.3,.6,.9,1.2],death=[.25,1.0,1.5,2.05,2.6,5.4]),cam=(float(os.environ.get('CAMY',-14)),10)); tick('looked')
