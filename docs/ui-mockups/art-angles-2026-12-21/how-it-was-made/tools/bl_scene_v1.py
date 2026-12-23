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
g=.035; T=.28
for x in range(C):
    for y in range(R):
        z=random.uniform(-.018,.018); a,b=x-C/2+g/2,x-C/2+1-g/2; c,d=R/2-y-1+g/2,R/2-y-g/2; e=.05
        v=[(a,c,z-T),(b,c,z-T),(b,d,z-T),(a,d,z-T),(a,c,z-e),(b,c,z-e),(b,d,z-e),(a,d,z-e),(a+e,c+e,z),(b-e,c+e,z),(b-e,d-e,z),(a+e,d-e,z)]
        f=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,9,8),(5,6,10,9),(6,7,11,10),(7,4,8,11),(8,9,10,11)]
        s=.23; ou,ov=random.random(),random.random(); uv=[(ou+(p[0]-a)*s,ov+(p[1]-c)*s+p[2]*s) for p in v]; mesh('t',v,f,uv,tm)
        if (x,y) in hi:
            i=.09; w=.035
            for q in ((a+i,c+i,b-i,c+i+w),(a+i,d-i-w,b-i,d-i),(a+i,c+i,a+i+w,d-i),(b-i-w,c+i,b-i,d-i)): mesh('h',[(q[0],q[1],z+.006),(q[2],q[1],z+.006),(q[2],q[3],z+.006),(q[0],q[3],z+.006)],[(0,1,2,3)],m=glow[hi[(x,y)]])
rm=mat('rim',tex=cfg.get('rim'),rough=.4,bump=.3) if cfg.get('rim') else mat('rim',(.02,.015,.012,1),rough=.35)
if cfg.get('frame',True):
    w=.42; h=.12
    for (x0,y0,x1,y1) in ((-C/2-w,-R/2-w,C/2+w,-R/2-.02),(-C/2-w,R/2+.02,C/2+w,R/2+w),(-C/2-w,-R/2-.02,-C/2-.02,R/2+.02),(C/2+.02,-R/2-.02,C/2+w,R/2+.02)):
        v=[(x,y,z) for z in (-.75,h) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]; uv=[((p[0]+p[2])*.22,(p[1]+p[2])*.22) for p in v]; mesh('rim',v,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],uv,rm)
gm=mat('under',(.006,.005,.005,1),rough=.3); mesh('u',[(-C,-R*2,-.7),(C,-R*2,-.7),(C,R,-.7),(-C,R,-.7)],[(0,1,2,3)],m=gm) if cfg.get('table',True) else None
# --- relief figures
base=mat('base',(.012,.011,.012,1),rough=.3)
def relief(name,cut,dep,pos,height,flip=False,thick=.35,disc=True,emit=.18,turn=0,sink=0):
    from_img=img(cut); W,H=from_img.size; px=np.empty(W*H*4,dtype=np.float32); from_img.pixels.foreach_get(px); al=px.reshape(H,W,4)[:,:,3]
    ys,xs=np.where(al>.5); y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max(); N=cfg.get('mesh_n',420); k=height/(y1-y0); step=max((y1-y0),(x1-x0))/N
    gx=np.arange(x0-2,x1+3,step); gy=np.arange(y0-2,y1+3,step); ix=np.clip(gx.astype(int),0,W-1); iy=np.clip(gy.astype(int),0,H-1); A=al[np.ix_(iy,ix)]
    di=img(dep,True); dp=np.empty(di.size[0]*di.size[1]*4,dtype=np.float32); di.pixels.foreach_get(dp); Dd=dp.reshape(di.size[1],di.size[0],4)[:,:,0][np.ix_(iy,ix)]
    mk=A>.5; lo,hi_=np.percentile(Dd[mk],[3,97]); Z=np.clip((Dd-lo)/(hi_-lo+1e-5),0,1); Z=Z*thick*height
    cx=(xs[ys<y0+(y1-y0)*.12].min()+xs[ys<y0+(y1-y0)*.12].max())/2 if disc else (x0+x1)/2; s=-1 if flip else 1; n0,n1=A.shape
    X=(gx-cx)*k*s; Yh=(gy-y0)*k; V=np.stack([np.tile(X,n0),-Z.ravel(),np.repeat(Yh,n1)],1).astype(np.float32); UV=np.stack([np.tile(gx/W,n0),np.repeat(gy/H,n1)],1).astype(np.float32)
    ok=(A>.35); q=ok[:-1,:-1]&ok[1:,:-1]&ok[:-1,1:]&ok[1:,1:]; I,J=np.where(q); a0=I*n1+J; F=np.stack([a0,a0+1,a0+n1+1,a0+n1],1).astype(np.int32); F=F if s>0 else F[:,::-1]
    used=np.zeros(len(V),bool); used[F.ravel()]=True; re_=np.cumsum(used)-1; F=re_[F].astype(np.int32); V=V[used]; UV=UV[used]
    m=mat(name,tex=cut,rough=.5,emit=emit,alpha=True); o=fast(name,V,F,UV,m)
    bx,by=pos[0]-C/2,R/2-pos[1]; o.location=(bx,by,.06-sink if disc else -sink); o.rotation_euler=(math.radians(cfg.get('lean',-6)),0,math.radians(turn))
    if disc:
        fw=(xs[ys<y0+(y1-y0)*.12].max()-xs[ys<y0+(y1-y0)*.12].min())*k/2; r=max(.33,min(fw*1.02,cfg.get('maxdisc',1.0))); bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=.09,location=(bx,by-.12*height*thick,.045)); bpy.context.object.scale=(1,.72 if r>.6 else 1,1); bpy.context.object.data.materials.append(base); bpy.ops.object.modifier_add(type='BEVEL'); bpy.context.object.modifiers[0].width=.025
    return o
for i,p in enumerate(cfg['figures']): relief(f'f{i}',**p)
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
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(*cfg.get('ambient',(.012,.012,.016)),1)
# --- camera
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); col.objects.link(cam); sc.camera=cam; tgt=bpy.data.objects.new('t',None); col.objects.link(tgt); con=cam.constraints.new('TRACK_TO'); con.target=tgt; con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'
cd.lens=cfg.get('lens',60); cd.dof.use_dof=cfg.get('dof',True); cd.dof.focus_object=tgt; cd.dof.aperture_fstop=cfg.get('fstop',.9)
def place(fr,yaw,pitch,dist,look):
    y,p=math.radians(yaw),math.radians(pitch); tgt.location=look; cam.location=(look[0]+dist*math.sin(y)*math.cos(p),look[1]-dist*math.cos(y)*math.cos(p),look[2]+dist*math.sin(p)); cam.keyframe_insert('location',frame=fr); tgt.keyframe_insert('location',frame=fr)
keys=cfg.get('camera',[[1,0,42,19,[0,-.2,.5]]])
for k in keys: place(*k)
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
sc.frame_start=1; sc.frame_end=keys[-1][0]; r.fps=30
if cfg.get('video'): r.filepath=os.path.join(S,cfg['out'],'f_'); bpy.ops.render.render(animation=True)
else: sc.frame_set(cfg.get('frame_no',1)); r.filepath=os.path.join(S,cfg['out']); bpy.ops.render.render(write_still=True)
