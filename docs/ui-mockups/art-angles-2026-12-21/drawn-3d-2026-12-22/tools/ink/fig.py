"""The Tall Apology: where every joint is, at rest (free body, free skeleton) and in the drawing."""
from k import *
from scipy.interpolate import CubicSpline, PchipInterpolator
unit=lambda v:np.asarray(v,float)/np.linalg.norm(v); M=A(-1,1,1)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
BJ=dict(S=A(.175,.022,1.335),E=A(.268,.007,1.135),W=A(.375,-.066,.868),H=A(.10,.03,.90),K=A(.137,.022,.437),N=A(.172,.052,.095))
SJ=dict(S=A(.183,-.016,1.423),E=A(.332,.011,1.159),W=A(.421,-.063,.927),H=A(.083,-.025,.922),K=A(.112,-.007,.496),N=A(.123,-.018,.069))
def ik(S,E0,W,a,b):  # elbow with exact bone lengths, near E0
    d=W-S; L=np.linalg.norm(d); d/=L; L=min(L,(a+b)*.995); x=(a*a-b*b+L*L)/(2*L); h=np.sqrt(max(a*a-x*x,1e-6)); p=E0-S; p=p-d*(p@d); return S+d*x+unit(p)*h
LU,LF,LT,LS=.545,.50,.72,.735
T={}
T['S.L']=A(.27,-.28,1.93); T['W.L']=A(.150,-.375,1.255); T['E.L']=ik(T['S.L'],A(.42,.09,1.52),T['W.L'],LU,LF)
T['S.R']=A(-.27,-.25,1.92); T['W.R']=A(.012,-.324,.923); T['E.R']=ik(T['S.R'],A(-.50,-.10,1.40),T['W.R'],LU,LF)
T['H.L']=A(.145,.31,1.535); T['N.L']=A(.235,.46,.165); T['K.L']=ik(T['H.L'],A(.24,-.3,.9),T['N.L'],LT,LS)
T['H.R']=A(-.145,.31,1.535); T['N.R']=A(-.20,.13,.165); T['K.R']=ik(T['H.R'],A(-.22,-.6,.9),T['N.R'],LT,LS)
YAWF={'L':16,'R':-10}      # which way the feet point
# trunk curve: rest height -> (y,z)
U=A(.70,.78,.90,1.02,1.15,1.28,1.38,1.45,1.50,1.56,1.62,1.70); C=A([.375,1.27],[.358,1.40],[.322,1.55],[.262,1.735],[.140,1.915],[-.055,2.035],[-.245,2.045],[-.40,1.985],[-.495,1.905],[-.605,1.885],[-.715,1.868],[-.86,1.835])
cs=CubicSpline(U,C); RAD=PchipInterpolator(A(.70,.90,1.02,1.15,1.28,1.38,1.45,1.52,1.70),A(1.60,1.58,1.42,1.62,1.72,1.62,1.45,1.55,1.55)); Y0=.025
TMJ=A(0,-.035,1.553); EYE=None
def jaw_open(p,deg=24):
    """rest head: drop the lower jaw"""
    a=np.radians(deg); q=p-TMJ; ln=(-q[:,1])*-.46; w=ss(.0,.016,ln-q[:,2])*ss(-.02,.05,-q[:,1])*ss(1.40,1.46,p[:,2]); c,s=np.cos(a),np.sin(a); r=np.c_[q[:,0],q[:,1]*c-q[:,2]*s,q[:,1]*s+q[:,2]*c]; return p+(r-q)*w[:,None]
def trunk(p):
    u=np.clip(p[:,2],.70,1.72); c=cs(u); t=cs(u,1); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.stack([t[:,1],-t[:,0]],1); r=RAD(u)  # n points to the back (+y at rest)
    q=np.empty_like(p); q[:,0]=p[:,0]*r; q[:,1:]=c+n*((p[:,1]-Y0)*r)[:,None]; return q
def frame(a,b,pole):
    x=unit(b-a); y=pole-x*(pole@x); y=unit(y); return np.stack([x,y,np.cross(x,y)],1)
def seg(p,a,b,pole,a2,b2,pole2,r):
    F,G=frame(a,b,pole),frame(a2,b2,pole2); k=np.linalg.norm(b2-a2)/np.linalg.norm(b-a); return a2+((p-a)@F)*A(k,r,r)@G.T
def limb(J,sd):
    """the maps for one side: rest joints J (left) -> target"""
    m=A(1,1,1) if sd=='L' else M; g=lambda n:T[n+'.'+sd]
    # poles: front of upper arm at rest is -y; elbow points back
    ab=lambda a,b,c:unit((b-(a+c)/2))  # bend direction (from the chord to the joint)
    be=ab(g('S'),g('E'),g('W')); bk=ab(g('H'),g('K'),g('N')); q=lambda v:v*m
    return dict(
     arm=lambda p,r:seg(p*m,J['S'],J['E'],A(0,1,0)*1.,q(g('S')),q(g('E')),q(be),r)*m,
     fore=lambda p,r:seg(p*m,J['E'],J['W'],A(0,1,0)*1.,q(g('E')),q(g('W')),q(be),r)*m,
     thigh=lambda p,r:seg(p*m,J['H'],J['K'],A(0,-1,0)*1.,q(g('H')),q(g('K')),q(bk),r)*m,
     shin=lambda p,r:seg(p*m,J['K'],J['N'],A(0,-1,0)*1.,q(g('K')),q(g('N')),q(bk),r)*m,
     foot=lambda p,r:foot(p*m,J,q(g('N')),YAWF[sd]*m[0],r)*m)
def foot(p,J,N,yaw,r):
    a=np.radians(yaw); Rz=A([np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]); d=p-J['N']; return N+(d*A(r*.92,r*1.12,N[2]/(J['N'][2]-J.get('floor',0.))))@Rz.T
