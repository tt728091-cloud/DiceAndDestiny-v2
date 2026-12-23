"""the same fight, flat and overview, 1920x1080"""
import sys; sys.path.insert(0,'tools')
from battle import *
def way(k0,mon='cairn',mh=3.3,cfg=None,heroes=(('smith',3.5,4.5),('wanderer',4.5,5.5),('curse',7.5,4.5)),mp=(5.7,2.5),props=(),flatmon=3.6):
    k=k0[:4]; wide=k0.endswith('H'); cfg=cfg or BD('t19-greystone','b20-moor',rim_col=(.75,.3,.28)); C,R=10,7; W2=lambda x,y:(x-C/2,R/2-y)
    if k=='flat':
        # heroes left, monster right, one line, low camera, no squares lit
        hs=[f(h+'-back',x,y,1.95) for (h,_,_),(x,y) in zip(heroes,((3.55,4.0),(2.35,3.5),(1.15,4.0)))]; fig_=[f(mon,7.2,3.3,flatmon)]+hs+[prop(p[0],*q,p[3]) for p,q in zip(props,((9.6,1.0),(.2,1.0)))]
        cam=[0,7,17.6,[.15,-.2,.95]] if wide else [0,6,14.6,[.1,-.2,.72]]; hl=[]
    else:
        fig_=[f(mon,*mp,mh)]+[f(h+'-back',x,y,1.78) for h,x,y in heroes]+[prop(*q) for q in props]; cam=[-6,29,23.5,[.1,-.9,.55]] if wide else [-9,33,19.2,[0,.1,.85]]
        sx,sy=int(heroes[1][1]),int(heroes[1][2]); occ={(int(h[1]),int(h[2])) for h in heroes}|{(int(p[1]),int(p[2])) for p in props}; mx,my=int(mp[0]),int(mp[1]); red=[[x,y] for x in range(mx-1,mx+2) for y in (my+1,my+2) if (x,y) not in occ]
        blue=[[x,y] for x in range(C) for y in range(R) if 0<abs(x-sx)+abs(y-sy)<=2 and (x,y) not in occ and [x,y] not in red]; hl=[dict(tiles=blue,color='blue'),dict(tiles=red,color='red')]
    return {**W,**cfg,**(dict(bd_h=14 if wide else 12.5,bd_w=31 if wide else 28) if k=='flat' or wide else {}),'ambient':(.002,.002,.003),'seed':77,'cols':C,'rows':R,'res':[1920,1080],'engine':'EEVEE','samples':64,'glow':1.1,'floor_rough':cfg.get('floor_rough',.8),'figures':fig_,'hl':[{**h,'from':2,'to':90} for h in hl],'camera':[[1,*cam],[90,*cam]],'video':False,'frame_no':30}
FIGHTS=dict(cairn=dict(props=[('p26-standing-stones',1.0,1.4,1.8),('p24-gate',9.2,1.2,1.9)]),
 reef=dict(mon='reef',mh=3.1,flatmon=3.0,cfg=base('shore',**HB),heroes=(('ashwidow',3.5,4.5),('wanderer',4.5,5.5),('reader',7.5,4.5)),props=[('bell',1.0,1.4,1.5),('dice-stack',9.1,1.4,1.5)]),
 collector=dict(mon='collector',mh=3.4,flatmon=3.7,cfg=BD('t3-peatwood','b12-archive',rim_col=(.8,.5,.3)),heroes=(('reader',3.5,4.5),('smith',4.5,5.5),('venom',7.5,4.5)),props=[('p12-books',1.0,1.4,1.2),('p14-pawn',9.1,1.4,1.4)]))
if __name__=='__main__':
    WH='H' in sys.argv; WH and sys.argv.remove('H')
    with T(3) as t: list(t.map(lambda a: render('tw_'+'_'.join(a),**way(a[1],**FIGHTS[a[0]])),[(n,k) for n in sys.argv[1:] for k in(('flatH','overH') if WH else ('flat','over'))]))
