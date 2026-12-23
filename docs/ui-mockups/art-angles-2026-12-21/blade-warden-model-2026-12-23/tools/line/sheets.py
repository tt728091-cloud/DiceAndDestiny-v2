"""sheets.py shoot|make <out folder> : the hand-over pictures of one creature"""
from k import *; import subprocess; from PIL import ImageDraw,ImageFont; from concurrent.futures import ThreadPoolExecutor as TP
info=json.load(open('gd/m/info.json')); mv=np.load('work/moves.npz'); LEN={k[:-2]:(len(mv[k])-1)/30 for k in mv.files if k.endswith('_R')}; TX,TY=info['tx'],info['ty']; HI=float(np.load('work/body.npz')['v'][:,1].max()); far=getattr(cfg,'FAR',1.0); ad=dict(dist=9.6,yaw=4,x=TX,y=TY); ad.update(getattr(cfg,'ATTACKCAM',{})); ad.update(getattr(cfg,'SHEETCAM',{})); ab=dict(dist=9.0,yaw=-58,x=TX,y=TY); ab.update(getattr(cfg,'ATTACKSIDE',{})); ab.update(getattr(cfg,'SHEETSIDE',{})); dd=dict(dist=9.6,yaw=8,x=TX,y=TY*.8); dd.update(getattr(cfg,'DEATHCAM',{})); cl=getattr(cfg,'CLOSE',[(TX,HI*.8,.2,4.2,-35,5),(TX,HI*.5,.2,4.0,28,-4)])
at=lambda m,l:','.join('%.3f'%(LEN[m]*q) for q in l); W=getattr(cfg,'WALKAT',(.0,.2,.4,.6,.8)); AT=getattr(cfg,'ATTACKAT',(.10,.26,.36,.48,.66)); HT=getattr(cfg,'HURTAT',(.04,.12,.25,.45,.7)); DT=getattr(cfg,'DEATHAT',(.12,.28,.42,.6,1.)); A6=getattr(cfg,'ATTACK6',(.10,.24,.33,.42,.52,.70))
cam=lambda y,p,d,a,b,z=0: f'{y},{p},{d},{a},{b},{z}'
def back(m,ts,c,edge=getattr(cfg,'EDGE',.95),most=1.5):
    """step back until every shown moment fits into its square"""
    y,p,d,X,Y,Z=[float(q) for q in c.split(',')]; b=np.load('work/body.npz'); g=np.load('work/rig.npz',allow_pickle=True); I,Wt,h,V=g['I'][::5],g['W'][::5],g['head'],b['v'][::5]; k=1/np.tan(np.radians(13.664627/2)); need=d; Rc=Cam(y,p).R; R,P,S=mv[m+'_R'],mv[m+'_P'],mv[m+'_S']
    for t in ts:
        i=min(int(t*30),len(R)-1); o=np.zeros_like(V)
        for a in range(4): j=I[:,a]; o+=Wt[:,a,None]*(P[i][j]+np.einsum('nij,nj->ni',R[i][j],(V-h[j])*S[i][j]))
        q=(o-[X,Y,Z])@Rc.T; need=max(need,float(np.quantile(np.abs(q[:,:2]).max(1)*k/edge+q[:,2],getattr(cfg,'EDGEQ',.9995))))
    return f'{y},{p},{min(need,d*most):.3f},{X},{Y},{Z}'
def shoot():
    J=[('mw','walk',W,cam(getattr(cfg,'WALKYAW',(16,4))[0],6,getattr(cfg,'WALKDIST',12.)*far*.86,TX,TY)),('ma','attack',AT,cam(ad['yaw'],3,ad['dist'],ad['x'],ad['y'])),('mh','hurt',HT,cam(-14,4,ad['dist'],TX,TY)),('md','death',DT,cam(dd['yaw'],8,dd['dist'],dd['x'],(TY+dd['y'])/2))]
    if 'run' in LEN: J+=[('mr','run',(.0,.2,.4,.6,.8),J[0][3]),('mc','cast',(.18,.33,.41,.55,.8),J[1][3]),('mg','guard',(.0,.25,.5,.75,.95),J[2][3])]
    L=[[f'shot={n}{c}',f'anim={m}','at='+at(m,l),'cam='+v,'size=600x600',f'col={c}'] for n,m,l,v in J for c in (0,1)]
    L+=[['shot=a6','anim=attack','at='+at('attack',A6),'cam='+cam(ad['yaw'],3,ad['dist']*.95,ad['x'],ad['y']),'size=1000x1000','cols=3','col=1'],['shot=a6s','anim=attack','at='+at('attack',A6),'cam='+cam(ab['yaw'],7,ab['dist'],ab['x'],ab['y'],ab.get('z',.2)),'size=667x667','cols=6','col=1']]
    L=[[('cam='+back(l[1][5:],[float(q) for q in l[2][3:].split(',')],q_[4:]) if q_.startswith('cam=') else q_) for q_ in l] for l in L]
    c3=[(x,y,z,di,a) for x,y,z,di,a,b in cl]; c3=(c3+[(x,y,z,di,a+75) for x,y,z,di,a in c3])[:3]; L+=[[f'shot=cu{c}','cam='+';'.join(f'{a},4,{di*.93},{x},{y},{z}' for x,y,z,di,a in c3),'size=1000x1000','cols=3',f'col={c}'] for c in (0,1)]
    with TP(4) as p: [print(r) for r in p.map(lambda a:subprocess.run(['gd/g.sh']+a,capture_output=True,text=True).stdout.strip(),L) if r]
    tick('shot')
