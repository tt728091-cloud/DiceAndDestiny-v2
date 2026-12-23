import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from rg import *; import numpy as np
clear(); o=append(lambda n:n in('GEO-body_male_realistic','GEO-head_male_realistic','GEO-hand_male_realistic','GEO-body_male_realistic.eye.L','GEO-body_male_realistic.eye.R')); print([x.name for x in o])
for x in o:
    for m in x.modifiers: print(x.name,m.type,getattr(m,'total_levels',''),getattr(m,'render_levels','')); 
    for m in x.modifiers:
        if m.type=='MULTIRES': m.levels=m.total_levels
    dg=bpy.context.evaluated_depsgraph_get(); e=x.evaluated_get(dg); me=e.to_mesh(); n=len(me.vertices); v=np.empty(n*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); M=np.array(x.matrix_world); v=v@M[:3,:3].T+M[:3,3]; me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); t=t.reshape(-1,3)
    print(x.name,n,len(t),v.min(0).round(3),v.max(0).round(3)); np.savez(R+'/work/hb_%s.npz'%x.name.replace('GEO-',''),v=v,t=t)
