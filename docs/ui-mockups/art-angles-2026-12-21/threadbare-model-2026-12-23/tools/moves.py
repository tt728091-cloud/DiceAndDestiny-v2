from rigk import *
r=Rig(); hz=-.22
H=lambda x,y,z:J(x,y,z=z)
r.bone('root',None,[0,0,0],hold=False)
r.bone('hips','root',H(880,1530,-.16),H(850,1330,-.14),rad=2.4)
r.bone('spine','hips',H(850,1330,-.14),H(840,1010,-.10),rad=2.3)
r.bone('chest','spine',H(840,1010,-.10),H(860,680,-.06),rad=2.3)
r.bone('neck','chest',H(880,640,-.02),H(950,480,.12),rad=1.1)
r.bone('head','neck',H(950,480,.12),H(1060,570,.36),rad=1.7)
r.bone('jaw','head',J(945,620,40),J(1075,735,25),rad=.8,zone=dict(p=[(925,590),(990,610),(1040,650),(1120,665),(1140,780),(1000,790),(930,700)]))
r.bone('earR','head',J(880,350,20),J(745,175,10),rad=.8,zone=[(700,140),(880,250),(905,390),(840,400),(700,320)]); r.bone('earL','head',J(1110,330,20),J(1200,185,10),rad=.8,zone=[(1090,290),(1190,150),(1240,180),(1200,380),(1130,370)])
hR,wR,eR,sR=J(1060,925,15),J(850,985,25),J(330,1105,45),H(560,700,.04)
FA=dict(p=[(270,1030),(400,1010),(620,1010),(800,930),(900,880),(1130,870),(1140,1010),(1060,1080),(880,1080),(620,1140),(420,1190),(270,1190)],z=(.24,9))
r.bone('upR','chest',sR,eR,rad=1.25,zone=[(250,560),(640,520),(700,700),(640,860),(560,980),(440,1190),(230,1190)]); r.bone('foR','upR',eR,wR,rad=1.,zone=FA); r.bone('haR','foR',wR,hR,rad=1.,zone=FA)
sL,eL,wL,hL=H(1140,800,-.02),J(1345,1085,35),J(1480,660,25),J(1555,520,25); nt=J(1870,220,0)
AL=[(1080,780),(1200,740),(1420,900),(1420,560),(1640,400),(1640,700),(1500,760),(1420,1160),(1280,1140),(1060,960)]
r.bone('upL','chest',sL,eL,rad=1.2,zone=AL); r.bone('foL','upL',eL,wL,rad=1.); r.bone('haL','foL',wL,hL,rad=1.)
ne=J(1420,610,0); r.bone('needle','haL',hL,nt,rad=.55,zone=[(1370,640),(1400,570),(1520,480),(1600,430),(1900,170),(1920,220),(1620,480),(1430,660)])
kR,aR,fR=J(515,1300,60),J(650,1690,40),J(600,1860,15); kL,aL,fL=J(1440,1430,70),J(1110,1720,35),J(1420,1840,15); hpR,hpL=H(690,1520,-.08),H(1080,1540,-.10)
r.bone('thR','hips',hpR,kR,rad=1.5); r.bone('shR','thR',kR,aR,rad=1.1); r.bone('ftR','shR',aR,fR,rad=1.6)
r.bone('thL','hips',hpL,kL,rad=1.5); r.bone('shL','thL',kL,aL,rad=1.1); r.bone('ftL','shL',aL,fL,rad=1.6)
SP=[(860,1780),(900,1800),(1050,1750),(1110,1800),(1100,1860),(960,1950),(850,1940)]; r.bone('spool','root',J(900,1890,20),J(1080,1790,20),rad=1.,zone=SP)
FL=dict(p=[(900,880),(1080,1010),(1100,1100),(1080,1240),(1120,1540),(1010,1540),(960,1250),(930,1060)],z=(.12,9))
r.rope('flap','chest',[J(960,900,30),J(1000,1080,25),J(1020,1230,20),J(1030,1390,20),J(1085,1515,15)],n=5,k=260,sway=.012,rad=1.,zone=FL,loose=.35)
r.rope('rag','foR',[J(340,1150,10),J(335,1300,5),J(335,1450,5),J(335,1600,5)],n=5,k=170,sway=.02,loose=.45,zone=[(270,1150),(405,1150),(400,1640),(260,1640)])
r.rope('ragM','hips',[J(870,1430,20),J(890,1560,20),J(900,1680,20),J(912,1780,10)],n=4,k=140,sway=.015,rad=.7,zone=[(800,1440),(1050,1440),(1050,1800),(840,1800)])
th=[J(1395,632,z=.335),J(1070,924,z=.512)]; r.rope('taut','needle',th,n=5,k=900,sway=0,loose=0,hold=False,pinend='haR')
dp=[J(x,y,z=z) for x,y,z in((1108,972,.43),(1108,1040,.43),(1112,1150,.42),(1113,1260,.41),(1120,1330,.39),(1131,1410,.36),(1136,1500,.31),(1128,1600,.23),(1122,1660,.13))]; r.rope('drop','haR',dp,n=9,k=60,sway=.02,loose=.5,hold=False)
r.done()
W=r.weights(shells=dict(thread='taut',drop='drop'))
nd=nt-hL; nd/=np.linalg.norm(nd); S_=np.sin; TAU=2*np.pi
def idle(t,p):
    w=TAU/6; b=S_(w*2*t)
    p.turn('spine',ax(1.2*b,1.*S_(w*t),.6*S_(w*t+1))); p.turn('chest',ax(1.4*S_(w*2*t-.5),0,0)); p.turn('head',ax(2*S_(w*t-.4),4*S_(w*t+.3),5*S_(w*t+1.2))); p.turn('jaw',ax(3+3*S_(w*3*t),0,0)); fl=max(0,S_(w*5*t))**12; p.turn('earL',ax(0,0,-9*fl)); p.turn('earR',ax(0,0,7*max(0,S_(w*4*t+1))**12))
    u=.5-.5*np.cos(w*t); p.turn('upL',ax(-4*u,-3*u,3*u)); p.turn('foL',ax(-5*u,0,-4*u)); p.turn('haL',ax(0,0,-4*S_(w*t*2))); p.turn('upR',ax(1.5*b,0,0))
    p.reach('thR','shR','ftR',aR,FW*.8+UP-RI*.4); p.reach('thL','shL','ftL',aL,FW*.4+UP*.7+RI); p.world('ftR',[0,0,0]); p.world('ftL',[0,0,0])
