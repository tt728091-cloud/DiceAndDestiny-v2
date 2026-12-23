import os
import sys,random; sys.path.insert(0,'tools')
from stage import *
from PIL import Image,ImageEnhance,ImageOps
import numpy as np,shutil
def bareof(n): return n+'_bare' if os.path.exists(f'fig/{n}_bare.png') else white(n)
def white(n):
    if os.path.exists(f'fig/{n}_w.png'): return n+'_w'
    im=Image.open(f'fig/{n}.png').convert('RGBA'); a=np.asarray(im).astype(np.float32); l=a[...,:3].mean(2); m=a[...,3]>128; lo,hi=np.percentile(l[m],[3,97]); v=np.clip((l-lo)/(hi-lo+1),0,1)**.6*.72+.2; o=np.dstack([v*255,v*252,v*244,a[...,3]]).astype(np.uint8); Image.fromarray(o).save(f'fig/{n}_w.png'); shutil.copy(f'fig/{n}_d.png',f'fig/{n}_w_d.png'); return n+'_w'
TX={'moor':'t6-ash','root':'t18-roots','bog':'t14-blackwater','sand':'t12-redsand','rock':'t19-greystone','slate':'t1b-slate','wood':'t3-peatwood','map':'t13-parchment','none':'t20-bonewhite'}
def hexes(N=4,seed=5,expl=lambda q,r:True):
    rnd=random.Random(seed); T_=[]; seeds=[(-3,1,'root'),(-1,3,'bog'),(0,0,'moor'),(-2,-1,'rock'),(2,1,'sand'),(1,-3,'slate'),(-1,1,'moor'),(3,-2,'root')]
    for q in range(-N,N+1):
        for r in range(max(-N,-q-N),min(N,-q+N)+1):
            if not expl(q,r): T_.append(dict(q=q,r=r,tex=P+TX['none']+'.png',h=round(rnd.uniform(0,.12)+(.35 if rnd.random()<.2 else 0),3),k='none')); continue
            k=min(seeds,key=lambda s_:abs(q-s_[0])+abs(r-s_[1])+abs(q+r-s_[0]-s_[1])+rnd.random()*2.2)[2]; h={'rock':.5,'slate':.3,'bog':-.06,'sand':.12}.get(k,.1)+rnd.uniform(-.04,.08); T_.append(dict(q=q,r=r,tex=P+TX[k]+'.png',h=round(h,3),k=k))
    return T_
XY=lambda q,r:(1.5*q,3**.5*(r+q/2))
fg=lambda n,q,r,h,**k: f(n,*XY(q,r),h,**k)
pp=lambda n,q,r,h,dx=0,dy=0: f(n,XY(q,r)[0]+dx,XY(q,r)[1]+dy,h,disc=False,thick=.42,sink=.1*h)
def hcfg(H,figs,cam=(-10,42,24),look=(.2,.1,.2),**x): return {**W,**dict(hex=H,figures=figs,camera=[[1,*cam,list(look)]],res=[1536,864],samples=40,key=3300,fill=260,floor_rough=.8,exposure=.95),**x}
E1=lambda q,r: q<=1 and not(q==1 and r<-1)
H1=hexes(4,5,E1)
for t in H1:
    if (t['q'],t['r']) in ((0,1),(1,0),(0,2)): t['ring']='blue'
    if (t['q'],t['r'])==(1,-1): t['ring']='gold'
M={
'm01-map-unpainted':hcfg(H1,[fg('wanderer',0,1,1.35),fg('coffin',-2,-1,1.8),fg('toad',-1,3,1.2),pp('p16-mushrooms',-3,2,1.1),pp('stump',-4,2,.9),pp('stump',-3,3,.9),pp('p15-well',-1,0,1.0),pp('p26-standing-stones',-2,1,1.1),pp('p24-gate',1,-1,1.6),pp('gallows',-4,4,1.2),pp('p25-thorns',-3,0,.9),pp('milestone',0,-1,.9),
   fg(white('bishop'),3,-1,1.9),pp(white('p26-standing-stones'),2,1,1.1),pp(white('p22-statue'),3,-3,1.4),pp(white('p24-gate'),4,-2,1.4),fg(white('stag'),2,-3,1.6),pp(white('p20-ribs'),3,1,1.0),pp(white('stump'),4,-4,.9)]),
'm02-map-night-warlord':hcfg(hexes(4,9,lambda q,r:True),[fg('wanderer',-1,2,1.3),fg('smith',-2,2,1.3),fg('warden',1,-2,2.3),fg('pipjaw',2,-2,1.1),fg('pipjaw',0,-1,1.1),fg('pipjaw',2,-3,1.1),pp('p21-organ',3,-3,1.5),pp('p15-well',-3,1,1.0),pp('p26-standing-stones',-3,3,1.1),pp('p16-mushrooms',0,3,1.1),pp('p17-fence',3,0,.8),pp('p11-coffins',2,1,.8),pp('p18-cart',-1,0,.8),pp('p20-ribs',-4,2,1.1),pp('p25-thorns',1,2,.9)],cam=(14,37,22.5),key=1500,key_col=(.55,.68,1),rimlight=700,rim_col=(.9,.3,.2),fill=140),
}
CARM="Finish this 3D hexagon map scene into a breathtaking cinematic photograph of a handmade dark fantasy tabletop exploration game. Keep every hexagon tile, every figure, its pose, its size and its position, the camera angle and the glowing outlines exactly as they are. Turn the painted tiles into tiny richly detailed landscapes with real depth: little black forests, wet bogs, cracked moor, dark red dunes, slate cliffs. "
if __name__=='__main__' and len(sys.argv)==1:
    list(T(2).map(lambda i: render('st_'+i,**M[i]),M))
    PR={'m01-map-unpainted':CARM+"The unexplored tiles and figures on the right side stay completely unpainted: bare chalk white carved bone and plaster with thin black cracks, waiting to be discovered, and at the border between them the paint is just beginning to spread onto the white tiles. Around the map only a black engraved wooden table in darkness. Painted palette of soot black, umber, dried crimson, moss and verdigris bronze.",
     'm02-map-night-warlord':CARM+"It is night: cold moonlight, low fog between the hills, a dull red glow around the tall antlered warlord. Around the map only a black engraved wooden table in darkness. Palette of soot black, umber, dried crimson, moss and verdigris bronze."}
    add(8,'klein','qa-d-hexmaps','cand/stage',[dict(id=i,w=1536,h=864,seed=910+n,refs=[str(S/f'bl/st_{i}.png')],prompt=PR[i]) for n,i in enumerate(M)])

