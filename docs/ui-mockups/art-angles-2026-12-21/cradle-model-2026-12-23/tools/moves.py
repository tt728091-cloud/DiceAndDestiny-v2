from rigk import *
r=Rig(); H=lambda x,y,z:J(x,y,z=z); S_=np.sin; TAU=2*np.pi; Z=np.zeros(3); V=lambda *q:np.array(q,float)
bx=v[(v[:,1]>1.0)&(v[:,1]<1.5)]; zc=float((np.quantile(bx[:,2],.03)+np.quantile(bx[:,2],.97))/2); print('middle of the box, depth',round(zc,2))
r.bone('root',None,[0,0,0],hold=False); r.bone('box','root',H(1000,1000,zc),H(1000,500,zc),rad=3.5)
BOX=[(170,290),(290,270),(480,440),(960,640),(1500,480),(1720,250),(1800,140),(1920,170),(1920,240),(1600,840),(1480,1000),(1150,1240),(1000,1230),(560,1050)]
CL=[(330,370),(420,330),(560,410),(800,390),(1000,350),(1200,280),(1350,300),(1560,190),(1700,240),(1760,260),(1620,380),(1420,490),(1180,580),(960,670),(780,600),(560,480)]
r.bone('cloth','box',H(1000,620,zc),H(1010,430,zc),rad=1.6,zone=CL); r.bone('knob','cloth',H(1500,500,zc-.1),J(1570,260,40),rad=1.6,zone=[(1380,340),(1480,230),(1600,180),(1720,240),(1700,330),(1560,430),(1420,480)])
LG={}
def leg(n,cx,hip,kn,an,toe,z0,z1,z2,z3,dc=14,zh=None):
    """a stub in the box, then two long bones and a claw; every bone keeps to its own drawn strip"""
    h,k,a,t=(J(*hip,dc) if zh is None else J(*hip,z=zh)),J(*kn,dc),J(*an,10),J(*toe,3); 
    if cx is not None: r.bone(n+'c','box',J(*cx,15),h,hold=False)
    r.bone(n+'f',n+'c' if cx is not None else 'box',h,k,hold=False); r.bone(n+'t',n+'f',k,a,hold=False); r.bone(n+'e',n+'t',a,t,hold=False); LG[n]=(h,k,a,t)
leg('A',(695,975),(570,945),(400,1190),(215,1680),(85,1785),[(710,900),(730,1010),(640,1020),(590,900),(640,880)],[(640,880),(600,1020),(440,1240),(360,1230),(360,1150),(540,920)],[(440,1150),(440,1250),(250,1690),(195,1680),(345,1180)],[(240,1660),(240,1740),(140,1810),(60,1810),(60,1770),(190,1660)])
leg('B',(1100,1085),(1205,975),(1370,1220),(1520,1735),(1600,1878),[(1060,1080),(1180,930),(1240,960),(1230,1020),(1130,1130),(1070,1130)],[(1180,930),(1260,960),(1410,1200),(1410,1260),(1330,1260),(1210,1060),(1170,980)],[(1330,1200),(1410,1190),(1545,1730),(1500,1750),(1330,1260)],[(1500,1720),(1550,1720),(1620,1890),(1580,1890),(1490,1790)])
leg('C',(1320,960),(1475,860),(1665,1160),(1815,1605),(1962,1710),[(1290,960),(1440,850),(1500,850),(1480,920),(1330,1010),(1290,1000)],[(1440,840),(1510,840),(1700,1120),(1690,1210),(1620,1190),(1450,920)],[(1630,1110),(1700,1120),(1835,1600),(1800,1620),(1630,1220)],[(1795,1590),(1840,1590),(1980,1720),(1900,1720),(1800,1680)])
leg('E',None,(850,1000),(812,1330),(765,1530),(638,1630),None,[(800,1130),(885,1140),(870,1340),(780,1340)],[(780,1320),(860,1320),(785,1550),(740,1530)],[(735,1520),(790,1530),(780,1600),(700,1620),(625,1645),(640,1610)],zh=-.14)
leg('F',None,(1245,1000),(1385,1390),(1490,1520),(1540,1590),None,[(1220,1140),(1300,1130),(1360,1240),(1395,1330),(1380,1410),(1330,1340)],[(1370,1330),(1400,1330),(1500,1510),(1480,1540),(1380,1420)],[(1470,1500),(1510,1500),(1560,1600),(1510,1600)],zh=-.10)
leg('D',None,(455,870),(372,930),(295,1010),(245,1100),None,[(400,850),(470,830),(480,900),(400,950),(340,960)],[(340,920),(410,930),(330,1010),(280,1030),(280,990)],[(260,980),(340,980),(365,1040),(320,1110),(280,1110),(230,1115),(230,1080)])
leg('G',None,(1600,850),(1680,860),(1775,965),(1820,1040),None,[(1580,810),(1680,830),(1690,890),(1580,890)],[(1660,830),(1790,940),(1770,990),(1660,890)],[(1710,930),(1770,930),(1835,950),(1835,1060),(1790,1010),(1730,1060),(1700,1040)])
ro=lambda n,p,P,nn=5,k=90,d=3,**q: r.rope(n,p,[J(x,y,d) for x,y in P],n=nn,k=k,sway=.012,loose=.6,**q)
ro('s1','box',[(1430,490),(1430,570),(1445,665)],rad=.9,zone=[(1400,490),(1455,470),(1465,680),(1400,650)],nn=4); r.rope('s2','box',[J(1788,470,z=.15),J(1790,640,z=.10),J(1790,820,z=.05),J(1795,1020,z=.0)],n=6,k=90,sway=.012,loose=.6,hold=False); ro('s3','box',[(290,370),(255,430),(250,520)],nn=4,rad=.8,zone=[(240,370),(340,350),(290,430),(270,530),(235,530)])
def stiff(W,s):
    """wood does not bend: every point of the box belongs to the box alone; loose bits follow what they lie on"""
    from scipy.spatial import cKDTree; q=np.load('work/wood.npz'); b=np.where(vk==0)[0]; dw=cKDTree(q['wood']).query(v[b],workers=8)[0]; dc=cKDTree(q['cloth']).query(v[b],workers=8)[0]; w=b[(dw<.02)&(dw<dc+.006)]; W[w]=0; W[w,s.ix['box']]=1; sh=set(getattr(cfg,'CARRY',{})); t=cKDTree(v[b]); print('stiff',len(w),'of',len(b))
    for k_,n in enumerate(PN):
        if k_ and n not in sh: i=np.where((vp==k_)&(vk>0))[0]; W[i]=W[b[t.query(v[i])[1]]] if len(i) else W[i]
