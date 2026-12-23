"""Finish the robes: clean the torn edges, make a light version, add frayed threads."""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from rg import *; from sdf import *; import time
from scipy.sparse import coo_matrix
T0=time.time(); n,tris=sys.argv[sys.argv.index('--')+1],int(sys.argv[sys.argv.index('--')+2]); d=np.load(R+f'/work/{n}.npz'); v,q=d['v'].astype(np.float64),d['q']; circ=float(d['circ']); uv=np.c_[d['u']*circ,d['l']].astype(np.float64); N=len(v)
e=np.concatenate([q[:,[0,1]],q[:,[1,2]],q[:,[2,3]],q[:,[3,0]]]); k=np.sort(e,1); key=k[:,0].astype(np.int64)*N+k[:,1]; _,i,c=np.unique(key,return_index=True,return_counts=True); b=e[i[c==1]]
# relax stair-steps along every cut, in space and in cloth coordinates together
A=coo_matrix((np.ones(len(b)*2),(np.r_[b[:,0],b[:,1]],np.r_[b[:,1],b[:,0]])),shape=(N,N)).tocsr(); deg=np.asarray(A.sum(1)).ravel(); on=deg>0; seam=np.zeros(N,bool)
if n=='gown': pass
X=np.c_[v,uv]
for it in range(6):
    m=A@X; m[on]/=deg[on][:,None]; f=.55 if it%2==0 else -.30; big=np.abs(m[:,3]-X[:,3])>.05; X=np.where((on&~big)[:,None],X+f*(m-X),X)
v,uv=X[:,:3],X[:,3:]; me=bpy.data.meshes.new(n); me.from_pydata(v.tolist(),[],q.tolist()); o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o)
lay=me.uv_layers.new(name='cloth'); li=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',li); L=uv[li].copy(); L=L.reshape(-1,4,2); wrap=(L[...,0].max(1)-L[...,0].min(1))>circ*.5; L[...,0]=np.where(wrap[:,None]&(L[...,0]<circ*.5),L[...,0]+circ,L[...,0]); lay.data.foreach_set('uv',(L.reshape(-1,2)).astype(np.float32).ravel())
m=o.modifiers.new('d','DECIMATE'); m.ratio=tris/(len(q)*2); m.use_collapse_triangulate=True; dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg).data; nv,nt=len(ev.vertices),len(ev.polygons)
lv=np.empty(nv*3,np.float32); ev.vertices.foreach_get('co',lv); lt=np.empty(len(ev.loops),np.int32); ev.loops.foreach_get('vertex_index',lt); lu=np.empty(len(ev.loops)*2,np.float32); ev.uv_layers['cloth'].data.foreach_get('uv',lu)
lv=lv.reshape(-1,3); lt=lt.reshape(-1,3); lu=lu.reshape(-1,3,2)
# frayed threads on every torn edge
g=np.random.default_rng(2); nn=normals(v.astype(np.float32),np.concatenate([q[:,:3],q[:,[0,2,3]]])).astype(float); cen={}; fq=np.concatenate([np.arange(len(q))]*4)[i[c==1]]; mid=(v[b[:,0]]+v[b[:,1]])/2; inw=v[q[fq]].mean(1)-mid; out=-inw/np.maximum(np.linalg.norm(inw,axis=1),1e-9)[:,None]
top=uv[b].mean(1)[:,1]<.12; sel=np.where((g.random(len(b))<(.42 if n=='cape' else .46))&~top)[0]; V=[];F_=[];U=[];att=[]; k0=0
for j in sel:
    Ln=float(np.clip(g.lognormal(-3.75,.75),.008,.13)); w=g.uniform(.0007,.0015); p=mid[j]-out[j]*.004; dr=out[j]+g.standard_normal(3)*.38; dr/=np.linalg.norm(dr); s=np.linspace(0,1,5); P=p+dr*(s*Ln*.75)[:,None]+np.array([0,0,-1.])*(s**1.7*Ln*.75)[:,None]+g.standard_normal(3)*(.10*Ln*np.sin(s*np.pi))[:,None]
    sd=np.cross(dr,nn[b[j,0]]); sd/=max(np.linalg.norm(sd),1e-6); W=(w*(1-.65*s))[:,None]
    for z in((sd if j%2 else nn[b[j,0]]),):
        V.append(np.stack([P-z*W,P+z*W],1).reshape(-1,3)); a=np.arange(4)*2+k0; F_.append(np.concatenate([np.stack([a,a+1,a+3],1),np.stack([a,a+3,a+2],1)])); vo=.80+.16*g.random(); U.append(np.stack([np.repeat(s*Ln*6+g.random(),2),np.tile([vo,vo+.02],5)],1)); att.append(np.full(10,b[j,0])); k0+=10
V=np.concatenate(V).astype(np.float32);F_=np.concatenate(F_);U=np.concatenate(U).astype(np.float32); at=np.concatenate(att)
np.savez(R+f'/work/{n}_hi.npz',v=v.astype(np.float32),q=q,uv=L.reshape(-1,2).astype(np.float32),circ=circ,vuv=uv.astype(np.float32)); np.savez(R+f'/work/{n}_low.npz',v=lv,t=lt,uv=lu,circ=circ); np.savez(R+f'/work/{n}_thr.npz',v=V,t=F_,uv=U,att=v[at].astype(np.float32),auv=uv[at].astype(np.float32)); print('CM',n,len(q)*2,'->',nt,'threads',len(sel),len(F_),'%.0fs'%(time.time()-T0))