Tw=1.9; ST=.46; bR,bL=aR+[.0,0,-.10],aL+[.20,0,-.02]
def step(b0,ph,t,du=.60):
    x=(t/Tw+ph)%1.
    if x<du: return b0+FW*ST*(.5-x/du),0.,0.
    a=(x-du)/(1-du); e=a*a*(3-2*a); return b0+FW*ST*(-.5+e)+UP*.20*S_(np.pi*a)**1.1,S_(np.pi*a),a
def walk(t,p):
    w=TAU/Tw; p.move('hips',UP*(.20+.035*S_(2*w*t+.6))+RI*.045*S_(w*t+.5)+FW*.02); p.turn('hips',ax(9+2*S_(2*w*t),7*S_(w*t),3.5*S_(w*t+.4))); p.turn('spine',ax(3,-5*S_(w*t),-2*S_(w*t))); p.turn('chest',ax(2+2*S_(2*w*t-.6),-5*S_(w*t-.2),-2.5*S_(w*t))); p.turn('neck',ax(-7,2*S_(w*t),0)); p.turn('head',ax(-6-3*S_(2*w*t-.9),3*S_(w*t-.4),4*S_(w*t))); p.turn('jaw',ax(5+4*S_(2*w*t),0,0))
    for s,b0,ph in(('R',bR,0.),('L',bL,.5)): q,li,a=step(b0,ph,t); p.reach('th'+s,'sh'+s,'ft'+s,q,(FW*.45+UP*.6+RI*1.) if s=='L' else (FW+UP*.5-RI*.35)); p.world('ft'+s,ax(26*li*(1 if a<.5 else -.35)*(1 if a<.5 else 1),0,0))
    p.turn('upL',ax(5*S_(w*t+.5),0,4*S_(2*w*t))); p.turn('foL',ax(-4*S_(2*w*t+.3),0,3*S_(w*t))); p.turn('upR',ax(-3*S_(w*t),0,0)); p.move('spool',FW*.05*S_(w*t)+RI*.0)
