"""Real 3D board + real 3D pieces. blender -b -P scene3d.py -- cfg.json"""
import bpy,bmesh,sys,json,math,random,os
import numpy as np
from mathutils import Vector,Matrix
cfg=json.load(open(sys.argv[sys.argv.index('--')+1])); S=cfg['root']; random.seed(cfg.get('seed',3)); C,R=cfg.get('cols',10),cfg.get('rows',7)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
def img(p,data=False):
    im=bpy.data.images.load(p if p[0]=='/' else os.path.join(S,p),check_existing=True); im.colorspace_settings.name='Non-Color' if data else 'sRGB'; return im
def mat(name,color=(.2,.2,.2),tex=None,rough=.6,metal=0,emit=0,ecol=None,bump=0,tint=None,rvar=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']
    b.inputs['Base Color'].default_value=(*color,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if tex:
        t=n.new('ShaderNodeTexImage'); t.image=img(tex); t.interpolation='Cubic'; out=t.outputs['Color']
        if tint:
            mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs['Factor'].default_value=1; c=[i for i in mx.inputs if i.type=='RGBA']; l.new(out,c[0]); c[1].default_value=(*tint,1); out=[o for o in mx.outputs if o.type=='RGBA'][0]
        a=n.new('ShaderNodeAttribute'); a.attribute_name='shade'; mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs['Factor'].default_value=1; c=[i for i in mx.inputs if i.type=='RGBA']; l.new(out,c[0]); l.new(a.outputs['Color'],c[1])
        l.new([o for o in mx.outputs if o.type=='RGBA'][0],b.inputs['Base Color'])
        if emit: l.new(t.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit; l.new(t.outputs['Color'],b.inputs['Base Color'])
        if rvar: r=n.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value=min(1,rough+rvar); r.inputs['To Max'].default_value=max(.05,rough-rvar); r.inputs['From Max'].default_value=.35; l.new(t.outputs['Color'],r.inputs['Value']); l.new(r.outputs['Result'],b.inputs['Roughness'])
        if bump: bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.02; l.new(t.outputs['Color'],bp.inputs['Height']); l.new(bp.outputs['Normal'],b.inputs['Normal'])
    elif emit: b.inputs['Emission Color'].default_value=(*(ecol or color),1); b.inputs['Emission Strength'].default_value=emit
    return m
class Boxes:
    """many bevelled boxes in one mesh, each with its own patch of the texture"""
    def __init__(s,name,m,scale=.25): s.bm=bmesh.new(); s.uv=s.bm.loops.layers.uv.new('u'); s.sh=s.bm.loops.layers.float_color.new('shade'); s.m=m; s.name=name; s.k=scale
    def add(s,cx,cy,z0,z1,lx,ly,bev=.02,turn=0,tilt=0,along='x',seg=3,shade=1,chip=0):
        b=bmesh.new(); bmesh.ops.create_cube(b,size=1); bmesh.ops.scale(b,vec=(lx,ly,z1-z0),verts=b.verts); bmesh.ops.bevel(b,geom=b.edges[:]+b.verts[:],offset=bev,segments=seg,profile=.6,affect='EDGES')
        if chip:
            for v in b.verts: v.co+=Vector([random.uniform(-chip,chip) for _ in 'xyz'])
        u0,v0=random.random(),random.random(); M=Matrix.Translation((cx,cy,(z0+z1)/2))@Matrix.Rotation(turn,4,'Z')@Matrix.Rotation(tilt,4,'X' if along=='x' else 'Y'); vm={}
        for v in b.verts: vm[v]=s.bm.verts.new(M@v.co)
        for f in b.faces:
            nf=s.bm.faces.new([vm[v] for v in f.verts]); nf.smooth=len(f.verts)!=4 or f.calc_area()<bev*max(lx,ly)*1.2
            for lo,l0 in zip(nf.loops,f.loops):
                p=l0.vert.co; a,c=(p.x,p.y) if along=='x' else (p.y,p.x); lo[s.uv].uv=(u0+a*s.k,v0+c*s.k+p.z*s.k); lo[s.sh]=(shade,shade,shade,1)
        b.free()
    def done(s):
        me=bpy.data.meshes.new(s.name); s.bm.to_mesh(me); s.bm.free(); me.materials.append(s.m); o=bpy.data.objects.new(s.name,me); col.objects.link(o); return o
def gone(x,y): return False
# --- board
kind=cfg.get('kind','planks'); g=cfg.get('gap',.03)
fm=mat('floor',tex=cfg['floor'],rough=cfg.get('floor_rough',.55),bump=cfg.get('floor_bump',.55),tint=cfg.get('floor_tint'),rvar=.18); B=Boxes('floor',fm,cfg.get('floor_scale',.3)); nail=[]
for x in range(C):
    for y in range(R):
        cx,cy=x-C/2+.5,R/2-y-.5; h=random.uniform(-.012,.012)
        if kind=='planks':
            n=cfg.get('nplank',4); w=(1-g)/n; al='x' if (x+y)%2 else 'y'
            for i in range(n):
                o=-(1-g)/2+w*(i+.5); dz=h+random.uniform(-.010,.010); le=1-g-random.uniform(0,.03); sh=random.uniform(.62,1.25)
                px,py=(cx+random.uniform(-.008,.008),cy+o) if al=='x' else (cx+o,cy+random.uniform(-.008,.008))
                B.add(px,py,-.3+dz,dz,le if al=='x' else w-.012,w-.012 if al=='x' else le,bev=.014,tilt=random.uniform(-.02,.02),along=al,shade=sh)
                for e in (-1,1):
                    q=.43*e; nail.append((px+q,py,dz) if al=='x' else (px,py+q,dz))
        else:
            B.add(cx,cy,-.32,h,1-g,1-g,bev=random.uniform(.03,.06),turn=random.uniform(-.008,.008),tilt=random.uniform(-.012,.012),seg=4,shade=random.uniform(.75,1.2),chip=.004,along=random.choice('xy'))
B.done()
if nail:
    nm=mat('nail',(.10,.085,.07),rough=.42,metal=1); bm=bmesh.new()
    for p in nail: bmesh.ops.create_uvsphere(bm,u_segments=12,v_segments=8,radius=.02,matrix=Matrix.Translation((p[0],p[1],p[2]-.004))@Matrix.Diagonal((1,1,.5,1)))
    for f in bm.faces: f.smooth=True
    me=bpy.data.meshes.new('n'); bm.to_mesh(me); me.materials.append(nm); col.objects.link(bpy.data.objects.new('n',me))
bed=mat('bed',(.004,.004,.004),rough=.9); BB=Boxes('bed',bed); BB.add(0,0,-.6,-.12,C+.1,R+.1); BB.done()
wm=mat('frame',tex=cfg.get('frame_tex',cfg['floor']),rough=.5,bump=.35,tint=cfg.get('frame_tint',(.55,.42,.36)),rvar=.12); W=Boxes('frame',wm,.22); w=.5; ft=.17
br=mat('brass',cfg.get('trim',(.42,.27,.11)),rough=.34,metal=1)
def rough_metal(m,s=9,lo=.22,hi=.6,dark=.35):
    n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=s; t.inputs['Detail'].default_value=10; t.inputs['Roughness'].default_value=.7; co=n.new('ShaderNodeNewGeometry'); l.new(co.outputs['Position'],t.inputs['Vector'])
    r=n.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value=.35; r.inputs['From Max'].default_value=.65; r.inputs['To Min'].default_value=lo; r.inputs['To Max'].default_value=hi; l.new(t.outputs['Fac'],r.inputs['Value']); l.new(r.outputs['Result'],b.inputs['Roughness'])
    c=b.inputs['Base Color'].default_value[:]; k=n.new('ShaderNodeMapRange'); k.inputs['From Min'].default_value=.45; k.inputs['From Max'].default_value=.62; l.new(t.outputs['Fac'],k.inputs['Value']); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; ca=[i for i in mx.inputs if i.type=='RGBA']; ca[0].default_value=c; ca[1].default_value=(c[0]*dark,c[1]*dark*1.1,c[2]*dark*1.3,1); l.new(k.outputs['Result'],mx.inputs['Factor']); l.new([o for o in mx.outputs if o.type=='RGBA'][0],b.inputs['Base Color'])
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=.01; l.new(t.outputs['Fac'],bp.inputs['Height']); l.new(bp.outputs['Normal'],b.inputs['Normal'])
rough_metal(br)
for s_ in (-1,1):
    W.add(0,s_*(R/2+w/2+.05),-.75,ft,C+2*w+.1,w,bev=.045,along='x',seg=5,shade=1); W.add(s_*(C/2+w/2+.05),0,-.75,ft-.002,w,R+.1,bev=.045,along='y',seg=5,shade=.92)
W.done(); T=Boxes('trim',br)
for s_ in (-1,1):
    T.add(0,s_*(R/2+.075),-.1,ft+.012,C+.15,.035,bev=.008); T.add(s_*(C/2+.075),0,-.1,ft+.012,.035,R+.15,bev=.008,along='y')
    for t_ in (-1,1):
        qx,qy=s_*(C/2+w/2+.05),t_*(R/2+w/2+.05); T.add(qx,qy,-.76,ft+.03,w+.03,w+.03,bev=.03); T.add(qx-s_*.55,qy,ft-.03,ft+.022,.62,w*.5,bev=.018); T.add(qx,qy-t_*.55,ft-.03,ft+.022,w*.5,.62,bev=.018,along='y')
T.done(); bm=bmesh.new()
def riv(x,y,z,r=.035): bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=12,radius=r,matrix=Matrix.Translation((x,y,z))@Matrix.Diagonal((1,1,.6,1)))
for s_ in (-1,1):
    for t_ in (-1,1):
        qx,qy=s_*(C/2+w/2+.05),t_*(R/2+w/2+.05)
        for a in (-1,1):
            for b_ in (-1,1): riv(qx+a*.17,qy+b_*.17,ft+.03)
        riv(qx-s_*.74,qy,ft+.022,.03); riv(qx,qy-t_*.74,ft+.022,.03)
for f in bm.faces: f.smooth=True
me=bpy.data.meshes.new('riv'); bm.to_mesh(me); me.materials.append(br); col.objects.link(bpy.data.objects.new('riv',me))
bpy.ops.mesh.primitive_plane_add(size=90 if cfg.get('table') else .1,location=(0,0,-.75)); tb=bpy.context.object; tb.data.materials.append(mat('table',cfg.get('table') or (0,0,0),rough=.5))
if cfg.get('export_board'):
    bpy.data.objects.remove(tb)
    for o in bpy.data.objects:
        o.select_set(o.type=='MESH')
        if o.type=='MESH' and 'shade' in o.data.color_attributes: a_=o.data.color_attributes; a_.active_color=a_['shade']; a_.render_color_index=a_.find('shade')
    bpy.ops.export_scene.gltf(filepath=os.path.join(S,cfg['export_board']),export_format='GLB',use_selection=True,export_image_format='NONE',export_colors=True,export_apply=True); print('EXPORTED'); sys.exit(0)
# --- marked squares: thin raised inlays
gl={'blue':mat('blue',(.02,.1,.2),emit=cfg.get('glow',2.2),ecol=(.10,.42,.85)),'red':mat('red',(.2,.02,.01),emit=cfg.get('glow',2.2),ecol=(.95,.10,.04))}
for h in cfg.get('hl',[]):
    H=Boxes('hl',gl[h['color']]); i=.075; lw=.026
    for x,y in h['tiles']:
        cx,cy=x-C/2+.5,R/2-y-.5; q=.5-i
        for s_ in (-1,1): H.add(cx,cy+s_*q,.0,.026,2*q+lw,lw,bev=.006,seg=2); H.add(cx+s_*q,cy,.0,.026,lw,2*q,bev=.006,seg=2)
    H.done()
# --- pieces
bmat=mat('base',(.012,.012,.013),rough=.26); ring={}
def ringmat(c):
    k=tuple(c)
    if k not in ring: ring[k]=mat('ring',c,rough=.3,metal=1); rough_metal(ring[k],14)
    return ring[k]
lib={}
def load(p):
    if p in lib: return lib[p]
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=p if p[0]=='/' else os.path.join(S,p)); new=[o for o in bpy.data.objects if o not in before]; ms=[o for o in new if o.type=='MESH']; bpy.context.view_layer.update()
    for o in ms: o.data.transform(o.matrix_world); o.parent=None; o.matrix_world=Matrix.Identity(4)
    for o in new:
        if o.type!='MESH': bpy.data.objects.remove(o)
    V=np.concatenate([np.array([v.co for v in o.data.vertices]) for o in ms]); lib[p]=(ms,V)
    for o in ms:
        for m in o.data.materials:
            if not m or not m.use_nodes: continue
            m.blend_method='OPAQUE'
            for t in m.node_tree.nodes:
                if t.type=='TEX_IMAGE': t.interpolation='Cubic'
            b=m.node_tree.nodes.get('Principled BSDF')
            if b:
                for lk in list(b.inputs['Alpha'].links): m.node_tree.links.remove(lk)
                b.inputs['Alpha'].default_value=1
                gm_=cfg.get('piece_gamma',1.12); bcl=b.inputs['Base Color'].links
                if gm_!=1 and bcl:
                    src=bcl[0].from_socket; gn=m.node_tree.nodes.new('ShaderNodeGamma'); gn.inputs[1].default_value=gm_; m.node_tree.links.new(src,gn.inputs[0]); m.node_tree.links.new(gn.outputs[0],b.inputs['Base Color'])
                mb=cfg.get('piece_bump',0)
                bc=b.inputs['Base Color'].links
                if mb and bc: bp=m.node_tree.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=mb; bp.inputs['Distance'].default_value=.004; m.node_tree.links.new(bc[0].from_socket,bp.inputs['Height']); m.node_tree.links.new(bp.outputs['Normal'],b.inputs['Normal'])
        o.location=(0,0,-100)
    return lib[p]
for f in cfg.get('models',[]):
    ms,V=load(f['glb']); z0,z1=V[:,2].min(),V[:,2].max(); k=f['height']/(z1-z0); lo=V[V[:,2]<z0+(z1-z0)*f.get('foot',.08)]
    c=(lo.min(0)+lo.max(0))/2 if f.get('centre','foot')=='foot' else (V.min(0)+V.max(0))/2
    fr=max(lo[:,0].max()-lo[:,0].min(),lo[:,1].max()-lo[:,1].min())*k/2; bx,by=f['pos'][0]-C/2,R/2-f['pos'][1]; disc=f.get('disc',True); r=f.get('radius',max(.34,min(fr*1.08,.95))); up=.10 if disc else 0
    sx_,sy_=f.get('shift',(0,0)); M=Matrix.Translation((bx+sx_,by+sy_,up-f.get('sink',0)+f.get('lift',0)))@Matrix.Rotation(math.radians(f.get('turn',0)),4,'Z')@Matrix.Scale(k,4)@Matrix.Translation((-c[0],-c[1],-z0))
    for o in ms: q=bpy.data.objects.new('p',o.data); col.objects.link(q); q.matrix_world=M
    if disc:
        bpy.ops.mesh.primitive_cylinder_add(vertices=128,radius=r,depth=.085,location=(bx,by,.0525+.01)); d=bpy.context.object; d.data.materials.append(bmat); bv=d.modifiers.new('b','BEVEL'); bv.width=.02; bv.segments=4; bv.limit_method='ANGLE'; bpy.ops.object.shade_smooth(); d.data.use_auto_smooth=True
        bpy.ops.mesh.primitive_torus_add(major_radius=r+.004,minor_radius=.014,major_segments=128,minor_segments=12,location=(bx,by,.045)); t=bpy.context.object; t.data.materials.append(ringmat(f.get('ring',(.42,.27,.11)))); bpy.ops.object.shade_smooth()
for o in [o for ms,_ in lib.values() for o in ms]: o.hide_render=True
# --- shadow-only stand-ins for pieces painted in afterwards
for f in cfg.get('ghosts',[]):
    x,y=f['pos'][0]-C/2,R/2-f['pos'][1]; r=f['r']; h=f['h']
    for (rr,z,d) in ((r,.05,.1),(r*.62,h*.35,h*.6),(r*.45,h*.78,h*.4)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=rr,depth=d,location=(x,y,z)); o=bpy.context.object; o.visible_camera=False; o.visible_glossy=False; o.data.materials.append(bmat)
# --- upright cut-out pieces, drawn for this very camera
for f in cfg.get('cards',[]):
    im=img(f['cut']); Wd,Hd=im.size; px=np.empty(Wd*Hd*4,dtype=np.float32); im.pixels.foreach_get(px); al=px.reshape(Hd,Wd,4)[:,:,3]; ys,xs=np.where(al>.5); y0,y1=ys.min(),ys.max(); yaw,pit=cfg['camera'][0][1],cfg['camera'][0][2]
    k=f['height']/(y1-y0); cx=(xs.min()+xs.max())/2; v=[((a-cx)*k,0,(b-y0)*k) for a,b in ((0,0),(Wd,0),(Wd,Hd),(0,Hd))]; me=bpy.data.meshes.new('c'); me.from_pydata(v,[],[(0,1,2,3)]); u=me.uv_layers.new(); 
    for i,t in enumerate(((0,0),(1,0),(1,1),(0,1))): u.data[i].uv=t
    m=bpy.data.materials.new('c'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; t=n.new('ShaderNodeTexImage'); t.image=im; b=n['Principled BSDF']; l.new(t.outputs['Color'],b.inputs['Base Color']); l.new(t.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=f.get('emit',.5); b.inputs['Roughness'].default_value=.6; l.new(t.outputs['Alpha'],b.inputs['Alpha'])
    me.materials.append(m); o=bpy.data.objects.new('c',me); col.objects.link(o); o.location=(f['pos'][0]-C/2,R/2-f['pos'][1]-.3,.03); o.rotation_euler=(math.radians(-pit),0,math.radians(yaw))
# --- backdrop
if cfg.get('backdrop'):
    d=cfg.get('bd_dist',9); wd=cfg.get('bd_w',40); im=img(cfg['backdrop']); h=wd*im.size[1]/im.size[0]*cfg.get('bd_stretch',1); yaw=math.radians(cfg['camera'][0][1]); n=Vector((-math.sin(yaw),math.cos(yaw),0)); r_=Vector((math.cos(yaw),math.sin(yaw),0)); c=n*15; z0=cfg.get('bd_y',-1.0)-h/2
    v=[c-r_*wd/2+Vector((0,0,z0)),c+r_*wd/2+Vector((0,0,z0)),c+r_*wd/2+Vector((0,0,z0+h)),c-r_*wd/2+Vector((0,0,z0+h))]; me=bpy.data.meshes.new('bd'); me.from_pydata(v,[],[(0,1,2,3)]); u=me.uv_layers.new()
    for i,t in enumerate(((0,0),(1,0),(1,1),(0,1))): u.data[i].uv=t
    m=bpy.data.materials.new('bd'); m.use_nodes=True; nn=m.node_tree.nodes; nn.remove(nn['Principled BSDF']); t=nn.new('ShaderNodeTexImage'); t.image=im; e=nn.new('ShaderNodeEmission'); e.inputs['Strength'].default_value=cfg.get('bd_emit',.6); m.node_tree.links.new(t.outputs['Color'],e.inputs['Color']); m.node_tree.links.new(e.outputs[0],nn['Material Output'].inputs['Surface']); me.materials.append(m); col.objects.link(bpy.data.objects.new('bd',me))
# --- light
def light(kind,loc,power,color,size=1,target=(0,0,.6),soft=.25):
    l=bpy.data.lights.new('l',kind); l.energy=power; l.color=color
    if kind=='AREA': l.size=size
    if kind=='SPOT': l.spot_size=math.radians(size); l.spot_blend=.8; l.shadow_soft_size=soft
    o=bpy.data.objects.new('l',l); o.location=loc; col.objects.link(o); o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
for L in cfg.get('lights',[]): light(*L[:4],**(L[4] if len(L)>4 else {}))
if not cfg.get('lights'):
    rc=cfg.get('rim_col',(.3,.75,.7)); rl=cfg.get('rimlight',1000); light('SPOT',(-7.5,-5.5,8),cfg.get('key',8500),cfg.get('key_col',(1,.76,.52)),62,soft=.3); light('SPOT',(7.5,7,5),rl,rc,70,soft=.6,target=(1,1,1.2)); light('SPOT',(-7,7.5,5),rl*.6,rc,70,soft=.6,target=(-1,1,1.2)); light('AREA',(1.5,-10,9),cfg.get('fill',420),cfg.get('fill_col',(.9,.88,.92)),5)
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(*cfg.get('ambient',(.014,.016,.02)),1)
nn=wd.node_tree.nodes; lp=nn.new('ShaderNodeLightPath'); b1=nn['Background']; b2=nn.new('ShaderNodeBackground'); b2.inputs[0].default_value=(0,0,0,1); mxs=nn.new('ShaderNodeMixShader'); wd.node_tree.links.new(lp.outputs['Is Camera Ray'],mxs.inputs[0]); wd.node_tree.links.new(b1.outputs[0],mxs.inputs[1]); wd.node_tree.links.new(b2.outputs[0],mxs.inputs[2]); wd.node_tree.links.new(mxs.outputs[0],nn['World Output'].inputs[0])
# --- camera
cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); col.objects.link(cam); sc.camera=cam; cd.lens=cfg.get('lens',60); cd.dof.use_dof=False
def place(fr,yaw,pitch,dist,look):
    y,p=math.radians(yaw),math.radians(pitch); L=Vector(look); cam.location=L+Vector((dist*math.sin(y)*math.cos(p),-dist*math.cos(y)*math.cos(p),dist*math.sin(p))); cam.rotation_euler=(L-cam.location).to_track_quat('-Z','Y').to_euler(); cam.keyframe_insert('location',frame=fr); cam.keyframe_insert('rotation_euler',frame=fr)
ks=cfg['camera']
if cfg.get('orbit'):
    a,b_,N=cfg['orbit']; k=ks[0]
    for i in range(1,N+1): t=(i-1)/(N-1); t=t*t*(3-2*t); place(i,a+(b_-a)*t,*[k[2]+(ks[1][2]-k[2])*t,k[3]+(ks[1][3]-k[3])*t,k[4]] if len(ks)>1 else k[2:])
    sc.frame_start,sc.frame_end=cfg.get('range',[1,N])
else: place(1,*ks[0][1:])
r=sc.render; r.resolution_x,r.resolution_y=cfg.get('res',[3840,2160]); sc.view_settings.view_transform='Filmic'; sc.view_settings.look=cfg.get('look','Medium High Contrast'); sc.view_settings.exposure=cfg.get('exposure',.55); r.filter_size=cfg.get('filter',1.0) if hasattr(r,'filter_size') else 1
if cfg.get('engine','CYCLES')=='CYCLES':
    r.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices(); [setattr(d,'use',True) for d in pr.devices]; sc.cycles.device='GPU'; sc.cycles.samples=cfg.get('samples',96); sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'; sc.cycles.pixel_filter_type='BLACKMAN_HARRIS'; sc.cycles.filter_width=1.1; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.015; sc.cycles.max_bounces=6; r.use_persistent_data=True
else:
    r.engine='BLENDER_EEVEE'; e=sc.eevee
    for k,v in dict(taa_render_samples=cfg.get('samples',64),use_gtao=True,gtao_distance=.5,use_ssr=True,use_soft_shadows=True,shadow_cube_size='4096',light_threshold=.001,use_bloom=False).items(): setattr(e,k,v)
if cfg.get('save_blend'): bpy.ops.wm.save_as_mainfile(filepath=os.path.join(S,cfg['save_blend']))
if cfg.get('video'): r.filepath=os.path.join(S,cfg['out'],'f_'); r.fps=24; bpy.ops.render.render(animation=True)
else: sc.frame_set(1); r.filepath=os.path.join(S,cfg['out']); bpy.ops.render.render(write_still=True)
