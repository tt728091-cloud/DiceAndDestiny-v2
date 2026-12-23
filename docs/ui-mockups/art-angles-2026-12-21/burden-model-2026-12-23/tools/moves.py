from rigk import *
FACE=np.radians(-45.); FW=np.array([np.sin(FACE),0,np.cos(FACE)]); RI=np.array([np.cos(FACE),0,-np.sin(FACE)]); ax=lambda f=0,t=0,r=0:RI*f+UP*t+FW*r   # the giant looks to the lower left of the drawing
G3=lambda r,u,w:RI*r+UP*u+FW*w; GH=lambda p,h:np.array([p[0],h,p[2]])
r=Rig(); H=lambda x,y,z:J(x,y,z=z); S_=np.sin; TAU=2*np.pi; Z=np.zeros(3); V=lambda *q:np.array(q,float)
d_=lambda x,y,d:J(x,y,d)
hp,sp,ch,nk=d_(1230,1000,190),d_(1080,960,190),d_(870,900,170),d_(690,920,120)
r.bone('root',None,[0,0,0],hold=False); r.bone('hips','root',hp,sp,rad=2.2); r.bone('spine','hips',sp,ch,rad=2.2); r.bone('chest','spine',ch,nk,rad=2.2)
HD=[(470,960),(540,850),(620,830),(720,880),(790,1080),(770,1240),(720,1360),(610,1470),(560,1520),(480,1250),(450,1100)]
r.bone('head','chest',nk,d_(570,1000,70),rad=1.7,zone=[(480,960),(540,850),(640,830),(740,900),(780,1040),(700,1060),(500,1060)])
TW=[(450,520),(520,320),(740,250),(1000,320),(1035,60),(1060,60),(1100,340),(1220,440),(1490,300),(1640,760),(1590,900),(1560,1020),(1480,1015),(1290,850),(1060,790),(860,715),(660,770),(540,900),(450,800)]
zt=surf(1060,650)-.30
r.bone('town','spine',H(1030,800,zt),H(1030,560,zt),rad=3.2,zone=TW); r.bone('tL','town',H(620,800,zt),H(560,620,zt),rad=1.8,zone=[(450,500),(660,480),(700,600),(700,720),(560,900),(450,820)]); r.bone('tR','town',H(1420,880,zt),H(1500,680,zt),rad=1.8,zone=[(1340,640),(1600,560),(1620,900),(1490,1010),(1350,860)]); r.bone('spire','town',H(1040,390,zt),H(1042,90,zt),rad=1.4,zone=[(990,380),(1030,60),(1060,60),(1110,380)])
sA,eA,wA,hA=d_(840,900,70),d_(975,1130,50),d_(930,1420,40),d_(920,1545,30)
r.bone('upA','chest',sA,eA,rad=1.3,zone=[(740,800),(900,790),(960,960),(1060,1130),(960,1200),(850,1120),(760,1000)]); r.bone('foA','upA',eA,wA,rad=1.3,zone=[(880,1080),(1060,1080),(1060,1300),(1000,1440),(880,1440),(900,1250)]); r.bone('haA','foA',wA,hA,rad=1.5,zone=[(860,1400),(990,1400),(980,1620),(860,1600)])
hpL,kL,fL,tL_=d_(830,1230,60),d_(790,1450,60),d_(815,1800,50),d_(620,1920,15)
r.bone('thL','hips',hpL,kL,rad=1.2,zone=[(690,1230),(900,1230),(900,1440),(850,1520),(700,1520),(680,1400)]); r.bone('shL','thL',kL,fL,rad=1.3,zone=[(690,1440),(900,1440),(910,1700),(880,1820),(740,1840),(700,1600)]); r.bone('ftL','shL',fL,tL_,rad=1.6,zone=[(740,1780),(880,1790),(880,1930),(660,1960),(540,1930),(560,1850)])
hpR,kR,fR,tR_=d_(1270,1090,120),d_(1190,1530,80),d_(1350,1810,55),d_(1200,1960,15)
r.bone('thR','hips',hpR,kR,rad=1.5,zone=[(1090,1000),(1260,880),(1420,1050),(1380,1350),(1260,1600),(1100,1520),(1090,1250)]); r.bone('shR','thR',kR,fR,rad=1.4,zone=[(1100,1480),(1290,1450),(1420,1640),(1460,1820),(1290,1840),(1200,1660)]); r.bone('ftR','shR',fR,tR_,rad=1.6,zone=[(1290,1780),(1460,1790),(1440,1940),(1280,1990),(1140,1970),(1180,1870)])
def ro(n,p,P,nn=4,k=110,d=5,rad=1.1,**q): r.rope(n,p,[J(x,y,d) for x,y in P],n=nn,k=k,sway=.012,loose=.5,rad=rad,**q)
ro('h1','head',[(520,960),(495,1100),(520,1330)],k=90,zone=[(460,980),(540,960),(550,1200),(560,1380),(510,1380),(450,1100)]); ro('h2','head',[(575,1000),(585,1200),(600,1430)],nn=5,k=90,zone=[(530,1000),(640,1000),(650,1300),(620,1450),(570,1450),(540,1200)]); ro('h3','head',[(660,980),(695,1140),(700,1330)],k=90,zone=[(630,980),(740,960),(790,1080),(770,1220),(730,1350),(650,1320),(640,1100)])
ro('c1','hips',[(1330,1080),(1340,1280),(1340,1460)],zone=[(1270,1080),(1420,1060),(1430,1300),(1390,1480),(1260,1480),(1260,1200)]); ro('c2','hips',[(1450,1010),(1480,1180),(1540,1370)],zone=[(1390,1010),(1500,1000),(1560,1300),(1540,1400),(1470,1290),(1400,1150)]); ro('c3','hips',[(1440,1260),(1440,1400),(1450,1540)],zone=[(1370,1280),(1510,1250),(1520,1560),(1390,1570)]); ro('c4','hips',[(1080,1340),(1080,1450),(1090,1580)],zone=[(1000,1340),(1110,1330),(1130,1640),(1040,1600),(990,1500)]); ro('c5','hips',[(690,1330),(685,1450),(680,1570)],zone=[(650,1330),(710,1350),(710,1560),(660,1600),(640,1540)])
zw=float(wA[2])-.04; r.rope('c6','foA',[H(1010,1230,zw+.02),H(1012,1360,zw),H(1015,1480,zw)],n=4,k=140,sway=.012,loose=.5,rad=.8,zone=[(985,1220),(1060,1240),(1050,1400),(1020,1500),(980,1460)]);   # the strip on the forearm: at the arm's own depth, not at the cloth behind it
ro('k1','tR',[(1560,890),(1565,960),(1570,1015)],nn=3,k=90,rad=.8,zone=[(1545,880),(1590,860),(1590,1030),(1545,1020)])
hd_=lambda a,b:round(float(np.degrees(np.arctan2((b-a)[0],(b-a)[2]))),0); print('turned to: hips>neck',hd_(hp,nk),'foot L',hd_(fL,tL_),'foot R',hd_(fR,tR_),'shoulder',sA.round(2),'wrist',wA.round(2),'feet',fL.round(2),fR.round(2)); r.done(); W=r.weights()
FIST=GH(sA+G3(.06,0,.44),.18)
def legs(p,a=Z,c=Z,ra=Z,rc=Z,pa=FW-RI*.25,pc=FW-RI*.35): p.reach('thL','shL','ftL',fL+a,pa); p.reach('thR','shR','ftR',fR+c,pc); p.world('ftL',ra); p.world('ftR',rc)
def load(p,q,a=1.):
    """the village: a stiff thing on a soft back, every corner answers late"""
    p.turn('tL',ax(1.2*S_(q-1.)*a,0,1.3*S_(q-1.2)*a)); p.turn('tR',ax(1.2*S_(q-1.5)*a,0,1.5*S_(q-1.8)*a)); p.turn('spire',ax(1.3*S_(q-1.6)*a,0,1.4*S_(q-1.9)*a))
