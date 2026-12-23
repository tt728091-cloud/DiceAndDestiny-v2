import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from rg import *
clear()
def grab(f,x,scale=1,z0=True):
    os_=append(f); os_=[o for o in os_ if o.type=='MESH']
    e=bpy.data.objects.new('e',None); bpy.context.scene.collection.objects.link(e)
    bpy.context.view_layer.update()
    pts=[o.matrix_world@Vector(c) for o in os_ for c in o.bound_box]
    lo=Vector([min(p[i] for p in pts) for i in range(3)]); hi=Vector([max(p[i] for p in pts) for i in range(3)])
    print("SET",x,len(os_),[round(v,2) for v in hi-lo],[round(v,2) for v in lo], os_[0].parent)
    c=(lo+hi)/2
    for o in os_:
        mw=o.matrix_world.copy(); o.parent=None
        o.matrix_world=Matrix.Translation(Vector((x,0,0)))@Matrix.Scale(scale,4)@Matrix.Translation(Vector((-c.x,-c.y,-lo.z)))@mw
        clay(o)
        for m in o.modifiers:
            if m.type in('MULTIRES','SUBSURF'):
                if m.type=='MULTIRES': m.render_levels=m.total_levels
                else: m.render_levels=2
        for p in o.data.polygons: p.use_smooth=True
grab(lambda n:n=='GEO-body_male_realistic',-2.4)
grab(lambda n:n.startswith('GEO-skelet'),-1.2)
grab({'Hand  - Realistic'},-.2,5); grab({'Foot - Realistic'},1.1,5)
grab({'Skull - Realistic'},2.1,5); grab({'Jaw - Realistic'},3.0,6)
cycles(2400,1300,48); studio(); area((0,-4,3),(0,0,1),300,4)
cam(0,6,9.6,(.4,0,.95),70); shot(R+'/shots/hbm.png')
