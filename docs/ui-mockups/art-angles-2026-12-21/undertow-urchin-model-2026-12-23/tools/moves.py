from rigk import *
_p=proj(v)[0]
FACE=np.radians(-35.); FW=np.array([np.sin(FACE),0,np.cos(FACE)]); RI=np.array([np.cos(FACE),0,-np.sin(FACE)]); ax=lambda f=0,t=0,r=0:RI*f+UP*t+FW*r   # its eye looks to the lower left of the drawing
r=Rig(); H=lambda x,y,z:J(x,y,z=z); S_=np.sin; TAU=2*np.pi; Z=np.zeros(3); V=lambda *q:np.array(q,float)
bx=v[(_p[:,0]>640)&(_p[:,0]<1420)&(_p[:,1]>400)&(_p[:,1]<1000)&(vk==0)]; zc=float((np.quantile(bx[:,2],.03)+np.quantile(bx[:,2],.97))/2); CB=H(1030,720,zc); print('middle of the shell',CB.round(2),'depth from',np.quantile(bx[:,2],[.03,.97]).round(2))
r.bone('root',None,[0,0,0],hold=False); r.bone('body','root',CB,H(1030,560,zc),rad=6.)
SD=dict(kL=(-1,.15,.1),kF=(-.35,.75,.6),kU=(.1,1,-.1),kR=(1,.25,.1),kB=(.1,.45,-1),kC=(.55,.8,.35)); SD={n:np.array(q,float)/np.linalg.norm(q) for n,q in SD.items()}
for n,q in SD.items(): r.bone(n,'body',CB,CB+q*.3,hold=False)   # the spikes stand in six groups; each group can sway, stand out or lie back
MO=[(650,700),(800,700),(860,760),(870,900),(900,960),(860,1030),(780,1010),(700,960),(670,860)]
r.bone('mouth','body',J(780,850,60),J(780,850,20),rad=1.,zone=MO); r.bone('eye','mouth',J(807,823,30),J(807,823,2),rad=2.,zone=[(765,823),(780,770),(807,758),(835,775),(850,823),(835,875),(807,892),(778,875)])
LG={}
def leg(n,hip,kn,an,toe,z1,z2,z3,dc=42,zh=None):
    h,k,a,t=(J(*hip,dc) if zh is None else J(*hip,z=zh)),J(*kn,dc),J(*an,dc*.8),J(*toe,10); r.bone(n+'f','body',h,k,rad=1.2,zone=z1); r.bone(n+'t',n+'f',k,a,rad=1.2,zone=z2); r.bone(n+'e',n+'t',a,t,rad=1.4,zone=z3); LG[n]=(h,k,a,t)
