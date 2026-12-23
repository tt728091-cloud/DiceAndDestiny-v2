"""blender -b -P slim.py -- in.glb out.glb triangles texture : game-weight copy"""
import bpy,sys
a,b,n,t=sys.argv[sys.argv.index('--')+1:][:4]; n,t=int(n),int(t)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a,merge_vertices=True); ms=[o for o in bpy.data.objects if o.type=='MESH']; T=sum(len(o.data.polygons) for o in ms)
for o in ms:
    bpy.context.view_layer.objects.active=o; k=len(o.data.polygons)
    if k>6000: m=o.modifiers.new('d','DECIMATE'); m.ratio=max(.02,n/T); m.use_collapse_triangulate=True; bpy.ops.object.modifier_apply(modifier='d')
for i in bpy.data.images:
    if i.size[0]>t: i.scale(t,round(t*i.size[1]/i.size[0]))
print('SLIM',T,'->',sum(len(o.data.polygons) for o in ms)); bpy.ops.export_scene.gltf(filepath=b,export_format='GLB',export_image_format='WEBP',export_image_quality=90)
