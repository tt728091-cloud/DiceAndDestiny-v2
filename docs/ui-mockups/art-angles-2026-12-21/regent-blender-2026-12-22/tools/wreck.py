"""A drowned ship seen from inside, like a rib cage, plus barrels and a fallen bell. -> S/gd4/stage/wreck.glb, props.glb"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from rg import *; from sdf import *
A=lambda *a:np.array(a,float); clear(); G=S_=R+'/../gd4/stage/'
class Bag:
    def __init__(s): s.V=[];s.T=[];s.U=[];s.k=0
    def put(s,V,T,U): s.V.append(np.asarray(V,float)); s.T.append(np.asarray(T)+s.k); s.U.append(np.asarray(U,float)); s.k+=len(V)
def noise1(g,x,f,o=3):  # smooth 1-D noise
    y=np.zeros_like(x)
    for i in range(o): p=g.random(4)*6.28; y+=(np.sin(x*f*2**i+p[0])+np.sin(x*f*1.7*2**i+p[1])+np.sin(x*f*.6*2**i+p[2]))/3*.55**i
    return y
def timber(bag,P,w,h,up,g,n=70,side=6,taper=.75,brk0=0.,brk1=1.,rot=.012,twist=0.):
    """a squared beam along P. w = half width along `up`, h = half thickness. Split lengthwise, worm-eaten, ends snapped into splinters."""
    n=max(12,int(n*.72)); P=spline(np.array(P,float),n); d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; up=np.broadcast_to(np.asarray(up,float),(n,3)); u=up-d*(up*d).sum(1)[:,None]; u/=np.linalg.norm(u,axis=1)[:,None]; q=np.cross(d,u); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    if twist: a=twist*L/L[-1]; u,q=u*np.cos(a)[:,None]+q*np.sin(a)[:,None],q*np.cos(a)[:,None]-u*np.sin(a)[:,None]
    e=np.r_[-.93,np.linspace(-.72,.72,side-1),.93]; m=len(e); sq=np.concatenate([np.c_[e,np.full(m,-1)],np.c_[np.full(m,1),e],np.c_[-e,np.full(m,1)],np.c_[np.full(m,-1),-e]]); K=len(sq); per=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[sq,sq[:1]],axis=0)*[w,h],axis=1))]; sq=np.r_[sq,sq[:1]]; ang=np.arctan2(sq[:,1],sq[:,0]); ang=np.unwrap(ang)
    t=(L/L[-1])[:,None]; sc=1-(1-taper)*t; r=np.ones((n,K+1))
    pr=np.c_[np.cos(ang)*1.3,np.sin(ang)*1.3]; X=np.concatenate([np.broadcast_to(pr[None],(n,K+1,2)),np.broadcast_to((L/ max(w,.05)*.10)[:,None,None],(n,K+1,1))],-1).reshape(-1,3)+g.random(3)*50; r+=(fbm(X,F(1.2,1.2,1.),4,int(g.integers(1e4))).reshape(n,K+1))*.16
    for c in range(int(g.integers(3,7))):  # drying cracks along the grain
        a0=g.uniform(-3.1,3.1); wob=noise1(g,L,1.6)*.12; s0,s1=np.sort(g.uniform(-.1,1.1,2)); mask=np.clip((L/L[-1]-s0)*9,0,1)*np.clip((s1-L/L[-1])*9,0,1); da=np.angle(np.exp(1j*(ang[None]-a0-wob[:,None]))); r-=g.uniform(.12,.30)*np.exp(-(da/.10)**2)*mask[:,None]
    V=P[:,None]+u[:,None]*(sq[None,:,0:1]*w*(sc*r)[...,None])+q[:,None]*(sq[None,:,1:2]*h*(sc*r)[...,None])
    ref=max(w,h)
    for en,bk in((0,brk0),(1,brk1)):  # long uneven splinters
        if bk<=0: continue
        z=noise1(g,ang[:-1],2.0,4); z=(z-z.min())/np.ptp(z); z=z**1.5; z=np.r_[z,z[:1]]; ln=bk*ref*g.uniform(3.5,8.); s=(L[-1]-L if en else L)[:,None]; gap=(1-z)[None]*ln; f=np.clip((s-gap)/(ref*1.4)+.02,0,1)**.55; V=P[:,None]+(V-P[:,None])*f[...,None]
    X=V.reshape(-1,3); 
    V=X.reshape(n,K+1,3); i,j=np.meshgrid(np.arange(n-1),np.arange(K),indexing='ij'); a=(i*(K+1)+j).ravel(); T=np.concatenate([np.stack([a,a+1,a+K+2],1),np.stack([a,a+K+2,a+K+1],1)]); c0=n*(K+1); jj=np.arange(K); T=np.concatenate([T,np.stack([np.full(K,c0),jj+1,jj],1),np.stack([np.full(K,c0+1),(n-1)*(K+1)+jj,(n-1)*(K+1)+jj+1],1)])
    o=g.random(2)*4; uv=np.stack([np.broadcast_to(per[None],(n,K+1))/1.05+o[0],np.broadcast_to(L[:,None],(n,K+1))/1.9+o[1]],-1).reshape(-1,2); bag.put(np.concatenate([X,P[:1],P[-1:]]),T,np.concatenate([uv,uv[:1],uv[-1:]]))
def pipe(bag,P,r,sg=6,us=3.):
    P=np.asarray(P,float); d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; u=np.cross(d,[.13,.05,1.]); u/=np.linalg.norm(u,axis=1)[:,None]; q=np.cross(d,u); th=np.arange(sg+1)/sg*2*np.pi; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; r=np.broadcast_to(r,(len(P),)); V=P[:,None]+r[:,None,None]*(np.cos(th)[None,:,None]*u[:,None]+np.sin(th)[None,:,None]*q[:,None]); i,j=np.meshgrid(np.arange(len(P)-1),np.arange(sg),indexing='ij'); a=(i*(sg+1)+j).ravel(); bag.put(V.reshape(-1,3),np.concatenate([np.stack([a,a+1,a+sg+2],1),np.stack([a,a+sg+2,a+sg+1],1)]),np.stack([np.tile(np.arange(sg+1)/sg*r.mean()*6.28*us,len(P)),np.repeat(L*us,sg+1)],1))
def emit(n,b):
    V=np.concatenate(b.V);T=np.concatenate(b.T);U=np.concatenate(b.U); o=to_obj(n,V.astype(np.float32),T.astype(np.int32)); m=bpy.data.materials.new(n); o.data.materials.append(m); y=o.data.uv_layers.new(name='UVMap'); y.data.foreach_set('uv',U[T].astype(np.float32).ravel()); print('MESH',n,len(T)); return o
def save(f,objs):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.ops.export_scene.gltf(filepath=G+f,export_format='GLB',export_yup=True,use_selection=True,export_tangents=True); print('SAVED',f)
# ---------------------------------------------------------------- the ship. x runs along it, z up
g=np.random.default_rng(8); wood=Bag(); rope=Bag(); Ls=13.
def hull(x):  # half width and height of the frame at x
    f=1-(abs(x-.5)/(Ls*.60))**2.3; return 2.55*f+.45,3.9*f+1.9
def rib(x,q):  # q 0 keel .. 1 top; leans in like a claw
    W,H=hull(x); a=np.clip(q*1.55,0,1); y=W*np.sin(np.pi*.5*a)**.75*(1-.62*np.clip((q-.50)/.5,0,1)**1.7); return y,-1.0+H*(1.18*q**1.12)+.25
for i in range(15):
    x=-Ls/2+i*Ls/14; 
    for sd in(-1,1):
        if g.random()<.07: continue
        top=g.choice([g.uniform(.86,1.0),g.uniform(.62,.86),g.uniform(.38,.6)],p=[.55,.32,.13]); q=np.linspace(0,top,9); y,z=rib(x,q); jx=x+g.normal(0,.05)+np.cumsum(g.normal(0,.018,9)); P=np.c_[jx,sd*y,z]; w=g.uniform(.10,.135)
        timber(wood,P,w,w*1.15,(1,0,0),g,n=84,taper=.62,brk0=0,brk1=1.15,twist=g.normal(0,.12))
        if g.random()<.75:  # the second, shorter half of a doubled frame
            q0,q1=g.uniform(0,.12),top*g.uniform(.45,.8); q=np.linspace(q0,q1,7); y,z=rib(x,q); P=np.c_[np.full(7,jx.mean()+w*2.05),sd*(y+.01),z]; timber(wood,P,w*.92,w*1.05,(1,0,0),g,n=60,taper=.8,brk0=0,brk1=.9)
for sd in(-1,1):  # planks that still hang on
    for q0 in np.arange(.13,.80,.062):
        x=-Ls/2-.2
        while x<Ls/2:
            ln=g.uniform(1.3,4.8); keep=g.random()<(.80 if q0<.36 else .46 if q0<.55 else .20)
            if keep:
                xs=np.linspace(x,min(x+ln,Ls/2+.3),8); y,z=np.array([rib(a,q0) for a in xs]).T; y2,z2=np.array([rib(a,q0+.03) for a in xs]).T; sag=g.normal(0,.05)*np.linspace(0,1,8)**2-(.35*np.linspace(0,1,8)**3 if g.random()<.25 else 0); up=A(0,sd*(y2-y).mean(),(z2-z).mean()); timber(wood,np.c_[xs,sd*(y+.155),z+sag],.155,.030,up,g,n=int(24+ln*10),side=4,taper=.97,brk0=.62,brk1=.62,twist=g.normal(0,.10))
            x+=ln+g.uniform(.05,.35)
timber(wood,[(-Ls/2-.6,0,-.3),(-Ls/2+1,0,-1.0),(0,0,-1.1),(Ls/2-1,0,-1.0),(Ls/2+.6,0,.2),(Ls/2+1.3,0,2.6),(Ls/2+1.5,0,5.2)],.22,.24,(0,1,0),g,n=150,taper=.8,brk0=0,brk1=1.)
for x in(-3.6,-1.3,1.6,3.9): W,H=hull(x); y,z=rib(x,.47); timber(wood,[(x,-y,z+g.normal(0,.05)),(x,-y*.3,z+.12),(x,y*g.uniform(.0,1.),z+g.normal(.02,.06))],.10,.12,(0,0,1),g,n=60,taper=.9,brk0=.2,brk1=1.)
timber(wood,[(2.2,.25,-1.),(2.35,.1,2.5),(2.75,-.25,5.8),(3.3,-.75,9.0)],.19,.19,(1,0,0),g,n=130,side=8,taper=.55,brk0=0,brk1=1.3); timber(wood,[(2.35,-2.7,6.7),(2.6,-.3,6.35),(2.9,2.6,5.4)],.085,.085,(0,0,1),g,n=80,taper=.9,brk0=.8,brk1=.8); timber(wood,[(-1.8,.1,-1.),(-1.95,.35,1.3),(-2.35,.75,3.3)],.17,.17,(1,0,0),g,n=60,taper=.8,brk0=0,brk1=1.5)
def sag(a,b,s,r=.018): a,b=A(*a),A(*b); q=np.linspace(0,1,34)[:,None]; P=a+(b-a)*q; P[:,2]-=s*np.sin(np.pi*q[:,0]); pipe(rope,P,r,6,5.)
def rt(x,sd,q): y,z=rib(x,q); return(x,sd*y,z)
m1=(3.0,-.5,7.6); m2=(2.7,-.2,6.1)
for a,b,s in((m1,rt(-3.7,1,.9),1.3),(m1,rt(-2.8,-1,.92),1.0),(m2,rt(0.5,1,.95),.9),(m2,rt(6.,-1,.8),.5),((2.35,-2.6,6.65),rt(-.4,-1,.93),.8),((2.9,2.5,5.4),rt(4.6,1,.9),.4),(rt(-4.6,-1,.9),rt(-4.6,1,.9),1.0),(rt(-1.9,1,.93),rt(.5,-1,.9),1.3)): sag(a,b,s)
for k in range(22):  # loose ends and weed hanging from the ribs
    x=g.uniform(-6,6); sd=g.choice([-1,1]); q=g.uniform(.66,.95); p=A(*rt(x,sd,q)); l=g.uniform(.5,2.0); n=14; s=np.linspace(0,1,n); w=g.uniform(0,6); pipe(rope,np.c_[p[0]+.06*np.sin(s*5+w)*s,p[1]+.05*np.sin(s*4+w)*s,p[2]-l*s],np.linspace(.022,.006,n)*g.uniform(.7,1.3),5,5.)
def rag(p0,p1,l,seed):
    q=np.random.default_rng(seed); nx,nz=70,70; X_,Z_=np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,nz),indexing='ij'); lim=.35+.75*fbm(np.c_[X_[:,0]*3+seed,X_[:,0]*0,X_[:,0]*0],F(1.6),4,seed)+.25; p0,p1=A(*p0),A(*p1); b=p0+(p1-p0)*X_[...,None]; o=.18*np.sin(X_*7+Z_*2)*Z_+.12*np.sin(X_*19+seed)*Z_+.03*np.sin(X_*43+Z_*9); p=b+np.stack([o,o*.2,-l*Z_*np.clip(lim,.12,1)[:,None]],-1); i,j=np.meshgrid(np.arange(nx-1),np.arange(nz-1),indexing='ij'); a=i*nz+j; ho=fbm(p.reshape(-1,3),F(1.9),4,seed+3); T=np.concatenate([np.stack([a,a+nz,a+nz+1],-1).reshape(-1,3),np.stack([a,a+nz+1,a+1],-1).reshape(-1,3)]); return p.reshape(-1,3),T[(ho[T].max(1)<.38)],np.stack([X_*3,Z_*l],-1).reshape(-1,2)
sail=Bag(); sail.put(*rag((2.37,-2.5,6.60),(2.52,-.75,6.35),3.4,1)); sail.put(*rag((2.68,.3,6.15),(2.88,2.3,5.5),2.6,4)); sail.put(*rag(rt(-3.7,1,.90),rt(-2.8,1,.93),1.6,7)); sail.put(*rag(rt(1.45,-1,.92),rt(2.3,-1,.9),1.5,9))
save('wreck.glb',[emit('wood',wood),emit('rope',rope),emit('sail',sail)])
# ---------------------------------------------------------------- barrels
g=np.random.default_rng(3); st=Bag(); ir=Bag(); H_=.92
def barrel(M,open_=False,gone=(),hoops=(.10,.27,.73,.90),lid=True):
    rad=lambda s:.235+.075*np.sin(np.pi*s); ns=15
    def add(bag,f):
        b=Bag(); f(b); V=np.concatenate(b.V); V=(np.c_[V,np.ones(len(V))]@M.T)[:,:3]; bag.put(V,np.concatenate([t for t in b.T]),np.concatenate(b.U)*2.2)
    for i in range(ns):
        if i in gone: continue
        a=(i+.5)/ns*2*np.pi+g.normal(0,.01); s0,s1=0.,1.; cut=0.
        if open_ and g.random()<.45: cut=1.; s1=g.uniform(.55,.95)
        s=np.linspace(s0,s1,8); r=rad(s)+g.normal(0,.003); P=np.c_[np.cos(a)*r,np.sin(a)*r,s*H_]; add(st,lambda b:timber(b,P,.2355*np.tan(np.pi/ns)*1.12,.013,(-np.sin(a),np.cos(a),0),g,n=30,side=5,taper=1.,brk0=0,brk1=cut*.9))
    for h in hoops:
        th=np.linspace(0,2*np.pi,49); r=rad(h)+.0165; dz=g.normal(0,.012); prof=[(0,-.021),(.0045,-.019),(.0045,.019),(0,.021)]
        V=np.stack([np.stack([np.cos(th)*(r+a),np.sin(th)*(r+a),np.full(49,h*H_+z)+dz*np.cos(th+1)],1) for a,z in prof],1); i,j=np.meshgrid(np.arange(48),np.arange(3),indexing='ij'); q=(i*4+j).ravel(); T=np.concatenate([np.stack([q,q+5,q+1],1),np.stack([q,q+4,q+5],1)]); uv=np.stack([np.repeat(th*.25,4),np.tile([0,.01,.05,.06],49)],1); V=V.reshape(-1,3); V=(np.c_[V,np.ones(len(V))]@M.T)[:,:3]; ir.put(V,T,uv*3)
    for z in((.045,.955) if lid else (.045,)):
        for k in range(5): y=(k-2)*.092; l=math.sqrt(max(.232**2-y*y,.0004)); add(st,lambda b:timber(b,[(-l,y,z*H_),(0,y,z*H_),(l,y,z*H_)],.045,.010,(0,1,0),g,n=14,side=4,taper=1.,brk0=0,brk1=0))
def place(x,y,z,yaw=0,tilt=0,axis='X',s=1.): return np.array(Matrix.Translation((x,y,z))@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(tilt,4,axis)@Matrix.Scale(s,4))
barrel(place(0,0,0,.4)); barrel(place(.66,-.22,0,1.3,.05),open_=True,gone=(3,4,9),lid=False,hoops=(.10,.27,.73)); barrel(place(.34,-1.02,.30,2.2,math.pi/2,s=.94),gone=(6,),lid=False)
for k in range(9): a=g.uniform(0,6.28); r=g.uniform(.45,1.0); c=A(.45+math.cos(a)*r,-.4+math.sin(a)*r*.9,.02); b=g.uniform(0,3.1); l=g.uniform(.18,.42); timber(st,[c-A(math.cos(b),math.sin(b),0)*l/2,c+A(0,0,.006),c+A(math.cos(b),math.sin(b),0)*l/2],.04,.011,(-math.sin(b),math.cos(b),0),g,n=18,side=4,brk0=.6,brk1=.6)
bs=emit('stave',st); bi=emit('iron',ir)
# ---------------------------------------------------------------- a fallen ship's bell
be=Bag(); pr=spline(A((0,1.02),(.10,1.015),(.20,.97),(.235,.90),(.245,.78),(.262,.60),(.30,.40),(.36,.22),(.435,.09),(.485,.02),(.480,-.012),(.44,-.01),(.40,.06),(.335,.20),(.27,.40),(.23,.62),(.20,.85),(.0,.93)) if False else [(0,1.02,0),(.10,1.015,0),(.20,.97,0),(.235,.90,0),(.245,.78,0),(.262,.60,0),(.30,.40,0),(.36,.22,0),(.435,.09,0),(.485,.02,0),(.480,-.012,0),(.44,-.01,0),(.40,.06,0),(.335,.20,0),(.27,.40,0),(.23,.62,0),(.20,.85,0),(.002,.93,0)],150)[:,:2]
for z,h,w in((.83,.010,.010),(.80,.014,.012),(.56,.007,.008),(.17,.012,.010),(.135,.016,.012),(.10,.010,.010)): o=np.arange(len(pr))<82; pr[:,0]+=np.where(o,h*np.exp(-((pr[:,1]-z)/w)**2),0)
sg=128; th=np.arange(sg+1)/sg*2*np.pi; V=np.stack([pr[:,None,0]*np.cos(th)[None],pr[:,None,0]*np.sin(th)[None],np.broadcast_to(pr[:,None,1],(len(pr),sg+1))],-1); s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))]
X=V.reshape(-1,3); a_=np.arctan2(X[:,1],X[:,0]); chip=np.exp(-((a_-1.1)/.22)**2)*np.exp(-((X[:,2]+.0)/.10)**2); X=X*(1-.10*chip)[:,None]+np.c_[X[:,0]*0,X[:,0]*0,.10*chip]; X+=X/np.maximum(np.linalg.norm(X*[1,1,.2],axis=1),.05)[:,None]*(fbm(X,F(9),3,4)*.006)[:,None]*[1,1,.3]
i,j=np.meshgrid(np.arange(len(pr)-1),np.arange(sg),indexing='ij'); q=(i*(sg+1)+j).ravel(); T=np.concatenate([np.stack([q,q+sg+2,q+1],1),np.stack([q,q+sg+1,q+sg+2],1)]); uv=np.stack([np.broadcast_to(th[None]/6.283*2,(len(pr),sg+1)),np.broadcast_to(s_[:,None]/1.5,(len(pr),sg+1))],-1).reshape(-1,2); be.put(X,T,uv)
for a in(0,math.pi/2): t=np.linspace(-.15,math.pi+.15,26); pipe(be,np.c_[np.cos(t)*.085*math.cos(a),np.cos(t)*.085*math.sin(a),1.0+np.sin(t)*.15],.024,10,2.)
t=np.linspace(0,1,12); pipe(be,np.c_[.02+t*.12,t*.05,.80-t*.72],np.r_[np.full(8,.022),.05,.075,.07,.03],14,2.)
bl=emit('bell',be); bl.matrix_world=Matrix.Translation((-9,0,0)); bpy.context.view_layer.update(); save('props.glb',[bs,bi,bl])