leg('A',(745,1000),(425,1115),(262,1665),(180,1740),[(690,960),(800,960),(800,1050),(760,1150),(720,1240),(600,1255),(480,1215),(380,1200),(370,1100),(430,1050),(560,1060),(620,1110),(690,1070)],[(300,1100),(430,1045),(480,1090),(460,1210),(400,1250),(350,1400),(355,1500),(310,1700),(210,1700),(230,1500),(260,1400),(290,1240)],[(200,1640),(300,1640),(290,1765),(140,1775),(140,1720)])
leg('B',(985,985),(845,1300),(845,1880),(780,1970),[(890,960),(960,905),(1060,1000),(1060,1080),(1000,1230),(930,1350),(770,1290),(780,1210),(880,1120)],[(770,1270),(900,1300),(930,1370),(880,1480),(870,1650),(905,1700),(905,1900),(790,1900),(770,1700),(770,1600),(715,1400)],[(790,1850),(905,1850),(895,1960),(800,2015),(700,2005),(710,1930)])
leg('C',(1400,1110),(1530,1575),(1650,1870),(1690,1935),[(1320,1070),(1380,1030),(1480,1110),(1470,1250),(1540,1420),(1610,1540),(1570,1620),(1480,1610),(1420,1560),(1430,1480),(1320,1260)],[(1440,1540),(1610,1560),(1630,1660),(1750,1850),(1620,1890),(1560,1760),(1500,1660)],[(1600,1840),(1745,1840),(1765,1940),(1690,1975),(1600,1925)])
leg('D',(1510,1180),(1720,1365),(1845,1700),(1850,1785),[(1480,1130),(1560,1100),(1610,1210),(1700,1290),(1750,1300),(1745,1400),(1680,1435),(1580,1400),(1490,1260)],[(1660,1310),(1770,1330),(1850,1560),(1905,1700),(1790,1730),(1720,1500),(1650,1430)],[(1780,1690),(1905,1690),(1915,1790),(1830,1815),(1760,1790)])
leg('E',(1070,1240),(1125,1450),(1195,1690),(1140,1735),[(1000,1180),(1090,1200),(1160,1380),(1160,1450),(1080,1480),(1040,1370)],[(1075,1430),(1180,1400),(1245,1700),(1170,1710),(1120,1570)],[(1080,1690),(1250,1670),(1255,1745),(1100,1760)],dc=34)
ro=lambda n,p,P,nn=4,k=110,d=5,**q: r.rope(n,p,[J(x,y,d) for x,y in P],n=nn,k=k,sway=.014,loose=.55,**q)
ro('bell','kL',[(500,690),(502,770),(506,900)],k=70,d=3,rad=.8,zone=[(478,705),(528,705),(560,860),(540,925),(470,925),(455,860),(480,780)])
ro('ring','Af',[(515,1215),(515,1270),(515,1325)],k=90,nn=3,d=3,rad=.8,zone=[(480,1212),(550,1212),(565,1345),(465,1345)])
ro('tag','body',[(1480,700),(1484,840),(1485,1010)],k=90,d=3,rad=.9,zone=[(1440,710),(1520,710),(1530,1035),(1435,1035)])
ro('c1','body',[(600,620),(600,820),(640,1080)],zone=[(540,600),(640,600),(640,900),(700,1050),(690,1120),(620,1110),(560,950)])
r.rope('c2','body',[H(650,1075,-.205),H(655,1170,-.215),H(656,1262,-.231),H(655,1360,-.244),H(654,1465,-.25)],n=5,k=110,sway=.014,loose=.55,zone=[(620,1238),(690,1238),(672,1485),(638,1485)])
ro('c3','body',[(1060,1150),(1050,1350),(1060,1535)],zone=[(980,1180),(1090,1190),(1110,1380),(1115,1560),(1040,1545),(1000,1380)])
ro('c4','body',[(1115,640),(1120,900),(1135,1270)],nn=5,rad=.9,zone=[(1075,640),(1165,680),(1165,1290),(1115,1290),(1090,1000)])
ro('c5','body',[(1240,1120),(1260,1350),(1270,1595)],zone=[(1190,1130),(1330,1130),(1340,1400),(1290,1605),(1250,1605),(1190,1360)])
ro('c6','body',[(1510,720),(1600,980),(1720,1265)],nn=5,zone=[(1480,560),(1560,700),(1680,950),(1760,1100),(1745,1290),(1560,1210),(1545,930)])
ro('c7','body',[(1660,770),(1700,900),(1765,1080)],zone=[(1600,720),(1700,760),(1795,1090),(1740,1095),(1640,900)])
ro('c8','body',[(1525,1010),(1530,1170),(1532,1310)],nn=3,zone=[(1500,1030),(1560,1030),(1562,1335),(1508,1335)])
ro('f1','mouth',[(790,930),(800,1010),(815,1070)],nn=3,k=160,rad=.8,zone=[(750,930),(830,930),(850,1100),(790,1080)]); ro('f2','mouth',[(850,900),(875,990),(890,1075)],nn=3,k=160,rad=.8,zone=[(835,900),(900,920),(915,1100),(860,1070)])
def spikes(W,s):
    """what stands out of the shell belongs to its group of spikes, the shell itself to the body. Small extra pieces on a spike go with the spike"""
    b_=np.arange(len(v)); dom=W.argmax(1); b_=b_[dom==s.ix['body']]; C_,R_=np.load('work/shell.npy').reshape(2,3); C_=TURN@C_; X=v[b_]-CB; q=X/np.maximum(np.linalg.norm(X,axis=1),1e-6)[:,None]; e=np.linalg.norm((v[b_]-C_)/R_,axis=1)
    a=np.clip((e-1.04)/.30,0,1); a=a*a*(3-2*a)*np.clip((q[:,1]+.45)/.25,0,1); D_=np.stack([np.exp(9*(q@d)) for d in SD.values()],1); D_/=D_.sum(1,keepdims=True); W[b_]*=(1-a)[:,None]
    for k_,n in enumerate(SD): W[b_,s.ix[n]]+=a*D_[:,k_]
    print('in the spikes',int((a>.2).sum()),'of',len(b_),'small pieces',int(((a>.2)&(vk[b_]>0)).sum()))
