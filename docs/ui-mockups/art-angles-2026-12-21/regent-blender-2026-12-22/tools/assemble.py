"""Light Regent: meshes with atlas UVs, a second UV in metres for the weave, bones and weights. -> work/regent.blend"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from rg import *; from sdf import *; from layout import *; import rig,json,time,trimgeo
from mathutils import Vector,Matrix
T0=time.time(); clear(); CM=np.array(json.load(open(R+'/work/crown_m.json'))); BM=np.eye(4); BM[:3,3]=(0,-.60,1.265); L=lambda n:np.load(R+f'/work/{n}.npz'); IX=rig.IX
tr=lambda M,v:v@M[:3,:3].T+M[:3,3]
def dq(v):  # sampled for weights in float64
    return np.asarray(v,float)
parts={} # material -> list of (v, t(corner->vert), uv corner, uv2 corner, I, W)
def put(mat,v,t,uv,I,Wt,uv2=None): parts.setdefault(mat,[]).append((np.asarray(v,np.float32),np.asarray(t,np.int64),np.asarray(uv,np.float32),np.asarray(uv if uv2 is None else uv2,np.float32),np.asarray(I),np.asarray(Wt,float)))
def low(st,n):
    d=L(n+'_low'); r=SETS[st][n]; return d['v'].astype(float),d['vm'][d['f']],d['uv'][d['f']]*r[2]*.996+np.array(r[:2])+.002*r[2]
v,t,u=low('flesh','skin'); put('flesh',v,t,u,*rig.w_body(v,.018))
v,t,u=low('gore','meat'); put('gore',v,t,u,*rig.w_body(v,.014))
v,t,u=low('gore','eyes'); put('gore',v,t,u,*rig.rigid(len(v),'head'))
v,t,u=low('gore','bones'); put('gore',v,t,u,*rig.w_body(v,hard=True))
v,t,u=low('gore','head'); 
jawd=rig._T['jaw'].query(v)[0]; hd_=rig._T['head'].query(v)[0]; I=np.zeros((len(v),4),int); I[:,0]=np.where(jawd<hd_,IX['jaw'],IX['head']); w1=np.zeros((len(v),4)); w1[:,0]=1; put('gore',v,t,u,I,w1)
v,t,u=low('gore','teeth')
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
def comps(v,t): 
    q=np.unique(np.round(v,5),axis=0,return_inverse=True)[1].ravel(); n=q.max()+1; e=q[t]; c,l=connected_components(coo_matrix((np.ones(len(t)*2,np.int8),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,2]])),shape=(n,n)),directed=False); return c,l[q]
c,l=comps(v,t); I=np.zeros((len(v),4),int); a=rig._T['jaw'].query(v)[0]; b=rig._T['head'].query(v)[0]
for k in range(c): m=l==k; I[m,0]=IX['jaw'] if a[m].min()<b[m].min() else IX['head']
print('teeth jaw/head',len(np.unique(l[I[:,0]==IX['jaw']])),len(np.unique(l[I[:,0]==IX['head']]))); w1=np.zeros((len(v),4)); w1[:,0]=1; put('gore',v,t,u,I,w1)
v,t,u=low('gore','claws'); c,l=comps(v,t); Ib,Wb=rig.w_body(v,hard=True); 
for k in range(c):
    m=l==k; bs=np.bincount(Ib[m,0],Wb[m,0],minlength=len(IX)); Ib[m]=0; Wb[m]=0; Ib[m,0]=bs.argmax(); Wb[m,0]=1
put('gore',v,t,u,Ib,Wb)
v,t,u=low('metal','crown'); v=tr(CM,v); put('metal',v,t,u,*rig.rigid(len(v),'head'))
v,t,u=low('metal','bowl'); v=tr(BM,v); put('metal',v,t,u,*rig.rigid(len(v),'bowl'))
RS=[k for k in rig.STR if rig.STR[k]['kind']=='root']; v,t,u=low('roots','roots'); 
from scipy.spatial import cKDTree
rh=np.load(R+'/work/roots.npz'); idr=rh['id'][cKDTree(rh['v'][::4]).query(v,workers=-1)[1]*4].astype(int); SN=['t'+k for k in rig.SP]
# away from the trunk each point belongs to the tentacle whose own surface it lies on, not to whichever centre line is nearest
from scipy.interpolate import interp1d
sd=np.full((len(v),len(SN)),9.); fr=np.linalg.norm(v[:,:2]-[0,.08],axis=1)>.26
for k,q in enumerate(rig.SP.values()):
    P_=np.array(q['P'],float); r_=np.array(q['r'],float) if isinstance(q['r'],list) else np.linspace(q['r'],.007,len(P_))
    for i in range(len(P_)-1):
        d_=P_[i+1]-P_[i]; w_=np.clip((v[fr]-P_[i])@d_/(d_@d_),0,1); sd[fr,k]=np.minimum(sd[fr,k],np.linalg.norm(v[fr]-P_[i]-w_[:,None]*d_,axis=1)-(r_[i]*(1-w_)+r_[i+1]*w_))
n_=sd.argmin(1); ch=fr&(n_!=idr)&(sd[np.arange(len(v)),np.minimum(idr,len(SN)-1)]-sd.min(1)>.004); print('tentacle points given back to their own arm:',ch.sum()); idr=np.where(ch,n_,idr)
Ir=np.zeros((len(v),4),int); Wr_=np.zeros((len(v),4))
for k in np.unique(idr): m=idr==k; Ir[m],Wr_[m]=rig.w_strand(v[m],[SN[k]])
# where two tentacles touch, the sculpt fused them: cut them apart and close both skins, or the skin stretches when they part
ti=idr[t]; cr=(ti.min(1)!=ti.max(1)); ce=v[t].mean(1); far=np.linalg.norm(ce[:,:2]-[0,.08],axis=1); cut=cr&(far>.26); vis=cr&~cut; keep=~cut
for it in range(2):  # drop slivers left hanging on the cut
    bad=np.zeros(len(v),bool); bad[t[cut].ravel()]=True
w_=np.unique(np.round(v,6),axis=0,return_inverse=True)[1].ravel(); T_=t[keep]; U_=u[keep]; W_=w_[T_]; ed={}
for f_ in range(len(T_)):
    if not bad[T_[f_]].any(): continue
    for k in range(3): ed[(W_[f_,k],W_[f_,(k+1)%3])]=(f_,k)
loops=[]; nxt={}
for (a_,b_),(f_,k) in ed.items():
    if (b_,a_) not in ed and not ((W_==b_).any(1)&(W_==a_).any(1)).sum()>1: nxt[b_]=(a_,f_,k)
seen=set()
for s0 in list(nxt):
    if s0 in seen: continue
    lp=[];x=s0
    while x in nxt and x not in seen: seen.add(x); lp.append(nxt[x]); x=nxt[x][0]
    if len(lp)>=3: loops.append(lp)
nv=[];ni=[];nw=[];nt=[];nu=[]; k0=len(v)
for lp in loops:
    # corner (f,k) is vertex a, (f,k+1) is b; closing triangle runs b -> a -> centre
    A_=[T_[f_,k] for _,f_,k in lp]; B_=[T_[f_,(k+1)%3] for _,f_,k in lp]; uA=[U_[f_,k] for _,f_,k in lp]; uB=[U_[f_,(k+1)%3] for _,f_,k in lp]; c_=v[A_].mean(0); b0_=A_[0]; j=k0+len(nv); nv.append(c_); ni.append(Ir[b0_]); nw.append(Wr_[b0_])
    for x,y,p_,q_ in zip(B_,A_,uB,uA): nt.append((x,y,j)); nu.append((p_,q_,(p_+q_)/2*.98+uA[0]*.02 if np.linalg.norm(p_-uA[0])<.05 else (p_+q_)/2))
print('tentacles cut apart: %d faces, %d holes closed with %d faces'%(cut.sum(),len(loops),len(nt)))
v=np.concatenate([v,np.array(nv).reshape(-1,3)]); Ir=np.concatenate([Ir,np.array(ni,int).reshape(-1,4)]); Wr_=np.concatenate([Wr_,np.array(nw).reshape(-1,4)]); t=np.concatenate([T_,np.array(nt,int).reshape(-1,3)]); u=np.concatenate([U_,np.array(nu).reshape(-1,3,2)])
put('roots',v,t,u,Ir,Wr_); rtree=cKDTree(v)
# robes
def clothuv(n,uv):
    return np.stack([uv[...,0]/3.4558,uv[...,1]/2.02*.5845],-1) if n=='cape' else np.stack([uv[...,0]/3.4558,.592+uv[...,1]/1.36*.3935],-1)
cw={}
for n in('cape','gown'):
    d=L(n+'_low'); v=d['v'].astype(float); I,Wt=rig.w_cloth(n,v); put('cloth',v,d['t'],clothuv(n,d['uv']),I,Wt,d['uv']); cw[n]=I,Wt
    h=L(n+'_thr'); k=len(rig.NAMES); at=h['att'].astype(float); I,Wt=rig.w_cloth(n,at); q=np.c_[h['uv'][:,0],1-h['uv'][:,1]]; put('trim',h['v'],h['t'],q[h['t']],I,Wt)
# torn collars where the raised arms burst through the cape: the inner edge moves with the cape, the flaps with the arm
v,t,uvm,bl,bp,ka=trimgeo.collar(); I0,W0=rig.w_cloth('cape',bp.astype(float)); I1=np.zeros((len(v),4),int); W1=np.zeros((len(v),4))
for a_,n_ in enumerate(trimgeo.COL): m=ka==a_; I1[m],W1[m]=rig.w_strand(v[m].astype(float),['t'+n_])
D_=np.zeros((len(v),len(rig.NAMES))); r_=np.arange(len(v))
for k_ in range(np.asarray(I0).shape[1]): np.add.at(D_,(r_,np.asarray(I0)[:,k_]),np.asarray(W0)[:,k_]*(1-bl))
for k_ in range(4): np.add.at(D_,(r_,I1[:,k_]),W1[:,k_]*bl)
I=np.argsort(-D_,1)[:,:4]; Wt=np.take_along_axis(D_,I,1); Wt/=Wt.sum(1,keepdims=True); sh_=np.array([[.25,.45],[-.10,.45]])[ka]; put('cloth',v,t,clothuv('cape',(uvm+sh_)[t]),I,Wt,uvm[t])  # a clean patch of the painted cloth: the bake is black under the arms
# net, kelp, rope
fl=lambda u:np.c_[u[:,0],1-u[:,1]]
v,t,u=trimgeo.net(); I,Wt=rig.w_cloth('cape',v.astype(float)); put('trim',v,t,fl(u)[t],I,Wt)
v,t,u,K=trimgeo.kelp(); I=np.zeros((len(v),4),int); Wt=np.zeros((len(v),4))
for b in range(K.max()+1): m=K==b; I[m],Wt[m]=rig.w_strand(v[m].astype(float),['k%d'%b])
put('trim',v,t,fl(u)[t],I,Wt)
v,t,u,K,at=trimgeo.hair(); I,Wt=rig.w_cloth('cape',at.astype(float)); I=np.asarray(I).copy(); Wt=np.asarray(Wt).copy()
for kd,kn in((1,'k0'),(2,'k6')): m=K==kd; I[m],Wt[m]=rig.w_strand(v[m].astype(float),[kn])
m=K==3; I[m],Wt[m]=rig.rigid(int(m.sum()),'head')
put('hair',v,t,u[t],I,Wt)
v,t,u=trimgeo.rope(); I,Wt=rig.rigid(len(v),'hips'); put('trim',v,t,fl(u)[t],I,Wt)
# small solid things
pl=L('place'); cnt={}
for M,n,g in zip(pl['M'],pl['mesh'],pl['grp']):
    n=str(n);g=str(g); v,t,u=low('orn',n); v=tr(M,v); c=M[:3,3][None]
    if g.startswith('cuff'): b='fore.'+g[-1]; I,Wt=rig.rigid(len(v),b)
    elif 'c_'+g in rig.STR: i_,w_=rig.w_strand(c,['c_'+g],soft=.02); I,Wt=rig.rigid(len(v),rig.NAMES[int(i_[0,w_[0].argmax()])])
    elif g in('skull','crown'): I,Wt=rig.rigid(len(v),'head')
    elif g=='bowl': I,Wt=rig.rigid(len(v),'bowl')
    else:
        i_,w_=(rig.w_body(c,.018) if g=='skin' else (lambda q:(Ir[q],Wr_[q]))(rtree.query(c)[1]) if g=='roots' else rig.w_cloth('cape',c)); I=np.repeat(i_,len(v),0); Wt=np.repeat(w_,len(v),0)
    cnt[g]=cnt.get(g,0)+1
    if M[:3,:3] is not None and np.linalg.det(M[:3,:3])<0: t=t[:,::-1]; u=u[:,::-1]
    put('orn',v,t,u,I,Wt)
print('placed',cnt)
# orb and water
bpy.ops.mesh.primitive_uv_sphere_add(radius=.064,segments=40,ring_count=24); s=bpy.context.object; me=s.data; me.calc_loop_triangles(); v=np.array([x.co[:] for x in me.vertices]); t=np.array([x.vertices[:] for x in me.loop_triangles]); lp=np.array([x.loops[:] for x in me.loop_triangles]); uu=np.array([x.uv[:] for x in me.uv_layers[0].data]); bpy.data.objects.remove(s); m=np.array(rig.MOUTH)+(0,.034,.004); v=v@np.array([[1,0,0],[0,0,-1],[0,1,0]]).T; dv=v/.064; put('orb',v+m,t,(dv[:,[0,2]]*.5+.5)[t],*rig.rigid(len(v),'orb'),np.stack([-dv[:,1]*.5+.5,dv[:,0]*0],1)[t])
rn,sg=10,64; r=np.linspace(0,.222,rn+1)[1:]; th=np.arange(sg)/sg*2*np.pi; v=np.concatenate([[[0,0,0]],np.stack([np.outer(r,np.cos(th)).ravel(),np.outer(r,np.sin(th)).ravel(),np.zeros(rn*sg)],1)]); t=[(0,1+j,1+(j+1)%sg) for j in range(sg)]
for i in range(rn-1):
    for j in range(sg): a,b=1+i*sg+j,1+i*sg+(j+1)%sg; t+=[(a,a+sg,b+sg),(a,b+sg,b)]
t=np.array(t); u=v[:,:2]/.444+.5; put('water',v+np.array([0,-.60,1.383]),t,u[t],*rig.rigid(len(v),'bowl'))
# ---- armature
ad=bpy.data.armatures.new('RegentRig'); arm=bpy.data.objects.new('RegentRig',ad); bpy.context.scene.collection.objects.link(arm); bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT')
for n,b in rig.B.items():
    e=ad.edit_bones.new(n); e.head=b['h']; e.tail=b['t']
    if b['p']: e.parent=ad.edit_bones[b['p']]
    e.align_roll(Vector((0,-1,.02)) if abs((e.tail-e.head).normalized().y)<.95 else Vector((0,0,1)))
bpy.ops.object.mode_set(mode='OBJECT')
img=lambda f,c:(lambda i:(setattr(i.colorspace_settings,'name','sRGB' if c else 'Non-Color'),i)[1])(bpy.data.images.load(f,check_existing=True))
def material(n):
    m=bpy.data.materials.new('R_'+n); m.use_nodes=True; nt=m.node_tree; p=nt.nodes['Principled BSDF']; m.use_backface_culling=n not in('cloth','trim','flesh','gore')
    if n=='hair': p.inputs['Base Color'].default_value=(.012,.011,.008,1); p.inputs['Roughness'].default_value=.38; m.use_backface_culling=False; return m
    if n in('orb','water'): p.inputs['Base Color'].default_value=(.05,.5,.1,1) if n=='orb' else (.01,.02,.015,1); p.inputs['Roughness'].default_value=.05; return m
    pre=R+'/tex/'+('trim_%s.png' if n=='trim' else 'bk_'+n+'_%s.png'); nm={'color':'col','orm':'orm','normal':'nrm'} if n=='trim' else dict(color='color',orm='orm',normal='normal'); y=nt.nodes.new('ShaderNodeUVMap'); y.uv_map='UVMap'
    def T(k,c): x=nt.nodes.new('ShaderNodeTexImage'); x.image=img(pre%nm[k],c); nt.links.new(y.outputs[0],x.inputs[0]); return x
    nt.links.new(T('color',1).outputs[0],p.inputs['Base Color']); s=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(T('orm',0).outputs[0],s.inputs[0]); nt.links.new(s.outputs[1],p.inputs['Roughness']); nt.links.new(s.outputs[2],p.inputs['Metallic']); q=nt.nodes.new('ShaderNodeNormalMap'); q.uv_map='UVMap'; nt.links.new(T('normal',0).outputs[0],q.inputs[1]); nt.links.new(q.outputs[0],p.inputs['Normal']); return m
tot=0
for mat,ls in parts.items():
    k=0; V=[];Tt=[];U=[];U2=[];I=[];Wt=[]
    for v,t,u,u2,i,w in ls: V.append(v); Tt.append(t+k); U.append(u.reshape(-1,2)); U2.append(u2.reshape(-1,2)); I.append(i); Wt.append(w); k+=len(v)
    V=np.concatenate(V);Tt=np.concatenate(Tt);U=np.concatenate(U);U2=np.concatenate(U2);I=np.concatenate(I);Wt=np.concatenate(Wt); o=to_obj(mat,V,Tt); tot+=len(Tt); y=o.data.uv_layers.new(name='UVMap'); y.data.foreach_set('uv',U.ravel())
    if mat in('cloth','orb'): y=o.data.uv_layers.new(name='weave'); y.data.foreach_set('uv',U2.ravel())
    bad=o.data.validate(verbose=False); o.name='Regent_'+mat; o.data.name='Regent_'+mat; o.data.materials.append(material(mat)); Wt=np.where(Wt<.004,0,Wt); Wt/=Wt.sum(1)[:,None]; assert np.isfinite(Wt).all(),mat
    for n in rig.NAMES: 
        if (Wt[I==IX[n]]>0).any(): o.vertex_groups.new(name=n)
    dd={}
    for c in range(I.shape[1]):
        for b in np.unique(I[:,c]):
            s=np.where((I[:,c]==b)&(Wt[:,c]>0))[0]
            if len(s): dd.setdefault(int(b),[]).append((s,Wt[s,c]))
    for b,l_ in dd.items():
        g=o.vertex_groups[rig.NAMES[b]]
        for s,w in l_:
            q=np.round(w*200).astype(int); 
            for z in np.unique(q): g.add(s[q==z].tolist(),z/200.,'ADD')
    o.parent=arm; md=o.modifiers.new('arm','ARMATURE'); md.object=arm; print('%-7s %7d verts %7d tris  %3d bones'%(mat,len(V),len(Tt),len(o.vertex_groups)),flush=True)
print('TOTAL',tot,'%.0fs'%(time.time()-T0)); bpy.ops.wm.save_as_mainfile(filepath=R+'/work/regent.blend')
