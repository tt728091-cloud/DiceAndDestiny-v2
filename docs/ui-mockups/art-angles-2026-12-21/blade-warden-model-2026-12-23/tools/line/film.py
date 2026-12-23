"""film.py plan|shoot|sound|join : the film of one creature (run through go.sh). Needs gd/m/info.json and the creature's sfx.py"""
from k import *; import subprocess,importlib; from concurrent.futures import ThreadPoolExecutor as TP
R_=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); info=json.load(open('gd/m/info.json')); mv=np.load('work/moves.npz'); LEN={k[:-2]:(len(mv[k])-1)/30 for k in mv.files if k.endswith('_R')}; TX,TY=info['tx'],info['ty']; HI=float(np.load('work/body.npz')['v'][:,1].max()); far=getattr(cfg,'FAR',1.0); wd=getattr(cfg,'WALKDIST',12.0)*far; ad=getattr(cfg,'ATTACKCAM',dict(dist=9.6,yaw=4,x=TX,y=TY)); ab=getattr(cfg,'ATTACKSIDE',dict(dist=9.0,yaw=-58,x=TX,y=TY)); dd=getattr(cfg,'DEATHCAM',dict(dist=9.6,yaw=8,x=TX,y=TY*.8)); cl=getattr(cfg,'CLOSE',[(TX,HI*.8,.2,4.2,-35,5),(TX,HI*.5,.2,4.0,28,-4)])
def plan():
    S=[];t=0.; CAP=[]; at=[]
    def shot(d,move,col,cams,start=0.,cap=None,ev=None):
        nonlocal t; S.append([round(t,3),round(t+d,3),move,round(t+start,3),col,[[round(t+q[0]*d,3)]+list(q[1:]) for q in cams]]); 
        if cap: CAP.append((t+.4,min(t+d-.3,t+max(3.4,len(cap)*.075)),cap))
        at.append((move,round(t+start,3),t+d)); t+=d
    fr=[0,info.get('tilt',0),9,TX,TY,info.get('tz',0)]; sp=9.2*far
    shot(8.6,'rest',0.,[[0]+fr,[1]+fr]); CAP+= [(.5,3.2,'The drawing'),(3.6,8.2,'The 3D model, from the same spot')]
    shot(10.8,'idle',0.,[[0]+fr,[.22,50,5,sp,TX,TY,0],[.46,140,8,sp,TX,TY,0],[.72,250,6,sp,TX,TY,0],[1,360,2,sp,TX,TY,0]],cap='All the way round')
    w=max(LEN['walk']*2,6.0); shot(w,'walk',0.,[[0,getattr(cfg,'WALKYAW',(16,4))[0],6,wd,TX,TY,0],[1,getattr(cfg,'WALKYAW',(16,4))[1],6,wd*.96,TX,TY,0]],cap='Walk')
    if 'run' in LEN: shot(max(LEN['run']*4,3.2),'run',0.,[[0,30,6,wd,TX,TY,0],[1,18,6,wd*.96,TX,TY,0]],cap='Run')
    shot(LEN['hurt']+1.0,'hurt',0.,[[0,-16,4,ad['dist'],TX,TY,0],[1,-10,4,ad['dist']*.98,TX,TY,0]],.5,'Taking damage')
    shot(LEN['attack']+.8,'attack',0.,[[0,ad['yaw'],3,ad['dist'],ad['x'],ad['y'],0],[1,ad['yaw']-6,3,ad['dist']*.97,ad['x'],ad['y'],0]],.3,'Attack')
    w0=t; shot(4.6,'idle',0.,[[0]+fr,[1]+fr],cap='The same model with the colour switched on'); S[-1][4]=1.0
    for i,(x,y,z,di,a,b) in enumerate(cl): shot(3.4,'idle',1.,[[0,a,3,di,x,y,z],[1,b,2,di*.92,x,y,z]],cap='Close up' if i==0 else None)
    shot(LEN['attack']+.7,'attack',1.,[[0,ad['yaw']-2,3,ad['dist'],ad['x'],ad['y'],0],[1,ad['yaw']-6,3,ad['dist']*.96,ad['x'],ad['y'],0]],.3,getattr(cfg,'ATTACKSAY','Attack, in colour'))
    shot(LEN['attack']+.5,'attack',1.,[[0,ab['yaw'],7,ab['dist'],ab['x'],ab['y'],.2],[1,ab['yaw']-6,6,ab['dist']*.97,ab['x'],ab['y'],.2]],.2,'The attack from the side')
    if 'cast' in LEN: shot(LEN['cast']+.6,'cast',1.,[[0,ad['yaw']-14,4,ad['dist'],ad['x'],ad['y'],0],[1,ad['yaw']-20,4,ad['dist']*.97,ad['x'],ad['y'],0]],.3,'Casting')
    if 'guard' in LEN: shot(3.4,'guard',1.,[[0,14,4,ad['dist'],TX,TY,0],[1,2,4,ad['dist']*.94,TX,TY,0]],cap='On guard')
    shot(max(LEN['walk']*1.5,4.),'walk',1.,[[0,-32,7,wd*.92,TX,TY,.1],[1,-40,7,wd*.9,TX,TY,.1]],cap='Walk')
    shot(LEN['hurt']+.7,'hurt',1.,[[0,10,3,ad['dist'],TX,TY,0],[1,6,3,ad['dist']*.98,TX,TY,0]],.35,'Taking damage')
    shot(LEN['death']+1.6,'death',1.,[[0,dd['yaw'],5,dd['dist'],dd['x'],TY,0],[.35,dd['yaw']-3,7,dd['dist']*.98,dd['x'],(TY+dd['y'])/2,0],[.7,dd['yaw']-12,11,dd['dist']*.93,dd['x'],dd['y'],.05],[1,dd['yaw']-18,13,dd['dist']*.86,dd['x'],dd['y'],.1]],.5,'Death')
    w4=t; shot(6.4,'idle',1.,[[0]+fr,[1]+fr]); CAP+=[(w4+.3,w4+1.9,'Left: the drawing.   Right: the 3D model.'),(w4+2.2,w4+3.8,'Colour off'),(w4+4.1,w4+5.9,'Colour on')]
    if getattr(cfg,'KEEPIN',1): keepin(S)
    json.dump(dict(end=round(t,3),shots=S,wipe=[w0,w0+.8,w0+3.8,w0+4.6,w4]),open('gd/m/film.json','w')); json.dump(dict(cap=CAP,at=at,end=t,w0=w0,w4=w4),open('work/plan.json','w')); print('film %.1f s'%t); return t