_X=bx-CB; RS=float(np.quantile(np.linalg.norm(_X,axis=1),.80)); print('shell radius',round(RS,2))
r.done(); W=r.weights(shells={'ragtop':'c2'},fix=[spikes])
out={n:(lambda d:d/np.linalg.norm(d))((LG[n][2]-CB)*np.array([1,0,1])) for n in LG}
def leg_to(p,n,to,ra=None,k=.55):
    h,kk,a,t=LG[n]; p.reach(n+'f',n+'t',n+'e',a+to,UP*k+out[n],1.); p.world(n+'e',Z if ra is None else ra)
def sway(p,t,w,a=1.,sz=1.,back=0.):
    """a slow current runs through the spikes, from the left side round to the right"""
    for i,(n,q) in enumerate(SD.items()): f=S_(w*t-i*1.05); p.turn(n,(ax(0,0,2.6*f)+ax(2.*S_(w*t-i*1.05-.8),0,0))*a+ax(-back,0,0)); p.s[n]=np.ones(3)*(sz+.012*f*a)
def look(p,x,y): p.move('eye',RI*x+UP*y)
PH=dict(A=0.,C=.4,E=.8,B=.6,D=.2)
Tw=2.4; ST=.38; du=.70
def step(ph,t):
    x=(t/Tw+ph)%1.
    if x<du: return FW*ST*(.5-x/du),0.
    a=(x-du)/(1-du); e=a*a*(3-2*a); return FW*ST*(-.5+e)+UP*.15*S_(np.pi*a),S_(np.pi*a)
def idle(t,p):
    # it stands like a rock in the tide: the shell rises and sinks, the spikes lean with a current that is not there
    w=TAU/6; b=S_(w*2*t); p.move('body',UP*(.012*b)+RI*.018*S_(w*t)); p.turn('body',ax(1.2*S_(w*2*t+.6),0,2.*S_(w*t))); sway(p,t,w*2); look(p,.010*float(cur(t,(0,-1.),(1.5,-1.),(1.8,1.),(3.6,1.),(3.9,.2),(5.4,.2),(5.8,-1.),(6.,-1.))),.004*b); p.s['mouth']=np.ones(3)*(1+.02*b); [leg_to(p,n,Z) for n in LG]
def walk(t,p):
    w=TAU/Tw; p.move('body',UP*(-.02+.016*S_(5*w*t*0+2*w*t+.6))+RI*.03*S_(w*t+2.2)); p.turn('body',ax(2.+1.6*S_(2*w*t),2.2*S_(w*t),3.*S_(w*t+2.2))); sway(p,t,w*2,1.3,back=3.); look(p,.006*S_(w*t),0)
    for n in LG: to,l=step(PH[n],t); leg_to(p,n,to,ax(-10*l,0,0))