def attack(t,p):
    # draws the needle back over the shoulder, lunges and drives it in, twice, then hauls the thread tight
    c=lambda *k:cur(t,*k); z=np.zeros(3)
    p.move('hips',c((0,z),(.7,UP*.05-FW*.10),(.86,UP*.30+FW*.34),(1.05,UP*.26+FW*.36),(1.28,UP*.24+FW*.20),(1.44,UP*.30+FW*.42),(1.65,UP*.28+FW*.42),(2.1,UP*.18+FW*.08),(3.0,z)))
    p.turn('hips',c((0,z),(.7,ax(-9,10,0)),(.86,ax(17,-12,0)),(1.05,ax(16,-12,0)),(1.28,ax(6,2,0)),(1.44,ax(20,-14,0)),(1.65,ax(18,-12,0)),(2.1,ax(-6,8,0)),(3.0,z)))
    p.turn('chest',c((0,z),(.7,ax(-9,14,4)),(.86,ax(12,-16,-4)),(1.05,ax(10,-14,-4)),(1.28,ax(-2,6,0)),(1.44,ax(13,-18,-4)),(1.65,ax(11,-15,0)),(2.1,ax(-10,10,0)),(3.0,z)))
    p.turn('head',c((0,z),(.7,ax(14,-14,-8)),(.86,ax(-20,8,4)),(1.65,ax(-18,8,4)),(2.1,ax(6,-6,-10)),(3.0,z))); p.turn('jaw',ax(float(c((0,3.),(.6,2.),(.84,30.),(1.65,26.),(2.1,8.),(3.,3.))),0,0)); [p.turn(e,ax(0,0,k_*float(c((0,0.),(.7,14.),(.9,24.),(1.7,20.),(2.3,0.))))) for e,k_ in(('earL',-1),('earR',1))]
    m=float(c((0,0.),(.62,1.),(2.2,1.),(2.9,0.))); hb=wL; back=np.array([.62,1.62,-.10]); f1=np.array([.22,1.12,1.06]); mid=np.array([.40,1.40,.62]); pull=np.array([.72,1.62,.30]); q=c((0,hb),(.70,back),(.84,f1),(1.02,f1+[0,-.02,.02]),(1.28,mid),(1.42,f1+[-.05,-.12,.08]),(1.65,f1+[-.05,-.12,.08]),(2.05,pull),(2.95,hb)); p.reach('upL','foL','haL',q,RI*1.+UP*-.6-FW*.2,m)
    d=c((0,nd),(.60,np.array([.25,.45,.86])),(.84,np.array([-.10,-.18,1.])),(1.05,np.array([-.10,-.18,1.])),(1.28,np.array([.0,.10,1.])),(1.42,np.array([-.08,-.30,1.])),(1.65,np.array([-.08,-.30,1.])),(2.05,np.array([.45,.55,.7])),(2.95,nd)); p.aim('haL',nd,d); p.wm['haL']=m
    p.turn('upR',c((0,z),(.7,ax(-10,0,-6)),(.86,ax(8,-6,6)),(1.65,ax(8,-6,6)),(2.05,ax(14,10,-10)),(3.,z))); p.turn('foR',c((0,z),(1.65,z),(2.05,ax(8,14,0)),(3.,z)))
    sf=c((0,z),(.72,z),(.88,FW*.10),(2.2,FW*.10),(2.9,z)); p.reach('thR','shR','ftR',aR+sf,FW*.8+UP-RI*.4); p.reach('thL','shL','ftL',aL,FW*.6+UP*.7+RI*.8); p.world('ftR',[0,0,0]); p.world('ftL',[0,0,0])
def hurt(t,p):
    c=lambda *k:cur(t,*k); z=np.zeros(3)
    p.move('hips',c((0,z),(.09,-FW*.12+UP*.03),(.3,-FW*.09-UP*.02),(.7,FW*.02),(1.3,z))); p.turn('hips',c((0,z),(.09,ax(-7,-8,5)),(.35,ax(-4,-4,2)),(.75,ax(3,2,0)),(1.3,z))); p.turn('chest',c((0,z),(.10,ax(-16,-18,9)),(.32,ax(-9,-10,5)),(.72,ax(7,4,-2)),(1.3,z)))
    p.turn('head',c((0,z),(.12,ax(-24,-26,18)),(.36,ax(6,-10,8)),(.72,ax(9,6,-3)),(1.3,z))); p.turn('jaw',ax(float(c((0,3.),(.1,28.),(.4,14.),(.9,4.),(1.3,3.))),0,0)); [p.turn(e,ax(0,0,k_*float(c((0,0.),(.12,26.),(.7,8.),(1.2,0.))))) for e,k_ in(('earL',-1),('earR',1))]
    p.turn('upL',c((0,z),(.12,ax(-16,0,14)),(.4,ax(-8,0,8)),(.8,ax(4,0,-3)),(1.3,z))); p.turn('foL',c((0,z),(.14,ax(-14,0,-10)),(.45,ax(-5,0,-4)),(1.3,z))); p.turn('upR',c((0,z),(.12,ax(-9,0,-14)),(.4,ax(-4,0,-6)),(1.3,z)))
    p.reach('thR','shR','ftR',aR,FW*.8+UP-RI*.4); p.reach('thL','shL','ftL',aL,FW*.4+UP*.7+RI); p.world('ftR',[0,0,0]); p.world('ftL',[0,0,0])