def keepin(S,edge=.955,most=1.45,fov=13.664627):
    """no part of the creature may leave the picture in a move: step back as far as needed, look a little up or down before stepping back (close-ups are left alone)"""
    b=np.load('work/body.npz'); g=np.load('work/rig.npz',allow_pickle=True); I,W,h=g['I'],g['W'],g['head']; V=b['v']; q=slice(None,None,5); V,I,W=V[q],I[q],W[q]; k=1/np.tan(np.radians(fov/2)); asp=16/9
    def pose(m,t):
        R,P,Z=mv[m+'_R'],mv[m+'_P'],mv[m+'_S']; i=int(min(max(t,0)*30,len(R)-1)) if m not in('idle','walk','run','guard') else int(t*30)%len(R); o=np.zeros_like(V)
        for a in range(4): j=I[:,a]; o+=W[:,a,None]*(P[i][j]+np.einsum('nij,nj->ni',R[i][j],(V-h[j])*Z[i][j]))
        return o
    for s in S:
        t0,t1,m,st,col,cs=s
        if m not in('walk','run','attack','cast','guard','hurt','death') or cs[0][3]<6: continue
        ks=np.array([[c[0]]+c[1:] for c in cs],float); T=np.arange(0,t1-t0,.1); X=[pose(m,t0+q_-st)+(np.array(info['step' if m=='walk' else 'step_run'],float)*(t0+q_-(t0+t1)*.5) if m in('walk','run') and 'step' in info else 0) for q_ in T]
        def need(f,dy):
            out=[0,0]
            for q_,x in zip(T,X):
                c=[np.interp(t0+q_,ks[:,0],ks[:,j]) for j in range(1,7)]; y,p=np.radians(c[0]),np.radians(c[1]); l=np.array([c[3],c[4]+dy,c[5]]); d=np.array([np.sin(y)*np.cos(p),np.sin(p),np.cos(y)*np.cos(p)]); r=np.array([np.cos(y),0,-np.sin(y)]); u=np.cross(d,r); e=x-(l+d*c[2]*f); z=-(e@d); px=np.abs(e@r)/z*k/asp; py=(e@u)/z*k; out[0]=max(out[0],px.max(),py.max()); out[1]=max(out[1],-py.min())
            return out
        best=None
        for f in np.arange(1.,most+.01,.05):
            for dy in sorted(np.arange(-.3,.31,.06),key=abs):
                a,b_=need(f,dy)
                if a<edge and b_<.93: best=(f,dy); break
            if best: break
        f,dy=best or (most,0.)
        if f>1.001 or abs(dy)>.001:
            print('shot',m,'at %.1f s:'%t0,'step back x%.2f, look %.2f higher'%(f,dy),'' if best else 'STILL CUT OFF')
            for c in cs: c[3]=round(c[3]*f,3); c[5]=round(c[5]+dy,3)
