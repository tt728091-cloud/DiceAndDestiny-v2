"""Blender board: real tiles + relief figures from cut-outs. blender -b -P bl_scene.py -- cfg.json"""
import bpy,sys,json,math,random,os
import numpy as np
cfg=json.load(open(sys.argv[sys.argv.index('--')+1])); S=cfg['root']; random.seed(cfg.get('seed',3)); C,R=cfg.get('cols',10),cfg.get('rows',7)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
def img(p,data=False):
    im=bpy.data.images.load(os.path.join(S,p),check_existing=True); im.colorspace_settings.name='Non-Color' if data else 'sRGB'; return im
def mat(name,color=(.2,.2,.2,1),tex=None,rough=.6,emit=0,alpha=False,scale=None,bump=0,metal=0,ecol=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Base Color'].default_value=color
    if tex:
        t=n.new('ShaderNodeTexImage'); t.image=img(tex); l.new(t.outputs['Color'],b.inputs['Base Color'])
        if emit: l.new(t.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
        if alpha: l.new(t.outputs['Alpha'],b.inputs['Alpha']); m.blend_method='HASHED'; m.shadow_method='HASHED'
        if bump: bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.03; l.new(t.outputs['Color'],bp.inputs['Height']); l.new(bp.outputs['Normal'],b.inputs['Normal'])
    elif emit: b.inputs['Emission Color'].default_value=ecol or color; b.inputs['Emission Strength'].default_value=emit
    return m
def mesh(name,v,f,uv=None,m=None,smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); 
    if uv is not None:
        u=me.uv_layers.new(); idx=np.empty(len(me.loops),dtype=np.int32); me.loops.foreach_get('vertex_index',idx); u.data.foreach_set('uv',np.asarray(uv,dtype=np.float32)[idx].ravel())
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me); col.objects.link(o)
    if m: me.materials.append(m)
    return o
def fast(name,V,F,UV,m):
    me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32)); me.polygons.foreach_set('loop_total',np.full(len(F),4,dtype=np.int32)); me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    u=me.uv_layers.new(); u.data.foreach_set('uv',UV[F.ravel()].ravel()); me.update(calc_edges=True); me.validate(); o=bpy.data.objects.new(name,me); col.objects.link(o); me.materials.append(m); return o
