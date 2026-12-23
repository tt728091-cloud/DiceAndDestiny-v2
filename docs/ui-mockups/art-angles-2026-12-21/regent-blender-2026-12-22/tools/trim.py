"""Fishing net and kelp thrown over the finished robes (second cloth pass)."""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from rg import *; from sdf import *; import json, time
T0=time.time(); say=lambda *a:print('TRIM %.1f'%(time.time()-T0),*a,flush=True); clear(); frames=int(sys.argv[sys.argv.index('--')+1]); g=np.random.default_rng(3)
def thick(n,h=.005):
    d=np.load(R+f'/work/{n}.npz'); v,q=d['v'],d['q']; t=np.concatenate([q[:,:3],q[:,[0,2,3]]]); nn=normals(v,t); N=len(v)
    e=np.concatenate([q[:,[0,1]],q[:,[1,2]],q[:,[2,3]],q[:,[3,0]]]); k=np.sort(e,1); _,i,c=np.unique(k[:,0].astype(np.int64)*N+k[:,1],return_index=True,return_counts=True); b=e[i[c==1]]
    side=np.concatenate([np.stack([b[:,1],b[:,0],b[:,0]+N],1),np.stack([b[:,1],b[:,0]+N,b[:,1]+N],1)]); return np.concatenate([v+nn*h,v-nn*h]).astype(np.float32),np.concatenate([t,t[:,::-1]+N,side])
c=np.load(R+'/work/collider.npz'); rt=np.load(R+'/work/roots.npz'); v,t=join([(c['v'],c['t']),thick('cape'),thick('gown'),(rt['v'],rt['t'])]); v,t=fixdir(*iso(ls(v,t,.008,4),.004)); say('collider',len(v))
col=to_obj('col',v,t); col.modifiers.new('c','COLLISION'); col.collision.thickness_outer=.004; col.collision.cloth_friction=20
cr=np.load(R+'/work/posed.npz')['cranium|v']; cy=float((cr[:,1].min()+cr[:,1].max())/2)-.012
V=[];Q=[];pin=[];meta=[];n0=0
def add(P,quads,pins,**k):
    global n0
    V.append(P);Q.append(np.asarray(quads)+n0);pin.extend([int(x)+n0 for x in pins]); meta.append(dict(start=n0,n=len(P),**k)); n0+=len(P)
def grid(nu,nv): i,j=np.meshgrid(np.arange(nu-1),np.arange(nv-1),indexing='ij'); a=(i*nv+j).ravel(); return np.stack([a,a+1,a+nv+1,a+nv],1)
# net: hangs from the crown rim over his right shoulder and back
nu,nv=64,84; st=.020; a=np.radians(np.linspace(-62,-172,nu)); j=np.arange(nv); s=j*st
rx=.185+np.where(s<.1,s*.35,.035+(s-.1)*.52); ry=.235+np.where(s<.1,s*.3,.03+(s-.1)*.50); z=2.345-np.where(s<.1,s*.9,.09+(s-.1)*.80)
P=np.stack([np.sin(a)[:,None]*rx,cy-np.cos(a)[:,None]*ry,np.broadcast_to(z,(nu,nv))],-1).reshape(-1,3); add(P,grid(nu,nv),[i*nv for i in range(0,nu,3)],kind='net',nu=nu,nv=nv)
# kelp blades
def blade(p,d,L,w,sd):
    nl=int(L/.016); nw=5; s=np.linspace(0,1,nl); x=np.linspace(-1,1,nw); d=np.array(d,float); d/=np.linalg.norm(d); side=np.cross(d,[0,0,1.]); side/=max(np.linalg.norm(side),1e-6)
    ww=w*np.minimum(1,s*7+.25)*np.clip((1.03-s)*5,0,1)**.7; C=np.array(p)+d*(np.minimum(s*L,.05+.10*s*L))[:,None]+np.array([0,0,-1.])*(np.maximum(s*L-.03,0))[:,None]; ru=.006*np.sin(s*L*105+sd)[:,None]*np.abs(x)**2*np.sign(x)*np.minimum(1,s*5)[:,None]
    up=np.array([0,0,1.])*.8+d*.2; P=C[:,None]+side*(ww[:,None]*x)[...,None]+up*(ru*1.0)[...,None]; add(P.reshape(-1,3),grid(nl,nw),[0,1,2,3,4],kind='kelp',nl=nl,nw=nw,L=L,w=w)
for k,(deg,L,w) in enumerate([(-66,.85,.026),(-95,1.25,.036),(-150,1.45,.034),(172,1.2,.030),(128,1.5,.038),(92,1.05,.032),(70,.62,.020)]):
    b=math.radians(deg); blade((math.sin(b)*.205,cy-math.cos(b)*.258,2.36),(math.sin(b),-math.cos(b),0),L,w,k)
sp=json.load(open(R+'/work/roots.json'))
for k,(nm,i,L,w) in enumerate([('L4',9,.62,.026),('L4',13,.46,.020),('R4',8,.70,.028),('R4',12,.42,.020),('L1',7,.55,.026),('R1',9,.50,.024)]):
    p=np.array(sp[nm]['P'][i]); r=sp[nm]['r'][i]; q=np.array(sp[nm]['P'][i+1])-p; o=np.cross(q,[0,0,1.]); o/=np.linalg.norm(o); blade(p+np.array([0,0,r+.022])-o*.02,o*(1 if k%2 else -1),L,w,20+k)
for k,(deg,L,w) in enumerate([(-35,.42,.022),(28,.55,.024),(80,.36,.018)]):
    b=math.radians(deg); blade((math.sin(b)*.268,-.60-math.cos(b)*.268,1.436),(math.sin(b),-math.cos(b),0),L,w,40+k)
P=np.concatenate(V); F_=np.concatenate(Q); me=bpy.data.meshes.new('trim'); me.from_pydata(P.tolist(),[],F_.tolist()); o=bpy.data.objects.new('trim',me); bpy.context.scene.collection.objects.link(o); say('verts',len(P))
o.vertex_groups.new(name='pin').add(pin,1.,'REPLACE'); m=o.modifiers.new('c','CLOTH'); s=m.settings; s.quality=8; s.mass=.25; s.air_damping=2.5; s.tension_stiffness=30; s.compression_stiffness=14; s.shear_stiffness=2; s.bending_stiffness=.02; s.vertex_group_mass='pin'
cs=m.collision_settings; cs.distance_min=.007; cs.collision_quality=4; cs.friction=25; cs.use_self_collision=False
sc=bpy.context.scene; sc.frame_start=1; sc.frame_end=frames; m.point_cache.frame_end=frames
for fr in range(1,frames+1):
    sc.frame_set(fr)
    if fr%15==0 or fr==frames:
        e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); X=np.empty(len(e.data.vertices)*3,np.float32); e.data.vertices.foreach_get('co',X); np.savez(R+'/work/trim.npz',v=X.reshape(-1,3),q=F_,rest=P); say('frame',fr)
json.dump(meta,open(R+'/work/trim.json','w'))