def expl_video(n):
    H=hexes(4,5,E1); by={(t['q'],t['r']):t for t in H}
    wave=[(66,[(2,0,'bog'),(2,-1,'moor'),(1,-2,'slate'),(2,1,'sand')]),(172,[(3,-1,'rock'),(3,0,'root'),(3,-2,'rock'),(3,1,'sand'),(2,-2,'slate'),(4,-1,'root')])]
    fr0={(2,0):(1,0),(2,-1):(1,0),(1,-2):(1,0),(2,1):(1,0)}
    for fr,L in wave:
        for i,(q,r,k) in enumerate(L):
            src=(1,0) if fr<100 else (2,0); a=hx(q,r); b=hx(*src); d=((b[0]-a[0])*.5,(b[1]-a[1])*.5); by[(q,r)]['paint']=dict(tex=P+TX[k]+'.png',f=fr+i*7,len=40,ox=d[0],oy=d[1])
    def hop(a,b,f0):
        pa,pb=XY(*a),XY(*b); s0=XY(0,1); z=lambda c: by[c]['h']-by[(0,1)]['h']; da=(pa[0]-s0[0],pa[1]-s0[1]); db=(pb[0]-s0[0],pb[1]-s0[1]); return [[f0,[*da,z(a)]],[f0+7,[(da[0]+db[0])/2,(da[1]+db[1])/2,max(z(a),z(b))+.55],[-7,0,0]],[f0+14,[*db,z(b)]],[f0+17,[*db,z(b)]]]
    an=[[1,[0,0,0]]]+hop((0,1),(1,0),44)+hop((1,0),(2,0),148)
    sw=lambda n_,q,r,h,fr: [fg(white(n_),q,r,h,vis=[[1,True],[fr,False]]),fg(n_,q,r,h,vis=[[1,False],[fr,True]])]
    sp=lambda n_,q,r,h,fr: [dict(pp(white(n_),q,r,h),vis=[[1,True],[fr,False]]),dict(pp(n_,q,r,h),vis=[[1,False],[fr,True]])]
    figs=[fg('wanderer',0,1,1.35,anim=an),fg('coffin',-2,-1,1.8),pp('p16-mushrooms',-3,2,1.1),pp('stump',-3,3,.9),pp('p15-well',-1,0,1.0),pp('p26-standing-stones',-2,1,1.1),pp('p24-gate',1,-1,1.6),pp('p25-thorns',-3,0,.9),pp('milestone',0,-1,.9),*sw('bishop',3,-1,2.3,196),*sp('p26-standing-stones',2,1,1.1,96),*sp('p22-statue',3,-2,1.4,205),pp(white('p24-gate'),4,-3,1.4),fg(white('stag'),2,-3,1.6),*sp('p20-ribs',3,1,1.0,212),pp(white('stump'),4,-4,.9),fg(white('heap'),4,-2,2.0)]
    m=hx(2,0); K=[[1,-12,40,21,[-.6,.2,.2]],[40,-12,40,20,[-.3,.1,.2]],[120,-6,36,14,[2.0,.2,.3]],[150,-6,36,14,[2.0,.2,.3]],[230,4,20,10.5,[hx(3,-1)[0]-.6,hx(3,-1)[1]-.4,1.0]],[312,10,15,9.5,[hx(3,-1)[0]-.5,hx(3,-1)[1]-.3,1.15]]]
    c={**hcfg(H,figs),'camera':K,'engine':'EEVEE','samples':32,'res':[1280,720],'video':True,'key':3800,'fstop':1.6}
    if n=='probe': render('hexv_p',**{**c,'step':24,'res':[640,360],'samples':12}); return
    n=int(n); cuts=[1+312*i//n for i in range(n+1)]; list(T(n).map(lambda i: render(f'hexv_{i}',**{**c,'range':[cuts[i],cuts[i+1]-1]}),range(n)))
def hx(q,r): return (1.5*q,-(3**.5)*(r+q/2))
if __name__=='__main__' and len(sys.argv)>1:
    if sys.argv[1]=='still': list(T(2).map(lambda i: render('st_'+i,**M[i]),M))
    else: expl_video(sys.argv[1])