# --- tiles
tm=mat('tile',tex=cfg.get('floor'),rough=cfg.get('floor_rough',.45),bump=.5) if cfg.get('floor') else mat('tile',(.07,.075,.085,1),rough=.5)
hi={tuple(t):'blue' for t in cfg.get('blue',[])}; hi.update({tuple(t):'red' for t in cfg.get('red',[])})
glow={'blue':mat('blue',(.1,.35,.6,1),emit=cfg.get('glow',.9),ecol=(.12,.42,.75,1)),'red':mat('red',(.6,.08,.05,1),emit=cfg.get('glow',.9),ecol=(.75,.09,.05,1))}
tm2=mat('tile2',tex=cfg['floor2'],rough=cfg.get('floor_rough',.45),bump=.5) if cfg.get('floor2') else tm
g=.035; T=.28
broken=cfg.get('broken'); T=cfg.get('tile_h',T)
HT={tuple(k):v for *k,v in cfg.get('heights',[])}
def paintmat(t1,pt,X0,Y0):
    m=bpy.data.materials.new('pm'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; b.inputs['Roughness'].default_value=.75
    A=n.new('ShaderNodeTexImage'); A.image=img(t1); B=n.new('ShaderNodeTexImage'); B.image=img(pt['tex']); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'
    g=n.new('ShaderNodeNewGeometry'); d=n.new('ShaderNodeVectorMath'); d.operation='DISTANCE'; d.inputs[1].default_value=(X0+pt.get('ox',0),Y0+pt.get('oy',0),0); l.new(g.outputs['Position'],d.inputs[0])
    ns=n.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=3.5; ns.inputs['Detail'].default_value=8; l.new(g.outputs['Position'],ns.inputs['Vector']); a=n.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=1.5; l.new(ns.outputs['Fac'],a.inputs[0]); l.new(d.outputs['Value'],a.inputs[2])
    r=n.new('ShaderNodeValue'); r.outputs[0].default_value=-.5; r.outputs[0].keyframe_insert('default_value',frame=pt['f']); r.outputs[0].default_value=4.2; r.outputs[0].keyframe_insert('default_value',frame=pt['f']+pt.get('len',34))
    c=n.new('ShaderNodeMath'); c.operation='SUBTRACT'; l.new(r.outputs[0],c.inputs[0]); l.new(a.outputs[0],c.inputs[1]); k=n.new('ShaderNodeMapRange'); k.inputs['From Min'].default_value=0; k.inputs['From Max'].default_value=.12; l.new(c.outputs[0],k.inputs['Value']); l.new(k.outputs['Result'],mx.inputs['Factor'])
    ca=[i for i in mx.inputs if i.type=='RGBA']; l.new(A.outputs['Color'],ca[0]); l.new(B.outputs['Color'],ca[1]); o=[o for o in mx.outputs if o.type=='RGBA'][0]; l.new(o,b.inputs['Base Color']); return m
HX=cfg.get('hex'); GH={}
def glow_h(c):
    if c not in GH: GH[c]=mat('gh'+c,(.1,.35,.6,1),emit=1,ecol={'blue':(.12,.42,.75,1),'red':(.75,.09,.05,1),'gold':(.8,.5,.12,1)}[c])
    return GH[c]
def hxy(q,r): return (1.5*q,-(math.sqrt(3)*(r+q/2)))
def hz(px,py):
    if HX: return min(HX,key=lambda t:(hxy(t['q'],t['r'])[0]-px)**2+(hxy(t['q'],t['r'])[1]+py)**2)['h']
    return HT.get((int(px),int(py)),0)
if HX:
    C=R=0; mats={}
    for t in HX:
        if t['tex'] not in mats: mats[t['tex']]=mat('hx'+t['tex'],tex=t['tex'],rough=.75,bump=.5)
        mt_=mats[t['tex']]; X0,Y0=hxy(t['q'],t['r'])
        if t.get('paint'): mt_=paintmat(t['tex'],t['paint'],X0,Y0)
        rr=.965; e=.07; H_=t['h']; ou,ov=random.random(),random.random()
        ring=lambda k,z:[(X0+k*math.cos(math.radians(60*i)),Y0+k*math.sin(math.radians(60*i)),z) for i in range(6)]
        v=ring(rr,-.6)+ring(rr,H_-e)+ring(rr-e,H_); f=[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)]+[(6+i,6+(i+1)%6,12+(i+1)%6,12+i) for i in range(6)]+[tuple(range(12,18))]
        mesh('hx',v,f,[(ou+(p[0]-X0)*.24+p[2]*.12,ov+(p[1]-Y0)*.24+p[2]*.2) for p in v],mt_)
        if t.get('ring'):
            a=.80; w=.05; col_=glow_h(t['ring']); vv=[(X0+k*math.cos(math.radians(60*i)),Y0+k*math.sin(math.radians(60*i)),H_+.012) for k in (a,a+w) for i in range(6)]; mesh('hr',vv,[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)],m=col_)
def gone(x,y):
    if not broken: return False
    if cfg.get('split') and x<cfg['split']: return False
    e=max(abs(x-(C-1)/2)/(C/2),abs(y-(R-1)/2)/(R/2)*.98); c_=((x-(C-1)/2)/(C/2))**2+((y-(R-1)/2)/(R/2))**2
    return (x,y) not in hi and (c_>1.32 or (c_>.95 and random.random()<broken))