def idle(t,p):
    w=TAU/6; b=S_(w*2*t); p.move('hips',UP*(-.012+.012*b)+RI*.012*S_(w*t)); p.turn('spine',ax(1.1*b,0,.6*S_(w*t))); p.turn('chest',ax(1.3*S_(w*2*t-.4),0,0)); p.turn('town',ax(-1.2*S_(w*2*t-.7),0,1.1*S_(w*t+.5))); load(p,w*2*t); p.turn('head',ax(2*S_(w*2*t-.8),4*S_(w*t+.4),1.5*S_(w*t))); p.turn('upA',ax(1.2*S_(w*2*t),0,1.4*S_(w*t+.3))); p.turn('foA',ax(1.5*S_(w*t),0,1.5*S_(w*t-.4))); legs(p)
Tw=3.0; ST=.44; du=.66
def step(ph,t):
    x=(t/Tw+ph)%1.
    if x<du: q=x/du; return FW*ST*(.5-q),ax(float(cur(q,(0,-9.),(.14,0.),(.74,0.),(1.,17.))),0,0)
    a=(x-du)/(1-du); e=a*a*(3-2*a); return FW*ST*(-.5+e)+UP*.12*S_(np.pi*a),ax(float(cur(a,(0,17.),(.35,24.),(.8,-8.),(1.,-9.))),0,0)
