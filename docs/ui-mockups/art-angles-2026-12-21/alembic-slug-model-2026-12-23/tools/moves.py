from rigk import *
FACE=np.radians(-62.); FW=np.array([np.sin(FACE),0,np.cos(FACE)]); RI=np.array([np.cos(FACE),0,-np.sin(FACE)]); ax=lambda f=0,t=0,r=0:RI*f+UP*t+FW*r   # it creeps to the left of the drawing, a little towards the viewer
r=Rig(); H=lambda x,y,z:J(x,y,z=z); S_=np.sin; TAU=2*np.pi; Z=np.zeros(3); V=lambda *q:np.array(q,float)
B=lambda x,y,d:J(x,y,d)      # inside the body
P0,P1,P2,P3=B(1060,1430,200),B(860,1340,230),B(660,1270,230),B(470,1290,150); Q1,Q2,Q3,Q4=B(1290,1480,170),B(1520,1520,120),B(1730,1560,70),B(1940,1612,14)
r.bone('root',None,[0,0,0],hold=False); r.bone('mid','root',P0,P0+RI*.02,rad=2.4,hold=False)
r.bone('f1','mid',P0,P1,rad=2.4); r.bone('f2','f1',P1,P2,rad=2.4); r.bone('head','f2',P2,P3,rad=2.4)
r.chain(['t1','t2','t3','t4'],'mid',[P0,Q1,Q2,Q3,Q4],rad=2.2)
F1=[(310,380),(400,255),(520,235),(640,300),(760,490),(835,515),(835,570),(960,605),(1070,720),(1115,860),(1100,1040),(1115,1110),(1000,1115),(990,1165),(900,1165),(880,1070),(780,990),(640,1005),(560,985),(530,860),(525,720),(555,700),(525,640),(560,600),(570,450),(540,380),(430,370),(420,450),(335,450)]
F2=[(1078,1060),(1175,900),(1270,875),(1370,780),(1400,735),(1505,760),(1512,850),(1445,900),(1445,980),(1492,1080),(1492,1200),(1440,1320),(1340,1365),(1255,1335),(1130,1240),(1100,1130)]
F3=[(1468,1300),(1540,1190),(1630,1160),(1630,1080),(1745,1085),(1755,1135),(1712,1200),(1765,1290),(1755,1420),(1705,1475),(1500,1405),(1445,1390)]
FL=dict(g1=((800,1080,150),(790,760),F1,'f1'),g2=((1290,1290,110),(1300,1050),F2,'t1'),g3=((1590,1400,80),(1620,1240),F3,'t2'))
for n,(a,b_,z_,p_) in FL.items(): r.bone(n,p_,J(*a),J(*b_,a[2]),rad=4.,zone=z_)
# the four feelers, three joints each
FE=dict(h1=[(352,1120),(300,1050),(200,1010),(112,1050)],h2=[(655,1175),(615,1080),(545,985),(478,985)],h3=[(285,1235),(215,1275),(150,1350),(125,1415)],h4=[(690,1290),(735,1340),(755,1410),(742,1465)])
FZ=dict(h1=[(300,1160),(385,1100),(330,1030),(200,975),(90,990),(95,1070),(160,1060),(260,1090)],h2=[(610,1160),(690,1160),(660,1060),(580,950),(480,925),(455,1010),(510,1010),(580,1060)],h3=[(300,1200),(290,1250),(200,1310),(140,1430),(110,1420),(110,1370),(180,1250)],h4=[(660,1270),(740,1240),(775,1400),(760,1480),(725,1480),(715,1390)])
for n,P in FE.items(): r.chain([n+'a',n+'b',n+'c'],'head',[J(x,y,24) for x,y in P],rad=1.1,zone=FZ[n])
# the fangs: each hangs on its own hinge under the spiked band
FT=dict(k1=((290,1210),(296,1480),[(258,1300),(300,1195),(335,1200),(320,1300),(312,1490),(278,1480)]),k2=((375,1195),(352,1530),[(320,1290),(365,1185),(435,1190),(392,1300),(382,1555),(330,1500)]),k3=((520,1210),(452,1565),[(402,1290),(470,1190),(590,1205),(505,1300),(472,1585),(408,1480)]),k4=((600,1290),(562,1565),[(502,1330),(585,1290),(625,1310),(575,1400),(576,1575),(510,1480)]),k5=((675,1335),(612,1605),[(602,1370),(660,1310),(695,1330),(662,1440),(628,1625),(588,1550)]))
for n,(a,b_,z_) in FT.items(): r.bone(n,'head',J(*a,20),J(*b_,12),rad=1.2,zone=z_)
SK=[(700,1630),(850,1670),(1000,1705),(1150,1705),(1300,1712),(1450,1690),(1600,1692),(1760,1652)]   # the pale skirt of its foot: a row of small bones that a wave runs through
SP=['f2','f1','mid','mid','t1','t1','t2','t3']
for i,((x,y),p_) in enumerate(zip(SK,SP)): r.bone(f'w{i}',p_,J(x,y,20),J(x,y-60,20),rad=1.,zone=[(x-95,y-95),(x+95,y-95),(x+95,y+40),(x-95,y+40)])
ro=lambda n,p,P,nn=3,k=130,d=3,**q: r.rope(n,p,[J(x,y,d) for x,y in P],n=nn,k=k,sway=.010,loose=.5,**q)
ro('d0','g1',[(368,425),(364,470),(358,520)],rad=.7,zone=[(335,425),(405,430),(385,530),(335,530)]); ro('d1','k2',[(340,1500),(342,1550),(341,1600)],rad=.7,zone=[(322,1500),(362,1500),(358,1612),(325,1612)]); ro('d2','k3',[(445,1560),(444,1630),(443,1685)],rad=.7,zone=[(415,1570),(475,1570),(462,1700),(425,1700)]); ro('d3','k5',[(608,1600),(607,1660),(605,1710)],rad=.7,zone=[(590,1605),(628,1605),(622,1720),(590,1720)])
def stiff(W,s):
    """glass and brass do not bend: every flask is one piece with its frame"""
    b_=np.where(vk==0)[0]
    for n,(_,_,z_,p_) in FL.items(): i=b_[W[b_][:,s.ix[n]]>.5]; W[i]=0; W[i,s.ix[n]]=1; print('stiff',n,len(i))
