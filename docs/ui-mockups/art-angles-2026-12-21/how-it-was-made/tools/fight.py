"""One battle turn as a clip. F[name] = scene + cast; python fight.py name probe|N|still:<frame>"""
import sys,os; sys.path.insert(0,'tools')
from bl_set import *
from concurrent.futures import ThreadPoolExecutor as T
ex=lambda n: os.path.exists(f'fig/{n}.png')
hop=lambda f0,a,b,h=.4: [[f0,[*a,0]],[f0+5,[(a[0]+b[0])/2,(a[1]+b[1])/2,h],[-6,0,0]],[f0+10,[*b,0]],[f0+13,[*b,0]]]
HCOL=dict(wanderer=(.36,.03,.045),smith=(.10,.165,.145),ashwidow=(.2,.03,.09),reader=(.24,.02,.06),venom=(.22,.05,.03),curse=(.12,.05,.2))
def stain(n,hero='wanderer'):
    o=f'fig/{n}_{hero}_stain.png'; c=HCOL.get(hero,(.36,.03,.045)); c=[q/max(c)*(165 if hero in('wanderer','reader') else 112) for q in c]
    if not os.path.exists(o):
        from PIL import Image; import numpy as np
        a=np.asarray(Image.open(f'fig/{n}.png').convert('RGBA')).astype(np.float32); l=a[...,:3].mean(2)/255; l=l**1.15; Image.fromarray(np.dstack([l*c[0],l*c[1],l*c[2],a[...,3]]).clip(0,255).astype(np.uint8)).save(o)
    return f'{n}_{hero}_stain'
