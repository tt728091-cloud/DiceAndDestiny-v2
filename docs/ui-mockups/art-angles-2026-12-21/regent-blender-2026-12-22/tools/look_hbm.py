import bpy
for o in bpy.data.objects:
    if o.type=='MESH':
        m=o.data; print("OBJ",o.name,len(m.vertices),len(m.polygons),[round(x,2) for x in o.dimensions],[x.type for x in o.modifiers],len(m.uv_layers), o.asset_data is not None)
