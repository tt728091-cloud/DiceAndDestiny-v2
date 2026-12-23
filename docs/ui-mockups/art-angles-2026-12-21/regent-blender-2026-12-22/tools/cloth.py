"""Real cloth simulation: hooded cape and gown fall over the posed body."""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from rg import *; from sdf import *; import json, time
T0=time.time(); say=lambda *a:print('CLOTH %.1f'%(time.time()-T0),*a,flush=True)
args=sys.argv[sys.argv.index('--')+1:]; which=args[0]; dx=float(args[1]); frames=int(args[2]); clear()
c=np.load(R+'/work/collider.npz'); col=to_obj('col',c['v'],c['t']); 
m=col.modifiers.new('c','COLLISION'); col.collision.thickness_outer=.004; col.collision.cloth_friction=12; col.collision.damping=.6
cr=np.load(R+'/work/posed.npz')['cranium|v']; cy=float((cr[:,1].min()+cr[:,1].max())/2)
g=np.random.default_rng(5 if which=='cape' else 9)
def build(nu,nl,Lmax,pos,closed):
    """grid (u around, l down). pos(u,l)->xyz"""
    u=np.linspace(0,1,nu,endpoint=not closed); l=np.arange(nl)*Lmax/(nl-1); U,Lw=np.meshgrid(u,l,indexing='ij'); return U,Lw,pos(U,Lw)
if which=='cape':
    op=np.radians(33); hem=2.02
    def pos(U,L_):
        a=op+(2*np.pi-2*op)*U; s=np.sin(a);co=np.cos(a)  # a=0 is front (-y)
        q=L_; rx=.158+np.where(q<.10,q*.18,.018+np.minimum(q-.10,.75)*.60+np.clip(q-.85,0,9)*.10); ry=.206+np.where(q<.10,q*.10,.010+np.minimum(q-.10,.75)*.50+np.clip(q-.85,0,9)*.10)
        rip=.020*np.clip(q-.05,0,.6)/.6*np.sin(U*2*np.pi*23+2*np.sin(U*17))+.03*np.clip(q-.2,0,1)*np.sin(U*2*np.pi*9+1)
        z=2.335-.02*np.cos(a)-np.where(q<.10,q*.98,.098+(q-.10)*.86); back=.10*np.clip(q-.25,0,1)
        return np.stack([(rx+rip)*s,cy-.012-(ry+rip)*co+back,z],-1)
    nu=int(2*np.pi*.62/dx); closed=False
else:
    hem=1.36
    def pos(U,L_):
        a=2*np.pi*U; q=L_; rip=.016*np.clip(q*3+.25,0,1)*np.sin(a*30+1.5*np.sin(a*5)); rx=.168+q*.26; ry=.138+q*.25
        return np.stack([(rx+rip)*np.sin(a),-.012-(ry+rip)*np.cos(a),1.405-q*.965],-1)
    nu=int(2*np.pi*.33/dx); closed=True
nl=int(hem/dx); U,Lw,X=build(nu,nl,hem,pos,closed)
# ---- how it is torn: ragged hem, long rips, moth holes (all in cloth space)
circ=2*np.pi*(.55 if which=='cape' else .30); S=U*circ
wrap=circ/(2*np.pi); Q=np.stack([np.cos(U*2*np.pi)*wrap,np.sin(U*2*np.pi)*wrap,Lw],-1).reshape(-1,3); N=lambda f,o,s:fbm(Q,F(*f),o,s).reshape(U.shape)
if which=='cape':
    a=np.degrees(op)+(360-2*np.degrees(op))*U; fr=np.minimum(a,360-a)
    edge=np.interp(fr,[33,50,75,110,150,180],[.70,.96,1.28,1.42,1.68,1.86])
