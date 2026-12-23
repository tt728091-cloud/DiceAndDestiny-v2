"""boss + its own minions, on its own board, two cameras. packs.py [name…] -> bl/pk_<n>_eye.png, bl/pk_<n>_top.png"""
import sys; sys.path.insert(0,'tools')
from battle import *

from eye import b
RIM=dict(b11=(.9,.5,.25),b12=(.5,.6,.85),b13=(.5,.75,1),b14=(.4,.75,.6),b15=(.8,.3,.45),b16=(.8,.65,.5),b17=(.55,.4,.95),b18=(.9,.4,.3),b19=(.95,.38,.15),b20=(.8,.3,.28),b1=(.7,.45,.35),b2=(.5,.6,.85),b3=(.9,.6,.35),b4=(.2,.7,.6))
rim=lambda bd: RIM[next(q for q in sorted(RIM,key=len,reverse=True) if bd.startswith(q))]
# name: title, floor, backdrop, boss (fig,h), minions [(fig,h)], props, heroes, azimuth
Z={
'salt':('The Drowned Regent','t3-peatwood','b4-shorec',('mregent',4.0),[('mdiver',2.5),('mbrine',2.2),('mbrine',1.8),('mribbon',2.5)],('bell','p23-barrels'),('wanderer','ashwidow'),-7),
}
def scene(n,top=False):
    t,fl,bd,(bn,bh),M,pr,hs,az=Z[n]; k=.8 if top else 1
    P4=[(2.9,3.3),(7.7,3.4),(0.9,1.4),(9.6,1.6)] if not top else [(2.6,2.6),(8.0,3.0),(1.3,4.3),(9.3,1.2)]
    figs=[f(bn,5.4,1.8 if not top else 2.0,bh*k)]+[f(m,*P4[i],h*(k if top else 1),**({'disc':False} if m=='m-sinew-walker' else {})) for i,(m,h) in enumerate(M)]+[b(h,x,y,1.8) for h,(x,y) in zip(hs,((4.0,5.9),(6.6,5.8)) if not top else ((3.5,5.5),(6.5,5.5)))]
    PP=((.5,.5),(9.7,4.3)) if not top else ((.7,.8),(9.4,5.2))
    ph={'p26-standing-stones':1.9,'p24-gate':2.2,'p12-books':1.15,'p13-spool':1.4,'p14-pawn':1.7,'p15-well':1.4,'p16-mushrooms':1.4,'p17-fence':1.2,'p19-hourglass':1.6,'p20-ribs':1.8,'p21-organ':2.2,'p22-statue':2.2,'p23-barrels':1.2,'p25-thorns':1.4,'bell':1.5,'milestone':1.4,'stump':1.2,'gallows':2.1,'dice-stack':1.5,'pillar':2.5,'dead-tree':2.8,'pew':1.1}
    figs+=[prop(p,*q,ph.get(p,1.5)) for p,q in zip(pr,PP)]
    cam=[az,8.5,12.2,[0,.35,1.7]] if not top else [az*1.6,33,18.8,[0,.05,.95]]
    occ={(int(g['x']) if isinstance(g,dict) and 'x' in g else -1,0) for g in figs}
    blue=[[x,y] for x in range(10) for y in range(7) if 0<abs(x-3)+abs(y-5)<=2] if top else []; red=[[4,3],[5,3],[6,3],[5,4]] if top else []
    c={**BD(fl,bd,rim_col=rim(bd),bd_emit=.38 if bd[:3] in('b13','b16') else .6)}; c.update({} if top else {'bd_h':15,'bd_w':34})
    return {**W,**c,'ambient':(.002,.002,.003),'seed':sum(map(ord,n)),'cols':10,'rows':7,'res':[1920,1080],'engine':'EEVEE','samples':64,'glow':1.1,'floor_rough':.8,**({} if top else {'lens':34,'fstop':1.1}),'figures':figs,'hl':[dict(tiles=t,color=q,**{'from':2,'to':90}) for t,q in ((blue,'blue'),(red,'red')) if t],'camera':[[1,*cam],[90,*cam]],'video':False,'frame_no':30}
def one(n): render(f'pk_{n}_eye',**scene(n)); render(f'pk_{n}_top',**scene(n,True))
if __name__=='__main__':
    try: from packlist import Z2; Z.update(Z2)
    except ImportError: pass
    from packlist import figs
    for n in sys.argv[1:] or [n for n in Z if not os.path.exists(f'bl/pk_{n}_top.png') and all(os.path.exists(f'fig/{q}.png') for q in figs(n))]: one(n)
