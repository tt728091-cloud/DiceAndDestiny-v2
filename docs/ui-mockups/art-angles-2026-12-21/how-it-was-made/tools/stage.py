"""Build a stage in Blender then queue the paint-over. A[id]=dict(...)"""
import sys,os; sys.path.insert(0,'tools')
from bl_set import P,W,f,prop,render
from q import add,S
MD5=dict(palette='a crab whose shell is a wooden painter\'s palette covered in wet paint, on thin legs',king='a seated king figure, one half finely painted and the other half a raw white uncarved block',gilder='a black wooden lion with torn peeling gold leaf',licker='a gaunt white hound-like beast with a long crimson-stained tongue',brushwolves='two black wolves with manes of crimson paint brush bristles',dryrot='a slumped wooden soldier with a big frilled fungus for a head and white threads hanging',varnish='a hulking shape made of dripping dark amber varnish',worm='a giant pale segmented woodworm full of round holes',counterfeit='a hooded crimson warrior with a completely empty black hood, spear and round shield',restorer='a spidery creature glued together from broken painted pieces')
from concurrent.futures import ThreadPoolExecutor as T
CAM={'tac':(-10,34,17.5),'low':(8,20,15),'high':(-6,52,19),'iso':(45,35.3,30),'left':(-18,30,17),'right':(16,30,17)}
STY="Finish this 3D board game scene into a breathtaking cinematic photograph of a handmade dark fantasy tabletop diorama. Keep every figure, its shape, its pose, its size and its position, keep the camera angle, the board outline, every square tile and the glowing blue and red square outlines exactly as they are. Add richer carved detail and natural contact shadows under each figure, dust and faint mist in the light. "
PAL=" Palette of soot black, oily umber, dried crimson and tarnished verdigris bronze, warm side light on the figures, cool rim light behind them, deep but readable shadows."
STH="Finish this 3D board game scene into a haunting dark illustration in soft heavy charcoal and fine pencil hatching on textured black paper. Almost everything is swallowed by deep black shadow: the floor is dark charcoal grey stone that fades into pure black towards its broken edges, and only one dim pale pool of light falls on the monster and the heroes. Keep every figure, its shape, its pose, its size and its position, keep the camera angle, the outline of the floating broken stone shelf, every square tile and the thin blue and red square outlines exactly as they are. The monster is chalk white and old bone. Only the small heroes keep their dark crimson and bronze colours, everything else is black, charcoal and bone. Heavy contact shadows. "
hb=lambda n: n+'-back' if os.path.exists(f'fig/{n}-back.png') else n
def around(x,y,r,occ,C,R): return [[a,b] for a in range(C) for b in range(R) if 0<abs(a-int(x))+abs(b-int(y))<=r and (a,b) not in occ]
def cfg(d):
    C,R=d.get('grid',(10,7)); m=d['mon']; ms=m if isinstance(m,list) else [m]; hs=d.get('heroes',[('wanderer',2.5,4.5)]); pr=d.get('props',[]); hol=d.get('hollow'); fg=[]
    occ=set()
    for a in ms:
        n,x,y,h=a[:4]; k=dict(a[4]) if len(a)>4 else {}
        if hol and 'disc' not in k: k={**dict(disc=False,thick=.2,emit=.35),**k}
        fg.append(f(n,x,y,h,**k)); occ|={(int(x)+i,int(y)+j) for i in ((-1,0,1) if h>2.6 else (0,)) for j in ((-1,0) if h>2.6 else (0,))}
    for a in hs: fg.append(f(hb(a[0]) if d.get('back',True) else a[0],a[1],a[2],a[3] if len(a)>3 else 1.75)); occ.add((int(a[1]),int(a[2])))
    for a in pr: fg.append(prop(*a[:4],**(a[4] if len(a)>4 else {}))); occ.add((int(a[1]),int(a[2])))
    for a in d.get('giants',[]): fg.append(f(a[0],a[1],a[2],a[3],disc=False,thick=.1,emit=a[5] if len(a)>5 else .16,sink=a[4] if len(a)>4 else 1.5))
    x,y=hs[0][1:3]; blue=d.get('blue'); blue=around(x,y,d.get('move',2),occ,C,R) if blue is None else blue
    mx,my=int(ms[0][1]),int(ms[0][2]); red=d.get('red'); red=[[a,b] for a in range(mx-1,mx+2) for b in range(my+1,my+1+d.get('reach',2)) if 0<=a<C and 0<=b<R and (a,b) not in occ] if red is None else red; blue=[b for b in blue if b not in red and tuple(b) not in occ]
    yaw,pit,dist=CAM[d.get('cam','tac')]; ht={(q[0],q[1]):q[2] for q in d.get('heights',[])}; mh=max(a[3]+ht.get((int(a[1]),int(a[2])),0)*1.3 for a in ms); up=max(0,mh-2.7)*(1.35 if d.get('cam') in('low','right','left') else 1); lk=d.get('look',(0,-.1,.7+up*.45)); dist=dist+max(0,C-10)*1.1+up*1.8+d.get('far',0)
    c=dict(W,cols=C,rows=R,figures=fg,blue=blue,red=red,floor=P+d.get('floor','t1b-slate')+'.png',camera=[[1,d.get('yaw',yaw),d.get('pitch',pit),dist,list(lk)]],res=[1536,864],samples=40,key=3000,fill=230,floor_rough=.7)
    if d.get('floor2'): c['floor2']=P+d['floor2']+'.png'
    if d.get('bd'): c.update(backdrop=P+d['bd']+'.png',bd_emit=.55)
    if d.get('heights'): c['heights']=d['heights']
    if d.get('cam')=='iso': c.update(ortho=d.get('ortho',13),key=4600,billboard=True,backdrop=None,lens=60,dof=False)
    if hol: c.update(rim=None,frame=False,table=False,broken=.5,tile_h=.55,ambient=(.0015,.0015,.002),floor=P+'t7c-hollow.png',floor_rough=.9,key_col=(1,.93,.82),rimlight=160,rim_col=(.6,.65,.75),fill=110,exposure=.8)
    c.update(d.get('cfg',{})); return c
