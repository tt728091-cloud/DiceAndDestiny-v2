"""skeleton and moves. Feet stay on the stone, the far hand stays on the cane; everything else is moved by hand-set curves."""
from bk import *; from scipy.spatial.transform import Rotation as Ro
J0=B['J']; Jn=list(B['Jn']); jp=lambda k:J0[Jn.index(k)].copy(); BN=['root']+NM+['h0','h1','h2','h3']; PAR=dict(root=None,pelvis='root',waist='pelvis',chest='waist',neck='chest',skull='neck',shN='chest',elN='shN',wrN='elN',knN_='wrN',shF='chest',elF='shF',wrF='elF',knF_='wrF',hipN='pelvis',kneeN='hipN',ankN='kneeN',hipF='pelvis',kneeF='hipF',ankF='kneeF',h0='root',h1='root',h2='root',h3='root'); HY=[1.30,.95,.60,.25]; HB=np.array([[0,0,0.]]+[jp(k) for k in NM]+[[-.38,y,.33] for y in HY]); PI=[-1 if PAR[k] is None else BN.index(PAR[k]) for k in BN]; ix={k:i for i,k in enumerate(BN)}
def hairw(X):
    """how much each hair bone holds a point of the hanging hair, by height; the floor holds the rest"""
    ys=np.array([1.42]+HY+[.09]); nm=['skull','h0','h1','h2','h3','root']; w=np.zeros((len(X),len(BN))); y=np.clip(X[:,1],ys[-1],ys[0])
    for i in range(5): t=np.clip((ys[i]-y)/(ys[i]-ys[i+1]),0,1); on=(y<=ys[i])&(y>=ys[i+1]); t=t*t*(3-2*t); w[on]=0; w[on,ix[nm[i]]]=1-t[on]; w[on,ix[nm[i+1]]]+=t[on]
    return w
