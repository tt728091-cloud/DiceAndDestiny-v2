"""Load the full detail Regent with materials. mode: pbr (look), color / orm / normal (baking)"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from rg import *; from sdf import *; import mats, json
J=json.load(open(R+'/work/joints.json')); CM=Matrix(json.load(open(R+'/work/crown_m.json'))); BM=Matrix.Translation((0,-.60,1.265))
def L(n): return np.load(R+f'/work/{n}.npz')
def solid(name,mat,attrs=(),M=None,src=None):
    d=L(src or name); o=to_obj(name,d['v'],d['t']); o.data.materials.append(mat)
    for a in attrs: attr(o,a,d[a])
    if M is not None: o.matrix_world=M
    return o
def teeth(mat):
    d=L('teeth'); hp=L('headparts'); v=d['v'].copy(); t=d['t']; n=len(v)
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    c,l=connected_components(coo_matrix((np.ones(len(t)*2,np.int8),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(n,n)),directed=False); return v,t,c,l
def quads(name,mat,sub=0):
    d=L(name+'_hi'); me=bpy.data.meshes.new(name); me.from_pydata(d['v'].tolist(),[],d['q'].tolist()); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    u=d['uv'].copy(); 
    if name=='cape': u=np.stack([u[:,0]/3.4558,1-u[:,1]/2.02],1)
    else: u=np.stack([u[:,0]/float(d['circ']),1-u[:,1]/1.36],1)
    y=me.uv_layers.new(name='cloth'); y.data.foreach_set('uv',u.astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o.data.materials.append(mat)
    if sub: m=o.modifiers.new('s','SUBSURF'); m.render_levels=sub; m.levels=sub
    return o
def instances(mm,only=None):
    d=L('place'); out=[]; me={}
    for M,n,gp in zip(d['M'],d['mesh'],d['grp']):
        if only and not only(n,gp): continue
        if n not in me:
            s=L(n); ob=to_obj(n,s['v'],s['t']); me[n]=ob.data; ob.data.materials.append(mm['barn' if n.startswith('barn') else ('iron' if n in('link','cuff') else 'brass')]); bpy.data.objects.remove(ob)
        o=bpy.data.objects.new(n,me[n]); o.matrix_world=Matrix(M.tolist()); bpy.context.scene.collection.objects.link(o); out.append(o)
    return out
def everything(mode='pbr',inst=True,need=None):
    mm=dict(barn=mats.shell(mode),iron=mats.iron(mode),brass=mats.gilt(mode,(.62,.40,.145),name='brass',amt=.12,grn=.9)); o={}; w=lambda n:need is None or n in need
    if w('skin'): o['skin']=solid('skin',mats.skin(mode),('bone','wound','socket'))
    if w('meat'): o['meat']=solid('meat',mats.meat(mode),('bone',))
    if w('eyes'): o['eyes']=solid('eyes',mats.eye(mode),('gaze',))
    if w('bones'): o['bones']=solid('bones',mats.bone(mode))
    if w('head'): o['head']=solid('head',mats.bone(mode,name='skull'))
    if w('claws'): o['claws']=solid('claws',mats.claw(mode))
    if w('roots'): o['roots']=solid('roots',mats.root(mode),('cav','u'))
    if w('teeth'): o['teeth']=solid('teeth',mats.tooth(mode),('root',))
    if w('crown'): o['crown']=solid('crown',mats.gilt(mode),M=CM)
    if w('bowl'): o['bowl']=solid('bowl',mats.gilt(mode,(.62,.335,.145),(.085,.040,.020),name='bronze',amt=.13),M=BM)
    if w('cape'): o['cape']=quads('cape',mats.cape(mode),1)
    if w('gown'): o['gown']=quads('gown',mats.gown(mode),1)
    if inst: o['inst']=instances(mm)
    o['mm']=mm; return o
