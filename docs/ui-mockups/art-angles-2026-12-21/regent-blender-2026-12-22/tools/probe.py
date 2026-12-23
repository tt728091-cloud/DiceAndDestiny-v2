import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from rg import *; import numpy as np
bpy.ops.wm.open_mainfile(filepath=R+'/work/regent.blend')
for o in bpy.data.objects:
    if o.type!='MESH': continue
    me=o.data; v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); t=t.reshape(-1,3); c=v[t].mean(1); m=(np.abs(c[:,0]+.0)<.045)&(c[:,1]<-.36)&(c[:,2]>2.20)&(c[:,2]<2.31)
    if m.any():
        a=np.linalg.norm(np.cross(v[t[m,1]]-v[t[m,0]],v[t[m,2]]-v[t[m,0]]),axis=1)/2; print(o.name,m.sum(),'area',a.sum(),'biggest',np.sort(a)[-3:], c[m][np.argsort(a)[-3:]].round(3).tolist(),'ymin',c[m][:,1].min())
