"""The piece that lost all its paint is lifted off the board. python taken.py probe|still<f>|N"""
import sys,os,random; sys.path.insert(0,'tools')
from fight import *
def cfg(hero='wanderer',mon='bishop',mh=3.4,k='chapel',others=(),props=()):
    hx,hy=4.5,4.5; m=(6.6,2.6); C,R=10,7; g=(hx-C/2,R/2-hy)
    lift=[[1,[0,0,0]],[40,[0,0,0],[0,0,0]],[44,[0,.12,0],[9,5,0]],[52,[0,.1,0],[0,0,0]],[158,[0,.1,0],[0,0,0]],[166,[0,.1,.05],[0,3,0]],[205,[.05,.1,1.1],[0,-4,0]],[250,[-.1,.2,3.4],[0,4,0]],[300,[-.3,.4,7.2],[0,-3,0]],[330,[-.3,.4,9.5],[0,0,0]]]
    # hand: root sits at its lowest point (finger tips); it follows the piece once it has closed
    top=1.45; ho=[[1,[0,0,12]],[84,[0,0,9]],[128,[.05,0,top+1.0],[0,4,0]],[146,[0,0,top+.12],[0,0,0]],[154,[0,0,top-.1],[0,0,0]]]
    hp=[[1,[0,0,top-.1]],[158,[0,0,top-.1],[0,0,0]]]+[[a[0],[a[1][0],a[1][1]-.1,a[1][2]+top-.1],a[2]] for a in lift if a[0]>158]
    w=dict(disc=False,thick=.12,emit=.5)
    cast=[f(hero+'-chip',hx,hy,1.8,anim=lift,vis=[[1,True],[41,False]]),f(hero+'-hollow',hx,hy,1.8,anim=lift,vis=[[1,False],[41,True]]),
      f('hand-open',hx,hy-.12,6.2,anim=ho,vis=[[1,True],[154,False]],**w),f('hand-pinch',hx,hy-.12,6.2,anim=hp,vis=[[1,False],[154,True]],**w),
      f(mon,*m,mh,anim=[[1,[0,0,0]],[34,[0,-.2,.2],[12,0,0]],[41,[-.3,.5,0],[-14,0,0]],[52,[-.2,.4,0],[-6,0,0]],[80,[0,0,0],[0,0,0]],[128,[0,0,0],[0,0,0]],[150,[.3,-.5,0],[6,0,0]],[330,[.35,-.6,0],[7,0,0]]]),
      *[f(*o[:4],**(o[4] if len(o)>4 else {})) for o in others],*[prop(*q) for q in props]]
    fl=[[1,2600],[84,2600],[130,1500],[330,1300]]
    return {**W,**base(k,**HB),'bd_h':14,'bd_w':31,'cols':C,'rows':R,'res':[1280,720],'engine':'EEVEE','samples':32,'video':True,'glow':1.1,'floor_rough':.8,'figures':cast,
      'flakes':[dict(pos=[hx,hy],f=41,dir=[-.3,-.9],h=1.7,n=60,color=HCOL[hero]),dict(pos=[hx,hy],f=41,dir=[-.3,-.9],h=1.7,n=30),dict(pos=[hx,hy],f=168,dir=[0,-.2],h=1.2,n=14)],
      'flash':[dict(pos=[hx+.3,hy-.4],f=41,z=.8,power=1300,color=(.7,.8,1),len=14)],
      'keykeys':fl,
      'camera':[[1,-9,26,13.5,[g[0]+.4,g[1]+.4,.9]],[38,-9,26,13,[g[0]+.4,g[1]+.4,.9]],[42,-8.6,25.4,12.8,[g[0]+.45,g[1]+.37,.82]],[46,-8,26.4,13,[g[0]+.4,g[1]+.4,.92]],[84,-4,18,11.5,[g[0]+.4,g[1]+.1,1.3]],[130,-2,14,14,[g[0]+.4,g[1]+.1,2.2]],[166,0,13,13.5,[g[0]+.4,g[1]+.1,2.1]],[205,2,12,14.5,[g[0]+.4,g[1]+.1,2.5]],[262,6,19,16,[g[0]+.6,g[1]+.4,2.0]],[330,10,34,16.5,[g[0]+.4,g[1]+.4,.6]]]}