r.done(); W=r.weights(fix=[stiff])
def feel(p,t,w,a=1.,back=0.,sz=1.):
    for j,n in enumerate(FE):
        for k_,(q,g) in enumerate((('a',6.),('b',9.),('c',12.))): p.turn(n+q,ax((g*S_(w*t+j*1.6-k_*.8)-back*(.5+.3*k_))*a,g*.7*S_(w*t*2+j*2.1-k_*.7)*a,g*.6*S_(w*t+j*.9-k_*.6+1)*a))
        p.s[n+'a']=np.ones(3)*sz
def jaws(p,t,w,a): [p.turn(n,ax(a*S_(w*t-i*.9),0,0)) for i,n in enumerate(FT)]
def ripple(p,t,w,a,k=1.05): [p.move(f'w{i}',UP*a*(.5+.5*S_(w*t+i*k))+FW*a*.5*np.cos(w*t+i*k)) for i in range(len(SK))]
def flasks(p,x,y=None,z=None): [p.turn(n,q) for n,q in zip(FL,(x,x if y is None else y,x if z is None else z))]
def idle(t,p):
    # it breathes through its skin; what is in the glass keeps boiling and makes the frames tremble
    w=TAU/6; b=S_(w*2*t); p.s['mid']=np.array([1.,1+.018*b,1.]); p.turn('f1',ax(-1.6*b,0,0)); p.turn('f2',ax(-1.6*S_(w*2*t-.4),2.*S_(w*t),0)); p.turn('head',ax(-1.5*S_(w*2*t-.8),3.*S_(w*t-.3),1.5*S_(w*t+.8))); p.turn('t2',ax(0,2.*S_(w*t+1.),0)); p.turn('t3',ax(0,4.*S_(w*t+.6),0)); p.turn('t4',ax(0,6.*S_(w*t+.2),0)); feel(p,t,w*1.); jaws(p,t,w*2,3.); ripple(p,t,w*2,.012)
    q=(.5+.5*S_(w*t))*.25; flasks(p,ax(q*S_(t*TAU*7),0,1.2*S_(w*2*t-.5)),ax(0,q*S_(t*TAU*8),1.*S_(w*2*t-1.)),ax(q*S_(t*TAU*9),0,1.*S_(w*2*t-1.4)))