def rot(a): return Ro.from_rotvec(np.radians(a)).as_matrix()
def between(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def ik(a,b,c,na,nc,Rb):
    """two bones a-b-c: new root na, new end nc; bend plane carried by Rb. returns the two turns and the new middle"""
    l1,l2=np.linalg.norm(b-a),np.linalg.norm(c-b); d=nc-na; L=np.clip(np.linalg.norm(d),abs(l1-l2)+1e-3,(l1+l2)*.9995); u=d/np.linalg.norm(d); pole=Rb@(b-(a+c)/2); pole-=u*(pole@u); pole/=np.linalg.norm(pole)+1e-9; x=(l1*l1-l2*l2+L*L)/(2*L); h=np.sqrt(max(l1*l1-x*x,0)); nb=na+u*x+pole*h; nc2=na+u*L; q1=between(Rb@(b-a),nb-na)@Rb; q2=between(q1@(c-b),nc2-nb)@q1; return q1,q2,nb,nc2
def pose(p):
    """p: dict of small numbers -> world turn and place of every bone"""
    g=lambda k,d=0.:np.asarray(p.get(k,np.zeros(3) if d is None else d),float); R={};P={}; R['root']=np.eye(3); P['root']=np.zeros(3)
    R['pelvis']=rot(g('pelvis',None)); P['pelvis']=jp('pelvis')+g('move',None); pr='pelvis'
    for k in ('waist','chest','neck','skull'): P[k]=P[pr]+R[pr]@(jp(k)-jp(pr)); R[k]=rot(g(k,None))@R[pr]; pr=k
    R['skull']=R['skull']
    for s in 'NF':
        for a,b,c,e in (('hip','knee','ank','toe'),):
            na=P['pelvis']+R['pelvis']@(jp(a+s)-jp('pelvis')); q1,q2,nb,nc=ik(jp(a+s),jp(b+s),jp(c+s),na,jp(c+s)+g('foot'+s,None),rot(g('knee'+s,None))); R[a+s],R[b+s],P[a+s],P[b+s],P[c+s]=q1,q2,na,nb,nc; R[c+s]=rot(g('toe'+s,None))
        na=P['chest']+R['chest']@(jp('sh'+s)-jp('chest')); h=g('hand'+s,None); q1,q2,nb,nc=ik(jp('sh'+s),jp('el'+s),jp('wr'+s),na,jp('wr'+s)+h,rot(g('elbow'+s,None))); R['sh'+s],R['el'+s],P['sh'+s],P['el'+s],P['wr'+s]=q1,q2,na,nb,nc; R['wr'+s]=rot(g('wrist'+s,None)); kn='kn'+s+'_'; P[kn]=nc+R['wr'+s]@(jp(kn)-jp('wr'+s)); R[kn]=rot(g('fing'+s,None))@R['wr'+s]
    top=P['skull']+R['skull']@(np.array([-.38,1.42,.33])-jp('skull'))-np.array([-.38,1.42,.33])
    for i,k in enumerate(('h0','h1','h2','h3')): f=[.93,.68,.40,.15][i]; R[k]=np.eye(3); P[k]=HB[ix[k]]+top*np.array([f,[.95,.72,.42,.14][i],f])+g('hair',None)*[.25,.7,1.,.55][i]
    return np.array([R[k] for k in BN]),np.array([P[k] for k in BN])
def curve(t,ks):
    ks=sorted(ks); 
    if t<=ks[0][0]: return np.asarray(ks[0][1],float)
    for (a,x),(b,y) in zip(ks,ks[1:]):
        if t<=b: u=(t-a)/(b-a); u=u*u*(3-2*u); return np.asarray(x,float)*(1-u)+np.asarray(y,float)*u
    return np.asarray(ks[-1][1],float)
def idle(t,T=5.):
    w=2*np.pi*t/T; s,s2,s3=np.sin(w),np.sin(w-.7),np.sin(w-1.4); b=1-np.cos(w); return dict(move=[.004*np.sin(w-.4),.007*s,.003*s2],pelvis=[0,.3*s2,.35*s],waist=[.2*s,0,-.9*s],chest=[.3*s2,.4*s3,-1.1*s2],neck=[0,.6*s3,.8*s3],skull=[.3*s3,.8*s3,.9*np.sin(w-1.9)],handN=[.003*s,.004*s2,.002*s],wristN=[0,0,1.5*s3],fingN=[0,0,2.5*s3],hair=[.006*np.sin(w-2.2),0,.005*np.sin(w-2.6)])
def add(a,b,k=1.): o=dict(a); [o.__setitem__(q,np.asarray(o.get(q,np.zeros(3)),float)+k*np.asarray(v,float)) for q,v in b.items()]; return o
def keyed(tab,T): return lambda t:add(idle(t*0+0,5.),{k:curve(t,v) for k,v in tab.items()})
Z=[0,0,0]
MOVES=dict(idle=(5.,lambda t:idle(t)),
 look=(5.0,keyed(dict(move=[(0,Z),(1.3,[.01,.015,0]),(3.4,[.01,.017,0]),(4.8,Z)],waist=[(0,Z),(1.2,[0,2,-3.]),(3.4,[0,2,-3.3]),(4.8,Z)],chest=[(.1,Z),(1.4,[0,5,-6]),(3.4,[0,5,-6.5]),(4.9,Z)],neck=[(.2,Z),(1.6,[0,5,-6]),(3.3,[0,6,-6]),(4.9,Z)],skull=[(.3,Z),(1.0,[0,-3,-1]),(1.9,[3,6,-3]),(3.2,[3,7,-3]),(4.6,Z)],fingN=[(0,Z),(1.4,[0,0,-14]),(3.3,[0,0,-12]),(4.4,Z)],hair=[(.3,Z),(1.3,[-.035,0,.01]),(2.0,[.028,0,.02]),(2.6,[.008,0,.01]),(3.4,[0,0,0]),(4.2,[.03,0,-.01]),(4.7,[-.012,0,0]),(5.0,Z)]),5.)),
 reach=(4.4,keyed(dict(move=[(0,Z),(.7,[.025,.01,-.01]),(1.6,[-.035,-.025,.035]),(2.6,[-.035,-.028,.035]),(4.2,Z)],pelvis=[(0,Z),(1.6,[0,-3,2]),(2.6,[0,-3,2]),(4.2,Z)],waist=[(0,Z),(.7,[0,3,-3]),(1.6,[2,-5,3]),(2.6,[2,-5,3]),(4.2,Z)],chest=[(0,Z),(.8,[0,5,-4]),(1.7,[3,-9,2]),(2.7,[3,-9,2]),(4.2,Z)],neck=[(.1,Z),(1.7,[0,3,-4]),(2.7,[0,3,-4]),(4.2,Z)],skull=[(.2,Z),(1.8,[0,8,-6]),(2.7,[0,8,-6]),(4.2,Z)],handN=[(0,Z),(.75,[.13,.13,.05]),(1.6,[.02,.19,.36]),(1.95,[-.05,.17,.42]),(2.6,[-.06,.155,.42]),(3.4,[.05,.11,.16]),(4.3,Z)],elbowN=[(0,Z),(1.6,[-20,-30,0]),(2.6,[-20,-30,0]),(4.2,Z)],wristN=[(0,Z),(.8,[0,0,25]),(1.7,[-50,-25,15]),(2.6,[-55,-25,15]),(4.2,Z)],fingN=[(0,Z),(.8,[0,0,16]),(1.7,[-18,0,-10]),(2.2,[-4,0,-4]),(2.6,[14,0,0]),(4.,Z)],hair=[(0,Z),(.8,[.02,0,-.01]),(1.7,[-.03,0,.025]),(2.3,[.012,0,.01]),(3.,Z),(3.8,[.015,0,0]),(4.4,Z)]),4.4)),
 bow=(5.0,keyed(dict(move=[(0,Z),(.6,[.01,.02,0]),(2.0,[.055,-.13,.0]),(3.0,[.055,-.135,.0]),(4.7,Z)],pelvis=[(0,Z),(2.,[0,0,7]),(3.,[0,0,7]),(4.7,Z)],waist=[(0,Z),(.6,[0,0,-3]),(2.,[0,0,6]),(3.,[0,0,6.5]),(4.8,Z)],chest=[(0,Z),(.7,[0,0,-4]),(2.1,[0,0,6]),(3.,[0,0,6.5]),(4.8,Z)],neck=[(0,Z),(2.2,[0,0,2]),(3.1,[0,0,3]),(4.8,Z)],handN=[(0,Z),(2.0,[-.03,-.10,.02]),(3.,[-.03,-.10,.02]),(4.7,Z)],elbowN=[(0,Z),(2.,[0,-14,0]),(3.,[0,-14,0]),(4.7,Z)],wristN=[(0,Z),(2.,[0,0,10]),(3.,[0,0,12]),(4.7,Z)],hair=[(0,Z),(1.2,[.012,0,.0]),(2.2,[-.02,0,.012]),(3.1,Z),(4.2,[.012,0,0]),(5.,Z)]),5.)),
 flinch=(2.2,keyed(dict(move=[(0,Z),(.12,[.05,.012,-.025]),(.5,[.03,-.01,-.01]),(1.1,[-.006,0,0]),(2.,Z)],pelvis=[(0,Z),(.14,[0,3,-3]),(.6,[0,1,-1]),(2.,Z)],waist=[(0,Z),(.14,[0,5,-6]),(.6,[0,1,-2]),(2.,Z)],chest=[(.02,Z),(.18,[-3,9,-8]),(.6,[0,2,-3]),(1.2,[0,-1,1]),(2.1,Z)],neck=[(.05,Z),(.22,[0,3,-4]),(.7,[0,-1,2]),(2.,Z)],skull=[(.05,Z),(.26,[3,4,-3]),(.75,[0,-4,4]),(1.3,[0,1,-1]),(2.1,Z)],handN=[(0,Z),(.16,[.09,.08,.03]),(.6,[.03,.03,.01]),(1.6,Z)],fingN=[(0,Z),(.16,[0,0,-25]),(.7,[0,0,5]),(1.6,Z)],hair=[(.05,Z),(.2,[-.05,0,.02]),(.5,[.055,0,-.02]),(.9,[-.03,0,.01]),(1.4,[.012,0,0]),(2.2,Z)]),2.2)))
def bake(fps=30):
    A={}
    for n,(T,f) in MOVES.items(): q=[pose(f(i/fps)) for i in range(int(round(T*fps))+1)]; A[n]=(np.array([a for a,_ in q]),np.array([b for _,b in q]),None)
    return A