for x in range(C):
    for y in range(R):
        if gone(x,y): continue
        z=random.uniform(-.018,.018)*(3 if broken else 1); T=cfg.get('tile_h',.28)*(random.uniform(.6,1.9) if broken else 1); h_=HT.get((x,y),0); z+=h_; T=T+h_; a,b=x-C/2+g/2,x-C/2+1-g/2; c,d=R/2-y-1+g/2,R/2-y-g/2; e=.05
        v=[(a,c,z-T),(b,c,z-T),(b,d,z-T),(a,d,z-T),(a,c,z-e),(b,c,z-e),(b,d,z-e),(a,d,z-e),(a+e,c+e,z),(b-e,c+e,z),(b-e,d-e,z),(a+e,d-e,z)]
        f=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,9,8),(5,6,10,9),(6,7,11,10),(7,4,8,11),(8,9,10,11)]
        s=.23; ou,ov=random.random(),random.random(); uv=[(ou+(p[0]-a)*s,ov+(p[1]-c)*s+p[2]*s) for p in v]; mesh('t',v,f,uv,tm2 if ((x+random.choice((0,0,1,-1))>=cfg['split']) if cfg.get('split') else (x+y)%2) else tm)
        if (x,y) in hi:
            i=.09; w=.035
            for q in ((a+i,c+i,b-i,c+i+w),(a+i,d-i-w,b-i,d-i),(a+i,c+i,a+i+w,d-i),(b-i-w,c+i,b-i,d-i)): mesh('h',[(q[0],q[1],z+.008),(q[2],q[1],z+.008),(q[2],q[3],z+.008),(q[0],q[3],z+.008)],[(0,1,2,3)],m=glow[hi[(x,y)]])
rm=mat('rim',tex=cfg.get('rim'),rough=.4,bump=.3) if cfg.get('rim') else mat('rim',(.02,.015,.012,1),rough=.35)
if cfg.get('frame',True) and not HX:
    w=.42; h=.12
    for (x0,y0,x1,y1) in ((-C/2-w,-R/2-w,C/2+w,-R/2-.02),(-C/2-w,R/2+.02,C/2+w,R/2+w),(-C/2-w,-R/2-.02,-C/2-.02,R/2+.02),(C/2+.02,-R/2-.02,C/2+w,R/2+.02)):
        v=[(x,y,z) for z in (-.75,h) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]; uv=[((p[0]+p[2])*.22,(p[1]+p[2])*.22) for p in v]; mesh('rim',v,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],uv,rm)
CU,RU=(C,R) if not HX else (22,14)
gm=mat('under',(.006,.005,.005,1),rough=.3); mesh('u',[(-CU,-RU*2,-.7),(CU,-RU*2,-.7),(CU,RU,-.7),(-CU,RU,-.7)],[(0,1,2,3)],m=gm) if cfg.get('table',True) else None
# --- relief figures
base=mat('base',(.012,.011,.012,1),rough=.3)
def peelmat(m,bare,keys):
    n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; A=[x for x in n if x.type=='TEX_IMAGE'][0]
    B=n.new('ShaderNodeTexImage'); B.image=img(bare); Z=n.new('ShaderNodeTexImage'); Z.image=img('fig/_noise.png',True)
    v=n.new('ShaderNodeValue')
    for f_,p_ in keys: v.outputs[0].default_value=p_; v.outputs[0].keyframe_insert('default_value',frame=f_)
    c=n.new('ShaderNodeMath'); c.operation='SUBTRACT'; l.new(v.outputs[0],c.inputs[0]); l.new(Z.outputs['Color'],c.inputs[1]); k=n.new('ShaderNodeMapRange'); k.inputs['From Min'].default_value=-.004; k.inputs['From Max'].default_value=.004; l.new(c.outputs[0],k.inputs['Value'])
    mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; l.new(k.outputs['Result'],mx.inputs['Factor']); ca=[i for i in mx.inputs if i.type=='RGBA']; l.new(A.outputs['Color'],ca[0]); l.new(B.outputs['Color'],ca[1]); o=[o for o in mx.outputs if o.type=='RGBA'][0]
    l.new(o,b.inputs['Base Color']); l.new(o,b.inputs['Emission Color']) if b.inputs['Emission Strength'].default_value else None
    bp=n.new('ShaderNodeBump'); bp.invert=True; bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.02; l.new(k.outputs['Result'],bp.inputs['Height']); l.new(bp.outputs['Normal'],b.inputs['Normal'])
