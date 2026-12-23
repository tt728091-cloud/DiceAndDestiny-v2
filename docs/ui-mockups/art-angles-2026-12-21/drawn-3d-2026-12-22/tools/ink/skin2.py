import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sdf import *; import json,time; T0=time.time(); W=R+'/work/'; X=.004
d=np.load(W+'sk_b.npz'); P=lambda n:(d[n+'v'],d[n+'t']); E=np.load(W+'eyes.npy'); J=json.load(open(W+'joints.json'))
def grid(m,vox=X,hw=9): return ls(*fixdir(*m),vox,hw)
def cutell(a,L,vox=X,hw=9):
    """carve ellipsoids (centre, radii, frame) out of a solid; dense box around each"""
    g=grid(a,vox,hw)
    for c,r,Fm in L:
        r=np.asarray(r,float); m=r.max()+hw*vox; lo=np.floor((c-m)/vox).astype(int); n=int(2*m/vox)+3; D=np.zeros((n,n,n),np.float32); g.copyToArray(D,ijk=tuple(int(x) for x in lo)); I=np.stack(np.meshgrid(*[np.arange(n)+lo[i] for i in range(3)],indexing='ij'),-1)*vox-c; q=I@Fm; k=np.linalg.norm(q/r,axis=-1); e=(k-1)*r.min(); k2=.012; a_,b_=D,-e; h=np.clip(.5+.5*(a_-b_)/k2,0,1); R_=b_*(1-h)+a_*h+k2*h*(1-h); g.copyFromArray(np.clip(np.where(D>=hw*vox*.99,D,R_),-hw*vox,hw*vox).astype(np.float32),ijk=tuple(int(x) for x in lo))
    return fixdir(*iso(g))
ell=lambda c,r,Rm=np.eye(3),n=24:(lambda s:((s[0]*np.asarray(r))@np.asarray(Rm).T+c,s[1]))(sphere((0,0,0),1.,n))
# face frame: f = the way the face looks, u = towards the crown
u=np.array([0,-.255,-.033]);u/=np.linalg.norm(u); f=np.array([0,u[2],-u[1]]); f=-f if f[2]>0 else f; F=np.stack([[1,0,0],f,u],1)
ec=E.mean(0); print('eyes',E.round(3),'face',f.round(2))
b=union([P('body'),P('bones')],X); b=close(*b,.024,.001,X)   # skin bridges the hollows between bones
hd=union([b],X)
b=cutell(b,[(e+f*.020,(.032,.045,.027),F) for e in E]+[(ec-u*.125+f*.012,(.034,.07,.050),F)])
b=union([b,P('head'),P('hands')],X)
v,t=b; np.savez(W+'skin.npz',v=v,t=t); print('SKIN',len(t),time.time()-T0)
