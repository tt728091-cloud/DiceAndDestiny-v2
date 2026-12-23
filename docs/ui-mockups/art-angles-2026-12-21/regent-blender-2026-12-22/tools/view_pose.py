import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from rg import *
import numpy as np, json
clear(); d=np.load(R+'/work/posed.npz'); J=json.load(open(R+'/work/joints.json'))
col=dict(arm=(.5,.4,.3))
for k in [x[:-2] for x in d.files if x.endswith('|v')]:
    me=bpy.data.meshes.new(k); me.from_pydata(d[k+'|v'].tolist(),[],d[k+'|t'].tolist()); o=bpy.data.objects.new(k,me); bpy.context.scene.collection.objects.link(o)
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); clay(o,(.55,.5,.42))
bpy.ops.mesh.primitive_uv_sphere_add(radius=.072,location=J['mouth'],segments=48,ring_count=24); clay(bpy.context.object,(.05,.6,.15),.1)
bpy.ops.mesh.primitive_cone_add(radius1=.14,radius2=.25,depth=.13,location=(0,-.60,1.345),vertices=64,end_fill_type='NOTHING'); clay(bpy.context.object,(.5,.35,.08),.3)
cycles(900,1100,24); studio(2.4)
for n,a in dict(front=(0,8,6.4,(0,-.1,1.25)),q=(38,14,6.4,(0,-.1,1.25)),hand=(35,18,1.9,(.05,-.45,1.36)),face=(25,5,2.0,(0,-.2,2.15))).items():
    cam(*a); shot(R+f'/shots/pose_{n}.png')
