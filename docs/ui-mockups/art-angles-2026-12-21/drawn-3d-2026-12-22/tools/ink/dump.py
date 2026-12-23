import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='/private/tmp/claude-501/-Users-daddymere-games-Dice-and-Destiny-v2/51090cb8-5e12-4430-ab54-460a0ad351be/scratchpad/regent/work/regent.blend')
arm=bpy.data.objects['RegentRig']; NM=[b.name for b in arm.data.bones]; IX={n:i for i,n in enumerate(NM)}; out={}
for o in bpy.data.objects:
    if o.type!='MESH': continue
    m=o.data; m.calc_loop_triangles(); n=len(m.vertices); v=np.empty(n*3,np.float32); m.vertices.foreach_get('co',v); v=v.reshape(-1,3); T=len(m.loop_triangles); t=np.empty(T*3,np.int32); m.loop_triangles.foreach_get('vertices',t); l=np.empty(T*3,np.int32); m.loop_triangles.foreach_get('loops',l)
    uv=np.empty(len(m.loops)*2,np.float32); m.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)[l].reshape(-1,3,2); g=[IX.get(x.name,-1) for x in o.vertex_groups]; I=np.zeros((n,4),np.int32); Wt=np.zeros((n,4),np.float32)
    for x in m.vertices:
        for k,q in enumerate(list(x.groups)[:4]): I[x.index,k]=g[q.group]; Wt[x.index,k]=q.weight
    k=o.name.replace('Regent_',''); out.update({k+'|v':v@np.array(o.matrix_world)[:3,:3].T+np.array(o.matrix_world)[:3,3],k+'|t':t.reshape(-1,3),k+'|uv':uv,k+'|I':I,k+'|W':Wt}); print(k,n,T,v.min(0).round(2),v.max(0).round(2),'nowt',(Wt.sum(1)<.5).sum())
out['bones']=np.array(NM); out['head']=np.array([np.array(b.head_local) for b in arm.data.bones]); out['tail']=np.array([np.array(b.tail_local) for b in arm.data.bones]); out['par']=np.array([IX[b.parent.name] if b.parent else -1 for b in arm.data.bones])
np.savez('/private/tmp/claude-501/-Users-daddymere-games-Dice-and-Destiny-v2/51090cb8-5e12-4430-ab54-460a0ad351be/scratchpad/ink/work/regent_parts.npz',**out); print(len(NM),'bones')