else: edge=np.interp(np.minimum(U,1-U)*360,[0,40,90,180],[1.02,1.00,.95,1.08])
edge=edge+N((7,7,.01),3,1)*.24+N((40,40,.01),3,2)*.075; cut=(edge-Lw)          # >0 keeps
rips=[]
for k in range(34 if which=='cape' else 28):
    u0=g.uniform(.03,.97) if which=='cape' else (k+g.uniform(-.3,.3))/28; e=np.interp(u0,U[:,0],edge[:,0]); ln=g.uniform(.15,.80)*(1 if which=='cape' else 1.0); w=g.uniform(.006,.020)*(1.0 if which=='cape' else 1.1)
    path=u0*circ+.05*np.sin(Lw*g.uniform(4,9)+g.uniform(0,6))+N((1,1,18),2,30+k)*.05; up=e-ln; d=np.abs(S-path)-w*np.clip((Lw-up)/ln,0,1)**.7; d=np.where(Lw<up,.05,d); cut=np.minimum(cut,d)
for k in range(30 if which=='cape' else 16):
    u0=g.uniform(.02,.98); l0=g.uniform(.45,.95)*np.interp(u0,U[:,0],edge[:,0]); r=g.uniform(.008,.038); d=np.hypot((S-u0*circ)*1.5,(Lw-l0)*.72)-r*(1+1.6*N((26,26,20),3,60+k)); cut=np.minimum(cut,d)
if which=='cape': cut=np.where(Lw<.30,np.maximum(cut,.05),cut)
else: cut=np.where(Lw<.12,np.maximum(cut,.05),cut); cut=np.where((np.minimum(U,1-U)<.16)&(Lw<.62),np.maximum(cut,.05),cut)  # front stays whole to mid thigh
idx=np.arange(nu*nl).reshape(nu,nl); ii=np.arange(nu if closed else nu-1); jj=np.arange(nl-1); I,Jx=np.meshgrid(ii,jj,indexing='ij'); I2=(I+1)%nu
f=np.stack([idx[I,Jx],idx[I,Jx+1],idx[I2,Jx+1],idx[I2,Jx]],-1).reshape(-1,4); kf=(cut.reshape(-1)[f]>-.0005).all(1)
f=f[kf]; used=np.zeros(nu*nl,bool); used[f]=True
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
n=nu*nl; _,lab=connected_components(coo_matrix((np.ones(len(f)*3,np.int8),(np.r_[f[:,0],f[:,1],f[:,2]],np.r_[f[:,1],f[:,2],f[:,3]])),shape=(n,n)),directed=False)
main=np.bincount(lab[used]).argmax(); f=f[lab[f[:,0]]==main]; used[:]=False; used[f]=True; mp=np.cumsum(used)-1; f=mp[f]
XV=X.reshape(-1,3)[used]; uu=U.reshape(-1)[used]; ll=Lw.reshape(-1)[used]
me=bpy.data.meshes.new(which); me.from_pydata(XV.tolist(),[],f.tolist()); o=bpy.data.objects.new(which,me); bpy.context.scene.collection.objects.link(o); say(which,len(XV),'verts')
vg=o.vertex_groups.new(name='pin'); pr=.030 if which=='cape' else .02; vg.add([int(i) for i in np.where(ll<=pr)[0]],1.,'REPLACE')
m=o.modifiers.new('cloth','CLOTH'); s=m.settings; s.quality=6; s.mass=.45; s.air_damping=2.2; s.tension_stiffness=28; s.compression_stiffness=22; s.shear_stiffness=8; s.bending_stiffness=.22 if which=='cape' else .16; s.tension_damping=18; s.compression_damping=18; s.shear_damping=12; s.bending_damping=.6; s.vertex_group_mass='pin'
cs=m.collision_settings; cs.use_collision=True; cs.distance_min=.0045; cs.collision_quality=3; cs.use_self_collision=True; cs.self_distance_min=.0038; cs.self_friction=8; cs.friction=14
m.point_cache.frame_start=1; m.point_cache.frame_end=frames; sc=bpy.context.scene; sc.frame_start=1; sc.frame_end=frames; sc.render.fps=24
wind=None
out=None
for fr in range(1,frames+1):
    sc.frame_set(fr)
    if fr%10==0 or fr==frames:
        e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); V=np.empty(len(e.data.vertices)*3,np.float32); e.data.vertices.foreach_get('co',V); V=V.reshape(-1,3); mv=0 if out is None else np.abs(V-out).mean(); out=V; say('frame',fr,'moving %.4f'%mv); np.savez(R+f'/work/{which}{args[3] if len(args)>3 else ""}.npz',v=V,q=f,u=uu,l=ll,circ=circ)
