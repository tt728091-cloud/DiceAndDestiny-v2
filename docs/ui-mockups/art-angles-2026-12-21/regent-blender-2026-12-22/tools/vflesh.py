import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from rg import *; from sdf import *
a=sys.argv[sys.argv.index('--')+1:]; clear(); src=a[0]; d=np.load(R+f'/work/{src}.npz'); o=to_obj('b',d['v'],d['t']); clay(o,(.42,.33,.28),.5)
for n,c in (('teeth',(.7,.6,.4)),('claws',(.1,.08,.07))): q=np.load(R+f'/work/{n}.npz'); clay(to_obj(n,q['v'],q['t']),c,.35)
if src!='skin': q=np.load(R+'/work/meat.npz'); clay(to_obj('m',q['v'],q['t']),(.30,.04,.03),.4)
if src=='skin' and len(a)>2: q=np.load(R+'/work/meat.npz'); clay(to_obj('m',q['v'],q['t']),(.25,.035,.03),.4)
g=np.load(R+'/work/gown_hi.npz'); me=bpy.data.meshes.new('g'); me.from_pydata(g['v'].tolist(),[],g['q'].tolist()); go=bpy.data.objects.new('g',me); bpy.context.scene.collection.objects.link(go); clay(go,(.2,.2,.2),.8)
studio(2.4); cycles(1000,1000,32); V=dict(face=(24,-2,1.7,(0,-.36,2.16)),all=(20,8,6.2,(0,-.05,1.25)),chest=(-22,4,2.6,(0,-.1,1.7)),arm=(62,14,2.4,(.3,-.15,1.5)),leg=(30,8,2.4,(0,0,.45)),back=(150,10,3.2,(0,0,1.6)))
for w in a[1].split(','): cam(*V[w],70); shot(R+f'/shots/F_{w}.png')