def relief(name,cut,dep,pos,height,flip=False,thick=.35,disc=True,emit=.18,turn=0,sink=0,anim=None,vis=None,peel=None,bare=None):
    from_img=img(cut); W,H=from_img.size; px=np.empty(W*H*4,dtype=np.float32); from_img.pixels.foreach_get(px); al=px.reshape(H,W,4)[:,:,3]
    ys,xs=np.where(al>.5); y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max(); N=cfg.get('mesh_n',420); k=height/(y1-y0); step=max((y1-y0),(x1-x0))/N
    gx=np.arange(x0-2,x1+3,step); gy=np.arange(y0-2,y1+3,step); ix=np.clip(gx.astype(int),0,W-1); iy=np.clip(gy.astype(int),0,H-1); A=al[np.ix_(iy,ix)]
    di=img(dep,True); dp=np.empty(di.size[0]*di.size[1]*4,dtype=np.float32); di.pixels.foreach_get(dp); Dd=dp.reshape(di.size[1],di.size[0],4)[:,:,0][np.ix_(iy,ix)]
    mk=A>.5; lo,hi_=np.percentile(Dd[mk],[3,97]); Z=np.clip((Dd-lo)/(hi_-lo+1e-5),0,1); Z=Z*thick*height
    cx=(xs[ys<y0+(y1-y0)*.12].min()+xs[ys<y0+(y1-y0)*.12].max())/2 if disc else (x0+x1)/2; s=-1 if flip else 1; n0,n1=A.shape
    X=(gx-cx)*k*s; Yh=(gy-y0)*k; V=np.stack([np.tile(X,n0),-Z.ravel(),np.repeat(Yh,n1)],1).astype(np.float32); UV=np.stack([np.tile(gx/W,n0),np.repeat(gy/H,n1)],1).astype(np.float32)
    ok=(A>.35); q=ok[:-1,:-1]&ok[1:,:-1]&ok[:-1,1:]&ok[1:,1:]; I,J=np.where(q); a0=I*n1+J; F=np.stack([a0,a0+1,a0+n1+1,a0+n1],1).astype(np.int32); F=F if s>0 else F[:,::-1]
    used=np.zeros(len(V),bool); used[F.ravel()]=True; re_=np.cumsum(used)-1; F=re_[F].astype(np.int32); V=V[used]; UV=UV[used]
    m=mat(name,tex=cut,rough=.5,emit=emit,alpha=True); peelmat(m,bare or cut.replace('.png','_bare.png'),peel) if peel else None; o=fast(name,V,F,UV,m)
    bx,by=pos[0]-C/2,R/2-pos[1]; o.location=(bx,by,.06-sink if disc else -sink); o.rotation_euler=(math.radians(cfg.get('lean',-6)),0,math.radians(turn+(cfg['camera'][0][1] if cfg.get('billboard') else 0)))
    root=bpy.data.objects.new(name+'_r',None); col.objects.link(root); bz=hz(*pos); root.location=(bx,by,bz); o.location=(0,0,o.location.z); o.parent=root
    if disc:
        fw=(xs[ys<y0+(y1-y0)*.12].max()-xs[ys<y0+(y1-y0)*.12].min())*k/2; r=max(.33,min(fw*1.02,cfg.get('maxdisc',1.0))); bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=.09,location=(bx,by-.12*height*thick,.045)); bpy.context.object.scale=(1,.72 if r>.6 else 1,1); bpy.context.object.data.materials.append(base); bpy.ops.object.modifier_add(type='BEVEL'); bpy.context.object.modifiers[0].width=.025; dk=bpy.context.object; dk.location=(0,-.12*height*thick,.045); dk.parent=root
    for fr,vv in vis or []:
        for q_ in [o]+([dk] if disc else []): q_.hide_render=not vv; q_.keyframe_insert('hide_render',frame=fr)
    for a in anim or []:
        fr,(dx,dy,dz)=a[0],a[1]; rr=a[2] if len(a)>2 else (0,0,0); root.location=(bx+dx,by-dy,bz+dz); root.rotation_euler=[math.radians(q) for q in rr]; root.keyframe_insert('location',frame=fr); root.keyframe_insert('rotation_euler',frame=fr)
    return o