def story(cfg,mon,mpos,mh,hero,start,hops,others=(),props=(),attack='slam',mkw=None,flash=(1,.12,.05),hitcol=(.35,1,.7),hh=1.8,close=None,C=10,R=7,ld=(0,-.35,.7),dcol=(.1,.008,.01),lift=1,mflake=(.3,.24,.16)):
    mkw=mkw or {}; e=(sum(h[0] for h in hops),sum(h[1] for h in hops)); a=[[1,[0,0,0]]]; f0=84; p=(0,0)
    for h in hops: q=(p[0]+h[0],p[1]+h[1]); a+=hop(f0,p,q); p=q; f0+=15
    fx,fy=start[0]+e[0],start[1]+e[1]; dx,dy=mpos[0]-fx,mpos[1]+.55-fy; L=(dx*dx+dy*dy)**.5; ux,uy=dx/L,dy/L; r=max(0,min(1.35,L-.75)); E0=[*e,0]
    a+=[[192,E0,[0,0,0]],[198,[e[0]-ux*.25,e[1]-uy*.2,0],[10,0,0]],[204,[e[0]+ux*r*.9,e[1]+uy*r*.9,.45],[-12,0,0]],[208,[e[0]+ux*r,e[1]+uy*r,.15],[-16,0,0]],[218,E0,[0,0,0]],[268,E0,[0,0,0]],[273,[e[0]-ux*.35,e[1]-uy*.45,.12],[16,6,0]],[284,[e[0]-ux*.3,e[1]-uy*.4,0],[0,0,0]]]
    hs=[]
    if ex(hero+'-back'):
        st=hero+'-strike' if ex(hero+'-strike') else None
        cp=hero+'-chip' if ex(hero+'-chip') and not mkw.get('nochip') else None
        hs.append(f(hero+'-back',*start,hh,anim=a,vis=[[1,True]]+([[197,False],[216,True]] if st else [])+([[269,False]] if cp else [])))
        if cp: hs.append(f(cp,*start,hh,anim=a,vis=[[1,False],[269,True]]))
        if st: hs.append(f(st,*start,hh,anim=a,vis=[[1,False],[197,True],[216,False]]))
    else: hs.append(f(hero,*start,hh,anim=a))
    m=[[1,[0,0,0]],[30,[0,0,0],[2,0,0]],[60,[0,0,0],[-1,0,0]],[205,[0,0,0],[0,0,0]],[209,[.12,-.22,0],[9,3,0]],[224,[0,0,0],[0,0,0]],[240,[0,0,0],[0,0,0]]]
    if attack=='slam': m+=[[258,[0,-.25,.35*lift],[17,0,0]],[263,[0,-.25,.4*lift],[18,0,0]],[268,[-ux*.2,.5,0],[-16,0,0]],[276,[-ux*.2,.45,0],[-13,0,0]],[300,[0,0,0],[0,0,0]]]
    elif attack=='lunge': m+=[[256,[ux*.3,-.35,0],[8,0,0]],[263,[ux*.35,-.4,0],[9,0,0]],[268,[-ux*.8,.95,.1],[-9,0,0]],[276,[-ux*.75,.9,0],[-7,0,0]],[300,[0,0,0],[0,0,0]]]
    else: m+=[[256,[0,0,.1],[4,14,0]],[263,[0,0,.1],[4,16,0]],[268,[0,.35,0],[-7,-16,0]],[276,[0,.3,0],[-6,-13,0]],[300,[0,0,0],[0,0,0]]]
    if not mkw.get('emit') and mkw.get('nopeel') is None:
        from hexmap import white,bareof
        mkw={**mkw,'peel':[[1,.0],[206,.0],[209,.3]],'bare':f'fig/{bareof(mon)}.png'}
    if mkw.get('emit') and mkw.get('nopeel') is None: mkw={**mkw,'peel':[[1,.0],[206,.0],[209,.34]],'bare':f'fig/{stain(mon,hero)}.png'}
    cast=[f(mon,*mpos,mh,anim=m,**mkw),*hs]
    for o in others:
        n,x,y,h=o[:4]; k=dict(o[4]) if len(o)>4 else {}; cast.append(f(n,x,y,h,anim=None if k.get('disc') is False else [[1,[0,0,0]],[268,[0,0,0],[0,0,0]],[273,[-.1*(1 if x<mpos[0] else -1),.2,.05],[9,-4,0]],[284,[0,0,0],[0,0,0]]],**k))
    cast+=[prop(*q) for q in props]; occ={(int(mpos[0]),int(mpos[1]))}|{(int(o[1]),int(o[2])) for o in others}|{(int(q[1]),int(q[2])) for q in props}|{(int(start[0]),int(start[1]))}
    mx,my=int(mpos[0]),int(mpos[1]); blue=[[x,y] for x in range(C) for y in range(R) if abs(x-int(start[0]))+abs(y-int(start[1]))<=2 and (x,y) not in occ and not(abs(x-mx)<=1 and y<=my+1 and y>=my-1)]
    red=[[x,y] for x in range(mx-1,mx+2) for y in (my+2,my+3) if 0<=x<C and 0<=y<R]
    g=(fx-C/2,R/2-fy); xw=2.3; mw=(mpos[0]-C/2,R/2-mpos[1]); up=max(0,mh-2.9); close=close or [13,13,8.5+up*2.2,[mw[0],mw[1]-.3,mh*.5]]; ld=(ld[0],ld[1],ld[2]+up*.9); dd=up*3.4
    return {**W,**cfg,'seed':sum(map(ord,mon)),'cols':C,'rows':R,'res':[1280,720],'engine':'EEVEE','samples':32,'video':True,'glow':1.1,'floor_rough':cfg.get('floor_rough',.8),'figures':cast,
     'hl':[dict(tiles=blue,color='blue',**{'from':70,'to':112}),dict(tiles=red,color='red',**{'from':228,'to':272})],
     'dice':{'from':116,'to':178,'clear':226,'n':5,'start':[-C/2-.6,-2.4,1.1],'ywall':[-R/2+.1,-R/2+2.25],'xwall':[-9,2.4],'speed':.34,'size':.54,'color':dcol,'blocks':[[fx,fy]]},
     'flakes':[dict(pos=[fx,fy],f=268,dir=[-ux*.9,-abs(uy)],h=hh*.95,n=30),dict(pos=[fx,fy],f=268,dir=[-ux*.7,-abs(uy)],h=hh*.95,n=48,color=HCOL.get(hero,(.3,.03,.04)))]+([dict(pos=[mpos[0],mpos[1]+.45],f=206,dir=[-ux*.4,-.8],h=min(2.2,mh*.6),n=36,color=HCOL[hero] if mkw.get('emit') else mflake)] if mflake else []),
     'flash':[dict(pos=[mpos[0]-ux*.5,mpos[1]+.9],f=206,z=1.3,color=flash,power=560),dict(pos=[mpos[0]-.2,mpos[1]+1.9],f=268,z=.6,power=1300,color=hitcol,len=14)],
     'camera':[[1,*close],[70,-9,32,16.5+(C-10)+dd,[0,-.2,.6+up*.5]],[114,-9,32,16.5+(C-10)+dd,[0,-.2,.6+up*.5]],[138,-4,42,12.5,[.5,-R/2+2.1,.2]],[184,-4,42,12.5,[.5,-R/2+2.1,.2]],[200,-12,29,14+dd,list(ld)],[268,-8,27,14+dd,list(ld)],[271,-8.4,26.4,13.8+dd,[ld[0]+.06,ld[1]-.03,ld[2]-.1]],[274,-7.7,27.4,14.1+dd,[ld[0]-.05,ld[1]+.02,ld[2]+.08]],[278,-8,27,14+dd,list(ld)],[290,-8,27,14+dd,list(ld)],[360,14,33,17.5+(C-10)+dd,[0,-.1,.6+up*.5]]]}