MD=dict(stairs='a rearing centipede made of a broken wooden staircase',bishop='a giant black chess bishop with a toothed slit in its head',belltree='a walking bare tree hung with bronze bells and red ribbons',choir='a tall hunched vulture with a feathered bird head and long beak, a crimson ruff and organ pipes in its chest',cairn='a hulking horned brute in a cloak with a crude club',warden='an armoured figure bristling with blades',croupier='a many-armed croupier creature',tusk='a tusked armoured beast',bellback='a hunched beast with bells growing on its back',toad='a bloated armoured toad',pipjaw='a squat round dice-toothed goblin beast',hourglass='a tall insect with a cracked hourglass of red sand for a body',moth='a huge upright moth wrapped in its own patterned wings',well='a stone well walking on black crab legs with teeth around its rim',stag='a gaunt stag with a split head and hanging bowls',ram='a huge black ram with spiral horns',bailiff='a massive walking chest of drawers with chained arms',reef='a giant crab with a mossy cracked shell and a round toothed mouth',thimble='a pincushion spider full of needles with a thimble head',coffin='a walking open coffin with many small arms',apology='a colossal gaunt long-haired giant bent double',ladder='a kneeling long-haired giant whose spine rises into a tall ladder',veil='a towering veiled shape with pale hands along its hem',weight='a huge knot of white hair and antlers with long arms',chapelb='a small bone chapel walking on thin insect legs with a curled steeple',harp='a giant ruined bird with a harp-like ribcage',ashwing='a pale moth-winged long-haired figure')
MD.update(cairn='a hulking brute with a bleached horned beast skull for a head, black fur and crimson cloth',warden='a tall armoured warden with branching antlers and a long sword',croupier='a tall thin figure in a black coat with a smooth blank pale oval head and many arms',tusk='a giant armoured boar with verdigris tusks and a spine of green crystal plates',bellback='a hunched long-armed beast carrying a huge cracked crimson bell as its shell, with no head visible',toad='a bloated toad with a small bronze crown and a wide mouth of teeth',pipjaw='a hunched armoured hound-like beast made of dice and plates')
MD.update(MD5)
def job(i,d,seed,out='g'):
    st=(STH if d.get('hollow') else STY)
    ms=d['mon'] if isinstance(d['mon'],list) else [d['mon']]; ds=' and '.join(dict.fromkeys(MD[a[0]] for a in ms if a[0] in MD)); ex=(f'The monster is {ds}; keep its body and head exactly as shown. ' if ds else '')+d.get('extra',''); env=d.get('env','')
    return dict(id=i,w=1536,h=864,seed=seed,refs=[str(S/f'bl/st_{i}.png')],prompt=st+ex+(' ' if ex else '')+(f"Build a full three-dimensional environment around and behind the board: {env}." if env else '')+('' if d.get('hollow') else PAL))
def run(A,prio,name,out='cand/stage',seed=5000,only=None,par=3):
    A={k:v for k,v in A.items() if not only or k in only}; list(T(par).map(lambda i: render('st_'+i,**cfg(A[i])),A)); add(prio,'klein',name,out,[job(i,d,seed+n) for n,(i,d) in enumerate(A.items())])
