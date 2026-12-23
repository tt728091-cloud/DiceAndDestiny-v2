"""hero's-eye shots: low camera close behind the heroes, monsters towering. -> bl/eye_<name>.png"""
import sys; sys.path.insert(0,'tools')
from battle import *
up=lambda z: [[1,[0,0,z]],[90,[0,0,z]]]
def sc(cfg,figs,cam,lens=34,C=10,R=7,blue=(),red=(),**x):
    return {**W,**cfg,'ambient':(.002,.002,.003),'seed':5,'cols':C,'rows':R,'res':[1920,1080],'engine':'EEVEE','samples':64,'glow':1.1,'floor_rough':cfg.get('floor_rough',.75),'lens':lens,'fstop':1.1,'figures':figs,'hl':[dict(tiles=[list(q) for q in t],color=c,**{'from':2,'to':90}) for t,c in((blue,'blue'),(red,'red')) if t],'camera':[[1,*cam],[90,*cam]],'video':False,'frame_no':30,**x}
B=lambda *a,**k: {**BD(*a,**k),'bd_h':15,'bd_w':34}
b=lambda n,x,y,h=1.8,**k: f(n+'-back',x,y,h,**k)
wh=lambda n,x,y,h=1.7: f(n+'-hollow',x,y,h)
Z={
'swarm':lambda: sc(B('t5-oxblood','b18-hall',rim_col=(1,.45,.35)),[f('dicemites',5.0,2.6,1.7),f('dicemites',7.6,1.7,1.3),f('bellticks',2.4,2.2,1.4),f('keyrats',8.6,3.4,1.25),f('bellticks',4.4,1.0,1.2),b('smith',4.0,6.0,1.85),b('ashwidow',6.4,5.7,1.8),prop('dice-stack',.9,3.4,1.6),prop('p14-pawn',9.4,1.6,2.0)],[-6,9,10.6,[0,.3,1.25]]),
'nest':lambda: sc(B('t18-roots','b17-forest',rim_col=(.6,.45,1)),[f('ribbonsnakes',5.4,2.3,2.3),f('hingecrows',2.2,2.4,1.7),f('hingecrows',8.4,1.8,1.6),f('ribbonsnakes',7.4,3.4,1.5),b('venom',3.9,6.0,1.85),b('wanderer',6.8,5.8,1.8),prop('dead-tree',.8,1.2,3.4),prop('p25-thorns',9.3,3.0,1.5)],[7,9,10.8,[0,.3,1.35]]),
'cairn':lambda: sc(B('t19-greystone','b20-moor',rim_col=(.85,.3,.26)),[f('cairn',5.6,2.0,4.4),b('smith',3.3,5.4),b('wanderer',4.9,6.2),b('curse',7.6,5.6),prop('p26-standing-stones',1.2,1.8,2.4),prop('p24-gate',9.0,1.6,2.6)],[-10,9,12.0,[.1,.3,1.75]]),
'warden':lambda: sc(B('t18-roots','b3-orchardc',rim_col=(.95,.6,.35)),[f('warden',5.4,1.9,5.2),b('ashwidow',4.6,6.0,1.85),prop('dead-tree',1.0,1.4,3.6),prop('dead-tree',9.2,2.2,3.2),prop('stump',7.9,4.6,1.0)],[8,8,12.2,[.2,.5,2.3]]),
'king':lambda: sc(B('t2-marble','b15-cathedral',floor2=P+'t5-oxblood.png',rim_col=(.85,.3,.45)),[f('king',5.5,1.8,4.8),b('reader',4.4,6.1,1.85),b('smith',6.4,5.7,1.8)]+[prop('p14-pawn',x,2.5+abs(x-5)*.25,1.7) for x in(.8,2.3,8.2,9.5)],[-6,8,11.6,[0,.4,1.9]]),
'rook':lambda: sc(B('t2-marble','b15-cathedral',floor2=P+'t5-oxblood.png',rim_col=(.7,.35,.6)),[f('rook',5.8,1.9,5.6),b('venom',3.6,5.9,1.85),b('wanderer',5.1,6.3,1.8),prop('p14-pawn',1.2,2.0,1.9),prop('p14-pawn',9.0,2.8,1.8)],[12,7,12.6,[.2,.4,2.5]]),
'reef':lambda: sc(B('t3-peatwood','b4-shorec',rim_col=(.2,.8,.65)),[f('reef',5.4,2.1,4.0),b('wanderer',3.4,5.8,1.85),b('ashwidow',7.4,5.9,1.8),prop('bell',9.1,1.8,2.0),prop('p23-barrels',.9,2.0,1.4)],[-8,8,11.4,[0,.3,1.6]]),
'belltree':lambda: sc(B('t18-roots','b17-forest',rim_col=(.55,.42,1)),[f('belltree',5.4,1.9,5.6),b('curse',4.3,6.0,1.85),b('reader',6.8,5.6,1.8),prop('p16-mushrooms',1.2,2.0,2.2),prop('p16-mushrooms',9.2,2.6,1.8)],[8,8,12.6,[.1,.5,2.4]]),
'collector':lambda: sc(B('t3-peatwood','b12-archive',rim_col=(.85,.55,.3)),[f('collector',5.5,2.0,4.8),b('smith',4.7,6.1,1.85),wh('wanderer',1.6,2.4),wh('reader',2.9,1.5),wh('venom',8.2,1.6),wh('ashwidow',9.2,2.8),wh('curse',.7,4.0)],[-8,9,11.6,[0,.3,1.8]]),
'missing':lambda: sc(B('t2-marble','b2b-chapel',rim_col=(.5,.6,1)),[f('missingpiece',5.5,2.0,4.4),b('wanderer',4.3,6.0,1.85),b('venom',6.9,5.8,1.8),prop('pillar',1.0,1.6,3.2),prop('pillar',9.2,1.8,3.2)],[6,8,11.4,[0,.3,1.7]]),
'ambush':lambda: sc(B('t6-ash','b1-roadc',rim_col=(.8,.4,.3)),[f('licker',3.0,1.9,3.0),f('mantis',7.3,1.9,3.2),f('pipjaw',.9,3.6,2.0),f('brushwolves',9.0,3.7,1.9),b('wanderer',5.0,5.8,1.85),prop('gallows',5.2,.8,3.0)],[0,10,11.8,[0,.2,1.5]]),
'thetable':lambda: sc(B('t5-oxblood','b18-hall',rim_col=(.95,.5,.4)),[f('drawstring',3.2,2.2,3.4),f('cheat',5.9,1.7,3.6),f('houseofcards',8.2,2.5,3.4),b('smith',4.2,6.0,1.85),b('curse',6.6,5.9,1.8),prop('dice-stack',.8,1.8,2.0)],[-5,9,12,[.1,.2,1.6]]),
'burden':lambda: sc({**HC,'fill':90},[f('burden',6.4,2.6,7.6,**HK),b('wanderer',5.2,7.6,1.5),b('reader',7.0,7.9,1.45),f('mourning',-1.0,-3.0,7.4,**HK),f('ladder',14.2,-4.0,8.0,**HK)],[-7,8,16.2,[.2,-.3,2.7]],C=12,R=9),
'moontick':lambda: sc({**HC,'fill':90},[f('moontick',6.2,3.0,6.4,anim=up(.25),**HK),f('ashwidow-chip',5.0,7.5,1.5),b('smith',7.4,7.8,1.5),f('veil',-1.4,-2.6,6.6,**HK),f('weight',13.6,-3.4,6.4,**HK)],[8,8,15.4,[.1,-.3,2.4]],C=12,R=9),
'guest':lambda: sc({**HC,'fill':90},[f('guest',6.4,2.6,7.4,**HK),b('ashwidow',3.9,7.4,1.45),b('wanderer',5.4,7.9,1.5),b('curse',7.0,7.7,1.45),b('venom',8.4,7.2,1.45),f('moontick',-.6,-3.4,5.4,anim=up(2.2),**HK),f('apology',14.6,-4.2,8.2,**HK)],[-6,8,16.2,[.2,-.3,2.7]],C=12,R=9),
'hand':lambda: sc(B('t1b-slate','b2b-chapel',rim_col=(.55,.65,1)),[f('bishop',7.6,2.0,3.8),wh('wanderer',4.6,4.6,1.85),b('smith',2.4,6.0,1.8),b('reader',8.0,6.1,1.8),f('hand-open',4.6,4.35,6.0,anim=up(2.3),disc=False,thick=.35),prop('pillar',.9,1.6,3.2)],[-6,8,12.2,[-.3,.2,2.0]]),
'toad':lambda: sc(B('t14-blackwater','b14-swamp',rim_col=(.5,.85,.55)),[f('toad',5.5,2.2,3.8),b('venom',3.8,5.9,1.85),b('ashwidow',7.0,5.6,1.8),prop('milestone',1.2,2.0,1.8),prop('p16-mushrooms',9.1,2.0,2.0),prop('p18-cart',8.8,4.6,1.0)],[-7,9,11.6,[0,.2,1.5]]),
'marbletoad':lambda: sc(B('t14-blackwater','b14-swamp',rim_col=(.4,.8,.7)),[f('marbletoad',5.5,2.0,4.0),b('smith',4.4,6.0,1.85),b('curse',7.0,5.7,1.8),prop('p15-well',1.3,2.0,1.8),prop('dead-tree',9.1,1.8,3.0)],[7,9,11.6,[0,.2,1.6]]),
'tusk':lambda: sc(B('t18-roots','b17-forest',rim_col=(.6,.45,1)),[f('tusk',5.4,2.1,3.7),b('wanderer',3.6,5.9,1.85),b('smith',7.3,5.7,1.8),prop('p16-mushrooms',.9,2.2,2.0),prop('p25-thorns',9.2,2.2,1.7)],[-6,9,11.6,[0,.2,1.5]]),
'oven':lambda: sc(B('t15-ironplate','b19-foundry',rim_col=(1,.4,.14)),[f('oven',5.5,2.1,4.0),b('smith',3.7,5.9,1.85),b('reader',7.0,5.8,1.8),prop('p23-barrels',1.1,1.9,1.5),prop('p18-cart',9.0,2.2,1.4)],[8,8,11.6,[0,.3,1.65]]),
'heron':lambda: sc(B('t14-blackwater','b14-swamp',rim_col=(.4,.7,.7)),[f('heron',5.6,1.9,5.6),b('reader',4.5,6.0,1.85),b('venom',7.2,5.6,1.8),prop('p26-standing-stones',1.1,2.0,2.2),prop('stump',9.0,2.3,1.4)],[-7,8,12.6,[0,.4,2.4]]),
'longcase':lambda: sc(B('t3-peatwood','b12-archive',rim_col=(.4,.6,.95)),[f('longcase',5.6,1.9,4.9),b('curse',4.5,6.0,1.85),b('wanderer',7.0,5.8,1.8),prop('p19-hourglass',1.1,1.9,2.0),prop('p12-books',9.1,2.2,1.6)],[7,8,11.9,[0,.4,2.0]]),
'domino':lambda: sc(B('t3-peatwood','b12-archive',rim_col=(.45,.6,.95)),[f('domino',5.5,2.0,5.0),b('ashwidow',4.2,6.0,1.85),b('smith',6.9,5.8,1.8),prop('p12-books',1.1,2.0,1.8),prop('dice-stack',9.1,2.0,2.0)],[-7,8,12.0,[0,.4,2.05]]),
'preacher':lambda: sc(B('t13-parchment','b15-cathedral',rim_col=(.85,.35,.55)),[f('preacher',5.5,1.9,5.0),b('venom',4.0,5.9,1.85),b('curse',7.1,5.7,1.8),prop('pew',1.2,3.2,1.3),prop('pew',9.0,3.4,1.3),prop('p21-organ',9.3,1.1,3.0)],[6,8,12.0,[0,.4,2.05]]),
'loom':lambda: sc(B('t3-peatwood','b16-workshop',bd_emit=.22,rim_col=(.85,.7,.6)),[f('loom',5.5,2.0,4.6),b('curse',4.0,6.0,1.85),b('ashwidow',7.0,5.8,1.8),prop('p13-spool',1.1,1.9,1.9),prop('p13-spool',9.1,2.1,1.5)],[-7,8,11.8,[0,.3,1.9]]),
'heap':lambda: sc(B('t5-oxblood','b18-hall',rim_col=(1,.55,.35)),[f('heap',5.5,2.0,4.4),b('smith',4.5,6.0,1.85),b('wanderer',7.1,5.7,1.8),prop('dice-stack',1.1,2.0,2.1),prop('p23-barrels',9.1,2.1,1.4)],[7,8,11.7,[0,.3,1.8]]),
'midwife':lambda: sc({**HC,'fill':90},[f('midwife',6.2,2.7,7.0,**HK),b('reader',4.6,7.4,1.5),b('venom',7.2,7.6,1.5),f('cradle',14.0,-3.4,5.6,**HK),f('burden',-1.6,-4.0,7.4,**HK)],[6,8,15.6,[.1,-.3,2.5]],C=12,R=9),
'mourning':lambda: sc({**HC,'fill':90},[f('mourning',6.0,2.6,7.4,**HK),b('smith',4.4,7.5,1.5),b('curse',6.1,7.9,1.5),b('ashwidow',7.7,7.4,1.5),f('guest',13.8,-3.6,7.0,**HK),f('chapelb',-1.6,-3.6,6.8,**HK)],[-6,8,16.0,[.1,-.3,2.6]],C=12,R=9),
}
if __name__=='__main__':
    ns=sys.argv[1:] or list(Z); list(T(3).map(lambda n: render('eye_'+n,**Z[n]()),ns))