r.done(); W=r.weights(shells=dict(getattr(cfg,'CARRY',{})),fix=[stiff])
out={n:(lambda d:d/np.linalg.norm(d))((LG[n][0]-H(1000,1000,zc))*np.array([1,0,1])) for n in LG}
def leg_to(p,n,to,ra=None,k=.75):
    h,kk,a,t=LG[n]; p.reach(n+'f',n+'t',n+'e',a+to,UP*k+out[n],1.); p.world(n+'e',Z if ra is None else ra)
WALKERS='ABCEF'; PH=dict(A=0.,F=.08,B=.5,E=.55,C=.25)
Tw=2.0; ST=.40; du=.66
def step(ph,t):
    x=(t/Tw+ph)%1.
    if x<du: return FW*ST*(.5-x/du),0.
    a=(x-du)/(1-du); e=a*a*(3-2*a); return FW*ST*(-.5+e)+UP*.17*S_(np.pi*a),S_(np.pi*a)
def hands(p,t,w,a=1.):
    for n,q in(('D',0.),('G',1.4)): p.turn(n+'f',ax(4*S_(w*t+q)*a,0,5*S_(w*t+q+.5)*a)); p.turn(n+'t',ax(0,0,7*S_(w*2*t+q)*a)); p.turn(n+'e',ax(0,0,12*S_(w*2*t+q-.6)*a))
def idle(t,p):
    # it rocks itself, and what lies in it breathes
    w=TAU/6; b=S_(w*2*t); p.move('box',UP*(.010*b)+RI*.03*S_(w*t)); p.turn('box',ax(1.*S_(w*2*t+.6),0,4.2*S_(w*t))); br=.5+.5*S_(w*2*t); p.s['cloth']=np.array([1.,1+.07*br,1.]); p.turn('knob',ax(2*S_(w*t),5*S_(w*t+1.),3*b)); p.move('knob',UP*.02*br); [leg_to(p,n,Z) for n in WALKERS]; hands(p,t,w)