def attack(t,p):
    # sinks and draws every spike in, the eye opens; heaves the whole shell forward with all spikes out, then drags back what hangs on them
    c=lambda *k:cur(t,*k); p.move('body',c((0,Z),(.85,-UP*.22-FW*.16),(.98,-UP*.20-FW*.17),(1.16,UP*.10+FW*.40),(1.30,UP*.02+FW*.42),(1.95,-UP*.20-FW*.06),(2.4,-UP*.16-FW*.04),(3.3,Z))); p.turn('body',c((0,Z),(.85,ax(-15,0,0)),(.98,ax(-16,0,0)),(1.16,ax(24,0,0)),(1.30,ax(21,0,0)),(1.95,ax(12,4,3)),(2.4,ax(6,0,0)),(3.3,Z)))
    z_=float(c((0,1.),(.85,.88),(1.0,.87),(1.14,1.20),(1.5,1.15),(1.95,1.04),(3.3,1.))); bk=float(c((0,0.),(.85,8.),(1.,8.),(1.14,-7.),(1.5,-4.),(2.0,6.),(3.3,0.)))
    for i,(n,q) in enumerate(SD.items()): p.s[n]=np.ones(3)*z_; p.turn(n,ax(-bk,0,0)+(ax(0,0,1.6*S_(t*30+i)) if .55<t<1.0 else 0))
    p.s['eye']=np.ones(3)*float(c((0,1.),(.85,1.22),(1.16,1.05),(3.3,1.))); p.s['mouth']=np.ones(3)*float(c((0,1.),(.85,1.10),(1.16,.95),(3.3,1.)))
    leg_to(p,'A',c((0,Z),(.80,Z),(1.0,FW*.12+UP*.16),(1.14,FW*.30),(1.45,FW*.30),(1.9,FW*.06),(3.3,Z)),c((0,Z),(.8,Z),(1.,ax(-22,0,0)),(1.14,Z),(3.3,Z))); leg_to(p,'B',c((0,Z),(.84,Z),(1.02,FW*.10+UP*.18),(1.16,FW*.30),(1.5,FW*.30),(1.95,FW*.05),(3.3,Z)),c((0,Z),(.84,Z),(1.02,ax(-24,0,0)),(1.16,Z),(3.3,Z))); [leg_to(p,n,c((0,Z),(1.0,Z),(1.16,FW*.03),(1.6,FW*.03),(2.1,Z),(3.3,Z))) for n in 'CDE']
def hurt(t,p):
    # the blow rings in the shell; every spike jumps out at once, and the feelers close over the eye
    c=lambda *k:cur(t,*k); p.move('body',c((0,Z),(.11,-FW*.15+UP*.03),(.36,-FW*.12-UP*.13),(.9,-UP*.03),(1.7,Z))); p.turn('body',c((0,Z),(.11,ax(-13,8,7)),(.36,ax(7,3,-6)),(.7,ax(-2,0,4)),(1.,ax(1,0,-2)),(1.7,Z)))
    for i,n in enumerate(SD): q=.012*i; p.s[n]=np.ones(3)*float(c((0,1.),(.10+q,1.24),(.30+q,.95),(.55+q,1.08),(.9+q,.99),(1.7,1.))); p.turn(n,ax(float(c((0,0.),(.1,-6.),(.35,7.),(.8,-2.),(1.7,0.))),0,3*S_(t*40+i)*np.exp(-t*5)))
    e=float(c((0,0.),(.09,1.),(.55,1.),(1.0,0.),(1.7,0.))); p.s['eye']=np.array([1-.25*e,1-.62*e,1.]); p.s['mouth']=np.ones(3)*(1-.16*e)
    leg_to(p,'A',c((0,Z),(.04,Z),(.18,-FW*.10+UP*.13),(.34,-FW*.12),(.95,-FW*.12),(1.12,-FW*.06+UP*.06),(1.32,Z))); leg_to(p,'B',c((0,Z),(.08,Z),(.24,-FW*.10+UP*.12),(.42,-FW*.12),(1.1,-FW*.12),(1.28,-FW*.06+UP*.06),(1.48,Z))); [leg_to(p,n,Z) for n in 'CDE']
def death(t,p):
    # the eye goes dull; the legs fold one after the other; the shell drops, rolls onto its side and the spikes sink like wet grass; the bell is the last thing to be still
    c=lambda *k:cur(t,*k); jt=(.1<t<.9)*ax(S_(t*43),0,S_(t*51))*1.1; rk=max(t-2.05,0.); ro_=9*np.exp(-rk*1.5)*np.cos(rk*TAU/.95)*(t>2.05)
    p.move('body',c((0,Z),(.2,-FW*.08+UP*.05),(.8,-UP*.08+RI*.04),(1.35,-UP*.34-RI*.04),(2.05,-UP*DR+FW*.04),(2.18,-UP*(DR-.03)+FW*.04),(2.32,-UP*DR+FW*.04),(5.6,-UP*DR+FW*.04))); p.turn('body',c((0,Z),(.2,ax(-9,5,4)),(.8,ax(4,0,-8)),(1.35,ax(8,-4,10)),(2.05,ax(10,-6,-9)),(2.6,ax(14,-6,-14)),(5.6,ax(14,-6,-14)))+jt+ax(0,0,ro_))
    for i,(n,d) in enumerate(SD.items()):
        q=float(c((0,0.),(.9+.16*i,0.),(2.4+.16*i,1.),(5.6,1.))); s_=np.cross(d,-UP); s_=s_/(np.linalg.norm(s_)+1e-6) if np.linalg.norm(s_)>.15 else -FW*0; p.turn(n,s_*15*q+ax(0,0,2*S_(t*38+i))*(.1<t<.8)); p.s[n]=np.ones(3)*float(c((0,1.),(.15,1.18),(.9,1.),(2.8,.93),(5.6,.92)))
    e=float(c((0,0.),(.12,.6),(.6,.1),(1.2,.1),(2.6,.62),(5.6,.66))); p.s['eye']=np.array([1.,1-e,1.]); p.s['mouth']=np.ones(3)*(1-.10*float(c((0,0.),(1.5,0.),(3.,1.),(5.6,1.))))
    for n,a_ in dict(B=.7,D=.95,A=1.1,C=.85,E=1.25).items(): q=float(c((0,0.),(a_,0.),(a_+.95,1.),(5.6,1.))); leg_to(p,n,out[n]*.20*q+UP*.015*q)
