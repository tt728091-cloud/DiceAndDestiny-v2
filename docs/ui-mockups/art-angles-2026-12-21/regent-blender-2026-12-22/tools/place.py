"""Decide where chains, weights, shackles, barnacles, rope and net cords go. -> work/place.npz / place.json"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from rg import *; from sdf import *; import json
from scipy.spatial import cKDTree
J=json.load(open(R+'/work/joints.json')); CM=np.array(json.load(open(R+'/work/crown_m.json'))); sp=json.load(open(R+'/work/roots.json')); g=np.random.default_rng(12); A=lambda *a:np.array(a,float)
I=[]  # (mesh, 4x4, group, order)
def mat(p,x,z,s=1.):
    z=z/np.linalg.norm(z); x=x-z*(x@z); x/=np.linalg.norm(x); M=np.eye(4); M[:3,0]=x*s; M[:3,1]=np.cross(z,x)*s; M[:3,2]=z*s; M[:3,3]=p; return M
S,E,W=[A(*x) for x in J['arm'][1:]]; chains=[]
def chain(name,p,L,w,parent,s=1.,yaw=0.,sway=(0,0)):
    pit=.0235*s; n=int(L/pit); p=np.array(p,float); c=math.cos(yaw);k=math.sin(yaw); q=[]
    for i in range(n):
        z=p+A(sway[0]*i/n,sway[1]*i/n,-pit*(i+.45)); a=yaw+(math.pi/2 if i%2 else 0); I.append(('link',mat(z,A(math.cos(a),math.sin(a),0),A(-sway[0]/n,-sway[1]/n,pit),s),name,i)); q.append(z)
    e=p+A(sway[0],sway[1],-pit*(n+.05)); I.append((w,mat(e,A(c,k,0),A(0,0,1),s if s!=1 else g.uniform(.95,1.15)),name,n)); chains.append(dict(name=name,p=p.tolist(),end=e.tolist(),n=n,pit=pit,parent=parent,s=s))
fa=(W-E)/np.linalg.norm(W-E)
for sg,nm in((1,'L'),(-1,'R')):
    M=A(sg,1,1); c=(W-fa*.085)*M; ax=fa*M; I.append(('cuff',mat(c,A(0,0,-1)-ax*(A(0,0,-1)@ax),ax,1.0),'cuff.'+nm,0))
    chain('cw'+nm,c+A(0,0,-.062),.40 if sg>0 else .30,'wA' if sg>0 else 'wD','fore.'+nm,1.,.4)
b=A(0,-.60,1.265)
for nm,deg,L,w in(('cb1',-52,.20,'wC'),('cb2',30,.30,'wB'),('cb3',-8,.13,'wD')): r=math.radians(deg); chain(nm,b+A(math.sin(r)*.235,-math.cos(r)*.235,.105),L,w,'bowl',.9,r)
for nm,t,i,L,w in(('cr1','L1',8,.22,'wB'),('cr2','R1',9,.26,'wA'),('cr3','L4',9,.26,'wD'),('cr4','R4',9,.20,'wC'),('cr5','L2',9,.16,'wC'),('cr6','R4',5,.34,'wB')):
    p=A(*sp[t]['P'][i]); r=sp[t]['r'][i]; chain(nm,p+A(0,0,-r-.004),L,w,'root.%s.%d'%(t,i),.92,g.uniform(0,3)); a=np.linspace(0,1,1)
for nm,deg,L in(('cc1',-63,.20),('cc2',66,.26),('cc3',-78,.13)):
    r=math.radians(deg); q=CM@np.append(A(math.sin(r)*.185,-math.cos(r)*.240,.004),1); chain(nm,q[:3],L,'wC' if nm!='cc2' else 'wB','crown',.62,r)
# barnacles
def load(n): d=np.load(R+f'/work/{n}.npz'); return d['v'],d['t']
def grow(n,centres,parent,M=None,nn=None):
    v,t=load(n); no=normals(v,t) if nn is None else nn
    if M is not None: v=(np.c_[v,np.ones(len(v))]@M.T)[:,:3]; no=no@M[:3,:3].T
    tr=cKDTree(v)
    for c,rad,cnt,smin,smax in centres:
        idx=tr.query_ball_point(c,rad); 
        if not idx: print('none near',n,c); continue
        idx=np.array(idx); done=[]; tries=0
        while len(done)<cnt and tries<cnt*30:
            tries+=1; i=g.choice(idx); d=np.linalg.norm(v[i]-c)/rad; s=(smax-(smax-smin)*d)*g.uniform(.6,1.1)
            if g.random()<d**2*.8 or any(np.linalg.norm(v[i]-p)<(s+q)*.72 for p,q in done): continue
            z=no[i]+g.standard_normal(3)*.22; I.append(('barn%d'%g.integers(3),mat(v[i]-no[i]*s*.12,g.standard_normal(3),z,s),parent,int(i))); done.append((v[i],s))
crn=np.load(R+'/work/posed.npz')['cranium|v']; hd=A(*J['head']); o0=A(0,-.027,1.612); pit=np.radians(-6); Rx=np.array([[1,0,0],[0,np.cos(pit),-np.sin(pit)],[0,np.sin(pit),np.cos(pit)]])
EY=np.load(R+'/work/flesh.npz')['eye']
for x in(-.033,):
    c=EY*A(-1,1,1)+A(0,.010,0); f=Rx@A(x*3.5,-1,.12); f/=np.linalg.norm(f)
    for k in range(24):  # a crust bulging out of each eye socket
        a=2.4*k; r=.0072*math.sqrt(k)*1.02; u=np.cross(f,A(0,0,1)); u/=np.linalg.norm(u); w=np.cross(u,f); z=f*math.sqrt(max(.036**2-r*r,1e-5))+(u*math.cos(a)+w*math.sin(a))*r; I.append(('barn%d'%(k%3),mat(c+z*.62+f*.004,u,z+g.standard_normal(3)*.006,g.uniform(.0095,.0165)*(1.15-r*8)),'skull',k))
grow('skin',[(EY*A(-1,1,1)+A(-.02,-.02,-.045),.055,15,.004,.012),(EY+A(.03,.0,.035),.035,6,.003,.008),((W+(E-W)*.42)*A(-1,1,1),.075,16,.004,.013),(A(*J['leg'][1])*A(-1,1,1)+A(0,-.05,-.12),.10,20,.005,.016),(A(*J['leg'][2])+A(.02,-.10,-.04),.07,12,.004,.012),(A(.06,-.10,1.83),.06,12,.004,.011)],'skin')
grow('crown',[((CM@A(-.15,-.13,.03,1))[:3],.085,17,.005,.015),((CM@A(.17,.02,.05,1))[:3],.07,12,.005,.014),((CM@A(-.02,-.25,.02,1))[:3],.04,6,.004,.009)],'crown',CM)
B=np.eye(4); B[:3,3]=b; grow('bowl',[(b+A(.17,-.15,.07),.09,16,.005,.015),(b+A(-.22,-.05,.10),.06,9,.005,.012)],'bowl',B)
rc=[]
for t,i,rr,cn in(('L1',4,.10,14),('L2',6,.10,14),('L3',10,.08,12),('L4',7,.08,13),('R1',5,.10,15),('R2',7,.10,14),('R3',9,.07,9),('R4',6,.08,14),('L1',11,.06,7),('R2',12,.06,8)): p=A(*sp[t]['P'][i]); o=g.standard_normal(3); o[2]=abs(o[2]); o[1]-=.6; rc.append((p+o/np.linalg.norm(o)*sp[t]['r'][i],rr,cn,.005,.017))
grow('roots',rc,'roots')
c=np.load(R+'/work/cape_hi.npz'); cv=c['v']; cq=c['q']; cn=normals(cv,np.concatenate([cq[:,:3],cq[:,[0,2,3]]])); o=cv-A(0,-.05,0); o[:,2]=0; cn*=np.sign((cn*o).sum(1))[:,None]
sh=[]
for a,z,rr,ct in((100,1.86,.12,26),(75,1.62,.10,18),(-110,1.76,.09,16),(150,1.3,.10,14)):
    a=math.radians(a); d=A(math.sin(a),-math.cos(a),0); s=(abs(cv[:,2]-z)<.05); w=np.where(s)[0]; pr=(cv[w]-A(0,0,0))@d-3*np.abs((cv[w]@np.cross(d,A(0,0,1)))); sh.append((cv[w[np.argmax(pr)]],rr,ct,.005,.017))
import types
def growc():
    global I
    tr=cKDTree(cv)
    for c_,rad,cnt,a,bb in sh:
        idx=np.array(tr.query_ball_point(c_,rad)); done=[]
        for _ in range(cnt*30):
            if len(done)>=cnt: break
            i=g.choice(idx); d=np.linalg.norm(cv[i]-c_)/rad; s=(bb-(bb-a)*d)*g.uniform(.6,1.1)
            if g.random()<d**2*.8 or any(np.linalg.norm(cv[i]-p)<(s+q)*.72 for p,q in done): continue
            I.append(('barn%d'%g.integers(3),mat(cv[i]-cn[i]*s*.1,g.standard_normal(3),cn[i]+g.standard_normal(3)*.2,s),'cape',int(i))); done.append((cv[i],s))
growc()
grow('skin',[(A(-.055,-.27,2.47),.060,34,.004,.017),(A(.085,-.20,2.42),.055,24,.004,.015),(A(.02,-.13,2.44),.060,26,.004,.016),(A(.0,-.345,2.44),.045,12,.003,.010)],'skull')
np.savez(R+'/work/place.npz',M=np.array([i[1] for i in I]),mesh=np.array([i[0] for i in I]),grp=np.array([i[2] for i in I]),k=np.array([i[3] for i in I])); json.dump(chains,open(R+'/work/chains.json','w'),indent=0)
from collections import Counter; print('PLACE',Counter(i[0] for i in I))
