"""trailer.py out.mp4 : cuts + captions + matched sound"""
import sys,os,subprocess,numpy as np,cv2; sys.path.insert(0,'tools')
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
from sound import *; import score
W,H=1280,720; FT='/System/Library/Fonts/Supplemental/Baskerville.ttc'
V=lambda n: f'out/video/{n}.mp4'; X=lambda n: f'shots/{n}.mp4'
best=lambda n: V(n+'-2') if os.path.exists(V(n+'-2')) else V(n)
# (source, first s, last s, fade in, fade out, caption, sound events of that clip)
T=turn()
BT=score.BATTLE()
FACES=(2.9,7.9,12.9,17.9,22.9); OV=(10.2,12.6)
FF=lambda i,off=.35,d=1.15,txt=None: (V('face-to-face'),i*2.5+off,i*2.5+off+d,0,0,txt,[])
SEG=[
 (X('carver'),.2,4.6,.8,.1,'They carved us.',[]),
 (X('dicehand'),0,3.7,.1,.3,'They put us on the board.',[(1.2,'dice',dict(a=.6,dur=1.8))]),
 (V('explore-paints-the-map'),1.6,10.4,.3,.2,'The world is bare until you walk it.',score.EXPL),
 *[(V('face-to-face'),t,t+1.25,0,0,None,[(t,'boom',dict(a=.7,d=.7,f0=62,f1=30))]) for t in FACES],
 (V('your-whole-cast'),0,5.7,.15,0,'Your monsters, carved.',[(0,'boom',dict(a=.9,d=1.2,f0=58,f1=26)),(.2,'bow',dict(dur=5,f=65.4,a=.2))]),
 (V('your-battles-short'),0,8*26/24,0,0,None,[(i*26/24,'boom',dict(a=.6,d=.7,f0=62,f1=30)) for i in range(8)]),
 (V('battle-drowned-regent'),3.4,5.6,0,0,None,BT),
 (V('battle-cairnknuckle'),4.0,5.5,0,0,None,BT),
 (best('turn-bridge'),7.9,9.6,0,0,None,T),
 (V('battle-drowned-regent'),6.9,9.3,0,0,'Every wound takes your paint.',BT),
 (V('battle-drowned-regent'),10.2,12.6,0,0,None,BT),
 (V('battle-cairnknuckle'),13.1,15.4,0,0,None,BT),
 (best('turn-chapel'),10.0,12.6,0,0,None,T),
 (V('taken-off-the-board'),1.0,11.3,0,.6,None,score.TAKEN),
 (V('into-the-hollow-dark'),1.4,12.6,.8,.3,'You are not dead. You are only removed.',score.INTO),
 (V('battle-hollow-dark'),9.7,12.4,.1,0,'The giants have no colour left.',BT),
 (V('battle-hollow-dark'),13.0,15.6,0,0,'Give them yours.',BT),
 (V('battle-hollow-dark'),17.6,23.2,0,.4,'The Hand only lifts what is painted.',BT),
 (V('back-on-the-board'),3.4,11.4,.3,.5,None,score.BACK),
 (V('your-cast-loses-its-paint'),.7,5.7,.3,.4,'Everything loses its paint in the end.',score.LOSE),
 (V('the-repainter'),.3,11.5,.6,.2,'Someone has been going through what was lost.',score.REP),
 (V('black-tide-in-godot'),8.6,14.0,.2,0,'He paints it his own colour.',score.GTIDE),
 (V('battle-set-free'),3.0,5.4,0,0,None,BT),
 (V('battle-set-free'),12.4,16.4,0,0,'You do not kill them.',BT),
 (V('battle-set-free'),18.8,23.4,0,.5,'You give them back.',BT),
 (V('the-sum'),1.9,10.4,.4,.4,'Everything you ever lost is still down there.',score.SUM),
 (X('watcher'),.2,4.9,.5,.4,'And they are still playing.',[(.3,'boom',dict(a=1.1,d=1.5,f0=60,f1=24)),(.5,'bow',dict(dur=4.4,f=55,a=.22)),(2.6,'creak',dict(dur=1.8,a=.7,f=44))]),
 (V('above-and-below'),0,11,0,0,None,score.UNDER),
]
def tex(text,size,col=(236,228,210)):
    f=ImageFont.truetype(FT,size,index=0); d=ImageDraw.Draw(Image.new('L',(1,1))); b=d.textbbox((0,0),text,font=f); im=Image.new('L',(b[2]-b[0]+60,b[3]-b[1]+60)); ImageDraw.Draw(im).text((30-b[0],30-b[1]),text,font=f,fill=255); a=np.asarray(im).astype(np.float32)/255; return a