Tw=2.4; ST=.30
def walk(t,p):
    # it stretches, holds on with the front, and pulls the rest after it; waves run through the edge of its foot
    w=TAU/Tw; s=S_(w*t); p.move('mid',FW*.035*S_(w*t-1.5)); p.move('f1',FW*.045*s+UP*.012*S_(w*t+1.)); p.move('f2',FW*.045*S_(w*t+.4)); p.move('head',FW*.030*S_(w*t+.7)); p.move('t1',FW*.035*S_(w*t-2.4)); p.move('t2',FW*.035*S_(w*t-3.)); p.move('t3',FW*.030*S_(w*t-3.5))
    p.turn('f1',ax(-3.5*S_(w*t+.9),2.*s,0)); p.turn('f2',ax(-3*S_(w*t+.6),2.*s,0)); p.turn('head',ax(5.*S_(w*t+.8),-4.*s,0)); p.turn('t1',ax(3.*S_(w*t-2.),0,0)); p.turn('t2',ax(-2*S_(w*t-2.),4.*S_(w*t-1.),0)); p.turn('t3',ax(0,6.*S_(w*t-1.6),0)); p.turn('t4',ax(0,8.*S_(w*t-2.2),0)); feel(p,t,w,1.1); jaws(p,t,w,6.); ripple(p,t,w*2,.036)
    flasks(p,ax(3.5*S_(w*t+2.6),0,2.*S_(w*t+.4)),ax(-3.5*S_(w*t+1.2),0,2.*S_(w*t-.8)),ax(-4*S_(w*t+.6),0,2.*S_(w*t-1.6)))
def attack(t,p):
    # the flasks boil up; it rears, the big one tips and its crooked neck spits a long arc of acid; then the head comes down and the row of fangs scrapes over whatever has gone soft
    c=lambda *k:cur(t,*k); p.turn('f1',c((0,Z),(.95,ax(-17,0,0)),(1.15,ax(-12,0,0)),(1.75,ax(-9,0,0)),(2.05,ax(5,0,0)),(2.4,ax(4,0,0)),(3.6,Z))); p.turn('f2',c((0,Z),(.95,ax(-18,0,0)),(1.15,ax(-10,0,0)),(1.75,ax(-14,0,0)),(2.05,ax(8,0,0)),(2.4,ax(5,0,0)),(3.6,Z))); p.turn('head',c((0,Z),(.95,ax(-12,0,0)),(1.15,ax(2,0,0)),(1.75,ax(-16,0,0)),(2.05,ax(7,0,0)),(2.4,ax(-5,0,0)),(2.65,ax(5,0,0)),(3.6,Z)))
    p.move('mid',c((0,Z),(.95,-FW*.07),(1.15,FW*.05),(1.75,Z),(2.05,FW*.16),(2.4,FW*.12),(3.6,Z))); p.move('f1',c((0,Z),(.95,-FW*.04+UP*.03),(1.15,FW*.05+UP*.02),(2.05,FW*.07),(3.6,Z)))
    sh=float(c((0,0.),(.6,1.),(.98,1.),(1.05,0.),(3.6,0.))); flasks(p,c((0,Z),(.95,ax(-6,0,0)),(1.08,ax(30,0,0)),(1.6,ax(32,0,0)),(1.95,ax(6,0,0)),(2.1,ax(9,0,0)),(2.5,ax(-3,0,0)),(3.6,Z))+ax(1.5*S_(t*44),0,1.4*S_(t*39))*sh,ax(1.8*S_(t*41),0,1.8*S_(t*47))*sh+c((0,Z),(1.08,ax(8,0,0)),(1.6,ax(6,0,0)),(2.05,ax(7,0,0)),(3.6,Z)),ax(2.*S_(t*50),0,2.*S_(t*43))*sh+c((0,Z),(1.08,ax(8,0,0)),(2.05,ax(9,0,0)),(3.6,Z)))
    for i,n in enumerate(FT): q=.045*i; p.turn(n,c((0,Z),(.95,ax(-10,0,0)),(1.5,ax(-6,0,0)),(1.80+q*.4,ax(-44,0,0)),(2.05+q,ax(24,0,0)),(2.28+q,ax(-16,0,0)),(2.52+q,ax(22,0,0)),(2.8+q,ax(-4,0,0)),(3.6,Z)))
    e=float(c((0,0.),(.9,1.),(1.6,.6),(2.05,.2),(3.6,0.))); feel(p,t,TAU/1.2,.6,back=30*e); p.turn('t2',c((0,Z),(.95,ax(3,0,0)),(3.6,Z))); p.turn('t4',ax(0,7*S_(t*TAU/1.2),0)*float(c((0,0.),(.3,1.),(3.,1.),(3.6,0.)))); ripple(p,t,TAU*2/3.6,.012)