def cfg2(hero='wanderer'):
    from hexmap import white
    C,R=16,11; hx,hy=8.5,7.5; g=(hx-C/2,R/2-hy); top=1.45
    A=[[1,[-.2,.2,9]],[40,[-.1,.1,3.2],[0,3,0]],[78,[0,0,.25],[0,-2,0]],[88,[0,0,0],[0,0,0]],[330,[0,0,0]]]
    hp=[[a[0],[a[1][0],a[1][1],a[1][2]+top-.1],a[2] if len(a)>2 else [0,0,0]] for a in A[:-1]]+[[98,[0,0,top-.1],[0,0,0]]]
    ho=[[1,[0,0,top-.1]],[98,[0,0,top-.1],[0,0,0]],[112,[0,0,top+.15],[0,2,0]],[165,[.3,.2,9],[0,-3,0]]]
    w=dict(disc=False,thick=.12,emit=.45); k=dict(disc=False,thick=.2,emit=.3)
    cast=[f(hero+'-hollow',hx,hy,1.7,anim=A),f('hand-pinch',hx,hy-.12,6,anim=hp,vis=[[1,True],[98,False]],**w),f('hand-open',hx,hy-.12,6,anim=ho,vis=[[1,False],[98,True]],**w)]
    still=['smith-strike','venom','curse','reader','ashwidow','warden','tusk','thimble','bishop','stag','choir','bear','venom-back','reader-back','bellback','rook','coatfive','moth']
    spots=[(6.5,8.5),(10.6,8.4),(5.0,7.0),(12.0,6.9),(3.4,8.3),(13.6,8.3),(7.0,5.6),(10.4,5.7),(3.2,5.7),(13.4,5.3),(5.2,4.6),(8.7,4.3),(11.8,3.8),(6.6,3.0),(3.4,3.3),(9.9,2.6),(4.9,1.9),(12.9,2.3)]
    H=dict(bishop=2.6,stag=2.2,rook=2.7,bear=2.0,bellback=2.0,tusk=1.9)
    for n,(x,y) in zip(still,spots): cast.append(f(white(n),x,y,H.get(n,1.7),turn=random.Random(n).uniform(-10,10)))
    for n,x,y,h,s in (('veil',2.0,.4,5.6,.0),('apology',12.6,-.6,6.4,.0),('weight',7.2,-1.6,6.6,.0)): cast.append(f(n,x,y,h,anim=[[1,[0,0,0]],[170,[0,0,0],[0,0,0]],[260,[0,.12,0],[7,0,0]],[330,[0,.14,0],[8,0,0]]],**k))
    return {**W,**HC,'floor':P+'t7d-hollow.png','broken':.5,'cols':C,'rows':R,'res':[1280,720],'engine':'EEVEE','samples':32,'video':True,'glow':1.1,'figures':cast,'key':3000,'exposure':.8,'fill':90,
      'flakes':[dict(pos=[hx,hy],f=88,dir=[0,-.3],h=.7,n=16)],
      'camera':[[1,3,13,8.5,[g[0],g[1],1.3]],[88,1,14,8.5,[g[0],g[1],1.0]],[112,0,15,9,[g[0],g[1],1.1]],[170,-2,17,13.5,[.2,-.8,1.3]],[262,-5,13.5,24,[.2,.8,2.75]],[330,-7,13,26.5,[.2,1.0,2.95]]]}