cap={}
def caption(fr_,text,k):
    if text not in cap:
        a=tex(text,40); sh=nd.gaussian_filter(np.pad(a,30),11)*2.4; cap[text]=(np.pad(a,30),np.clip(sh,0,1))
    a,sh=cap[text]; h,w=a.shape; x=(W-w)//2; y=H-52-h+44; y=min(y,H-h); R=fr_[y:y+h,x:x+w]; R*=(1-.75*sh*k)[...,None]; R+=(a*k)[...,None]*(np.array([205,224,234],np.float32)-R*0)-R*(a*k)[...,None]
def title(n=132):
    a=tex('DICE AND DESTINY',104); b=tex('concept reel',30); r=np.random.default_rng(8); h,w=a.shape; N=sum(nd.zoom(r.random((h//s+2,w//s+2)),s,order=1)[:h,:w]*g for s,g in ((40,1),(14,.8),(5,.5))); N=(N-N.min())/(N.max()-N.min()); cr=np.abs(nd.zoom(r.random((h//22+2,w//22+2)),22,order=3)[:h,:w]-.5)<.018
    for i in range(n):
        t=i/n; f=np.zeros((H,W,3),np.float32); k=min(1,i/14)*min(1,(n-i)/22); y,x=(H-h)//2-20,(W-w)//2; bare=np.clip((t*1.25-.12-N*.95)*16,0,1)[...,None]; col=np.array([44,30,142],np.float32)*(1-bare)+np.array([214,226,232],np.float32)*bare*(1-.75*cr[...,None]*bare); f[y:y+h,x:x+w]=col*a[...,None]*k
        hb,wb=b.shape; f[y+h:y+h+hb,(W-wb)//2:(W-wb)//2+wb]=np.array([150,158,165],np.float32)*b[...,None]*k*min(1,max(0,(i-34)/20)); yield f
def main(out):
    tmp='out/_tr.mp4'; ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-crf','18','-preset','slow','-pix_fmt','yuv420p',tmp],stdin=subprocess.PIPE)
    n0=0; EV=[]; put=lambda f: ff.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes())
    for src,a,b,fi,fo,txt,ev in SEG:
        if not os.path.exists(src): print('missing',src); continue
        c=cv2.VideoCapture(src); c.set(cv2.CAP_PROP_POS_FRAMES,int(a*24)); n=int((b-a)*24)
        for i in range(n):
            ok,f=c.read()
            if not ok: n=i; break
            f=(f if f.shape[1]==W else cv2.resize(f,(W,H))).astype(np.float32); k=min(1,(i+1)/(fi*24) if fi else 1,(n-i)/(fo*24) if fo else 1)
            if txt: caption(f,txt,min(1,max(0,(i-10)/14))*min(1,max(0,(n-i-6)/12)))
            put(f*k)
        t0=n0/24; EV+=[(t0+t-a,k_,kw) for t,k_,kw in ev if k_ not in('drone','wind') and a-.3<=t<b]
        if n0 and not fi: EV.append((t0,'knock',dict(f=70,d=.14,a=.5)))
        n0+=n
    t1=n0/24
    if not os.path.exists(V('above-and-below')):
        for f in title(): put(f); n0+=1
    ff.stdin.close(); ff.wait(); D=n0/24
    EV+=[(0,'drone',dict(dur=D,a=.13)),(0,'wind',dict(dur=D,a=.14))]
    r=np.random.default_rng(2); t=1.
    while t<D-6: EV.append((t,'bow',dict(dur=5.2,f=float(r.choice([73.4,87.3,98,110,116.5])),a=.07))); t+=3.7
    mux(tmp,EV,out,D)
if __name__=='__main__': main(sys.argv[1])
