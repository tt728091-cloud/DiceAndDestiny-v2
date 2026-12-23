"""Chain links, hanging weights, shackles (high detail)."""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from sdf import *; import json
def lathe(pr,seg=160,sub=26):
    pr=np.array(pr,float); r=[];z=[]
    for a,b in zip(pr[:-1],pr[1:]): s=np.linspace(0,1,sub,endpoint=False); r+=list(a[0]+(b[0]-a[0])*s); z+=list(a[1]+(b[1]-a[1])*s)
    r.append(pr[-1][0]); z.append(pr[-1][1]); return tube(np.c_[np.zeros(len(z)),np.zeros(len(z)),np.array(z)+np.linspace(0,1e-6,len(z))],np.maximum(r,1e-4),seg)
def worn(v,t,vox,rough=1.):
    v,t=fixdir(*iso(ls(v,t,vox,4),0.)); X=v.astype(np.float64); n=normals(v,t); w=worley(X,F(260),3)[:,0]
    d=-np.clip(.40-w,0,1)*np.clip(fbm(X,F(40),3,4)+.25,0,1)*.0030*rough+fbm(X,F(55),3,5)*.0011*rough+fbm(X,F(420),2,6)*.00018; return (v+n*d[:,None]).astype(np.float32),t
S=lambda n,m:(np.savez(R+f'/work/{n}.npz',v=m[0],t=m[1]),print('ORN',n,len(m[0])))
# link: long stadium ring, hangs along -z from its own centre
a=np.linspace(0,2*np.pi,90); L,w=.0125,.0088; P=np.c_[w*np.sign(np.cos(a))*np.abs(np.cos(a))**.9,0*a,(L*np.clip(np.sin(a)*1.6,-1,1)+w*.62*np.sin(a))]; S('link',worn(*tube(P,.0036,28),.0006,.7))
ring=lambda y,z0,r=.0085,k=.0028:tube(np.c_[r*np.cos(a),0*a+y,z0+r*np.sin(a)],k,20)
# weights hang from z=0
S('wA',worn(*join([ring(0,-.006),lathe([(.004,-.012),(.012,-.016),(.012,-.024),(.030,-.034),(.041,-.055),(.041,-.068),(.030,-.090),(.014,-.100),(.014,-.108),(.019,-.112),(.019,-.150),(.014,-.156),(.017,-.166),(.010,-.190),(.0008,-.232)])]),.0010))
S('wB',worn(*join([ring(0,-.006),lathe([(.004,-.012),(.010,-.016),(.010,-.022),(.026,-.030),(.034,-.048),(.026,-.066),(.009,-.074),(.009,-.082),(.030,-.104),(.034,-.108),(.010,-.150),(.006,-.158),(.010,-.166),(.0008,-.196)],8)]),.0010))
S('wC',worn(*join([ring(0,-.006),lathe([(.004,-.012),(.016,-.016),(.018,-.026),(.018,-.074),(.022,-.078),(.022,-.086),(.012,-.094),(.0008,-.126)],6)]),.0010))
# drowned bell
S('wD',worn(*join([ring(0,-.006),lathe([(.004,-.012),(.012,-.016),(.022,-.024),(.026,-.050),(.034,-.074),(.046,-.090),(.047,-.096),(.041,-.096),(.029,-.074),(.021,-.050),(.016,-.030),(.001,-.028)]),tube([(0,0,-.03),(0,0,-.10)],.003,12),sphere((0,0,-.104),.0095,16)]),.0010))
# shackle: two hinged halves with a bolt, hole along z
q=np.linspace(0,2*np.pi,160); prof=[]; H=.034
v,t=lathe([(.050,-H/2),(.0555,-H/2),(.0575,-H/2+.004),(.0555,-H/2+.008),(.0555,H/2-.008),(.0575,H/2-.004),(.0555,H/2),(.050,H/2)],200,16); 
def tor(pr,seg=200):
    pr=np.array(pr,float); n=len(pr); th=np.linspace(0,2*np.pi,seg,endpoint=False); v=np.stack([pr[None,:,0]*np.cos(th)[:,None],pr[None,:,0]*np.sin(th)[:,None],np.broadcast_to(pr[None,:,1],(seg,n))],-1).reshape(-1,3); i,j=np.meshgrid(np.arange(seg),np.arange(n),indexing='ij'); A=lambda i,j:(i%seg)*n+j%n; f=np.stack([A(i,j),A(i+1,j),A(i+1,j+1),A(i,j+1)],-1).reshape(-1,4); return fixdir(v.astype(np.float32),np.concatenate([f[:,:3],f[:,[0,2,3]]]).astype(np.int32))
def box(c,s,b=.0015):
    import itertools; c=np.array(c,float); s=np.array(s,float); P=np.array(list(itertools.product((-1,1),repeat=3)),float)*s+c; f=[(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)]; return fixdir(P.astype(np.float32),np.array(f,np.int32))
cu=[tor([(.044,-H/2),(.050,-H/2),(.0530,-H/2+.004),(.050,-H/2+.009),(.050,H/2-.009),(.0530,H/2-.004),(.050,H/2),(.044,H/2)]),box((.056,0,0),(.011,.0045,.012)),box((-.055,0,0),(.008,.010,.015)),tube([(.058,-.013,0),(.058,.013,0)],.0055,14)]+[sphere((.0505*np.cos(x),.0505*np.sin(x),0),.0052,12) for x in np.linspace(.5,2.64,5)]+[sphere((.0505*np.cos(x),-.0505*np.sin(x),0),.0052,12) for x in np.linspace(.5,2.64,5)]+[tube(np.c_[0*a,-.058+.0*a-.010*np.cos(a),.010*np.sin(a)],.0032,16)]
S('cuff',worn(*join(cu),.0010))