def walk(t,p):
    w=TAU/Tw; p.move('box',UP*(-.02+.018*S_(2*w*t+.6))+RI*.035*S_(w*t+2.4)); p.turn('box',ax(1.8*S_(2*w*t),2.5*S_(w*t),3.6*S_(w*t+2.2))); p.turn('cloth',ax(1.5*S_(2*w*t-1.),0,-3*S_(w*t+1.4))); p.turn('knob',ax(3*S_(2*w*t-1.4),4*S_(w*t),0)); hands(p,t,w,1.4)
    for n in WALKERS: to,l=step(PH[n],t); leg_to(p,n,to,ax(-16*l,0,0))
def attack(t,p):
    # it creeps up on its back legs, the bundle swells, and it comes down with both front claws at once
    c=lambda *k:cur(t,*k); p.move('box',c((0,Z),(.25,-UP*.06),(.95,UP*.16-FW*.16),(1.18,-UP*.20+FW*.22),(1.32,-UP*.15+FW*.21),(1.7,-UP*.16+FW*.20),(3.0,Z))); p.turn('box',c((0,Z),(.25,ax(3,0,0)),(.95,ax(-25,4,3)),(1.05,ax(-23,3,2)),(1.18,ax(21,-2,-2)),(1.32,ax(16,-1,-1)),(1.7,ax(17,-1,-1)),(3.0,Z)))
    e=float(c((0,0.),(.9,1.),(1.2,-.35),(1.5,.4),(3.,0.))); p.s['cloth']=np.array([1+.04*e,1+.30*max(e,-.3),1+.04*e]); p.turn('knob',c((0,Z),(.9,ax(-12,10,4)),(1.2,ax(26,-4,0)),(1.7,ax(14,-8,-4)),(3.,Z))); p.move('knob',c((0,Z),(.9,UP*.10),(1.2,FW*.08),(3.,Z)))
    leg_to(p,'A',c((0,Z),(.35,Z),(.9,UP*.78+FW*.30-RI*.05),(1.05,UP*.84+FW*.42),(1.18,FW*.46+RI*.12+UP*.01),(2.0,FW*.46+RI*.12),(2.3,FW*.25+UP*.12+RI*.06),(2.65,Z)),c((0,Z),(.95,ax(-40,0,0)),(1.18,ax(20,0,0)),(2.,ax(14,0,0)),(2.65,Z)))
    leg_to(p,'B',c((0,Z),(.30,Z),(.85,UP*.86+FW*.28),(1.05,UP*.92+FW*.40),(1.16,FW*.42-RI*.14+UP*.01),(2.15,FW*.42-RI*.14),(2.45,FW*.22+UP*.12-RI*.07),(2.8,Z)),c((0,Z),(.95,ax(-40,0,0)),(1.16,ax(20,0,0)),(2.1,ax(14,0,0)),(2.8,Z))); [leg_to(p,n,Z) for n in 'CEF']
    for n,s in(('D',-1),('G',1)): p.turn(n+'f',c((0,Z),(.95,ax(-20,0,-34*s)),(1.18,ax(24,0,16*s)),(3.,Z))); p.turn(n+'e',c((0,Z),(.95,ax(0,0,-30*s)),(1.18,ax(0,0,34*s)),(3.,Z)))
def hurt(t,p):
    c=lambda *k:cur(t,*k); p.move('box',c((0,Z),(.12,-FW*.15+UP*.03),(.36,-FW*.12-UP*.12),(.8,-UP*.03),(1.6,Z))); p.turn('box',c((0,Z),(.12,ax(-15,8,7)),(.36,ax(8,3,-7)),(.65,ax(-3,0,5)),(.95,ax(1,0,-3)),(1.25,ax(0,0,1.5)),(1.6,Z))); p.turn('cloth',c((0,Z),(.16,ax(12,0,0)),(.42,ax(-7,0,5)),(.8,ax(3,0,-3)),(1.6,Z))); p.turn('knob',c((0,Z),(.15,ax(-22,20,10)),(.45,ax(12,-10,0)),(1.6,Z))); q=float(c((0,0.),(.14,1.),(.5,-.2),(1.6,0.))); p.s['cloth']=np.array([1.,1-.16*q,1.])
    leg_to(p,'A',c((0,Z),(.04,Z),(.18,-FW*.10+UP*.16),(.36,-FW*.12),(.9,-FW*.12),(1.1,-FW*.06+UP*.06),(1.3,Z))); leg_to(p,'B',c((0,Z),(.08,Z),(.24,-FW*.10+UP*.14),(.42,-FW*.12),(1.05,-FW*.12),(1.25,-FW*.06+UP*.06),(1.45,Z))); [leg_to(p,n,Z) for n in 'CEF']
    for n,s in(('D',-1),('G',1)): p.turn(n+'f',c((0,Z),(.14,ax(0,0,-30*s)),(.5,ax(0,0,10*s)),(1.6,Z))); p.turn(n+'e',c((0,Z),(.16,ax(0,0,-36*s)),(.55,ax(0,0,12*s)),(1.6,Z)))