FG=[relief(f'f{i}',**p) for i,p in enumerate(cfg['figures'])]
# --- swarm: many copies of the same pieces, one mesh each
SW=cfg.get('swarm')
if SW:
    from mathutils import Matrix,Vector
    N0=cfg.get('mesh_n',420); cfg['mesh_n']=SW.get('mesh_n',150); PR={}
    for n_ in sorted({q['n'] for q in SW['items']}):
        o=relief('sw_'+n_,f'fig/{n_}.png',f'fig/{n_.split("_")[0] if not os.path.exists(cfg.get("root","")+f"fig/{n_}_d.png") else n_}_d.png',(C/2,R/2),1.,disc=False,thick=.3,emit=SW.get('emit',.25)); PR[n_]=o.data; o.hide_render=True; o.location=(0,0,-50)
    cfg['mesh_n']=N0; GR={}
    for g_,d_ in (SW.get('groups') or {'body':{}}).items():
        e=bpy.data.objects.new('grp_'+g_,None); col.objects.link(e); pv=Vector(d_.get('pivot',(0,0,0))); e.location=pv; GR[g_]=(e,Matrix.Translation(-pv),pv)
    def tie(o,g_): o.parent=GR[g_][0]; o.matrix_parent_inverse=GR[g_][1]
    for q in SW['items']:
        o=bpy.data.objects.new('s',PR[q['n']]); col.objects.link(o); o.matrix_basis=Matrix(q['m']); tie(o,q.get('g','body'))
    for c_ in SW.get('core',[]):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=c_[0]); q=bpy.context.object; q.scale=c_[1]; q.data.materials.append(gm); tie(q,c_[2] if len(c_)>2 else 'body')
    for g_,d_ in (SW.get('groups') or {}).items():
        e,_,pv=GR[g_]
        for a_ in d_.get('anim',[]): e.location=pv+Vector(a_[1]); e.rotation_euler=[math.radians(v) for v in a_[2]]; e.keyframe_insert('location',frame=a_[0]); e.keyframe_insert('rotation_euler',frame=a_[0])
# --- timed squares
for h in cfg.get('hl',[]):
    for x,y in h['tiles']:
        a,b,c,d=x-C/2,x-C/2+1,R/2-y-1,R/2-y; i=.1; w=.045; obs=[mesh('hl',[(q[0],q[1],.024),(q[2],q[1],.024),(q[2],q[3],.024),(q[0],q[3],.024)],[(0,1,2,3)],m=glow[h['color']]) for q in ((a+i,c+i,b-i,c+i+w),(a+i,d-i-w,b-i,d-i),(a+i,c+i,a+i+w,d-i),(b-i-w,c+i,b-i,d-i))]
        for o in obs:
            for fr,v in ((1,True),(h['from'],False),(h['to'],True)): o.hide_render=v; o.keyframe_insert('hide_render',frame=fr)
# --- dice
PIP={1:[(0,0)],2:[(-1,-1),(1,1)],3:[(-1,-1),(0,0),(1,1)],4:[(-1,-1),(1,1),(-1,1),(1,-1)],5:[(-1,-1),(1,1),(-1,1),(1,-1),(0,0)],6:[(-1,-1),(-1,0),(-1,1),(1,-1),(1,0),(1,1)]}
def die(size,body,pip):
    import bmesh; bm=bmesh.new(); bmesh.ops.create_cube(bm,size=size); bmesh.ops.bevel(bm,geom=bm.edges[:]+bm.verts[:],offset=size*.13,segments=5,profile=.5,affect='EDGES'); 
    for f_ in bm.faces: f_.smooth=True
    ax=[(1,(0,0,1),(1,0,0),(0,1,0)),(6,(0,0,-1),(1,0,0),(0,1,0)),(2,(1,0,0),(0,1,0),(0,0,1)),(5,(-1,0,0),(0,1,0),(0,0,1)),(3,(0,1,0),(1,0,0),(0,0,1)),(4,(0,-1,0),(1,0,0),(0,0,1))]
    from mathutils import Vector,Matrix
    for n,N,U,V_ in ax:
        N,U,V_=Vector(N),Vector(U),Vector(V_)
        for a,b in PIP[n]:
            p=N*size*.497+U*a*size*.24+V_*b*size*.24; r=bmesh.ops.create_uvsphere(bm,u_segments=12,v_segments=8,radius=size*.085); vs=r['verts']; q=N.to_track_quat('Z','Y').to_matrix().to_4x4()
            bmesh.ops.transform(bm,matrix=Matrix.Translation(p)@q@Matrix.Scale(.22,4,(0,0,1)),verts=vs)
            for f_ in {f_ for v in vs for f_ in v.link_faces}: f_.material_index=1; f_.smooth=True
    me=bpy.data.meshes.new('die'); bm.to_mesh(me); bm.free(); me.materials.append(body); me.materials.append(pip); o=bpy.data.objects.new('die',me); col.objects.link(o); return o
