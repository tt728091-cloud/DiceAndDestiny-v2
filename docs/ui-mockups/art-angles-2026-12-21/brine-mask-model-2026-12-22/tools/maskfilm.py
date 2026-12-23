"""maskfilm.py out.mp4 : joins the pictures of the Brine Mask film, adds words and made-up sound (run from the brine-mask folder)"""
import sys,subprocess; from masksound import *; import masksound
def scratch(r,dur=.4,a=.2,f=3200):
    n=int(SR*dur); t=np.arange(n)/SR; k=np.arange(0,dur+.05,.022); m=np.abs(np.interp(t,k,r.random(len(k))))**1.6; return a*bp(r.standard_normal(n),f*.5,f*1.7,1)*m*np.sin(np.pi*np.minimum(1,t/dur))**.4
masksound.scratch=scratch; exec(s2[s2.index('def mix('):s2.index('def mux(')].replace("swoosh=swoosh)","swoosh=swoosh,splash=splash,growl=growl,chime=chime,beam=beam,glow=glow,scratch=scratch)"))
out=sys.argv[1]; END=71; FONT='/System/Library/Fonts/Supplemental/Georgia.ttf'
cap=[(.5,3.2,'The drawing'),(3.6,8.2,'The 3D model, from the same spot'),(9.0,13.5,'All the way round'),(19.8,23.6,'Walk'),(26.8,29.5,'Taking damage'),(30.0,33.7,'Attack'),(34.3,38.3,'The same model with the colour switched on'),(38.9,42.0,'Close up'),(45.4,48.7,'Attack, in colour'),(49.2,52.1,'The attack from the other side'),(52.7,55.9,'Walk'),(56.4,58.2,'Taking damage'),(59.0,63.8,'Death'),(64.9,66.5,'Left\\: the drawing.   Right\\: the 3D model.'),(66.8,68.4,'Colour off'),(68.7,70.4,'Colour on')]
T=lambda a,b,s: f"drawtext=fontfile={FONT}:text='{s}':fontsize=36:fontcolor=0xf4f0e4:borderw=6:bordercolor=0x0a0a0c:x=(w-tw)/2:y=h-62:alpha='min(1,min((t-{a})/.3,({b}-t)/.3))':enable='between(t,{a},{b})'"
vf="setsar=1,format=yuv420p,"+",".join(T(*c) for c in cap)+f",fade=t=in:d=0.5,fade=t=out:st={END-.8}:d=0.8"
E=[(0,'drone',dict(dur=36,a=.15,root=34.6)),(33.5,'drone',dict(dur=37.5,a=.16,root=30.9)),(0,'wind',dict(dur=71,a=.10)),(.3,'bell',dict(f=73.4,a=.26,d=4)),(8.8,'bow',dict(dur=6,f=87.3,a=.08)),(14.6,'bow',dict(dur=5,f=116.5,a=.06))]
E+=[(t,'scratch',dict(dur=.5,a=.15,pan=p)) for t,p in((.6,-.4),(1.2,.3),(1.9,-.2),(2.6,.4))]+[(3.4+.3*k,'scratch',dict(dur=.32,a=.16,pan=-.6+.1*k)) for k in range(12)]+[(7.0,'bell',dict(f=147,a=.16,d=2.5))]
for i in range(3): E+=walk(19.4+2.4*i,(i-1)*-.3)
E+=[e for e in walk(52.4)+walk(54.8) if e[0]<56.0]+hurt(27.22)+hurt(56.62)+attack(30.0,-.15)+attack(45.4,-.15)+[e for e in attack(48.6,.2) if e[0]>=48.95]+death(58.92)
E+=[(34.7,'bell',dict(f=98,a=.22,d=3))]+[(34.8+.3*k,'scratch',dict(dur=.32,a=.15,pan=-.6+.12*k)) for k in range(10)]+[(38.6,'bow',dict(dur=6,f=77.8,a=.09)),(42.2,'chime',dict(a=.05,n=5,dur=1.2)),(64.6,'bell',dict(f=110,a=.24,d=4)),(66.7,'scratch',dict(dur=.4,a=.14)),(68.5,'scratch',dict(dur=.4,a=.14)),(68.7,'bell',dict(f=147,a=.14,d=2)),(64.8,'bow',dict(dur=6,f=87.3,a=.08))]
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    v='out/bm_silent.mp4'; w='out/bm.wav'
    with ThreadPoolExecutor(2) as ex: a=ex.submit(mix,END,E,w); b=ex.submit(subprocess.run,['ffmpeg','-y','-loglevel','error','-framerate','60','-t',str(END),'-i','gd6/film/f_%05d.jpg','-vf',vf,'-c:v','libx264','-crf','22','-preset','medium','-tune','animation','-pix_fmt','yuv420p',v],check=True); a.result(); b.result()
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',v,'-i',w,'-c:v','copy','-c:a','aac','-b:a','176k','-shortest','-movflags','+faststart',out],check=True); print('done',out)