def walk(t,p):
    # slow, and never a step too many: the back sags on every footfall and the whole village leans after it
    w=TAU/Tw; (a,ra),(c,rc)=step(0.,t),step(.5,t); p.move('hips',UP*(-.05+.026*S_(2*w*t+.4))+RI*.045*S_(w*t+2.6)); p.turn('hips',ax(1.5*S_(2*w*t),-4*S_(w*t),3*S_(w*t+2.6))); p.turn('spine',ax(1.6*S_(2*w*t-.3),2.5*S_(w*t),-1.*S_(w*t+2.6))); p.turn('chest',ax(1.8*S_(2*w*t-.6),3*S_(w*t-.2),-1.*S_(w*t+2.6))); p.turn('town',ax(2.2*S_(2*w*t-1.),1.*S_(w*t),3.2*S_(w*t+1.8))); load(p,2*w*t,1.5); p.turn('head',ax(4*S_(2*w*t-1.1),-3*S_(w*t),2.5*S_(w*t+1.6))); p.turn('upA',ax(9*S_(w*t),0,1.5*S_(w*t))); p.turn('foA',ax(6*S_(w*t-.6),0,2*S_(w*t))); p.turn('haA',ax(5*S_(w*t-1.),0,0)); legs(p,a,c,ra,rc)
def attack(t,p):
    # it straightens under the load for the first time, the village leans back and groans, and the fist comes down with all of it behind
    c=lambda *k:cur(t,*k); m=float(c((0,0.),(.5,1.),(2.2,1.),(3.2,0.)))
    p.move('hips',c((0,Z),(1.05,UP*.05-FW*.12),(1.36,-UP*.17+FW*.18),(1.55,-UP*.14+FW*.17),(2.1,-UP*.13+FW*.16),(3.5,Z))); p.turn('hips',c((0,Z),(1.05,ax(-7,5,0)),(1.36,ax(10,-5,0)),(1.55,ax(9,-5,0)),(2.1,ax(9,-4,0)),(3.5,Z))); p.turn('spine',c((0,Z),(1.05,ax(-8,6,0)),(1.36,ax(11,-6,0)),(1.55,ax(9,-6,0)),(2.1,ax(9,-5,0)),(3.5,Z))); p.turn('chest',c((0,Z),(1.05,ax(-8,10,3)),(1.36,ax(12,-10,-2)),(1.55,ax(10,-9,-2)),(2.1,ax(10,-8,-2)),(3.5,Z)))
    p.turn('town',c((0,Z),(1.05,ax(-6,0,-3)),(1.36,ax(-5,0,0)),(1.5,ax(9,0,3)),(1.72,ax(-3,0,-2)),(1.95,ax(2,0,1)),(3.5,Z))); q=np.exp(-max(t-1.38,0)*3.2)*(t>1.38)*S_((t-1.38)*20); p.turn('tL',ax(3.5*q,0,3*q)); p.turn('tR',ax(-3*q,0,-3.5*q)); p.turn('spire',c((0,Z),(1.05,ax(-5,0,0)),(1.36,ax(-3,0,0)),(1.5,ax(6,0,0)),(1.7,ax(-3,0,0)),(3.5,Z))+ax(2.5*q,0,1.5*q))
    p.turn('head',c((0,Z),(1.05,ax(-12,8,0)),(1.36,ax(16,-6,0)),(1.6,ax(8,-6,0)),(3.5,Z)))
    p.reach('upA','foA','haA',c((0,wA),(.6,sA+G3(.16,-.18,.34)),(1.05,sA+G3(.14,.30,.30)),(1.20,sA+G3(.10,.26,.44)),(1.36,FIST),(2.1,FIST),(3.2,wA)),RI*.7-FW*.25+UP*.1,m); hd=(hA-wA)/np.linalg.norm(hA-wA); p.aim('haA',hd,c((0,hd),(1.05,G3(0,.8,.1)),(1.22,G3(0,.3,.9)),(1.36,G3(0,-.9,.4)),(2.1,G3(0,-.9,.4)),(3.2,hd))); p.wm['haA']=m
    legs(p,c((0,Z),(.65,Z),(1.,FW*.12+UP*.12),(1.3,FW*.22),(2.6,FW*.22),(2.9,FW*.12+UP*.07),(3.2,Z)),Z,c((0,Z),(.7,Z),(1.,ax(-12,0,0)),(1.3,Z),(3.5,Z)))