low=float(np.quantile(v[W[:,[r.ix['body']]].sum(1)>.7][:,1],.01)); DR=low-.03; print('shell above the floor',round(low,2))
OUT={}; g_=lambda t:float(np.interp(t,[1.0,1.6],[0,5.])); st=lambda t:float(np.interp(t,[1.0,1.8],[1,.14])); we=lambda t:float(np.interp(t,[2.6,4.],[0,5.]))
OUT['idle']=play(r,6.,idle,loop=True); OUT['walk']=play(r,Tw,walk,loop=True,floor=.012); OUT['attack']=play(r,3.4,attack,floor=.012); OUT['hurt']=play(r,1.8,hurt,floor=.012); OUT['death']=play(r,5.6,death,grav=g_,stiff=st,wet=we,floor=.02)
sea=[.40,.46,.40]; top=[CB+RI*x+UP*y+FW*.50 for x,y in((-.3,.25),(0,.42),(.3,.25),(0,.1))]
fx=[dict(type='puff',move='attack',n=80,t0=1.10,t1=1.26,life=.9,ats=top,at=CB,bone='body',dir=(FW*1.+UP*.35).tolist(),speed=2.0,spread=.8,rise=-1.2,size=.015,seed=2,wet=1,tone=sea),dict(type='puff',move='attack',n=10,t0=1.14,t1=1.22,life=.9,ats=[LG['A'][3]+FW*.3,LG['B'][3]+FW*.3],at=LG['B'][3],bone='root',dir=[0,.25,.3],speed=.8,spread=.8,rise=-.1,size=.10,seed=3,tone=[.40,.38,.33]),
 dict(type='puff',move='hurt',n=50,t0=.03,t1=.16,life=.9,ats=top,at=CB,bone='body',dir=(FW*.6+UP*.6).tolist(),speed=1.7,spread=.9,rise=-1.3,size=.013,seed=5,wet=1,tone=sea),dict(type='puff',move='death',n=14,t0=2.0,t1=2.15,life=1.3,at=[0,.05,.1],bone='root',dir=[0,.25,.2],speed=1.1,spread=1.1,rise=-.05,size=.14,seed=6,tone=[.40,.38,.33])]
save(r,OUT,dict(step=(ST/(du*Tw)*FW),close=[float(H(807,823,0)[0]),float(H(807,823,0)[1])],fx=fx,pulse=.14,glow=dict(attack=[[0,0.],[.85,1.],[1.2,1.],[1.7,.25],[3.3,0.]],hurt=[[0,0.],[.07,.7],[.2,-.7],[.6,-.7],[1.1,0.]],death=[[0,0.],[.15,.9],[.6,.1],[.95,.5],[1.6,.0],[2.2,-1.],[5.6,-1.]])))
film(r,OUT,moves=['walk','attack','hurt','death'],times=dict(walk=[0,.4,.8,1.2,1.6,2.0],attack=[.4,.9,1.08,1.18,1.6,2.1],hurt=[.05,.12,.3,.6,.9,1.2],death=[.25,1.0,1.5,2.05,2.6,5.4]),cam=(float(os.environ.get('CAMY',-14)),8)); tick('looked')