def cfg3(hero='wanderer',mon='coffin',mh=3.2,k='road',others=(),props=()):
    """put back: the hand sets a bare piece on its tile and the colour climbs back up it"""
    hx,hy=4.5,4.5; m=(6.8,2.4); C,R=10,7; g=(hx-C/2,R/2-hy); top=1.45
    dn=[[1,[-.3,.4,9.5]],[30,[-.2,.3,7.2],[0,3,0]],[78,[0,.1,2.2],[0,-3,0]],[108,[0,0,.12],[0,2,0]],[116,[0,0,0],[0,0,0]]]
    A=dn+[[196,[0,0,0],[0,0,0]],[206,[0,-.05,.0],[8,0,0]],[222,[0,0,.35],[-12,0,0]],[230,[0,0,0],[0,0,0]],[300,[0,0,0]]]
    hp=[[a[0],[a[1][0],a[1][1]-.1,a[1][2]+top-.1],a[2] if len(a)>2 else [0,0,0]] for a in dn]+[[128,[0,-.1,top-.1],[0,0,0]]]; ho=[[1,[0,-.1,top-.1]],[128,[0,-.1,top-.1],[0,0,0]],[144,[0,0,top+.2],[0,2,0]],[186,[.3,.2,5],[0,-3,0]],[210,[.3,.2,11],[0,0,0]]]
    w=dict(disc=False,thick=.12,emit=.5)
    cast=[f(hero+'-back',hx,hy,1.8,anim=A,bare=f'fig/{hero}-back_bare.png',peel=[[1,1.0],[136,1.0],[204,.0]],vis=[[1,True],[214,False],[236,True]]),f(hero+'-strike',hx,hy,1.8,anim=A,vis=[[1,False],[214,True],[236,False]]),
      f('hand-pinch',hx,hy-.12,6.2,anim=hp,vis=[[1,True],[128,False]],**w),f('hand-open',hx,hy-.12,6.2,anim=ho,vis=[[1,False],[128,True],[210,False]],**w),
      f(mon,*m,mh,anim=[[1,[0,0,0]],[112,[0,0,0],[0,0,0]],[118,[.1,-.3,.1],[8,0,0]],[214,[.1,-.3,0],[4,0,0]],[232,[.15,-.7,0],[10,0,0]],[300,[.15,-.7,0],[10,0,0]]]),
      *[f(*o[:4],**(o[4] if len(o)>4 else {})) for o in others],*[prop(*q) for q in props]]
    return {**W,**base(k,**HB),'bd_h':14,'bd_w':31,'cols':C,'rows':R,'res':[1280,720],'engine':'EEVEE','samples':32,'video':True,'glow':1.1,'floor_rough':.8,'figures':cast,
      'flakes':[dict(pos=[hx,hy],f=114,dir=[0,-.5],h=.4,n=18)],
      'flash':[dict(pos=[hx+.3,hy-.4],f=114,z=.5,power=700,color=(.8,.85,1),len=14),dict(pos=[hx,hy-.6],f=168,z=.8,power=900,color=(1,.35,.25),len=40)],
      'camera':[[1,2,12,15,[g[0]+.3,g[1]+.2,2.6]],[60,2,13,14,[g[0]+.3,g[1]+.1,2.2]],[108,-2,17,10,[g[0]+.2,g[1]+.1,1.1]],[116,-2,16.6,9.9,[g[0]+.2,g[1]+.1,1.04]],[136,-4,16,8.2,[g[0]+.1,g[1]+.1,1.0]],[204,-14,14,6.6,[g[0],g[1]+.1,1.0]],[212,-14,14,6.6,[g[0],g[1]+.1,1.0]],[240,-10,24,13.5,[g[0]+.5,g[1]+.5,.9]],[300,-8,28,16,[g[0]+.5,g[1]+.6,.8]]]}
if __name__=='__main__':
    a=sys.argv[1]; hero=sys.argv[2] if len(sys.argv)>2 else 'wanderer' if ex('wanderer-hollow') else 'reader'
    c=cfg(others=[('smith-back',2.5,5.5,1.8),('ashwidow-back',7.5,5.5,1.75),('choir',8.9,2.9,1.9)],props=[('pillar',1.0,1.4,2.4),('pillar',9.2,1.2,2.4)])
    if a[0]=='B': a=a[1:]; c=cfg2(hero); pre='tb'
    elif a[0]=='P': a=a[1:]; pre='tp'; c=cfg3(hero,others=[('smith-back',2.5,5.5,1.8),('reader-back',7.5,5.5,1.8)],props=[('milestone',9.0,1.4,1.4),('stump',1.0,1.4,1.4),('gallows',2.3,1.2,2.0)])
    else: pre='tk'
    if a.startswith('still'): fr=int(a[5:]); render(f'{pre}_{fr}',**{**c,'video':False,'frame_no':fr})
    else:
        k=int(a); cuts=[1+(300 if pre=='tp' else 330)*i//k for i in range(k+1)]; list(T(k).map(lambda i: render(f'{pre}v_{i}',**{**c,'range':[cuts[i],cuts[i+1]-1]}),range(k)))