def death(t,p):
    # the thread gives: arms drop, the head goes last, it folds forward over its own knees
    c=lambda *k:cur(t,*k); z=np.zeros(3); j=(.15<t<1.3)*ax(S_(t*47),S_(t*39+1),S_(t*53))*1.1
    p.move('hips',c((0,z),(.25,-FW*.08+UP*.04),(.9,-FW*.03+UP*.02),(1.7,-UP*.03),(2.2,-UP*.05-FW*.02),(4.4,-UP*.05-FW*.02))); p.turn('hips',c((0,z),(.25,ax(-6,-5,3)),(1.,ax(0,0,0)),(1.9,ax(10,6,-6)),(2.25,ax(14,8,-8)),(4.4,ax(14,8,-8)))+j)
    p.turn('spine',c((0,z),(.25,ax(-5,0,0)),(1.1,ax(4,0,0)),(1.95,ax(22,6,-6)),(2.2,ax(27,7,-8)),(2.5,ax(25,7,-8)),(4.4,ax(26,7,-8)))); p.turn('chest',c((0,z),(.25,ax(-14,-10,5)),(1.0,ax(5,-3,0)),(1.95,ax(24,8,-6)),(2.2,ax(30,9,-8)),(2.5,ax(27,9,-8)),(4.4,ax(28,9,-8)))+j)
    p.turn('neck',c((0,z),(.3,ax(-12,0,0)),(1.2,ax(4,0,4)),(2.0,ax(14,4,8)),(2.35,ax(24,5,12)),(4.4,ax(25,5,12)))); p.turn('head',c((0,z),(.25,ax(-22,-14,10)),(1.1,ax(4,-6,16)),(2.0,ax(10,4,22)),(2.4,ax(24,6,30)),(2.7,ax(20,6,28)),(4.4,ax(22,6,29)))); p.turn('jaw',ax(float(c((0,3.),(.25,30.),(1.2,12.),(2.3,22.),(2.6,30.),(4.4,28.))),0,0)); [p.turn(e,ax(0,0,k_*float(c((0,0.),(.2,24.),(1.2,10.),(2.6,34.),(4.4,36.))))) for e,k_ in(('earL',-1),('earR',1))]
    # arms
    m=float(c((0,0.),(1.0,0.),(1.75,1.),(4.4,1.))); p.turn('upL',c((0,z),(.25,ax(-14,0,12)),(.9,ax(-4,0,4)),(1.5,z))); p.reach('upL','foL','haL',c((0,wL),(1.0,wL),(1.8,np.array([.62,.32,.52])),(2.1,np.array([.64,.13,.60])),(2.25,np.array([.64,.16,.60])),(2.5,np.array([.64,.12,.60])),(4.4,np.array([.64,.12,.60]))),RI+UP*.6,m); p.turn('upR',c((0,z),(.25,ax(-8,0,-12)),(1.2,z))); m2=float(c((0,0.),(1.1,0.),(1.9,1.),(4.4,1.))); p.reach('upR','foR','haR',c((0,wR),(1.1,wR),(2.1,np.array([-.30,.31,.76])),(4.4,np.array([-.30,.27,.78]))),-RI+UP*.5,m2)
    # the dead hand keeps its needle; it comes to lie along the ground
    p.aim('haL',nd,c((0,nd),(1.0,nd),(1.85,np.array([.55,.25,.8])),(2.12,np.array([.72,-.03,.69])),(2.25,np.array([.72,.05,.69])),(2.5,np.array([.72,-.02,.69])),(4.4,np.array([.72,-.02,.69])))); p.wm['haL']=m
    p.reach('thR','shR','ftR',aR,FW*.8+UP*.8-RI*.6); p.reach('thL','shL','ftL',aL,FW*.4+UP*.6+RI); p.world('ftR',[0,0,0]); p.world('ftL',[0,0,0])
OUT={}
OUT['idle']=play(r,6.,idle,loop=True); OUT['walk']=play(r,Tw,walk,loop=True,floor=.012); OUT['attack']=play(r,3.1,attack,floor=.012); OUT['hurt']=play(r,1.4,hurt); OUT['death']=play(r,4.6,death,grav=lambda t:float(np.interp(t,[1.3,1.6],[0,5.])),stiff=lambda t:float(np.interp(t,[1.3,1.7],[1,.12])),floor=.012,wet=lambda t:float(np.interp(t,[2.,3.5],[0,5.])))
save(r,OUT,dict(step=(ST/(.60*Tw)*FW),close=[float(H(980,560,0)[0]),float(H(980,560,0)[1])]))
film(r,OUT,moves=['walk','attack','hurt','death'],times=dict(walk=[0,.3,.6,.95,1.25,1.6],attack=[.35,.7,.86,1.28,1.45,2.05],hurt=[.05,.12,.3,.6,.9,1.2],death=[.25,1.1,1.7,2.0,2.3,4.5]),cam=(-20,5)); tick('looked')