base=lambda k,**x: {**{a:b for a,b in SC[k].items() if a not in('figures','blue','red','camera','engine')},**x}
HB=dict(key=3300,fill=230)
F={
'shore':lambda: story(base('shore',**HB),'reef',(5.6,2.8),3.2,'wanderer',(2.5,5.5),[(1,0),(1,0)],others=[('thimble',2.0,1.9,1.9),('ashwidow-back' if ex('ashwidow-back') else 'ashwidow',8.5,4.5,1.75)],props=[('bell',8.9,1.5,1.5),('dice-stack',.8,3.6,1.5)]),
'road':lambda: story(base('road',**HB),'coffin',(6.0,2.7),3.3,'smith',(2.5,4.5),[(1,0),(1,0)],attack='lunge',hitcol=(1,.5,.2),others=[('venom-back' if ex('venom-back') else 'venom',3.5,6.5,1.75)],props=[('milestone',8.7,1.4,1.4),('stump',1.0,1.4,1.4),('gallows',9.2,4.6,2.0)]),
'chapel':lambda: story(base('chapel',**HB),'bishop',(5.3,2.5),3.4,'reader',(2.5,5.5),[(1,0),(1,-1)],attack='slam',lift=2.2,hitcol=(.6,.7,1),others=[('choir',8.0,2.7,1.9),('curse-back' if ex('curse-back') else 'curse',7.5,5.5,1.75)],props=[('pillar',1.0,1.4,2.4),('pillar',9.2,1.2,2.4)]),
'orchard':lambda: story(base('orchard',**HB),'stairs',(5.6,2.6),3.3,'venom',(2.5,4.5),[(1,0),(1,0)],attack='sweep',hitcol=(1,.6,.25),others=[('stag',8.4,2.2,2.3),('smith-back' if ex('smith-back') else 'smith',6.5,5.5,1.75)],props=[('stump',.9,1.7,1.7),('gallows',2.6,1.0,2.0)]),
}
BD=lambda fl,bd,**x: dict(floor=P+fl+'.png',backdrop=P+bd+'.png',**{'bd_emit':.6,**HB,**x})
F['heap']=lambda: story(BD('t5-oxblood','b18-hall'),'heap',(5.7,2.6),3.5,'smith',(2.5,4.5),[(1,0),(1,0)],attack='slam',lift=1.2,hitcol=(1,.55,.25),others=[('reader-back',7.5,5.5,1.75)],props=[('dice-stack',1.0,1.4,1.6),('p23-barrels',9.0,1.4,1.1)],dcol=(.012,.05,.04))
F['bridge']=lambda: story(BD('t19-greystone','b20-moor',rim_col=(.8,.3,.25)),'bridge',(5.8,2.8),4.6,'wanderer',(2.5,5.5),[(1,0),(1,0)],mkw=dict(disc=False,thick=.3),attack='slam',lift=.8,hitcol=(1,.45,.3),others=[('ashwidow-back',8.5,5.5,1.75)],props=[('p26-standing-stones',.9,1.3,1.8)])
F['oven']=lambda: story(BD('t15-ironplate','b19-foundry',rim_col=(.9,.35,.15)),'oven',(5.7,2.7),3.0,'venom',(2.5,5.5),[(1,0),(1,-1)],attack='lunge',hitcol=(1,.35,.08),others=[('smith-back',8.5,4.5,1.75)],props=[('p23-barrels',1.0,1.4,1.2)])
F['heron']=lambda: story(BD('t14-blackwater','b14-swamp',rim_col=(.4,.7,.6)),'heron',(5.5,2.5),4.0,'reader',(2.5,4.5),[(1,0),(1,0)],attack='lunge',hitcol=(.6,1,.8),others=[('curse-back',7.5,5.5,1.75)],props=[('p26-standing-stones',9.0,1.3,1.6),('p16-mushrooms',1.0,1.4,1.4)],dcol=(.03,.012,.05))
HC=dict(floor=P+'t7d-hollow.png',rim=None,frame=False,table=False,broken=.5,tile_h=.55,ambient=(.0015,.0015,.002),floor_rough=.9,key_col=(1,.93,.82),key=3400,rimlight=160,rim_col=(.6,.65,.75),fill=130,exposure=.85)
HK=dict(disc=False,thick=.2,emit=.35)
F['hollow']=lambda: story(HC,'apology',(6.6,3.2),4.4,'wanderer',(3.5,6.5),[(1,0),(0,-1)],mkw=HK,attack='slam',lift=.6,hitcol=(1,1,1),flash=(1,.2,.1),C=12,R=9,hh=1.5,dcol=(.62,.56,.45),ld=(0,-.6,.9),others=[('ashwidow-back',8.5,6.5,1.45),('veil',10.2,2.4,2.4,HK)])
F['weight']=lambda: story(HC,'weight',(6.4,3.2),3.8,'smith',(3.5,6.5),[(1,0),(0,-1)],mkw=HK,attack='lunge',hitcol=(1,1,1),flash=(1,.2,.1),C=12,R=9,hh=1.55,dcol=(.62,.56,.45),ld=(0,-.6,.9),others=[('reader-back',8.5,6.5,1.45),('harp',2.2,2.6,2.0,HK)])
F['rook']=lambda: story(BD('t2-marble','b15-cathedral',floor2=P+'t5-oxblood.png',rim_col=(.8,.3,.4)),'rook',(5.7,2.6),3.7,'smith',(2.5,5.5),[(1,0),(1,-1)],attack='slam',lift=1.6,hitcol=(1,.35,.4),others=[('p14-pawn',8.6,3.2,1.5),('reader-back',8.5,5.5,1.75)],props=[('p14-pawn',1.0,1.4,1.6),('p22-statue',9.3,1.2,2.2)],dcol=(.012,.012,.014))
F['longcase']=lambda: story(BD('t3-peatwood','b12-archive',rim_col=(.4,.55,.8)),'longcase',(5.6,2.6),3.6,'reader',(2.5,4.5),[(1,0),(1,0)],attack='lunge',hitcol=(1,.75,.4),others=[('wanderer-back',7.5,5.5,1.75)],props=[('p19-hourglass',9.0,1.4,1.5),('p12-books',1.0,1.4,1.2)])
F['loom']=lambda: story(BD('t3-peatwood','b16-workshop',bd_emit=.22,rim_col=(.8,.7,.6)),'loom',(5.7,2.6),3.3,'curse',(2.5,5.5),[(1,0),(1,-1)],attack='sweep',hitcol=(1,.2,.2),others=[('ashwidow-back',8.5,4.5,1.75)],props=[('p13-spool',1.0,1.4,1.5),('p13-spool',9.2,1.3,1.1)],dcol=(.06,.015,.05))
F['belltree']=lambda: story(BD('t18-roots','b17-forest',rim_col=(.5,.4,.9)),'belltree',(5.6,2.6),4.0,'venom',(2.5,4.5),[(1,0),(1,0)],attack='sweep',hitcol=(.7,.5,1),others=[('curse-back',8.5,5.5,1.75)],props=[('p16-mushrooms',1.0,1.4,1.4),('p16-mushrooms',9.1,1.5,1.2)],dcol=(.02,.05,.02))
F['map']=lambda: story(BD('t12-redsand','b11-dunes',rim_col=(.9,.5,.25)),'map',(5.6,2.7),3.2,'wanderer',(2.5,5.5),[(1,0),(1,-1)],attack='lunge',hitcol=(1,.7,.35),others=[('smith-back',8.5,4.5,1.75)],props=[('milestone',1.0,1.4,1.4),('p18-cart',9.0,1.5,1.1)])
F['keywarden']=lambda: story(BD('t17-ice','b13-ice',bd_emit=.38,rim_col=(.5,.75,1),key=2600),'keywarden',(5.6,2.6),3.7,'ashwidow',(2.5,4.5),[(1,0),(1,0)],attack='slam',lift=.8,hitcol=(.6,.85,1),others=[('venom-back',7.5,5.5,1.75)],props=[('p24-gate',1.1,1.3,2.0),('p17-fence',9.1,1.5,1.2)])
F['collector']=lambda: story(BD('t3-peatwood','b12-archive',rim_col=(.8,.5,.3)),'collector',(5.6,2.6),3.5,'wanderer',(2.5,5.5),[(1,0),(1,-1)],attack='slam',lift=.7,hitcol=(1,.7,.4),others=[('ashwidow-back',8.5,5.5,1.75)],props=[('p12-books',1.0,1.4,1.2),('p14-pawn',9.1,1.4,1.4)])
F['palette']=lambda: story(BD('t1b-slate','b16-workshop',bd_emit=.22,rim_col=(.5,.7,.9)),'palette',(5.7,2.7),2.7,'curse',(2.5,4.5),[(1,0),(1,0)],attack='sweep',hitcol=(.4,.9,.8),others=[('smith-back',8.5,4.5,1.75)],props=[('p23-barrels',1.0,1.4,1.1),('p13-spool',9.2,1.3,1.2)],mflake=(.05,.14,.16))
F['gilder']=lambda: story(BD('t5-oxblood','b18-hall',rim_col=(1,.7,.3)),'gilder',(5.6,2.6),3.5,'venom',(2.5,5.5),[(1,0),(1,-1)],attack='slam',lift=.7,hitcol=(1,.8,.3),others=[('reader-back',7.5,5.5,1.75)],props=[('p22-statue',1.0,1.3,2.1),('p21-organ',9.2,1.2,2.0)],mflake=(.5,.32,.08))
F['licker']=lambda: story(BD('t18-roots','b17-forest',rim_col=(.8,.4,.5)),'licker',(5.6,2.7),3.0,'ashwidow',(2.5,4.5),[(1,0),(1,0)],attack='lunge',hitcol=(1,.3,.4),others=[('wanderer-back',7.5,5.5,1.75)],props=[('p25-thorns',1.0,1.4,1.4),('stump',9.1,1.4,1.4)])
F['worm']=lambda: story(BD('t3-peatwood','b16-workshop',bd_emit=.22,rim_col=(.9,.6,.4)),'worm',(5.6,2.7),3.0,'smith',(2.5,5.5),[(1,0),(1,-1)],attack='lunge',hitcol=(1,.6,.3),others=[('venom-back',8.5,4.5,1.75)],props=[('p14-pawn',1.0,1.4,1.6),('p18-cart',9.0,1.5,1.1)])
F['toad']=lambda: story(BD('t14-blackwater','b14-swamp',rim_col=(.5,.8,.5)),'toad',(5.6,2.7),2.8,'wanderer',(2.5,4.5),[(1,0),(1,0)],attack='slam',lift=1.2,hitcol=(.6,1,.5),others=[('curse-back',8.5,5.5,1.75)],props=[('milestone',1.0,1.4,1.4),('p16-mushrooms',9.1,1.5,1.2)],mflake=(.05,.12,.06))
def deep(m,h,hero,at,o1,bg,lift=.5,pos=(6.5,3.2),hops=((1,0),(0,-1)),start=(3.5,6.5),hit=(1,1,1)): return story(HC,m,pos,h,hero,start,list(hops),mkw=HK,attack=at,lift=lift,hitcol=hit,flash=(1,.2,.1),C=12,R=9,hh=1.5,dcol=(.62,.56,.45),ld=(0,-.6,1.1),others=[(o1+'-back',8.5,6.5,1.45),(bg,10.6,2.0,2.8,HK)])
F['burden']=lambda: deep('burden',5.0,'reader','slam','venom','mourning')
F['moontick']=lambda: deep('moontick',4.4,'curse','lunge','smith','cradle')
F['guest']=lambda: deep('guest',4.8,'wanderer','sweep','ashwidow','moontick')
F['midwife']=lambda: deep('midwife',4.6,'venom','sweep','reader','burden')
F['mourning']=lambda: deep('mourning',4.9,'smith','slam','curse','guest')
F['drawstring']=lambda: story(BD('t5-oxblood','b18-hall',rim_col=(.9,.4,.35)),'drawstring',(5.6,2.7),2.9,'smith',(2.5,5.5),[(1,0),(1,-1)],attack='slam',lift=1.6,hitcol=(1,.4,.35),others=[('curse-back',8.5,4.5,1.75)],props=[('dice-stack',1.0,1.4,1.6),('p14-pawn',9.1,1.4,1.5)],mflake=(.03,.028,.03))
F['missingpiece']=lambda: story(BD('t2-marble','b2b-chapel',rim_col=(.5,.6,.9)),'missingpiece',(5.6,2.6),3.4,'reader',(2.5,4.5),[(1,0),(1,0)],attack='lunge',hitcol=(.7,.75,1),others=[('wanderer-back',8.5,5.5,1.75)],props=[('pillar',1.0,1.3,2.4),('p14-pawn',9.1,1.4,1.5)],mflake=(.3,.03,.05))
F['domino']=lambda: story(BD('t3-peatwood','b12-archive',rim_col=(.4,.6,.9)),'domino',(5.6,2.6),3.7,'venom',(2.5,5.5),[(1,0),(1,-1)],attack='lunge',hitcol=(.8,.9,1),others=[('ashwidow-back',8.5,4.5,1.75)],props=[('p12-books',1.0,1.4,1.2),('dice-stack',9.0,1.4,1.4)],mflake=(.05,.05,.06))
F['preacher']=lambda: story(BD('t13-parchment','b15-cathedral',rim_col=(.8,.35,.5)),'preacher',(5.6,2.6),3.8,'curse',(2.5,4.5),[(1,0),(1,0)],attack='slam',lift=.6,hitcol=(1,.85,.4),others=[('smith-back',7.5,5.5,1.75)],props=[('p12-books',1.0,1.4,1.2),('p21-organ',9.2,1.2,2.1)],mflake=(.5,.34,.1))
F['lid']=lambda: story(BD('t3-peatwood','b16-workshop',bd_emit=.22,rim_col=(.8,.6,.5)),'lid',(5.7,2.7),2.9,'wanderer',(2.5,5.5),[(1,0),(1,-1)],attack='slam',lift=1.0,hitcol=(1,.7,.4),others=[('reader-back',8.5,4.5,1.75)],props=[('p14-pawn',1.0,1.4,1.5),('dice-stack',9.0,1.4,1.4)],mflake=(.05,.045,.04))
BKK=lambda **k: BD('t21d-lacquer','b21-black-keep',rim_col=(.95,.72,.16),bd_emit=.38,**k)
F['warlord']=lambda: story(BKK(),'warlordhollow',(5.6,2.6),3.7,'smith',(2.5,5.5),[(1,0),(1,-1)],attack='slam',lift=1.0,hitcol=(1,.8,.2),others=[('ashwidow-back',8.5,4.5,1.75),('blackhounds',1.6,1.6,1.9)],props=[('p28-brushes',9.2,1.4,2.0)],mflake=(.012,.012,.013))
F['rider']=lambda: story(BD('t6-ash','b1-roadc',rim_col=(.95,.72,.16)),'warlordrider',(5.6,2.6),3.9,'wanderer',(2.5,5.5),[(1,0),(1,-1)],attack='lunge',hitcol=(1,.8,.2),others=[('reader-back',8.5,4.5,1.75),('tuskover',9.0,1.4,2.3)],props=[('gallows',1.0,1.4,1.9)],mflake=(.012,.012,.013))
F['mites']=lambda: story(BD('t5-oxblood','b18-hall',rim_col=(1,.45,.35)),'dicemites',(5.6,3.0),1.9,'smith',(2.5,5.5),[(1,0),(1,-1)],attack='lunge',hitcol=(1,.7,.4),others=[('curse-back',8.5,4.5,1.75),('dicemites',8.0,1.9,1.5),('bellticks',2.8,1.8,1.6)],props=[('dice-stack',1.0,1.4,1.6),('p14-pawn',9.4,1.4,1.5)],mflake=(.4,.3,.2))
if __name__=='__main__':
    n,a=sys.argv[1:3]; c=F[n]()
    if a.startswith('probe'): render(f'fp_{n}',**{**c,'step':18,'samples':12,'res':[640,360]})
    elif a.startswith('still'): fr=int(a[5:]); render(f'fs_{n}_{fr}',**{**c,'video':False,'frame_no':fr})
    else:
        k=int(a); cuts=[1+360*i//k for i in range(k+1)]; list(T(k).map(lambda i: render(f'f_{n}_{i}',**{**c,'range':[cuts[i],cuts[i+1]-1]}),range(k)))
