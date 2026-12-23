"""The Repainter and his army. necro.py scenes [name…] | film still<f> | film N  (N = parallel parts)"""
import sys,os; sys.path.insert(0,'tools')
from eye import *
E_=os.path.exists
FL='t21d-lacquer'
BK='b21-black-keep' if E_(P+'b21-black-keep.png') else 'b20-moor'
Y=(.95,.72,.16)
N_=lambda **k: B(FL,BK,rim_col=Y,floor_rough=.22,bd_emit=.38,**k)
o=lambda n,x,y,h,**k: f(n+'over',x,y,h,**k) if E_(f'fig/{n}over.png') else f(n,x,y,h,**k)
S_={
'throne':lambda: sc(N_(),[f('repainterking',5.4,1.8,5.6),b('wanderer',3.6,6.0,1.85),b('smith',5.6,6.3,1.8),b('ashwidow',7.6,5.8,1.8),prop('p27-paintpot',1.0,2.2,1.6),prop('p28-brushes',9.2,2.0,2.8)],[-6,8,12.2,[0,.4,2.2]]),
'warlord':lambda: sc(N_(),[f('warlordhollow',5.5,2.0,4.4),f('blackhounds',2.2,2.6,2.0),f('blackhounds',8.8,2.4,1.9),b('venom',4.2,6.0,1.85),b('reader',6.9,5.8,1.8)],[7,8,11.6,[0,.3,1.8]]),
'rider':lambda: sc(B('t6-ash','b1-roadc',rim_col=Y),[f('warlordrider',5.4,2.1,4.8),o('cairn',1.6,2.0,3.0),o('tusk',9.0,2.4,2.6),b('smith',4.3,6.1,1.85),b('curse',6.8,5.8,1.8),prop('gallows',7.4,.6,3.0)],[-7,8,12,[0,.4,2.0]]),
'army':lambda: sc(N_(),[f('repainter',5.5,1.2,4.2),o('cairn',3.2,2.0,3.1),o('warden',8.0,1.7,3.5),o('reef',1.2,2.8,2.6),o('stag',9.5,3.2,2.6),o('oven',6.6,3.0,2.3),b('wanderer',4.0,6.1,1.85),b('smith',5.6,6.4,1.8),b('ashwidow',7.4,6.0,1.8)],[-4,9,12.6,[0,.4,1.9]]),
'hounds':lambda: sc(B('t18-roots','b3-orchardc',rim_col=Y),[f('blackhounds',4.0,2.6,2.3),f('blackhounds',7.4,2.0,2.2),f('blackbrush',5.8,1.2,3.8),b('reader',5.1,6.0,1.85),prop('dead-tree',.9,1.3,3.6),prop('dead-tree',9.4,1.9,3.2)],[6,8,11.4,[0,.3,1.6]]),
'lady':lambda: sc(B('t2-marble','b15-cathedral',rim_col=Y),[f('stripper',5.4,2.1,4.2),wh('wanderer',2.0,2.6,1.9),wh('venom',8.6,2.4,1.9),b('smith',4.3,6.0,1.85),b('curse',6.9,5.7,1.8),prop('pillar',.7,1.2,3.4),prop('pillar',9.6,1.2,3.4)],[-6,8,11.4,[0,.3,1.75]]),
}
def film():
    """a dead white piece stands on the board; one touch of the brush and it gets up black"""
    C,R=10,7; T0=74
    gone=lambda t0,t1:[[1,1.02],[t0,1.02],[t1,-.02]]
    rise=lambda t,k=1:[[1,[0,0,0]],[t-1,[0,0,0],[0,0,0]],[t+4,[.03*k,0,0],[0,3*k,0]],[t+8,[-.03*k,0,0],[0,-3*k,0]],[t+12,[.03*k,0,0],[0,2*k,0]],[t+18,[0,.12,0],[14,0,0]],[t+27,[0,-.25,.45],[-14,0,0]],[t+33,[0,-.35,0],[-6,0,0]],[t+48,[0,-.35,0],[0,0,0]]]
    rep=[[1,[1.6,-.6,0]]]+[[k,[1.6+p[0],-.6+p[1],p[2]],*q] for k,p,*q in hop(14,(0,0),(-.8,.3))]+[[k,[1.6+p[0],-.6+p[1],p[2]],*q] for k,p,*q in hop(32,(-.8,.3),(-1.6,.6))]+[[56,[0,0,0],[0,0,0]],[T0-6,[.12,-.05,0],[-7,-7,0]],[T0,[-.18,.12,0],[8,9,0]],[T0+16,[-.18,.12,.02],[6,7,0]],[T0+34,[0,0,0],[0,0,0]],[330,[0,0,0]]]
    pic=[f('repainter',6.3,3.3,3.5,anim=rep),f('cairnover',4.2,3.9,3.0,anim=rise(T0+74),peel=gone(T0,T0+72),bare='fig/cairnover_bare.png')]
    more=[('tusk',2.0,2.5,2.4,176),('warden',8.4,1.9,3.3,184),('reef',.9,4.3,2.3,192),('stag',9.2,3.9,2.5,198),('wanderer',6.0,1.3,1.8,204),('oven',3.7,1.2,2.4,210),('bellback',7.4,.9,2.4,216),('king',.6,1.4,2.8,222)]
    for i,(n,x,y,h,t) in enumerate(more):
        if E_(f'fig/{n}over.png'): pic.append(f(n+'over',x,y,h,anim=rise(t+34,.7),peel=gone(t,t+36),bare=f'fig/{n}over_bare.png'))
    dr=dict(color=(.012,.012,.013))
    return {**W,**BD(FL,BK,rim_col=Y,bd_emit=.38),'bd_h':14,'bd_w':31,'ambient':(.002,.002,.003),'seed':9,'cols':C,'rows':R,'res':[1280,720],'engine':'EEVEE','samples':32,'video':True,'glow':1.1,'floor_rough':.22,'figures':pic,
      'flakes':[dict(pos=[4.3,3.6],f=T0,dir=[-.5,-.5],h=1.9,n=34,**dr),dict(pos=[4.3,3.6],f=T0,dir=[-.4,-.6],h=1.9,n=16,color=(.42,.28,.03)),dict(pos=[4.2,3.7],f=T0+92,dir=[0,-.9],h=1.6,n=50,**dr)],
      'flash':[dict(pos=[4.6,3.2],f=T0,z=1.6,color=Y,power=900,len=20)],
      'camera':[[1,-20,14,14.2,[.1,0,1.4]],[60,-12,12,12.2,[.1,-.2,1.5]],[T0,-10,11.6,11.6,[0,-.3,1.5]],[T0+70,-3,12,11.0,[-.4,-.4,1.45]],[T0+92,-2,12,11.6,[-.4,-.4,1.4]],[T0+101,-1.5,11.4,11.9,[-.4,-.4,1.3]],[176,2,14,13.5,[-.2,-.2,1.4]],[250,8,17,17.5,[0,.1,1.5]],[330,14,15,19.5,[0,.2,1.7]]]}
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='scenes': ns=a[1:] or list(S_); list(T(3).map(lambda n: render('eye_'+n,**S_[n]()),ns))
    elif a[1].startswith('still'):
        c=film(); k=int(a[1][5:]); c.update(video=False,frame_no=k); render(f'rep_s{k}',**c)
    else:
        c=film(); k=int(a[1]); cuts=[1+330*i//k for i in range(k+1)]; list(T(k).map(lambda i: render(f'rep_{i}',**{**c,'range':[cuts[i],cuts[i+1]-1]}),range(k)))
