import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from rg import *; import sdf, numpy as np, json
J=json.load(open(R+'/work/joints.json')); what=sys.argv[sys.argv.index('--')+1:]
def met(o,c,r,m=1.):
    clay(o,c,r); o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=m
def add(n,c,r,m=0):
    d=np.load(R+f'/work/{n}.npz'); o=sdf.to_obj(n,d['v'],d['t']); met(o,c,r,m); return o
def crownM():
    c=np.load(R+'/work/posed.npz')['cranium|v']; y=(c[:,1].min()+c[:,1].max())/2; return Matrix.Translation((0,y-.012,2.285))@Matrix.Rotation(math.radians(5),4,'Y')@Matrix.Rotation(math.radians(-6),4,'X')
for w in what:
    clear()
    if w=='crown':
        add('crown',(.75,.52,.2),.33,1); cycles(1100,900,48); studio(.5); area((0,-1.2,.9),(0,0,.2),20,.8); cam(22,14,1.35,(0,0,.17),60)
    if w=='bowl':
        add('bowl',(.55,.33,.14),.35,1); 
        for i in range(3): o=add(f'barn{i}',(.5,.47,.4),.7); o.scale=(.022,)*3; o.location=(-.05+.05*i,-.33,.02)
        cycles(1100,900,48); studio(.5); area((0,-1.2,.9),(0,0,.1),20,.8); cam(10,24,1.35,(0,-.05,.06),60)
    if w in('all','back','rootclose'):
        add('skin',(.10,.085,.075),.38); add('bones',(.5,.42,.30),.5); add('head',(.5,.42,.30),.5); add('teeth',(.6,.5,.3),.3); add('claws',(.03,.025,.02),.25); add('roots',(.06,.035,.03),.4)
        o=add('crown',(.75,.52,.2),.33,1); o.matrix_world=crownM(); o=add('bowl',(.55,.33,.14),.35,1); o.location=(0,-.60,1.265)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.088,location=J['mouth'],segments=48,ring_count=24); clay(bpy.context.object,(.05,.6,.15),.1); bpy.ops.object.shade_smooth()
        cycles(1100,1200,40); studio(2.4); a=dict(all=(16,14,6.6,(0,-.1,1.32)),back=(160,16,6.6,(0,0,1.3)),rootclose=(-40,14,2.2,(-.7,-.2,.8)))[w]; cam(*a)
    shot(R+f'/shots/p_{w}.png')