F=lambda s:ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia.ttf',s); BG=(7,7,8); IN=(232,226,208)
def make(O):
    op=lambda n:Image.open(f'gd/shot/{n}.png').convert('RGB'); lab=lambda im,x,y,s,z=40: ImageDraw.Draw(im).text((x,y),s,font=F(z),fill=IN,anchor='mm'); os.makedirs(O,exist_ok=True)
    Z=1500; sq=lambda i:(lambda s,o:(o.paste(i,((s-i.width)//2,(s-i.height)//2)),o)[1])(max(i.size),Image.new('RGB',(max(i.size),)*2,BG)); src=getattr(cfg,'COL',None); src=src if isinstance(src,str) else getattr(cfg,'COLPIC',None)
    P=[(Image.open('art/drawing.png').convert('RGB'),'The drawing'),(op('front'),'The 3D model, colour off')]+([(None,getattr(cfg,'COLNAME','Your colour picture'))] if src else [])+[(op('c1'),'The 3D model, colour on')]
    if src:
        i=Image.open(src); i=i.convert('RGBA'); b=Image.new('RGBA',i.size,BG+(255,)); b.alpha_composite(i); P[2]=(sq(b.convert('RGB')),P[2][1])
    n=len(P); cols=2 if n==4 else n; rows=-(-n//cols); im=Image.new('RGB',(Z*cols,(Z+70)*rows),BG)
    for i,(p,t) in enumerate(P): x,y=i%cols*Z,i//cols*(Z+70); im.paste(p.resize((Z,Z),Image.LANCZOS),(x,y)); lab(im,x+Z//2,y+Z+30,t)
    im.save(O+'/01-side-by-side.png')
    a,b=op('r0'),op('r1'); z=.75; a,b=[q.resize((int(q.width*z),int(q.height*z)),Image.LANCZOS) for q in (a,b)]; im=Image.new('RGB',(a.width,a.height*2+140),BG); lab(im,a.width//2,34,'All the way round, colour off'); im.paste(a,(0,70)); lab(im,a.width//2,a.height+104,'All the way round, colour on'); im.paste(b,(0,a.height+140)); im.save(O+'/02-all-the-way-round.png')
    a,b=op('cu0'),op('cu1'); im=Image.new('RGB',(a.width,a.height*2),BG); im.paste(a,(0,0)); im.paste(b,(0,a.height)); im.save(O+'/03-close-up.png')
    w=600; R=[('mw','Walk'),('ma','Attack'),('mh','Taking damage'),('md','Death')]
    if 'run' in LEN: R[1:1]=[('mr','Run')]; R[3:3]=[('mc','Casting'),('mg','On guard')]
    im=Image.new('RGB',(w*5,(w+70)*len(R)),BG)
    for k,(q,t) in enumerate(R): lab(im,w*5//2,k*(w+70)+36,t); im.paste(op(q+'0').resize((w*5,w),Image.LANCZOS),(0,k*(w+70)+70))
    im.save(O+'/04-moves.png'); a,b=op('a6'),op('a6s'); b=b.resize((a.width,round(b.height*a.width/b.width)),Image.LANCZOS); im=Image.new('RGB',(a.width,a.height+b.height+140),BG); lab(im,a.width//2,34,getattr(cfg,'ATTACKSAY','The attack, in colour')); im.paste(a,(0,70)); lab(im,a.width//2,a.height+104,'The same six moments from the side'); im.paste(b,(0,a.height+140)); im.save(O+'/05-attack.png'); tick('sheets')
if sys.argv[1]=='shoot': shoot()
else: make(sys.argv[2])