def death(t,p):
    # the legs give way one after the other; the box drops, and rocks, and rocks less, and is still
    c=lambda *k:cur(t,*k); rk=max(t-2.0,0.); ro_=11*np.exp(-rk*1.05)*np.cos(rk*TAU/1.15)*(t>2.0); jt=(.1<t<.9)*ax(S_(t*43),0,S_(t*51))*1.2
    p.move('box',c((0,Z),(.2,-FW*.08+UP*.04),(.8,-UP*.08+RI*.05),(1.3,-UP*.38-RI*.04),(2.0,-UP*DR),(5.6,-UP*DR))+UP*abs(np.radians(ro_))*.42); p.turn('box',c((0,Z),(.2,ax(-10,5,4)),(.8,ax(4,0,-10)),(1.3,ax(10,-4,12)),(2.0,ax(TL,-6,11)),(2.001,ax(TL,-6,0)),(5.6,ax(TL,-6,0)))+jt+ax(0,0,ro_))
    sk=float(c((0,0.),(.9,0.),(3.4,1.),(5.6,1.))); p.s['cloth']=np.array([1.,1-.34*sk,1.]); p.turn('knob',c((0,Z),(.2,ax(-18,16,0)),(1.,ax(8,-10,0)),(2.05,ax(22,0,0)),(3.4,ax(30,-6,-8)),(5.6,ax(30,-6,-8)))); p.move('knob',-UP*.10*sk)
    for n,a_ in dict(A=.75,B=1.05,C=.9,E=1.2,F=1.25).items(): q=float(c((0,0.),(a_,0.),(a_+.95,1.),(5.6,1.))); o=out[n]; leg_to(p,n,o*.34*q+UP*.02*q,np.degrees(np.cross(UP,o))*0+ax(0,0,0),k=.75+.0*q)
    for n,s in(('D',-1),('G',1)): p.turn(n+'f',c((0,Z),(.2,ax(0,0,-26*s)),(1.2,ax(0,0,14*s)),(2.4,ax(10,0,22*s)),(5.6,ax(10,0,22*s)))); p.turn(n+'e',c((0,Z),(1.4,ax(0,0,-20*s)),(2.6,ax(0,0,40*s)),(5.6,ax(0,0,40*s))))
low=float(np.quantile(v[vk==0][:,1],.002)); DR=low-.02; TL=4.; print('box bottom above the floor',round(low,2))
OUT={}; g_=lambda t:float(np.interp(t,[1.0,1.6],[0,5.])); st=lambda t:float(np.interp(t,[1.0,1.8],[1,.14])); we=lambda t:float(np.interp(t,[2.6,4.],[0,5.]))
OUT['idle']=play(r,6.,idle,loop=True); OUT['walk']=play(r,Tw,walk,loop=True,floor=.012); OUT['attack']=play(r,3.2,attack,floor=.012); OUT['hurt']=play(r,1.7,hurt,floor=.012); OUT['death']=play(r,5.6,death,grav=g_,stiff=st,wet=we,floor=.02)
fx=[dict(type='puff',move='attack',n=10,t0=1.16,t1=1.24,life=.9,ats=[LG['A'][3]+FW*.46+RI*.12,LG['B'][3]+FW*.42-RI*.14],at=LG['A'][3],bone='root',dir=[0,.35,.3],speed=.8,spread=.8,rise=-.1,size=.10,seed=3,tone=[.42,.38,.32]),dict(type='puff',move='death',n=16,t0=1.95,t1=2.1,life=1.3,at=[0,.05,.1],bone='root',dir=[0,.25,.2],speed=1.1,spread=1.1,rise=-.05,size=.15,seed=5,tone=[.42,.38,.32])]
save(r,OUT,dict(step=(ST/(du*Tw)*FW),close=[float(H(1000,600,0)[0]),float(H(1000,600,0)[1])],fx=fx))
film(r,OUT,moves=['walk','attack','hurt','death'],times=dict(walk=[0,.33,.67,1.,1.33,1.67],attack=[.35,.75,1.02,1.18,1.6,2.3],hurt=[.05,.12,.3,.6,.9,1.2],death=[.25,1.0,1.5,2.0,2.6,5.4]),cam=(-14,8)); tick('looked')