def hurt(t,p):
    c=lambda *k:cur(t,*k); q=np.exp(-max(t-.08,0)*3.)*(t>.08)*S_((t-.08)*21); p.move('hips',c((0,Z),(.13,-FW*.10-UP*.02),(.42,-FW*.08-UP*.08),(1.,-UP*.02),(1.7,Z))); p.turn('hips',c((0,Z),(.13,ax(-5,6,2)),(.45,ax(3,3,1)),(1.7,Z))); p.turn('spine',c((0,Z),(.13,ax(-8,6,2)),(.45,ax(5,2,1)),(1.7,Z))); p.turn('chest',c((0,Z),(.13,ax(-11,10,4)),(.45,ax(8,4,2)),(1.7,Z))); p.turn('town',c((0,Z),(.2,ax(-9,0,-4)),(.48,ax(7,0,4)),(.8,ax(-4,0,-2)),(1.15,ax(2,0,1)),(1.7,Z))); p.turn('tL',ax(4*q,0,4*q)); p.turn('tR',ax(-4*q,0,-4*q)); p.turn('spire',ax(5*q,0,4*q)); p.turn('head',c((0,Z),(.14,ax(-24,20,12)),(.45,ax(14,8,-4)),(1.,ax(-3,0,0)),(1.7,Z))); p.turn('upA',c((0,Z),(.15,ax(-18,0,16)),(.5,ax(8,0,-3)),(1.7,Z))); p.turn('foA',c((0,Z),(.18,ax(-22,0,8)),(.55,ax(6,0,0)),(1.7,Z)))
    legs(p,c((0,Z),(.06,Z),(.22,-FW*.10+UP*.06),(.38,-FW*.11),(.95,-FW*.11),(1.15,-FW*.05+UP*.05),(1.35,Z)),Z)
def death(t,p):
    # the knees go, and still it lets the village down slowly. Then it does not get up. The church bell is the last to stop
    c=lambda *k:cur(t,*k); jt=(.1<t<1.0)*ax(S_(t*40),S_(t*35+1),S_(t*47))*.8; q=np.exp(-max(t-2.5,0)*2.2)*(t>2.5)*S_((t-2.5)*17)
    p.move('hips',c((0,Z),(.25,-FW*.06),(1.,-UP*.08),(1.7,-UP*.38-FW*.04),(2.6,-UP*DR-FW*.06),(6.,-UP*DR-FW*.06))); p.turn('hips',c((0,Z),(.25,ax(-5,4,2)),(1.,ax(3,0,-2)),(1.7,ax(4,-2,3)),(2.6,ax(8,0,3)),(6.,ax(8,0,3)))+jt); p.turn('spine',c((0,Z),(.25,ax(-7,4,2)),(1.,ax(4,0,0)),(1.7,ax(4,0,2)),(2.7,ax(9,0,2)),(6.,ax(9,0,2)))); p.turn('chest',c((0,Z),(.25,ax(-10,8,3)),(1.,ax(6,0,0)),(1.7,ax(6,0,2)),(2.8,ax(16,2,4)),(6.,ax(17,2,4)))+jt)
    p.turn('town',c((0,Z),(.3,ax(-7,0,-3)),(1.,ax(3,0,3)),(1.7,ax(-7,0,-3)),(2.55,ax(-10,0,-4)),(2.8,ax(-4,0,2)),(3.2,ax(-7,0,0)),(6.,ax(-6,0,1)))); p.turn('tL',ax(4*q,0,4*q)+c((0,Z),(2.5,Z),(3.,ax(3,0,5)),(6.,ax(3,0,5)))); p.turn('tR',ax(-4*q,0,-4*q)+c((0,Z),(2.5,Z),(3.1,ax(2,0,-6)),(6.,ax(2,0,-6)))); p.turn('spire',ax(4*q,0,4*q)+c((0,Z),(2.6,Z),(3.5,ax(2,0,-9)),(3.8,ax(2,0,-7)),(6.,ax(2,0,-8))))
    p.turn('head',c((0,Z),(.25,ax(-20,14,8)),(1.,ax(8,-6,-4)),(1.7,ax(-10,4,4)),(2.9,ax(14,8,8)),(3.4,ax(18,8,8)),(6.,ax(18,8,8))))
    mA=float(c((0,0.),(.9,0.),(1.7,1.),(6.,1.))); p.turn('upA',c((0,Z),(.25,ax(-14,0,12)),(.9,Z))); p.reach('upA','foA','haA',c((0,wA),(.9,wA),(1.7,GH(sA+G3(.10,0,.36),.16)),(2.7,GH(sA+G3(.18,0,.36),.10)),(6.,GH(sA+G3(.18,0,.36),.09))),RI*.9-FW*.2+UP*.1,mA); hd=(hA-wA)/np.linalg.norm(hA-wA); p.aim('haA',hd,G3(.1,-.25,.95)); p.wm['haA']=mA
    legs(p,c((0,Z),(1.,Z),(1.8,-FW*.10-RI*.03),(6.,-FW*.10-RI*.03)),c((0,Z),(1.4,Z),(2.3,-FW*.10+RI*.04),(6.,-FW*.10+RI*.04)),c((0,Z),(1.,Z),(1.9,ax(28,0,0)),(6.,ax(28,0,0))),c((0,Z),(1.4,Z),(2.4,ax(28,0,0)),(6.,ax(28,0,0))),pa=FW-RI*.5,pc=FW+RI*.2)