def hurt(t,p):
    # everything soft pulls together at once; the glass rattles in its frames
    c=lambda *k:cur(t,*k); q=float(c((0,0.),(.12,1.),(.45,.85),(1.1,.1),(1.8,0.))); p.move('mid',c((0,Z),(.12,-FW*.12),(.5,-FW*.10),(1.8,Z))); p.move('f1',-FW*.07*q+UP*.03*q); p.move('f2',-FW*.06*q); p.move('head',-FW*.05*q); p.move('t1',FW*.06*q); p.move('t2',FW*.05*q); p.move('t3',FW*.04*q); p.s['mid']=np.array([1.,1+.08*q,1.]); p.turn('f1',ax(-6*q,0,0)); p.turn('head',c((0,Z),(.12,ax(-14,10,0)),(.45,ax(10,0,0)),(1.8,Z)))
    g=np.exp(-max(t-.06,0)*3.)*(t>.06)*min(1,(1.8-t)/.4); flasks(p,ax(-9*np.cos((t-.12)*15),0,6*S_(t*17))*g,ax(-8*np.cos((t-.14)*18),0,6*S_(t*19))*g,ax(-9*np.cos((t-.16)*22),0,7*S_(t*23))*g); feel(p,t,TAU/1.8,.5,back=46*q,sz=1-.42*q); [p.turn(n,ax(12*q,0,0)) for n in FT]
def death(t,p):
    # the light goes out flask by flask; the body lets go and spreads; the big flask leans over and drips empty
    c=lambda *k:cur(t,*k); q=float(c((0,0.),(.9,0.),(2.9,1.),(5.6,1.))); j=(.1<t<.9)*1.; p.move('mid',c((0,Z),(.18,-FW*.08),(.9,-FW*.03),(5.6,-FW*.03))); fl=1-.46*q
    p.s['mid']=np.array([1+.10*q,fl,1+.10*q]); 
    for n in ('f1','f2','head','t1','t2','t3'): p.s[n]=np.array([1+.10*q,fl,1+.10*q])
    p.turn('f1',c((0,Z),(.18,ax(-9,0,0)),(.9,ax(-3,0,0)),(1.7,ax(-6,0,0)),(2.7,ax(1,0,0)),(5.6,ax(1,0,0)))); p.turn('f2',c((0,Z),(.18,ax(-9,0,0)),(1.6,ax(-9,4,0)),(2.7,ax(2,4,0)),(5.6,ax(2,4,0)))); p.turn('head',c((0,Z),(.18,ax(-12,9,0)),(.9,ax(2,0,0)),(1.6,ax(-9,5,0)),(2.65,ax(5,5,0)),(2.8,ax(3,5,0)),(5.6,ax(4,5,0))))
    flasks(p,c((0,Z),(.18,ax(-8,0,3)),(.9,ax(0,0,-2)),(1.7,ax(-3,0,4)),(2.75,ax(13,0,TIP)),(2.95,ax(11,0,TIP*.8)),(3.2,ax(13,0,TIP)),(5.6,ax(13,0,TIP)))+ax(1.4*S_(t*44),0,1.4*S_(t*39))*j,c((0,Z),(.18,ax(-7,0,-3)),(1.4,Z),(2.6,ax(-4,0,TIP*.6)),(2.8,ax(-3,0,TIP*.45)),(3.0,ax(-4,0,TIP*.55)),(5.6,ax(-4,0,TIP*.55)))+ax(1.4*S_(t*41),0,1.4*S_(t*47))*j,c((0,Z),(.18,ax(-7,0,3)),(1.2,Z),(2.4,ax(-8,0,-TIP*.5)),(5.6,ax(-8,0,-TIP*.5)))+ax(1.6*S_(t*50),0,1.6*S_(t*43))*j)
    feel(p,t,TAU/1.4,1-.96*q,back=20*float(c((0,0.),(.15,1.),(.9,0.),(5.6,0.)))); [p.turn(n+a_,ax(g_*q,0,0)) for n in ('h1','h2') for a_,g_ in (('a',34),('b',26),('c',14))]; [p.turn(n+a_,ax(g_*q,0,0)) for n in ('h3','h4') for a_,g_ in (('a',8),('b',5),('c',4))]
    for i,n in enumerate(FT): p.turn(n,c((0,Z),(.15,ax(-16,0,0)),(.8,ax(-4,0,0)),(1.6+.08*i,ax(-26,0,0)),(2.7+.08*i,ax(-7,0,0)),(5.6,ax(-7,0,0))))
    p.turn('t4',ax(0,9*S_(t*TAU/.8)*(1-q),0)); ripple(p,t,TAU/1.5,.016*(1-q))