def shoot(n=6,fps=60):
    end=json.load(open('gd/m/film.json'))['end']; os.makedirs('gd/film',exist_ok=True); [os.remove('gd/film/'+q) for q in os.listdir('gd/film') if q.endswith('.jpg')]; e=dict(os.environ,T='film'); c=np.linspace(0,end,n+1)
    with TP(n) as p: r=list(p.map(lambda i:subprocess.run(['gd/g.sh',f'from={c[i]:.4f}',f'to={c[i+1]:.4f}',f'fps={fps}'],env=e,capture_output=True,text=True).stdout.strip(),range(n)))
    print(r); print('pictures',len(os.listdir('gd/film')),'wanted',int(round(end*fps))); tick('shot')
def sound():
    sys.path.insert(0,R_+'/line'); from sfxk import mix; P=json.load(open('work/plan.json')); X=importlib.import_module('sfx'); end=P['end']; w0,w4=P['w0'],P['w4']
    E=[(0,'drone',dict(dur=w0+1,a=.15,root=34.6)),(w0-.5,'drone',dict(dur=end-w0+.5,a=.16,root=30.9)),(0,'wind',dict(dur=end,a=.10)),(.3,'bell',dict(f=73.4,a=.26,d=4)),(8.8,'bow',dict(dur=6,f=87.3,a=.08)),(14.6,'bow',dict(dur=5,f=116.5,a=.06))]+[(q,'scratch',dict(dur=.5,a=.15,pan=p)) for q,p in((.6,-.4),(1.2,.3),(1.9,-.2),(2.6,.4))]+[(3.4+.3*k,'scratch',dict(dur=.32,a=.16,pan=-.6+.1*k)) for k in range(12)]+[(7.0,'bell',dict(f=147,a=.16,d=2.5))]
    for m,t0,t1 in P['at']:
        if m in('walk','run'):
            t=t0
            while t<t1-.2: E+=[e for e in getattr(X,m)(t) if e[0]<t1-.15]; t+=LEN[m]
        elif m in('attack','cast','guard','hurt','death'): E+=getattr(X,m)(t0)
    E+=[(w0+.7,'bell',dict(f=98,a=.22,d=3))]+[(w0+.8+.3*k,'scratch',dict(dur=.32,a=.15,pan=-.6+.12*k)) for k in range(10)]+[(w0+4.6,'bow',dict(dur=6,f=77.8,a=.09)),(w4,'bell',dict(f=110,a=.24,d=4)),(w4+2.1,'scratch',dict(dur=.4,a=.14)),(w4+3.9,'scratch',dict(dur=.4,a=.14)),(w4+4.1,'bell',dict(f=147,a=.14,d=2)),(w4+.2,'bow',dict(dur=5.8,f=87.3,a=.08))]
    os.makedirs('out',exist_ok=True); mix(end,E,'out/film.wav'); tick('sound')
def join():
    P=json.load(open('work/plan.json')); end=P['end']; FONT='/System/Library/Fonts/Supplemental/Georgia.ttf'; q=lambda s:s.replace(':','\\:').replace("'",'\u2019'); T_=lambda a,b_,s:f"drawtext=fontfile={FONT}:text='{q(s)}':fontsize=36:fontcolor=0xf4f0e4:borderw=6:bordercolor=0x0a0a0c:x=(w-tw)/2:y=h-62:alpha='min(1,min((t-{a:.2f})/.3,({b_:.2f}-t)/.3))':enable='between(t,{a:.2f},{b_:.2f})'"
    vf="setsar=1,format=yuv420p,"+",".join(T_(*c) for c in P['cap'])+f",fade=t=in:d=0.5,fade=t=out:st={end-.8}:d=0.8"; out='out/film.mp4'; subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','60','-t',str(end),'-i','gd/film/f_%05d.jpg','-i','out/film.wav','-vf',vf,'-c:v','libx264','-crf','22','-preset','medium','-tune','animation','-pix_fmt','yuv420p','-c:a','aac','-b:a','176k','-shortest','-movflags','+faststart',out],check=True); print(out,os.path.getsize(out)//1000000,'MB'); tick('film')
for a in sys.argv[1:]: globals()[a]()
