import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from rg import *; import sdf, numpy as np, json
J=json.load(open(R+'/work/joints.json')); a=sys.argv[sys.argv.index('--')+1:]; suf=a[0] if a else ''; suf='' if suf=='-' else suf; views=a[1:] or ['all']
clear()
def met(o,c,r,m=1.):
    clay(o,c,r); o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=m
def add(n,c,r,m=0):
    d=np.load(R+f'/work/{n}.npz'); o=sdf.to_obj(n,d['v'],d['t']); met(o,c,r,m); return o
add('skin',(.10,.085,.075),.38); add('bones',(.5,.42,.30),.5); add('head',(.5,.42,.30),.5); add('teeth',(.6,.5,.3),.3); add('claws',(.03,.025,.02),.25); add('roots',(.06,.035,.03),.4)
o=add('crown',(.75,.52,.2),.33,1); o.matrix_world=Matrix(json.load(open(R+'/work/crown_m.json'))); o=add('bowl',(.55,.33,.14),.35,1); o.location=(0,-.60,1.265)
for n,c in(('cape',(.07,.10,.075)),('gown',(.085,.085,.06))):
    d=np.load(R+f'/work/{n}{suf}.npz'); me=bpy.data.meshes.new(n); me.from_pydata(d['v'].tolist(),[],d['q'].tolist()); o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o); clay(o,c,.6)
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); m=o.modifiers.new('s','SUBSURF'); m.render_levels=1 if len(me.vertices)<60000 else 0; m=o.modifiers.new('t','SOLIDIFY'); m.thickness=.004
bpy.ops.mesh.primitive_uv_sphere_add(radius=.088,location=J['mouth'],segments=48,ring_count=24); clay(bpy.context.object,(.05,.6,.15),.1); bpy.ops.object.shade_smooth()
cycles(1000,1100,40); studio(2.4)
V=dict(all=(16,14,6.4,(0,-.1,1.32)),front=(-12,28,6.4,(0,-.1,1.25)),back=(160,16,6.4,(0,0,1.3)),side=(80,10,6.4,(0,0,1.3)),chest=(12,8,2.6,(0,-.2,1.75)))
for w in views: cam(*V[w]); shot(R+f'/shots/v{suf}_{w}.png')