DR=.52; OUT={}; g_=lambda t:float(np.interp(t,[1.2,2.],[0,5.])); st=lambda t:float(np.interp(t,[1.2,2.2],[1,.15])); we=lambda t:float(np.interp(t,[2.6,4.],[0,5.]))
OUT['idle']=play(r,6.,idle,loop=True); OUT['walk']=play(r,Tw,walk,loop=True,floor=.012); OUT['attack']=play(r,3.6,attack,floor=.012); OUT['hurt']=play(r,1.8,hurt,floor=.012); OUT['death']=play(r,6.,death,grav=g_,stiff=st,wet=we,floor=.02)
dust=[.40,.36,.30]; fist=GH(FIST,.05)
fx=[dict(type='puff',move='attack',n=14,t0=1.35,t1=1.46,life=1.2,at=fist,bone='root',dir=[0,.22,.35],speed=1.0,spread=.9,rise=-.05,size=.15,seed=3,tone=dust),dict(type='puff',move='attack',n=26,t0=1.36,t1=1.6,life=1.0,ats=[H(620,560,zt+.2),H(800,520,zt+.3),H(1150,560,zt+.3),H(1420,560,zt+.2)],at=H(1000,600,zt),bone='town',dir=[0,.3,.4],speed=.8,spread=.8,rise=-1.3,size=.09,dots=1,seed=9,tone=dust),
 dict(type='puff',move='hurt',n=20,t0=.06,t1=.3,life=1.0,ats=[H(620,560,zt+.2),H(800,520,zt+.3),H(1150,560,zt+.3),H(1420,560,zt+.2)],at=H(1000,600,zt),bone='town',dir=[0,.3,.4],speed=.8,spread=.8,rise=-1.3,size=.09,dots=1,seed=6,tone=dust),
 dict(type='puff',move='death',n=22,t0=2.5,t1=2.7,life=1.6,at=[0,.05,.2],bone='root',dir=[0,.22,.3],speed=1.2,spread=1.1,rise=-.03,size=.18,seed=5,tone=dust)]
save(r,OUT,dict(step=(ST/(du*Tw)*FW),close=[float(H(620,1000,0)[0]),float(H(620,1000,0)[1])],fx=fx))
CAMY=float(os.environ.get('CAMY',-14)); film(r,OUT,moves=['walk','attack','hurt','death'],times=dict(walk=[0,.5,1.,1.5,2.,2.5],attack=[.5,1.05,1.22,1.36,1.6,2.6],hurt=[.05,.15,.35,.6,.9,1.2],death=[.3,1.1,1.7,2.3,2.8,5.8]),cam=(CAMY,6)); tick('looked')
