import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from rg import *
import numpy as np, json
clear(); os_=[o for o in append(lambda n:n.startswith('GEO-skelet')) if o.type=='MESH']
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
P=[]; F=[]; info={}; n=0
for o in os_:
    for m in o.modifiers:
        if m.type=='SUBSURF': m.levels=1; m.render_levels=1
dg.update()
root=min((o.matrix_world@Vector(c)).z for o in os_ for c in o.bound_box)
pel=[o for o in os_ if 'sacr' in o.name] or os_; cx=pel[0].matrix_world.translation.x
cx=np.mean([ (o.matrix_world@Vector(c)).x for o in os_ if o.name.endswith(('.L','.R')) for c in o.bound_box])
for o in os_:
    e=o.evaluated_get(dg); me=e.to_mesh(); me.calc_loop_triangles()
    v=np.array([o.matrix_world@x.co for x in me.vertices]); v[:,0]-=cx; v[:,2]-=root
    t=np.array([l.vertices[:] for l in me.loop_triangles])
    if o.matrix_world.determinant()<0: t=t[:,::-1]
    k=o.name.replace('GEO-skeletion.',''); np.savez(R+'/work/sk_'+k+'.npz',v=v,t=t)
    c=v.mean(0); org=np.array(o.matrix_world.translation); org[0]-=cx; org[2]-=root
    info[k]=dict(c=c.round(3).tolist(),org=org.round(3).tolist(),lo=v.min(0).round(3).tolist(),hi=v.max(0).round(3).tolist(),n=len(v),par=o.parent.name.replace('GEO-skeletion.','') if o.parent else None)
json.dump(info,open(R+'/work/skel.json','w'),indent=0)
for k,i in sorted(info.items()):
    if not k.endswith('.R'): print("B",k,i['c'],i['org'],i['n'],i['par'])
