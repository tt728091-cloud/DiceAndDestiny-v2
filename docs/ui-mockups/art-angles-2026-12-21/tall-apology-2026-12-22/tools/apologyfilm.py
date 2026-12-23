"""apologyfilm.py out.mp4 : joins the pictures of the Tall Apology film, adds words and made-up sound"""
import sys,subprocess,re; sys.path.insert(0,'tools')
import sound; from sound import *
src=open('tools/regentfilm.py').read(); exec(src[src.index('def splash('):src.index('_m=sound.mix')]); s2=open('tools/sound.py').read(); exec(s2[s2.index('def mix('):s2.index('def mux(')].replace("swoosh=swoosh)","swoosh=swoosh,splash=splash,growl=growl,chime=chime,scratch=scratch)")); sound.mix=mix
def scratch(r,dur=.4,a=.2,f=3200):
    n=int(SR*dur); t=np.arange(n)/SR; k=np.arange(0,dur+.05,.022); m=np.abs(np.interp(t,k,r.random(len(k))))**1.6; return a*bp(r.standard_normal(n),f*.5,f*1.7,1)*m*np.sin(np.pi*np.minimum(1,t/dur))**.4
out=sys.argv[1]; END=48; FONT='/System/Library/Fonts/Supplemental/Georgia.ttf'
cap=[(.5,3.3,'The drawing'),(3.6,8.2,'The 3D model, from the same spot'),(9.0,14.0,'All the way round'),(21.8,25.8,'It can move'),(35.0,37.0,'Close up'),(42.5,47.2,'Left\\: the drawing.   Right\\: the 3D model.')]
T=lambda a,b,s: f"drawtext=fontfile={FONT}:text='{s}':fontsize=36:fontcolor=0xf4f0e4:borderw=6:bordercolor=0x0a0a0c:x=(w-tw)/2:y=h-62:alpha='min(1,min((t-{a})/.35,({b}-t)/.35))':enable='between(t,{a},{b})'"
vf="setsar=1,format=yuv420p,"+",".join(T(*c) for c in cap)+f",fade=t=in:d=0.5,fade=t=out:st={END-.8}:d=0.8"
E=[(0,'drone',dict(dur=24,a=.17,root=30.9)),(22,'drone',dict(dur=26,a=.18,root=32.7)),(0,'wind',dict(dur=48,a=.09)),(.3,'bell',dict(f=73.4,a=.28,d=4)),(9,'bow',dict(dur=6,f=82.4,a=.08)),(15,'bow',dict(dur=6,f=110,a=.06))]
E+=[(t,'scratch',dict(dur=.5,a=.15,pan=p)) for t,p in((.6,-.4),(1.2,.3),(1.9,-.2),(2.6,.4))]+[(3.4+.3*k,'scratch',dict(dur=.32,a=.17,pan=-.6+.1*k)) for k in range(12)]+[(7.0,'bell',dict(f=147,a=.16,d=2.5)),(8.3,'creak',dict(dur=1.2,a=.3,f=58)),(21.4,'bell',dict(f=98,a=.2,d=3))]
E+=[(21.8,'creak',dict(dur=1.7,a=.6,f=56)),(23.0,'bow',dict(dur=2.4,f=69.3,a=.12)),(24.4,'creak',dict(dur=1.2,a=.4,f=84)),(26.8,'creak',dict(dur=1.9,a=.6,f=48)),(27.4,'growl',dict(dur=2.4,a=.35,f=41)),(29.8,'creak',dict(dur=1.4,a=.4,f=62)),(32.05,'knock',dict(f=140,d=.08,a=.9)),(32.1,'growl',dict(dur=.8,a=.45,f=52,up=-.3)),(32.2,'swoosh',dict(dur=.3,a=.35)),(33.2,'creak',dict(dur=.9,a=.4,f=70))]
E+=[(t,'bell',dict(f=f,a=.12,d=1.6)) for t,f in((34.6,147),(37.1,196),(39.6,165))]+[(t,'scratch',dict(dur=.4,a=.14)) for t in(34.6,37.1,39.6,42.2)]+[(42.2,'bell',dict(f=110,a=.24,d=4)),(42.4,'bow',dict(dur=5,f=82.4,a=.09))]
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    v='out/ap_silent.mp4'; w='out/ap.wav'
    with ThreadPoolExecutor(2) as ex: a=ex.submit(mix,END,E,w); b=ex.submit(subprocess.run,['ffmpeg','-y','-loglevel','error','-framerate','60','-t',str(END),'-i','gd6/film/f_%05d.jpg','-vf',vf,'-c:v','libx264','-crf','23','-preset','medium','-tune','animation','-pix_fmt','yuv420p',v],check=True); a.result(); b.result()
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',v,'-i',w,'-c:v','copy','-c:a','aac','-b:a','176k','-shortest','-movflags','+faststart',out],check=True); print('done',out)