if cfg.get('dice'):
    D=cfg['dice']; f0,f1=D['from'],D['to']; body=mat('dbody',(*D.get('color',(.16,.012,.012)),1),rough=.22); pip=mat('dpip',(.78,.68,.5,1) if D.get('color',(.1,0,0))[0]<.4 else (.02,.015,.015,1),rough=.5); bpy.ops.rigidbody.world_add(); rw=sc.rigidbody_world; rc=bpy.data.collections.new('rb'); col.children.link(rc); rw.collection=rc; rw.point_cache.frame_start=1; rw.point_cache.frame_end=400; rw.substeps_per_frame=20
    def pas(loc,sz): 
        bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.scale=sz; o.hide_render=True; rc.objects.link(o); o.rigid_body.type='PASSIVE'; o.rigid_body.collision_shape='BOX'; o.rigid_body.restitution=.35; o.rigid_body.friction=.7; return o
    pas((0,0,-.5),(60,R+6,1)); x0,x1=D.get('xwall',[-4.6,4.6]); y0,y1=D.get('ywall',[-3.4,-.6]); pas((0,y0-.5,2),(60,1,8)); pas((0,y1+.5,2),(60,1,8)); pas((x1+.5,0,2),(1,30,8))
    for bp_ in D.get('blocks',[]): pas((bp_[0]-C/2,R/2-bp_[1],1),(.75,.6,2))
    ds=[]; n=D.get('n',5); sz=D.get('size',.55)
    for i in range(n):
        o=die(sz,body,pip); rc.objects.link(o); o.rigid_body.type='ACTIVE'; o.rigid_body.collision_shape='BOX'; o.rigid_body.mass=1; o.rigid_body.friction=.55; o.rigid_body.restitution=.35; o.rigid_body.linear_damping=.15; o.rigid_body.angular_damping=.2
        sx,sy,szz=D.get('start',[-7,-2,1.6]); p=(sx-(i//2)*1.15,(y0+y1)/2+(.5 if i%2 else -.5)*(y1-y0-sz*1.9)*.9,szz+random.uniform(0,.5)); r=[random.uniform(0,6.28) for _ in 'xyz']; vx=D.get('speed',.27)*random.uniform(.85,1.25)
        o.rigid_body.kinematic=True; o.keyframe_insert('rigid_body.kinematic',frame=1); o.location=p; o.rotation_euler=r; o.keyframe_insert('location',frame=1); o.keyframe_insert('rotation_euler',frame=1); o.location=(p[0]+vx*5,p[1],p[2]); o.rotation_euler=[a+random.uniform(1.0,2.2) for a in r]; o.keyframe_insert('location',frame=6); o.keyframe_insert('rotation_euler',frame=6); o.rigid_body.kinematic=False; o.keyframe_insert('rigid_body.kinematic',frame=6)
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation='LINEAR' if 'kinematic' not in fc.data_path else 'CONSTANT'
        ds.append(o)
    rec=[]; dg=bpy.context.evaluated_depsgraph_get()
    for fr in range(1,f1-f0+2): sc.frame_set(fr); dg=bpy.context.evaluated_depsgraph_get(); rec.append([o.evaluated_get(dg).matrix_world.copy() for o in ds])
    print('DICE',[[tuple(round(q,1) for q in rec[j][k].translation) for j in (0,6,15,30,61)] for k in range(n)])
    for k,o in enumerate(ds):
        q=bpy.data.objects.new('d',o.data); col.objects.link(q); q.rotation_mode='QUATERNION'; pq=None
        for j,ms in enumerate(rec):
            l,ro,_=ms[k].decompose(); ro.make_compatible(pq) if pq else None; pq=ro; q.location=l; q.rotation_quaternion=ro; q.keyframe_insert('location',frame=f0+j); q.keyframe_insert('rotation_quaternion',frame=f0+j)
        for fr,v in ((1,True),(f0+4,False)): q.hide_render=v; q.keyframe_insert('hide_render',frame=fr)
        if D.get('clear'): q.hide_render=True; q.keyframe_insert('hide_render',frame=D['clear'])
    for o in list(rc.objects): bpy.data.objects.remove(o)
    bpy.ops.rigidbody.world_remove()
# --- paint flakes
for fk in cfg.get('flakes',[]):
    fm=mat('flk'+str(fk['f']),(*fk.get('color',(.75,.72,.66)),1),rough=.7,emit=fk.get('emit',.12)); fx_,fy_=fk['pos'][0]-C/2,R/2-fk['pos'][1]; dir_=fk.get('dir',(0,-1))
    for i in range(fk.get('n',46)):
        k=random.randint(4,6); s_=random.uniform(.03,.105); pts=[(s_*random.uniform(.55,1)*math.cos(6.283*j/k),s_*random.uniform(.55,1)*math.sin(6.283*j/k),random.uniform(-.008,.008)) for j in range(k)]
        o=mesh('fk',pts,[tuple(range(k))],m=fm); x,y,z=fx_+random.uniform(-.25,.25),fy_+random.uniform(-.1,.1),random.uniform(.35,fk.get('h',1.6)); sp=random.uniform(.6,2.6); an=random.uniform(0,6.283); vx,vy=dir_[0]*sp+math.cos(an)*.9,dir_[1]*sp+math.sin(an)*.9; vz=random.uniform(.4,3.2); r0=[random.uniform(0,6.28) for _ in 'xyz']; rv=[random.uniform(-9,9) for _ in 'xyz']; land=None
        for fr,v in ((1,True),(fk['f'],False))+(((fk['to'],True),) if fk.get('to') else ()): o.hide_render=v; o.keyframe_insert('hide_render',frame=fr)
        for j in range(0,44,2):
            t=j/24; X,Y,Zz=x+vx*t*(1-.25*t),y+vy*t*(1-.25*t),z+vz*t-3.4*t*t
            if Zz<=.03: X,Y,Zz=X,Y,.03; land=True
            o.location=(X,Y,Zz); o.rotation_euler=[random.uniform(-.12,.12),0,r0[2]] if land else [a+b*t for a,b in zip(r0,rv)]; o.keyframe_insert('location',frame=fk['f']+j); o.keyframe_insert('rotation_euler',frame=fk['f']+j)
            if land: break
# --- backdrop
if cfg.get('backdrop'):
    d=cfg.get('bd_dist',6); w=cfg.get('bd_w',19); h=cfg.get('bd_h',8); z0=cfg.get('bd_z',-5.2); n=24; v=[];uv=[]
    for i in range(n+1):
        a=(i/n-.5)*1.5; 
        for t in (0,1): v.append((math.sin(a)*w/1.5*1.25,R/2+d-(1-math.cos(a))*-0+ -math.cos(a)*0 - (abs(a)**2)*6,z0+t*h)); uv.append((i/n,t))
    mesh('bd',v,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)],uv,mat('bd',tex=cfg['backdrop'],emit=cfg.get('bd_emit',.5),rough=1))
