"""Bake the sculpt's detail and materials onto the light meshes. usage: bake.py -- set size passes"""
import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from hi import *; from layout import *; import time
a=sys.argv[sys.argv.index('--')+1:]; st,size,passes=a[0],int(a[1]),a[2].split(','); T0=time.time(); clear()
def lowmesh(n):
    d=L(n+'_low'); r=SETS[st][n]
    if n in('cape','gown'):
        v,t=d['v'],d['t']; u=d['uv'].reshape(-1,2).copy(); u=np.stack([u[:,0]/3.4558,u[:,1]/2.02*.5845],1) if n=='cape' else np.stack([u[:,0]/3.4558,.592+u[:,1]/1.36*.3935],1)
    else: v=d['v']; t=d['vm'][d['f']]; u=d['uv'][d['f']].reshape(-1,2)*r[2]*.996+np.array(r[:2])+.002*r[2]
    o=to_obj(n+'_low',v,t); y=o.data.uv_layers.new(name='uv'); y.data.foreach_set('uv',u.astype(np.float32).ravel()); return o
sc=bpy.context.scene
for ps in passes:
    clear(); mode={'color':'color','orm':'orm','normal':'normal'}[ps]; mm=None; o=everything(mode,inst=False,need=NEED[st]); mm=o['mm']; img=bpy.data.images.new(ps,size,size,alpha=False,float_buffer=False); img.colorspace_settings.name='sRGB' if ps=='color' else 'Non-Color'; img.generated_color=(0.5,.5,1,1) if ps=='normal' else (0,0,0,1)
    cycles(64,64,1); sc=bpy.context.scene; sc.cycles.samples=dict(color=10,orm=10,normal=4)[ps]; sc.cycles.use_denoising=False; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
    bm=bpy.data.materials.new('b'); bm.use_nodes=True; tn=bm.node_tree.nodes.new('ShaderNodeTexImage'); tn.image=img; bm.node_tree.nodes.active=tn; k=0
    for n in SETS[st]:
        lo=lowmesh(n); lo.data.materials.append(bm); k+=1
        if n in('crown','bowl'): lo.matrix_world=CM if n=='crown' else BM; hi=o[n]
        elif n in o: hi=o[n]
        else: hi=solid(n,mm['barn' if n.startswith('barn') else 'iron' if n in('link','cuff') else 'brass']); hi.matrix_world=lo.matrix_world=Matrix.Translation((60+k*4,0,0))
        bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active=lo; b=sc.render.bake; b.use_selected_to_active=True; b.cage_extrusion=EXT[n]; b.max_ray_distance=EXT[n]*2.6; b.margin=10; b.use_clear=False; b.margin_type='EXTEND'
        for x in bpy.data.objects:  # light copies must not shade the sculpt
            if x.name.endswith('_low') and x is not lo: x.hide_render=True
        lo.visible_diffuse=lo.visible_glossy=lo.visible_shadow=lo.visible_transmission=False
        bpy.ops.object.bake(type='NORMAL' if ps=='normal' else 'EMIT',margin=10,use_clear=False); lo.hide_render=True
    img.filepath_raw=R+f'/tex/bk_{st}_{ps}.png'; img.file_format='PNG'; img.save(); print('BAKE',st,ps,'%.0fs'%(time.time()-T0),flush=True)
