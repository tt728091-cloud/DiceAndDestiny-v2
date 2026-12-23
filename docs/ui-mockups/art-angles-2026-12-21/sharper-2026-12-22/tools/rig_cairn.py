"""blender -b -P rig_cairn.py -- in.glb out.glb : a simple skeleton and one cleaver swing"""
import bpy,sys,math,numpy as np
from mathutils import Matrix,Vector
a,b=sys.argv[sys.argv.index('--')+1:][:2]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a); ms=[o for o in bpy.data.objects if o.type=='MESH']; sc=bpy.context.scene; sc.render.fps=30
P=lambda x,y,z: np.array([x,-z,y],float)      # model axes -> Blender axes
B={ # name: parent, joint, tip, [(from,to,radius)...]
'base':(None,P(-.06,-.10,-.03),P(-.06,-.02,-.03),[(P(-.06,-.08,-.03),P(-.06,-.04,-.03),.15),(P(-.15,-.1,.05),P(-.27,-.25,.10),.10),(P(-.27,-.25,.1),P(-.28,-.42,.05),.09),(P(-.28,-.45,.0),P(-.36,-.47,.18),.07),(P(.05,-.1,.05),P(.13,-.25,.1),.10),(P(.13,-.25,.1),P(.13,-.42,.05),.09),(P(.12,-.46,.0),P(.22,-.47,.2),.07),(P(.0,-.15,-.15),P(.0,-.25,-.18),.13)]),
'spine':('base',P(-.06,-.02,-.03),P(-.04,.24,-.02),[(P(-.05,.08,-.0),P(-.04,.24,-.02),.16),(P(-.04,.30,-.05),P(-.04,.05,-.15),.15),(P(-.18,.30,-.03),P(.12,.30,-.03),.10)]),
'head':('spine',P(-.03,.29,.10),P(-.03,.20,.35),[(P(-.03,.33,.16),P(-.03,.22,.34),.11),(P(-.19,.44,.1),P(.12,.44,.1),.07)]),
'armR':('spine',P(-.23,.22,.02),P(-.30,.03,.02),[(P(-.25,.17,.02),P(-.30,.05,.02),.075)]),
'foreR':('armR',P(-.30,.03,.02),P(-.35,-.07,.20),[(P(-.31,.0,.05),P(-.345,-.06,.18),.065)]),
'knife':('foreR',P(-.35,-.07,.20),P(-.355,.1,.26),[(P(-.36,-.05,.23),P(-.355,.28,.28),.075),(P(-.35,-.17,.24),P(-.36,-.05,.23),.06)]),
'armL':('spine',P(.16,.21,.02),P(.26,.05,.02),[(P(.18,.17,.02),P(.26,.06,.02),.075)]),
'foreL':('armL',P(.26,.05,.02),P(.31,-.10,.12),[(P(.28,.03,.03),P(.32,-.10,.10),.11)]),
'tail1':('base',P(.0,-.22,-.18),P(.05,-.36,-.30),[(P(.02,-.28,-.24),P(.05,-.36,-.30),.08)]),
'tail2':('tail1',P(.05,-.36,-.30),P(.40,-.46,-.12),[(P(.08,-.39,-.32),P(.25,-.43,-.28),.08),(P(.25,-.43,-.28),P(.40,-.46,-.1),.07)])}
ad=bpy.data.armatures.new('rig'); rig=bpy.data.objects.new('rig',ad); sc.collection.objects.link(rig); bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode='EDIT')
for n,(p,j,t,_) in B.items():
    e=ad.edit_bones.new(n); e.head=Vector(j); e.tail=Vector(t)
    if p: e.parent=ad.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT'); names=list(B)
def seg(X,a,b): d=b-a; t=np.clip(((X-a)@d)/(d@d+1e-12),0,1); return np.linalg.norm(X-(a+t[:,None]*d),axis=1)
for o in ms:
    X=np.array([o.matrix_world@v.co for v in o.data.vertices]); D=np.stack([np.min([seg(X,p,q)/r for p,q,r in B[n][3]],0) for n in names],1); W=np.exp(-3.2*(D**2-D.min(1,keepdims=True)**2)); W[D>D.min(1,keepdims=True)*1.9+.15]=0
    k=names.index('knife'); hard=(X[:,0]<-.305)&(-X[:,1]>.235)&(X[:,2]>-.0); W[hard]=0; W[hard,k]=1      # the blade never bends
    if o.name.startswith('cloth') or 'cloth' in o.data.name: W[:]=0; W[:,names.index('base')]=1
    W/=W.sum(1,keepdims=True); W[W<.03]=0; W/=W.sum(1,keepdims=True)
    for i,n in enumerate(names):
        g=o.vertex_groups.new(name=n); w=np.round(W[:,i],2)
        for val in np.unique(w[w>0]): g.add(np.where(w==val)[0].tolist(),float(val),'REPLACE')
    M=o.matrix_world.copy(); o.parent=rig; o.matrix_world=M; m=o.modifiers.new('a','ARMATURE'); m.object=rig
Rx=lambda d:Matrix.Rotation(math.radians(d),3,'X'); Ry=lambda d:Matrix.Rotation(math.radians(d),3,'Y'); Rz=lambda d:Matrix.Rotation(math.radians(d),3,'Z')
K={ # seconds: bone -> turn
0:{},
.55:dict(spine=Rz(-20)@Rx(-9),head=Rz(12)@Rx(4),armR=Rx(-88)@Ry(-14),foreR=Rx(-46),knife=Rx(18),armL=Rx(-22),foreL=Rx(-20),tail1=Rz(10),tail2=Rz(14)),
.72:dict(spine=Rz(-22)@Rx(-11),head=Rz(14)@Rx(6),armR=Rx(-96)@Ry(-14),foreR=Rx(-52),knife=Rx(24),armL=Rx(-26),foreL=Rx(-22),tail1=Rz(12),tail2=Rz(18)),
.90:dict(spine=Rz(16)@Rx(20),head=Rz(-8)@Rx(-8),armR=Rx(-30)@Ry(10),foreR=Rx(8),knife=Rx(46),armL=Rx(26),foreL=Rx(-6),tail1=Rz(-14),tail2=Rz(-22)),
1.12:dict(spine=Rz(18)@Rx(23),head=Rz(-8)@Rx(-10),armR=Rx(-24)@Ry(12),foreR=Rx(10),knife=Rx(50),armL=Rx(28),foreL=Rx(-6),tail1=Rz(-16),tail2=Rz(-26)),
1.9:{}}
act=bpy.data.actions.new('chop'); rig.animation_data_create(); rig.animation_data.action=act
for t,q in K.items():
    for n in names:
        pb=rig.pose.bones[n]; pb.rotation_mode='QUATERNION'; R=ad.bones[n].matrix_local.to_3x3(); pb.rotation_quaternion=(R.inverted()@q.get(n,Matrix.Identity(3))@R).to_quaternion(); pb.keyframe_insert('rotation_quaternion',frame=round(t*30))
bpy.ops.export_scene.gltf(filepath=b,export_format='GLB',export_animations=True,export_image_format='WEBP',export_image_quality=92,export_influence_nb=4); print('RIGGED')