# --- light
def light(kind,loc,power,color,size=1,target=(0,0,.6)):
    l=bpy.data.lights.new('l',kind); l.energy=power; l.color=color
    if kind=='AREA': l.size=size
    if kind=='SPOT': l.spot_size=math.radians(size); l.spot_blend=.9; l.shadow_soft_size=.6
    o=bpy.data.objects.new('l',l); o.location=loc; col.objects.link(o); d=np.array(target)-np.array(loc); from mathutils import Vector; o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); return o
key=light('SPOT',(-7.5,-4.5,7.5),cfg.get('key',2600),cfg.get('key_col',(1,.72,.45)),58); light('AREA',(6,5,6),cfg.get('rimlight',420),cfg.get('rim_col',(.35,.5,.75)),4); light('AREA',(0,-9,8),cfg.get('fill',160),(.8,.75,.7),8)
for fl in cfg.get('flash',[]):
    l=bpy.data.lights.new('fl','POINT'); l.color=fl.get('color',(1,.12,.05)); l.shadow_soft_size=.3; o=bpy.data.objects.new('fl',l); o.location=(fl['pos'][0]-C/2,R/2-fl['pos'][1],fl.get('z',1.2)); col.objects.link(o)
    for fr,e_ in ((1,0),(fl['f']-1,0),(fl['f']+1,fl.get('power',900)),(fl['f']+fl.get('len',9),0)): l.energy=e_; l.keyframe_insert('energy',frame=fr)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(*cfg.get('ambient',(.012,.012,.016)),1)
