"""Materials: every surface is its own thing (rotten skin, bone, horn, gilt, iron, wet root, brocade, linen, shell)."""
import bpy, os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T=R+'/tex/'
SC=lambda n,m:T+f'{n}/{n}_2K-JPG_{m}.jpg'
class G:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear(); s.co=s.n('ShaderNodeTexCoord').outputs['Object']; s.geo=s.n('ShaderNodeNewGeometry')
    def n(s,k,**p):
        x=s.t.nodes.new(k)
        for a,b in p.items(): setattr(x,a,b)
        return x
    def set(s,sock,v):
        if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,sock)
        else:
            if isinstance(v,(tuple,list)) and len(v)==3 and sock.type=='RGBA': v=(*v,1)
            sock.default_value=v
    def math(s,op,a,b=0.,c=None,clamp=False):
        x=s.n('ShaderNodeMath',operation=op,use_clamp=clamp); s.set(x.inputs[0],a); s.set(x.inputs[1],b)
        if c is not None: s.set(x.inputs[2],c)
        return x.outputs[0]
    def add(s,a,b): return s.math('ADD',a,b)
    def mul(s,a,b): return s.math('MULTIPLY',a,b)
    def sub(s,a,b): return s.math('SUBTRACT',a,b)
    def step(s,x,a,b,to0=0.,to1=1.):
        r=s.n('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); s.set(r.inputs['Value'],x); r.inputs['From Min'].default_value=a; r.inputs['From Max'].default_value=b; r.inputs['To Min'].default_value=to0; r.inputs['To Max'].default_value=to1; return r.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        x=s.n('ShaderNodeMix',data_type='RGBA',blend_type=mode); s.set(x.inputs[0],f); s.set(x.inputs[6],a); s.set(x.inputs[7],b); return x.outputs[2]
    def fmix(s,f,a,b): x=s.n('ShaderNodeMix',data_type='FLOAT'); s.set(x.inputs[0],f); s.set(x.inputs[2],a); s.set(x.inputs[3],b); return x.outputs[0]
    def vec(s,co,sc): x=s.n('ShaderNodeMapping'); s.set(x.inputs[0],co); x.inputs['Scale'].default_value=sc; return x.outputs[0]
    def noise(s,scale,detail=5,rough=.55,sc=(1,1,1),off=0,co=None,dist=0.):
        x=s.n('ShaderNodeTexNoise'); mp=s.n('ShaderNodeMapping'); s.set(mp.inputs[0],co or s.co); mp.inputs['Scale'].default_value=sc; mp.inputs['Location'].default_value=(off,off*1.7,-off); s.set(x.inputs['Vector'],mp.outputs[0]); x.inputs['Scale'].default_value=scale; x.inputs['Detail'].default_value=detail; x.inputs['Roughness'].default_value=rough; x.inputs['Distortion'].default_value=dist; return x.outputs[0]
    def img(s,path,scale,color=False,co=None,box=True):
        x=s.n('ShaderNodeTexImage'); x.image=bpy.data.images.load(path,check_existing=True)
        if not color: x.image.colorspace_settings.name='Non-Color'
        if box: x.projection='BOX'; x.projection_blend=.35
        s.set(x.inputs[0],s.vec(co or s.co,(scale,)*3)); return x.outputs[0]
    def attr(s,name): return s.n('ShaderNodeAttribute',attribute_name=name).outputs['Fac']
    def point(s): return s.geo.outputs['Pointiness']
    def ao(s,d,samples=12): x=s.n('ShaderNodeAmbientOcclusion',samples=samples); x.inputs['Distance'].default_value=d; return x.outputs['AO']
    def nz(s): x=s.n('ShaderNodeSeparateXYZ'); s.set(x.inputs[0],s.geo.outputs['Normal']); return x.outputs[2]
    def z(s): x=s.n('ShaderNodeSeparateXYZ'); s.set(x.inputs[0],s.co); return x.outputs[2]
    def bump(s,h,dist,strength=1.,nrm=None):
        x=s.n('ShaderNodeBump'); s.set(x.inputs['Height'],h); x.inputs['Distance'].default_value=dist; s.set(x.inputs['Strength'],strength)
        if nrm: s.set(x.inputs['Normal'],nrm)
        return x.outputs[0]
    def finish(s,color,rough,metal=0.,normal=None,mode='pbr',occl=.10,emit=None):
        o=s.n('ShaderNodeOutputMaterial')
        if mode in('pbr','normal'):
            b=s.n('ShaderNodeBsdfPrincipled'); s.set(b.inputs['Base Color'],color); s.set(b.inputs['Roughness'],rough); s.set(b.inputs['Metallic'],metal)
            if normal: s.set(b.inputs['Normal'],normal)
            s.t.links.new(b.outputs[0],o.inputs[0]); return s.m
        e=s.n('ShaderNodeEmission'); s.t.links.new(e.outputs[0],o.inputs[0])
        if mode=='color': s.set(e.inputs[0],color)
        else:
            c=s.n('ShaderNodeCombineColor'); s.set(c.inputs[0],s.ao(occl,24)); s.set(c.inputs[1],rough); s.set(c.inputs[2],metal); s.set(e.inputs[0],c.outputs[0])
        return s.m
def skin(mode):
    """drowned: pallid, bruised, veined, slick; black and raw where it has torn"""
    g=G('skin'); pt=g.point(); ao=g.ao(.03); n1=g.noise(5.0,6); n2=g.noise(15,6,off=3); n3=g.noise(60,4,off=5); st=g.noise(11,6,.6,(1,1,.10),7); wo=g.attr('wound'); bd=g.attr('bone')
    v1=g.math('ABSOLUTE',g.sub(g.noise(13,3,.55,off=31,dist=1.9),.5)); v2=g.math('ABSOLUTE',g.sub(g.noise(30,3,.55,off=47,dist=1.5),.5))
    c=g.mix(g.step(n1,.36,.64),(.150,.150,.112),(.118,.078,.078)); c=g.mix(g.mul(g.step(n2,.46,.70),.70),c,(.145,.108,.060)); c=g.mix(g.mul(g.step(g.noise(7,5,off=11),.52,.68),.80),c,(.050,.040,.062))      # livid blotches
    c=g.mix(g.mul(g.step(n3,.55,.75),.45),c,(.205,.190,.145)); c=g.mix(g.mul(g.step(bd,.016,.004),.45),c,(.215,.185,.125))                                                                        # tight over bone
    c=g.mix(g.mul(g.sub(1.,g.step(v1,.006,.030)),.72),c,(.030,.026,.050)); c=g.mix(g.mul(g.sub(1.,g.step(v2,.004,.020)),.50),c,(.045,.030,.045))
    c=g.mix(g.mul(g.step(st,.52,.70),.85),c,(.018,.015,.012)); c=g.mix(g.mul(g.mul(g.step(g.nz(),.15,.8),g.step(g.noise(13,6,off=17),.47,.62)),.8),c,(.034,.056,.020)); c=g.mix(g.mul(g.step(pt,.52,.57),.40),c,(.255,.225,.165))
    c=g.mix(g.mul(g.step(g.add(g.attr('socket'),g.mul(g.sub(n2,.5),.35)),.12,.80),.86),c,(.030,.018,.028))
    c=g.mix(g.step(g.add(wo,g.mul(g.sub(n2,.5),.9)),.18,.60),c,(.060,.010,.012)); c=g.mix(g.step(wo,.70,.97),c,(.020,.006,.006)); c=g.mix(g.step(ao,.70,.16),c,(.014,.007,.007)); c=g.mix(g.mul(g.step(pt,.485,.43),.85),c,(.022,.013,.012))
    wet=g.step(g.noise(8,5,off=23),.36,.58); r=g.fmix(wet,.52,.20); r=g.add(r,g.mul(g.sub(n3,.5),.36)); r=g.fmix(g.step(wo,.3,.8),r,.14); r=g.fmix(g.step(ao,.5,.1),r,.62)
    h=g.add(g.mul(g.img(SC('Leather037','Displacement'),7.),.55),g.mul(g.img(SC('Leather026','Displacement'),4.),.7)); nr=g.bump(h,.0015,1.); nr=g.bump(g.noise(300,3),.0004,.6,nr); return g.finish(c,r,0.,nr,mode)
def meat(mode):
    g=G('meat'); pt=g.point(); ao=g.ao(.03); n=g.noise(16,6); n2=g.noise(70,5,.6,(1,1,.22),3); bd=g.attr('bone'); c=g.mix(g.step(n,.35,.66),(.105,.014,.014),(.038,.010,.014)); c=g.mix(g.mul(g.step(n2,.50,.66),.65),c,(.190,.060,.042)); c=g.mix(g.mul(g.step(bd,.0075,.003),.75),c,(.30,.215,.125))
    c=g.mix(g.mul(g.step(g.noise(9,5,off=6),.52,.66),.75),c,(.030,.022,.018)); c=g.mix(g.step(pt,.488,.44),c,(.010,.004,.004)); c=g.mix(g.step(ao,.72,.18),c,(.008,.003,.003)); return g.finish(c,g.fmix(g.noise(25,5,off=8),.10,.42),0.,g.bump(g.add(g.mul(n2,1.),g.mul(g.noise(200,3),.4)),.0016,.9),mode)
def eye(mode):
    """a blind, boiled-looking eye"""
    g=G('eye'); a=g.attr('gaze'); n=g.noise(70,6); v=g.math('ABSOLUTE',g.sub(g.noise(60,3,.55,off=3,dist=1.6),.5)); c=g.mix(g.step(n,.35,.7),(.42,.40,.30),(.30,.26,.17)); c=g.mix(g.mul(g.sub(1.,g.step(v,.008,.045)),g.step(a,.80,.25)),c,(.16,.020,.016)); c=g.mix(g.step(a,.800,.835),c,(.235,.250,.215)); c=g.mix(g.mul(g.step(a,.925,.965),.40),c,(.080,.095,.090)); c=g.mix(g.mul(g.step(a,.835,.800),g.step(a,.765,.800)),c,(.05,.05,.045))
    return g.finish(c,g.fmix(n,.05,.14),0.,g.bump(n,.0002,.5),mode)
def bone(mode,tone=(.46,.37,.235),name='bone'):
    g=G(name); ao=g.ao(.03); n=g.noise(9,6); n2=g.noise(38,6,off=4); c=g.mix(g.step(n,.35,.65),tone,(tone[0]*.52,tone[1]*.46,tone[2]*.36)); c=g.mix(g.mul(g.step(n2,.50,.68),.7),c,(.085,.055,.026)); c=g.mix(g.mul(g.step(g.noise(6,5,off=9),.52,.66),.55),c,(.060,.075,.030)); c=g.mix(g.step(ao,.75,.18),c,(.035,.018,.012))
    nr=g.bump(g.add(g.mul(g.noise(120,5,.7),1.),g.mul(g.step(g.noise(70,3,.6,(1,1,.2),2),.55,.65),-.8)),.0013,.8); return g.finish(c,g.fmix(n2,.32,.60),0.,nr,mode)
def tooth(mode):
    g=G('tooth'); z=g.attr('root'); n=g.noise(45,5); c=g.mix(g.step(n,.35,.7),(.42,.33,.17),(.26,.17,.07)); c=g.mix(g.step(z,.25,.95),c,(.060,.028,.014)); c=g.mix(g.step(g.noise(90,4,off=3),.60,.70),c,(.02,.012,.008)); c=g.mix(g.step(g.ao(.012),.7,.2),c,(.025,.010,.008))
    return g.finish(c,g.fmix(n,.16,.42),0.,g.bump(g.noise(130,4,.6,(1,1,.25)),.0009,.9),mode)
def claw(mode):
    g=G('claw'); n=g.noise(60,5,.6,(1,1,.4)); c=g.mix(n,(.016,.012,.011),(.075,.048,.030)); c=g.mix(g.step(g.ao(.012),.6,.2),c,(.03,.012,.01)); return g.finish(c,g.fmix(n,.16,.38),0.,g.bump(n,.0010,.8),mode)
def root(mode):
    g=G('root'); pt=g.point(); ao=g.ao(.05); cv=g.attr('cav'); u=g.attr('u'); n=g.noise(6,6); n2=g.noise(24,6,off=4)
    c=g.mix(g.step(n,.35,.65),(.040,.014,.020),(.022,.015,.026)); c=g.mix(g.mul(g.step(cv,.05,.62),.85),c,(.120,.046,.036)); c=g.mix(g.mul(g.step(pt,.51,.56),.6),c,(.225,.105,.072)); c=g.mix(g.mul(g.step(n2,.52,.66),.55),c,(.020,.014,.018))
    c=g.mix(g.mul(g.mul(g.step(g.nz(),.0,.7),g.step(g.noise(10,6,off=8),.46,.60)),.85),c,(.040,.072,.026)); c=g.mix(g.step(u,1.1,2.0),c,g.mix(.5,c,(.018,.009,.012))); c=g.mix(g.step(ao,.72,.18),c,(.010,.005,.006)); c=g.mix(g.step(cv,-.25,-.62),c,(.012,.006,.006))
    r=g.fmix(g.step(g.noise(7,5,off=12),.40,.60),.52,.16); r=g.fmix(g.step(ao,.5,.15),r,.70)
    h=g.add(g.mul(g.img(T+'palm_tree_bark/Displacement.jpg',3.2),.9),g.mul(g.img(SC('Bark012','Displacement'),5.),.6)); return g.finish(c,r,0.,g.bump(h,.0032,.75),mode)
def gilt(mode,gold=(.76,.52,.215),old=(.130,.070,.030),ver=(.045,.150,.118),amt=.10,name='gilt',grn=1.):
    g=G(name); pt=g.point(); ao=g.ao(.022); n=g.noise(7,7,.62); n2=g.noise(34,6,off=5); drip=g.noise(16,6,.6,(1,1,.12),9)
    wear=g.step(g.add(g.mul(g.sub(pt,.5),5.5),g.mul(g.sub(n,.5),1.5)),-.16+amt,.16+amt); c=g.mix(wear,old,gold); c=g.mix(g.mul(g.step(n2,.55,.72),.55),c,(.075,.036,.018))
    v=g.math('MAXIMUM',g.step(g.add(g.sub(1.,ao),g.mul(g.sub(n2,.5),1.3)),.12,.42),g.mul(g.step(drip,.50,.60),g.step(n,.40,.56))); v=g.mul(v,grn); c=g.mix(v,c,g.mix(g.step(g.noise(60,4,off=2),.35,.7),ver,(.018,.050,.046))); c=g.mix(g.step(ao,.40,.08),c,(.012,.012,.010))
    sc=g.img(SC('Metal048C','Roughness'),4.); r=g.add(g.fmix(wear,.50,.21),g.mul(g.sub(sc,.4),.45)); r=g.fmix(v,r,.86); m=g.sub(1.,g.mul(v,.92))
    nr=g.bump(g.add(g.mul(g.noise(230,4,.7),.7),g.mul(v,.9)),.0007,.8); return g.finish(c,r,m,nr,mode,.05)
def iron(mode):
    g=G('iron'); pt=g.point(); ao=g.ao(.012); n=g.noise(26,7,.65); n2=g.noise(110,5,.7,off=4); ru=g.step(g.add(n,g.mul(g.sub(.5,pt),2.2)),.40,.60); c=g.mix(ru,(.115,.105,.095),g.mix(g.step(n2,.35,.7),(.070,.026,.012),(.215,.078,.026))); c=g.mix(g.mul(g.step(pt,.53,.60),.8),c,(.36,.34,.31)); c=g.mix(g.step(ao,.6,.15),c,(.012,.007,.005))
    return g.finish(c,g.fmix(ru,.36,.88),g.sub(1.,g.mul(ru,.85)),g.bump(g.add(n2,g.mul(ru,.5)),.0009,.9),mode,.03)
def shell(mode):
    g=G('shell'); ao=g.ao(.5,16); z=g.z(); n=g.noise(2.2,6); c=g.mix(g.step(z,.05,.85),(.155,.135,.100),(.52,.485,.385)); c=g.mix(g.mul(g.step(n,.45,.65),.6),c,(.105,.115,.070)); c=g.mix(g.step(ao,.70,.18),c,(.030,.022,.018)); return g.finish(c,.72,0.,g.bump(g.noise(7,5,.7,(1,1,.35)),.06,.8),mode,.5)
def cape(mode):
    g=G('cape'); uv=g.n('ShaderNodeUVMap',uv_map='cloth').outputs[0]; ti=g.n('ShaderNodeTexImage'); ti.image=bpy.data.images.load(T+'cape_pattern.png',check_existing=True); ti.image.colorspace_settings.name='Non-Color'; g.set(ti.inputs[0],uv); s=g.n('ShaderNodeSeparateColor'); g.set(s.inputs[0],ti.outputs[0]); go,dm,ht=s.outputs[0],s.outputs[1],s.outputs[2]
    sx=g.n('ShaderNodeSeparateXYZ'); g.set(sx.inputs[0],uv); down=g.sub(1.,sx.outputs[1]); pt=g.point(); ao=g.ao(.07); n=g.noise(5,7); n2=g.noise(22,6,off=4); st=g.noise(13,6,.6,(1,1,.10),8)
    c=g.mix(dm,(.018,.046,.040),(.050,.098,.074)); c=g.mix(g.mul(g.step(n,.42,.66),.7),c,(.044,.050,.030)); bl=g.math('MULTIPLY',g.step(g.add(down,g.mul(g.sub(n2,.5),.55)),.42,.80),.80); c=g.mix(bl,c,(.165,.165,.112)); 
    c=g.mix(g.mul(g.step(pt,.505,.55),.65),c,(.215,.235,.170)); c=g.mix(g.mul(g.step(st,.53,.68),.85),c,(.020,.018,.012)); c=g.mix(g.mul(g.step(g.noise(9,6,off=14),.56,.68),.6),c,(.100,.048,.020))
    gw=g.mul(g.step(go,.35,.65),g.step(g.add(n2,g.mul(g.sub(n,.5),.6)),.62,.44)); c=g.mix(gw,c,g.mix(g.step(n2,.3,.6),(.62,.40,.135),(.30,.17,.055))); c=g.mix(g.step(ao,.66,.12),c,(.008,.010,.008))
    r=g.fmix(dm,.86,.60); r=g.fmix(g.step(st,.52,.66),r,.34); r=g.fmix(gw,r,.40); return g.finish(c,r,g.mul(gw,.75),g.bump(ht,.0016,.9),mode,.14)
def gown(mode):
    g=G('gown'); uv=g.n('ShaderNodeUVMap',uv_map='cloth').outputs[0]; sx=g.n('ShaderNodeSeparateXYZ'); g.set(sx.inputs[0],uv); down=g.sub(1.,sx.outputs[1]); pt=g.point(); ao=g.ao(.07); n=g.noise(6,7); n2=g.noise(24,6,off=4); st=g.noise(15,6,.6,(1,1,.08),8)
    c=g.mix(g.step(n,.36,.66),(.190,.150,.098),(.095,.082,.055)); w=g.step(g.add(down,g.mul(g.sub(n2,.5),.6)),.38,.86); c=g.mix(g.mul(w,.88),c,(.026,.028,.020)); c=g.mix(g.mul(g.step(st,.52,.66),.8),c,(.034,.018,.012)); c=g.mix(g.mul(g.step(g.noise(8,6,off=15),.55,.66),.7),c,(.110,.030,.018)); c=g.mix(g.mul(g.step(pt,.505,.55),.55),c,(.29,.25,.175)); c=g.mix(g.step(ao,.66,.12),c,(.010,.008,.006))
    return g.finish(c,g.fmix(w,.88,.42),0.,g.bump(g.noise(150,4),.0005,.5),mode,.14)
