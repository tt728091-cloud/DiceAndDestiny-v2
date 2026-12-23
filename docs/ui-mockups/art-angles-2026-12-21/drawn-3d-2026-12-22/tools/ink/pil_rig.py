"""The spear pilgrim: joints, standing pose, bones."""
from k import *; import sys
unit=lambda v:np.asarray(v,float)/np.linalg.norm(v)
def ss(a,b,x): t=np.clip((np.asarray(x)-a)/(b-a),0,1); return t*t*(3-2*t)
M=A(-1,1,1); BJ=dict(S=A(.172,.022,1.335),E=A(.268,.007,1.135),W=A(.375,-.066,.868),H=A(.10,.03,.90),K=A(.137,.022,.437),N=A(.172,.052,.095)); LA=np.linalg.norm(BJ['E']-BJ['S']); LB=np.linalg.norm(BJ['W']-BJ['E'])
def ik(S,E0,W,a,b): d=W-S; L=np.linalg.norm(d); d/=L; L=min(L,(a+b)*.995); x=(a*a-b*b+L*L)/(2*L); h=np.sqrt(max(a*a-x*x,1e-6)); p=E0-S; p=p-d*(p@d); return S+d*x+unit(p)*h
# where the hands are: C = middle of the grip, frame columns = (back of hand, toward wrist, thumb)
HS=1.13   # hands a little large
HF={'R':np.stack([A(-1,0,0),unit(A(-.12,1,-.06)),A(0,0,1)],1)}; q=HF['R']; q[:,0]=unit(np.cross(q[:,1],q[:,2]))*1.; q[:,1]=np.cross(q[:,2],q[:,0])
HF['L']=np.stack([A(1,0,0),A(.10,.22,1),A(0,-1,.2)],1); q=HF['L']; q[:,2]=unit(q[:,2]); q[:,0]=unit(np.cross(q[:,1],q[:,2])); q[:,1]=np.cross(q[:,2],q[:,0])
HC={'R':A(-.300,-.250,1.075),'L':A(.300,-.115,.865)}; WL=A(.018,.080,0)*HS   # wrist in the hand's own frame
def handp(sd,p): p=p*HS*A(1 if sd=='L' else -1,1,1); return p@HR[sd].T+HC[sd]
# right-handed frames for both sides: mirror the model, not the frame
HR={}
for sd in 'LR': z=HF[sd][:,2]; y=HF[sd][:,1]; x=np.cross(y,z); HR[sd]=np.stack([x,y,z],1)
TJ={'S.L':BJ['S'],'S.R':BJ['S']*M}
for sd in 'LR': TJ['W.'+sd]=handp(sd,WL/HS); TJ['E.'+sd]=ik(TJ['S.'+sd],TJ['S.'+sd]+(A(.10,.25,-.25) if sd=='L' else A(-.16,.20,-.25)),TJ['W.'+sd],LA,LB)
for sd in 'LR':
    for j in 'HKN': TJ[j+'.'+sd]=BJ[j]*(A(1,1,1) if sd=='L' else M)
def rotab(a,b): a,b=unit(a),unit(b); v=np.cross(a,b); c=a@b; K=A([0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]); return np.eye(3)+K+K@K/(1+c)
def armw(q,sd):
    m=1 if sd=='L' else -1; Q=q*A(m,1,1); d=BJ['W']-BJ['E']; k=((Q-BJ['E'])@d)/(d@d); f=ss(-.16,.16,k); d=BJ['E']-BJ['S']; up=((Q-BJ['S'])@d)/(d@d); return k,f,up
def pose(q,wa):
    """rest body -> standing pose (only the arms move)"""
    o=q.copy()
    for sd in 'LR':
        m=1 if sd=='L' else -1; s=(q[:,0]*m>0)&(wa>0); Q=q[s]; k,f,up=armw(Q,sd); mm=A(m,1,1); S,E,W_=[BJ[x]*mm for x in 'SEW']; RA=rotab(E-S,TJ['E.'+sd]-TJ['S.'+sd]); d2=RA@(W_-E); RB=rotab(d2,TJ['W.'+sd]-TJ['E.'+sd])@RA
        w=wa[s]*ss(-.35,.25,up); a=(Q-S)@RA.T+TJ['S.'+sd]; b=(Q-E)@RB.T+TJ['E.'+sd]; p=a*(1-f[:,None])+b*f[:,None]; o[s]=Q*(1-w[:,None])+p*w[:,None]
    return o
SPD=A(0,0,1.); SPL=2.12; SPB=A(HC['R'][0],HC['R'][1],0.012)   # spear: butt on the floor, blade up
UB=dict(hips=.90,spine=1.03,chest=1.19,neck=1.42,head=1.49); ks=list(UB); cy=lambda z:np.interp(z,[.9,1.03,1.19,1.42,1.49,1.68],[.02,.015,.015,.0,-.025,-.05])
B={}; STR={}
def bone(n,h,t,p): B[n]=dict(h=A(*h),t=A(*t),p=p)
c_=lambda z:A(0,cy(z),z); bone('root',(0,0,0),(0,0,.2),None); us=[UB[k] for k in ks]+[1.66]
for i,k in enumerate(ks): bone(k,c_(us[i]),c_(us[i+1]),'root' if i==0 else ks[i-1])
bone('spear',SPB,SPB+SPD*SPL,'root')
for s in 'LR':
    m=1 if s=='L' else -1; g=lambda n:TJ[n+'.'+s]; bone('clav.'+s,A(.03*m,-.01,1.375),g('S'),'chest'); bone('arm.'+s,g('S'),g('E'),'clav.'+s); bone('fore.'+s,g('E'),g('W'),'arm.'+s); bone('hand.'+s,g('W'),HC[s],'fore.'+s)
    bone('thigh.'+s,g('H'),g('K'),'hips'); bone('shin.'+s,g('K'),g('N'),'thigh.'+s); bone('foot.'+s,g('N'),g('N')+A(.03*m,-.15,-.07),'shin.'+s)
def strand(n,P,anchor,kind):
    p=anchor; bs=[]
    for i in range(len(P)-1): k='%s.%d'%(n,i); bone(k,P[i],P[i+1],p); p=k; bs.append(k)
    STR[n]=dict(bones=bs,pts=np.array(P,float),anchor=anchor,kind=kind)
NC=9; CZ=A(1.29,1.09,.86,.62,.38); CA_=np.arange(NC)*2*np.pi/NC   # cloak; angle 0 = front (-y)
NR=8; RZ=A(1.00,.84,.68,.52); RA=np.arange(NR)*2*np.pi/NR            # torn skirt
def soft(fc,fr,rb):
    for i,a in enumerate(CA_): strand('c%d'%i,[fc(a,z) for z in CZ],'chest','cloak')
    for i,a in enumerate(RA): strand('r%d'%i,[fr(a,z) for z in RZ],'hips','skirt')
    strand('b0',rb,'spear','ribbon'); strand('p0',[HC['L']+A(.012*i/3,0,-.115*i) for i in range(4)],'hand.L','beads')