TIP=14.
OUT={}; g_=lambda t:float(np.interp(t,[1.4,2.4],[0,2.5])); st=lambda t:float(np.interp(t,[1.2,2.2],[1,.3])); we=lambda t:float(np.interp(t,[2.6,4.],[0,5.]))
OUT['idle']=play(r,6.,idle,loop=True); OUT['walk']=play(r,Tw,walk,loop=True,floor=.012); OUT['attack']=play(r,3.7,attack,floor=.012); OUT['hurt']=play(r,1.9,hurt,floor=.012); OUT['death']=play(r,5.6,death,grav=g_,stiff=st,wet=we,floor=.02)
acid=[.56,.68,.22]; mo=J(362,425,2); fw=lambda a,b_,c_=0.:(FW*a+UP*b_+RI*c_).tolist(); hit=np.array([mo[0],.05,mo[2]])+FW*1.05
fx=[dict(type='puff',move='attack',n=300,t0=1.06,t1=1.66,life=1.05,bone='g1',at=mo,dir=fw(1.,.42),speed=2.9,spread=.13,rise=-1.7,size=.020,seed=1,wet=1,tone=acid),dict(type='puff',move='attack',n=12,t0=1.45,t1=2.0,life=1.5,ats=[hit+RI*x+FW*y for x,y in((0,0),(.12,.1),(-.12,.05),(.05,-.12))],at=hit,bone='root',dir=[0,.55,0],speed=.6,spread=.35,rise=.10,size=.15,seed=3,tone=[.46,.52,.28]),
 dict(type='puff',move='attack',n=40,t0=2.02,t1=2.5,life=.8,bone='head',at=J(440,1500,0),dir=fw(.8,.4),speed=1.3,spread=.8,rise=-1.4,size=.014,seed=4,wet=1,tone=acid),
 dict(type='puff',move='hurt',n=50,t0=.05,t1=.35,life=.9,bone='g1',at=mo,dir=fw(.7,.6),speed=1.4,spread=.7,rise=-1.4,size=.016,seed=5,wet=1,tone=acid),dict(type='puff',move='death',n=60,t0=2.5,t1=4.4,life=.9,bone='g1',at=mo,dir=fw(.12,-.2),speed=.4,spread=.10,rise=-1.2,size=.016,seed=6,wet=1,tone=[.42,.52,.18])]
save(r,OUT,dict(step=(ST/Tw*1.6*FW),close=[float(H(440,1330,0)[0]),float(H(440,1330,0)[1])],fx=fx,pulse=.20,glow_a=[.20,.36,.05],glow_b=[.50,.66,.19],glow=dict(attack=[[0,0.],[.95,1.],[1.2,.8],[1.7,.1],[2.1,.25],[3.5,0.]],hurt=[[0,0.],[.08,.7],[.25,.1],[.45,.5],[.7,.0],[1.6,0.]],death=[[0,0.],[.15,.9],[.5,.1],[.9,.6],[1.5,-.2],[2.2,-.1],[3.2,-1.],[5.6,-1.]])))
film(r,OUT,moves=['walk','attack','hurt','death'],times=dict(walk=[0,.4,.8,1.2,1.6,2.0],attack=[.5,.95,1.15,1.6,1.85,2.1],hurt=[.05,.12,.3,.6,.9,1.2],death=[.25,1.0,1.6,2.2,2.8,5.4]),cam=(float(os.environ.get('CAMY',-14)),8)); tick('looked')
