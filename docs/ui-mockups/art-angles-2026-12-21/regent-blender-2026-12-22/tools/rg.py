"""Shared helpers for building the Regent."""
import bpy, math, os, sys
from mathutils import Vector, Matrix
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HBM=R+'/dl/hbm/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend'
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def append(names):
    with bpy.data.libraries.load(HBM) as (a,b): b.objects=[n for n in a.objects if n in names] if not callable(names) else [n for n in a.objects if names(n)]
    out=[]
    for o in b.objects:
        if o.asset_data: o.asset_clear()
        bpy.context.scene.collection.objects.link(o); out.append(o)
    return out
def cycles(w=1200,h=1200,s=64):
    sc=bpy.context.scene; sc.render.engine='CYCLES'
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
    for d in p.devices: d.use=True
    sc.cycles.device='GPU'; sc.cycles.samples=s; sc.cycles.use_denoising=True
    sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.resolution_percentage=100
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
def area(loc,to,power,size,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.energy=power; l.size=size; l.color=col
    o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    bpy.context.scene.collection.objects.link(o); return o
def cam(yaw,pit,dist,look,lens=60):
    c=bpy.data.cameras.new('c'); c.lens=lens; o=bpy.data.objects.new('c',c); bpy.context.scene.collection.objects.link(o)
    y,p=math.radians(yaw),math.radians(pit); L=Vector(look)
    o.location=L+dist*Vector((math.sin(y)*math.cos(p),-math.cos(y)*math.cos(p),math.sin(p)))
    o.rotation_euler=(L-o.location).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=o; return o
def world(c=(.05,.055,.06),s=1):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True
    b=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value=(*c,1); b.inputs[1].default_value=s
def studio(h=1.8):
    world((.35,.38,.42),.25)
    area((-2.2,-2.6,h*1.5),(0,0,h*.6),220,1.2,(1,.95,.88)); area((2.6,1.8,h*1.3),(0,0,h*.6),260,.8,(.55,.8,1)); area((2.4,-2,h*.5),(0,0,h*.5),40,2)
def shot(path):
    bpy.context.scene.render.filepath=path; bpy.ops.render.render(write_still=True)
def clay(o,c=(.35,.35,.35),r=.55):
    m=bpy.data.materials.new('clay'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r
    o.data.materials.clear(); o.data.materials.append(m)
