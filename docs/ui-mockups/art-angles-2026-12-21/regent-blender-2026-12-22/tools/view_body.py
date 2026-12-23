import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from rg import *; import sdf, numpy as np, json
clear(); J=json.load(open(R+'/work/joints.json'))
def add(n,c,r):
    d=np.load(R+f'/work/{n}.npz'); o=sdf.to_obj(n,d['v'],d['t']); clay(o,c,r); return o
add('skin',(.10,.085,.075),.38); add('bones',(.5,.42,.30),.5); add('head',(.5,.42,.30),.5); add('teeth',(.6,.5,.3),.3); add('claws',(.03,.025,.02),.25)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.09,location=J['mouth'],segments=48,ring_count=24); clay(bpy.context.object,(.05,.6,.15),.1); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cone_add(radius1=.14,radius2=.25,depth=.13,location=(0,-.60,1.345),vertices=64,end_fill_type='NOTHING'); clay(bpy.context.object,(.5,.35,.08),.3)
cycles(1000,1200,32); studio(2.4); m=J['mouth']
V=dict(front=(12,10,5.2,(0,-.1,1.28)),chest=(-20,8,1.9,(0,-.1,1.72)),hand=(28,10,1.3,(.12,-.45,1.36)),face=(28,3,1.5,(0,m[1]+.08,2.12)))
for n in (sys.argv[sys.argv.index('--')+1:] or V): cam(*V[n]); shot(R+f'/shots/body_{n}.png')
