"""The giant's skeleton: who hangs from whom."""
from fig import *; import json
J=json.load(open(W+'joints.json')); TJ={k:A(*x) for k,x in J['T'].items()}; CT,CB=A(*J['CT']),A(*J['CB']); FN=('index','middle','ring','little','thumb')
B={}; STR={}
def bone(n,h,t,p): B[n]=dict(h=A(*h),t=A(*t),p=p)
c_=lambda u:np.r_[0,cs(u)]; UB=dict(hips=.90,spine=1.02,spine2=1.15,chest=1.28,neck=1.43,head=1.53)
bone('root',(0,0,0),(0,0,.2),None); ks=list(UB); us=[UB[k] for k in ks]+[1.66]
for i,k in enumerate(ks): bone(k,c_(us[i]),c_(us[i+1]),'root' if i==0 else ks[i-1])
HC=c_(1.62); JW=trunk(TMJ[None])[0]; bone('jaw',JW,JW+A(0,-.02,-.12),'head'); bone('cane',CB,CT,'root')
for s in 'LR':
    m=1 if s=='L' else -1; g=lambda n:TJ[n+'.'+s]; bone('clav.'+s,A(.05*m,-.20,1.97),g('S'),'chest'); bone('arm.'+s,g('S'),g('E'),'clav.'+s); bone('fore.'+s,g('E'),g('W'),'arm.'+s); q=J['F'][s]; bone('hand.'+s,g('W'),A(*q['middle'][1]),'fore.'+s)
    for f in FN: P=[A(*x) for x in q[f]]; a,b=(1,2); bone(f+'1.'+s,P[a],P[b],'hand.'+s); bone(f+'2.'+s,P[b],P[-1],f+'1.'+s)
    bone('thigh.'+s,g('H'),g('K'),'hips'); bone('shin.'+s,g('K'),g('N'),'thigh.'+s); a=np.radians(YAWF[s])*1; bone('foot.'+s,g('N'),g('N')+A(np.sin(a)*.2*1,-.2*np.cos(a),-.13),'shin.'+s)
def strand(n,P,anchor,kind):
    p=anchor; bs=[]
    for i in range(len(P)-1): k='%s.%d'%(n,i); bone(k,P[i],P[i+1],p); p=k; bs.append(k)
    STR[n]=dict(bones=bs,pts=np.array(P,float),anchor=anchor,kind=kind)
# curtain of hair: chains round the head, down to the floor
NH=10; HZ_=A(1.80,1.52,1.24,.96,.68,.40,.14)
def hairc(a,z): r=np.interp(z,[0,.14,.6,1.2,1.8],[.40,.31,.23,.185,.165]); return A(HC[0]+np.sin(a)*r,HC[1]-np.cos(a)*r*1.05-.02,z)
HA=np.linspace(-2.45,2.45,NH)   # 0 = straight ahead (-y)
for i,a in enumerate(HA): strand('h%d'%i,[hairc(a,z) for z in HZ_],'head','hair')
NR=8; RZ=A(1.46,1.26,1.06,.86); RA=np.arange(NR)*2*np.pi/NR
def add_rag(f):
    for i,a in enumerate(RA): strand('r%d'%i,[f(a,z) for z in RZ],'hips','rag')
