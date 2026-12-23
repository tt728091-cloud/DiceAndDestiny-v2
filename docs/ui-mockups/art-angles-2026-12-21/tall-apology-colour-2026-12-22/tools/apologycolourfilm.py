"""apologyfilm.py out.mp4 : joins the pictures of the Tall Apology film, adds words and made-up sound"""
import sys,subprocess,re; sys.path.insert(0,'tools')
import sound; from sound import *
src=open('tools/regentfilm.py').read(); exec(src[src.index('def splash('):src.index('_m=sound.mix')]); s2=open('tools/sound.py').read(); exec(s2[s2.index('def mix('):s2.index('def mux(')].replace("swoosh=swoosh)","swoosh=swoosh,splash=splash,growl=growl,chime=chime,scratch=scratch)")); sound.mix=mix
def scratch(r,dur=.4,a=.2,f=3200):
    n=int(SR*dur); t=np.arange(n)/SR; k=np.arange(0,dur+.05,.022); m=np.abs(np.interp(t,k,r.random(len(k))))**1.6; return a*bp(r.standard_normal(n),f*.5,f*1.7,1)*m*np.sin(np.pi*np.minimum(1,t/dur))**.4
out=sys.argv[1]; END=44; FONT='/System/Library/Fonts/Supplemental/Georgia.ttf'
cap=[(.4,1.7,'The original'),(2.2,5.9,'The same model, painted under the ink'),(28.7,31.0,'The blood starts at the cane'),(31.5,33.8,'The hair soaks it up'),(34.3,36.4,'Old blood has sunk to the feet'),(37.2,43.0,'One key switches colour on and off')]
T=lambda a,b,s: f"drawtext=fontfile={FONT}:text='{s}':fontsize=36:fontcolor=0xf4f0e4:borderw=6:bordercolor=0x0a0a0c:x=(w-tw)/2:y=h-62:alpha='min(1,min((t-{a})/.35,({b}-t)/.35))':enable='between(t,{a},{b})'"
vf="setsar=1,format=yuv420p,"+",".join(T(*c) for c in cap)+f",fade=t=in:d=0.5,fade=t=out:st={END-.8}:d=0.8"
E=[(0,'drone',dict(dur=22,a=.17,root=30.9)),(20,'drone',dict(dur=24,a=.18,root=32.7)),(0,'wind',dict(dur=44,a=.09)),(.2,'bell',dict(f=73.4,a=.26,d=4)),(7,'bow',dict(dur=6,f=82.4,a=.08)),(13,'bow',dict(dur=6,f=110,a=.06))]
E+=[(1.8+.33*q,'scratch',dict(dur=.34,a=.15,pan=-.6+.1*q)) for q in range(12)]+[(5.8,'bell',dict(f=147,a=.16,d=2.5)),(6.4,'creak',dict(dur=1.2,a=.3,f=58))]
E+=[(19.1,'creak',dict(dur=1.7,a=.6,f=56)),(20.3,'bow',dict(dur=2.4,f=69.3,a=.12)),(21.8,'creak',dict(dur=1.2,a=.4,f=84)),(23.5,'creak',dict(dur=1.9,a=.6,f=48)),(24.2,'growl',dict(dur=2.4,a=.35,f=41)),(26.6,'creak',dict(dur=1.4,a=.4,f=62))]
E+=[(t,'bell',dict(f=f,a=.12,d=1.6)) for t,f in((28.4,147),(31.2,196),(34.0,165))]+[(t,'splash',dict(a=.10,d=.25,f=900)) for t in(29.6,32.1,33.2)]+[(36.6,'bell',dict(f=110,a=.24,d=4)),(36.8,'bow',dict(dur=6,f=82.4,a=.09))]+[(37.4+.3*q,'scratch',dict(dur=.3,a=.13,pan=.5-.13*q)) for q in range(7)]+[(39.9+.3*q,'scratch',dict(dur=.3,a=.13,pan=-.4+.13*q)) for q in range(7)]
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    v='out/apc_silent.mp4'; w='out/apc.wav'
    with ThreadPoolExecutor(2) as ex: a=ex.submit(mix,END,E,w); b=ex.submit(subprocess.run,['ffmpeg','-y','-loglevel','error','-framerate','60','-t',str(END),'-i','gd6/film2/f_%05d.jpg','-vf',vf,'-c:v','libx264','-crf','23','-preset','medium','-tune','animation','-pix_fmt','yuv420p',v],check=True); a.result(); b.result()
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',v,'-i',w,'-c:v','copy','-c:a','aac','-b:a','176k','-shortest','-movflags','+faststart',out],check=True); print('done',out)
