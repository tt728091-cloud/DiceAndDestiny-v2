"""blender -b -P viewrender.py -- model.glb out.png yaw pitch  : even-lit picture of a model from a known camera (same maths as paint3d.proj); prints CAM yaw,pit,inv,sc,tx,ty"""
import bpy,sys,math,numpy as np
from mathutils import Vector,Matrix
glb,out,yaw,pit=sys.argv[sys.argv.index('--')+1:][:4]; yaw,pit=math.radians(float(yaw)),math.radians(float(pit)); inv=.35
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; bpy.ops.import_scene.gltf(filepath=glb); bpy.context.view_layer.update(); ms=[o for o in bpy.data.objects if o.type=='MESH']
P=np.concatenate([np.array([o.matrix_world@v.co for v in o.data.vertices]) for o in ms]); X=np.stack([P[:,0],P[:,2],-P[:,1]],1)   # back to gltf axes
cy,sy,cp,sp=math.cos(yaw),math.sin(yaw),math.cos(pit),math.sin(pit); x=X[:,0]*cy+X[:,2]*sy; z=-X[:,0]*sy+X[:,2]*cy; y=X[:,1]*cp-z*sp; z=X[:,1]*sp+z*cp; k=1/(1-z*inv); x,y=x*k,y*k
s=.90/max(x.max()-x.min(),y.max()-y.min()); tx=-s*(x.max()+x.min())/2; ty=s*(y.max()+y.min())/2; print('CAM',yaw,pit,inv,s,tx,ty)
D=1/inv; vd=Vector((-sy*cp,-cy*cp,sp)); cd=bpy.data.cameras.new('c'); cam=bpy.data.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam; cam.location=vd*D; cam.rotation_euler=(-vd).to_track_quat('-Z','Y').to_euler(); cd.sensor_width=36; cd.lens=36*s*D; cd.shift_x=-tx; cd.shift_y=ty; cd.clip_start=.01
for m in bpy.data.materials:
    if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes:
        b=m.node_tree.nodes['Principled BSDF']
        for l in list(b.inputs['Metallic'].links): 
            q=m.node_tree.nodes.new('ShaderNodeMath'); q.operation='MULTIPLY'; q.inputs[1].default_value=.55; m.node_tree.links.new(l.from_socket,q.inputs[0]); m.node_tree.links.new(q.outputs[0],b.inputs['Metallic'])
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.76,.78,1); w.node_tree.nodes['Background'].inputs[1].default_value=.9
r_=Vector((cy,-sy,0)); 
for d,e in ((vd+Vector((0,0,1.1))-r_*.9,70),(vd+r_*1.4+Vector((0,0,.3)),35)):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=2; o=bpy.data.objects.new('l',l); sc.collection.objects.link(o); o.location=d.normalized()*3; o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
r=sc.render; r.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices(); [setattr(d,'use',True) for d in pr.devices]; sc.cycles.device='GPU'; sc.cycles.samples=24; sc.cycles.use_denoising=True; r.resolution_x=r.resolution_y=1536; sc.view_settings.view_transform='Standard'; r.filepath=out; bpy.ops.render.render(write_still=True)
