import sys; sys.path.insert(0,'tools')
from bl import f,render
P='cand/parts/'; W=dict(res=[1600,900],samples=48,exposure=.9,rim=P+'t8b-rim.png')
prop=lambda n,x,y,h,**k: f(n,x,y,h,disc=False,thick=.42,sink=.11*h,**k)
cam=lambda y=-10,p=32,d=17.5,l=(0,0,.7): [[1,y,p,d,list(l)]]
SC={
'road':dict(floor=P+'t1b-slate.png',backdrop=P+'b1-roadc.png',bd_emit=.55,camera=cam(),figures=[f('coffin',6.6,2.9,3.1),f('wanderer',2.6,4.5,1.75),f('smith',1.6,3.0,1.75),f('ashwidow',3.5,5.6,1.7),prop('milestone',8.6,1.3,1.4),prop('stump',.9,1.1,1.3),prop('gallows',9.2,4.4,2.0)],blue=[[2,3],[3,3],[4,3],[3,4],[4,4],[2,5]],red=[[5,3],[6,3],[5,4]]),
'chapel':dict(floor=P+'t2-marble.png',backdrop=P+'b2b-chapel.png',bd_emit=.6,camera=cam(9,30,17),key_col=(1,.78,.55),figures=[f('bishop',4.9,2.5,3.2),f('choir',7.4,3.4,1.9),f('reader',3,5.2,1.7),f('curse',5.6,5.7,1.7),prop('pillar',1.0,1.5,2.4),prop('pillar',9.0,1.3,2.4)],blue=[[2,4],[3,4],[2,3],[4,5],[3,5]],red=[[4,3],[5,3],[5,4]]),
'orchard':dict(floor=P+'t6-ash.png',backdrop=P+'b3-orchardc.png',bd_emit=.6,camera=cam(-6,38,18),figures=[f('stairs',5.2,2.6,3.0),f('stag',8.0,2.6,2.3),f('venom',2.4,4.8,1.75),f('smith',4.2,5.7,1.75),prop('stump',.9,1.7,1.7),prop('milestone',9.3,5.0,1.4),prop('gallows',2.6,1.0,2.0)],blue=[[2,3],[3,4],[3,3],[2,5]],red=[[4,3],[5,3],[6,3]]),
'shore':dict(floor=P+'t3-peatwood.png',backdrop=P+'b4-shorec.png',bd_emit=.6,camera=cam(12,28,17),rim_col=(.2,.7,.6),rimlight=700,figures=[f('reef',5.6,2.8,3.2),f('thimble',2.4,2.7,2.0),f('ashwidow',3.6,5.4,1.75),f('wanderer',6.7,5.6,1.8),prop('bell',8.9,1.6,1.5),prop('dice-stack',.9,5.2,1.5)],blue=[[3,4],[4,4],[6,4],[7,4]],red=[[4,3],[5,3],[6,3]]),
'hollow':dict(floor=P+'t7b-hollow.png',rim=None,frame=False,table=False,broken=.5,tile_h=.55,cols=12,rows=9,ambient=(.0015,.0015,.002),floor_rough=.9,camera=cam(-8,29,19.5,(0,.2,1.2)),key_col=(1,.93,.82),key=3000,rimlight=160,rim_col=(.6,.65,.75),fill=110,exposure=.75,figures=[f('apology',6.6,3.4,4.3,disc=False,thick=.2,emit=.35),f('veil',9.6,3.1,2.6,disc=False,thick=.2,emit=.35),f('wanderer',3.6,5.6,1.5),f('ashwidow',5.4,6.6,1.45)],blue=[[3,4],[4,4],[4,5],[4,6],[2,5]],red=[[5,4],[6,4],[7,4],[6,5]]),
'hollow2':dict(floor=P+'t7b-hollow.png',rim=None,frame=False,table=False,broken=.5,tile_h=.55,cols=12,rows=9,ambient=(.0015,.0015,.002),floor_rough=.9,camera=cam(10,24,17,(0,.2,1.1)),key_col=(1,.93,.82),key=2800,rimlight=160,rim_col=(.6,.65,.75),fill=90,exposure=.75,figures=[f('ladder',6.8,3.0,5.2,disc=False,thick=.2,emit=.35),f('smith',4.4,5.6,1.5),f('venom',7.6,6.5,1.45),f('reader',2.6,4.6,1.45)],blue=[[4,4],[5,5],[3,5],[4,6],[6,6]],red=[[5,4],[6,4],[7,4]]),
}
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor as T
    list(T(3).map(lambda n: render('s_'+n,**{**W,**SC[n]}),sys.argv[1:] or SC))