# --- camera
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); col.objects.link(cam); sc.camera=cam; tgt=bpy.data.objects.new('t',None); col.objects.link(tgt); con=cam.constraints.new('TRACK_TO'); con.target=tgt; con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'
cd.lens=cfg.get('lens',60); cd.dof.use_dof=cfg.get('dof',True); cd.dof.focus_object=tgt; cd.dof.aperture_fstop=cfg.get('fstop',.9)
if cfg.get('ortho'): cd.type='ORTHO'; cd.ortho_scale=cfg['ortho']
def place(fr,yaw,pitch,dist,look):
    y,p=math.radians(yaw),math.radians(pitch); tgt.location=look; cam.location=(look[0]+dist*math.sin(y)*math.cos(p),look[1]-dist*math.cos(y)*math.cos(p),look[2]+dist*math.sin(p)); cam.keyframe_insert('location',frame=fr); tgt.keyframe_insert('location',frame=fr)
keys=cfg.get('camera',[[1,0,42,19,[0,-.2,.5]]])
for k in keys:
    place(*k)
    if cfg.get('follow'):
        for o in FG: o.rotation_euler[2]=math.radians(k[1]*cfg['follow']); o.keyframe_insert('rotation_euler',index=2,frame=k[0])
if cfg.get('flicker'):
    for fr in range(1,keys[-1][0]+1,4): key.data.energy=cfg.get('key',2600)*random.uniform(.9,1.08); key.data.keyframe_insert('energy',frame=fr)
# --- render
r=sc.render; r.resolution_x,r.resolution_y=cfg.get('res',[1920,1080]); r.film_transparent=False; sc.view_settings.view_transform='Filmic'; sc.view_settings.look=cfg.get('look','High Contrast'); sc.view_settings.exposure=cfg.get('exposure',.3)
if cfg.get('engine','CYCLES')=='CYCLES':
    r.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices(); [setattr(d,'use',True) for d in pr.devices]; sc.cycles.device='GPU'; sc.cycles.samples=cfg.get('samples',96); sc.cycles.use_denoising=True; sc.cycles.transparent_max_bounces=24
else:
    r.engine='BLENDER_EEVEE'; e=sc.eevee
    for k,v in dict(taa_render_samples=cfg.get('samples',32),use_gtao=True,gtao_distance=.6,use_ssr=True,use_soft_shadows=True,shadow_cube_size='2048',use_bloom=True,bloom_intensity=.03,shadow_pool_size='512',use_raytracing=True).items():
        try: setattr(e,k,v)
        except Exception as x: print('skip',k)
sc.frame_start=1; sc.frame_end=keys[-1][0]; r.fps=24
if cfg.get('shake'):
    for f0_,amp in cfg['shake']:
        for ob in (cam,):
            pass
if cfg.get('range'): sc.frame_start,sc.frame_end=cfg['range']
sc.frame_step=cfg.get('step',1)
if cfg.get('video'): r.filepath=os.path.join(S,cfg['out'],'f_'); bpy.ops.render.render(animation=True)
else: sc.frame_set(cfg.get('frame_no',1)); r.filepath=os.path.join(S,cfg['out']); bpy.ops.render.render(write_still=True)
