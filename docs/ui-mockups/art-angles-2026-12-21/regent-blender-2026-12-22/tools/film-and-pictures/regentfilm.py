"""regentfilm.py out.mp4 [vsfirst] : battle film + old/new turntable with made-up sound"""
import sys,subprocess; sys.path.insert(0,'tools')
import sound; from sound import *
def splash(r,a=.5,d=.35,f=2600):
    n=int(SR*d*5); t=np.arange(n)/SR; x=lp(bp(r.standard_normal(n),160,f,1),f)*np.exp(-t/d)*np.minimum(1,t/.006); b=np.zeros(n)
    for _ in range(26): i=int(SR*d*2.5*r.random()**1.4)+int(.02*SR); m=int(SR*.05); q=np.arange(m)/SR; fr=300+1100*r.random(); k=np.sin(6.283*(fr*q+fr*5*q*q))*np.exp(-q/.012)*r.random()*.25; b[i:i+m]+=k[:max(0,n-i)]
    return a*(x*1.6+b)
def growl(r,dur,a=.5,f=52,up=0.):
    """wet throat: rough pulses through a hollow mouth"""
    n=int(SR*dur); t=np.arange(n)/SR; w=np.interp(t,np.linspace(0,dur,12),r.standard_normal(12)); ff=f*(1+.10*w+up*t/dur); ph=np.cumsum(ff)/SR; j=np.where(np.diff(np.floor(ph))>0)[0]; p=np.zeros(n); p[j]=.5+.8*r.random(len(j)); ph2=np.cumsum(ff*.5)/SR; p*=1+.6*(np.floor(ph2[np.arange(n)])%2)
    x=sum(g*sg.sosfilt(sg.butter(2,[c*.86,c*1.16],'band',fs=SR,output='sos'),p) for c,g in ((330,1),(620,.8),(1080,.45),(2300,.16)))*30+.35*bp(r.standard_normal(n),250,1500,1)*(.4+.6*np.abs(np.sin(6.283*ph)))
    return a*np.tanh(x*.8)*np.sin(np.pi*np.minimum(1,t/dur))**.55
def chime(r,a=.12,n=7,dur=.6):
    L=int(SR*(dur+1.2)); x=np.zeros(L); q=np.arange(int(SR*.9))/SR
    for _ in range(n): i=int(SR*dur*r.random()); f=1500+2600*r.random(); k=(np.sin(6.283*f*q)+.5*np.sin(6.283*f*2.41*q))*np.exp(-q/(.05+.16*r.random()))*(.3+.7*r.random()); k=k[:L-i]; x[i:i+len(k)]+=k
    return a*x
_m=sound.mix
src=open('tools/sound.py').read(); a=src.index('def mix('); b=src.index('def mux('); exec(src[a:b].replace("swoosh=swoosh)","swoosh=swoosh,splash=splash,growl=growl,chime=chime)")); sound.mix=mix
out=sys.argv[1]; FONT='/System/Library/Fonts/Supplemental/Georgia.ttf'
lab=lambda s,x,y,sz,a='1': f"drawtext=fontfile={FONT}:text='{s}':fontsize={sz}:fontcolor=0xd8cfb8:x={x}:y={y}:shadowcolor=black:shadowx=2:shadowy=2:alpha={a}"
f=["[0:v]fps=60,setsar=1,format=yuv420p,fade=t=in:d=0.6,fade=t=out:st=28.3:d=0.7[a]","[1:v]fps=60,setsar=1,format=yuv420p,"+lab('BEFORE  -  made by an AI model generator','(w/4)-(tw/2)+20','h-90',30)+","+lab('NOW  -  built in Blender','(3*w/4)-(tw/2)-20','h-90',30)+",fade=t=in:d=0.4,fade=t=out:st=8.4:d=0.6[b]","[a][b]concat=n=2:v=1[v]"]
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate','60','-i','gd4/film/bt_%05d.jpg','-framerate','60','-i','gd4/film/vs_%05d.jpg','-filter_complex',';'.join(f),'-map','[v]','-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p','out/rg_silent.mp4'],check=True)
E=[(0,'drone',dict(dur=29,a=.20,root=30.9)),(0,'wind',dict(dur=38,a=.12)),(29,'drone',dict(dur=9,a=.15,root=36.7)),(.3,'bow',dict(dur=6,f=61.7,a=.13)),(.8,'bell',dict(f=65.4,a=.3,d=4)),(.7,'splash',dict(a=.14,d=.5,f=700)),(1.1,'splash',dict(a=.25,d=.4)),(1.4,'splash',dict(a=.25,d=.4,pan=-.4)),(1.7,'splash',dict(a=.2,d=.4,pan=.4))]
for i,(ang,d) in enumerate([[62,0.],[205,.16],[-8,.30],[118,.40],[28,.52],[238,.22],[172,.62],[-52,.46]]): t=2.13+d*.55; p=np.cos(np.radians(ang))*.8; E+=[(t,'knock',dict(f=88+7*(i%4),d=.10,a=.85,pan=p)),(t,'boom',dict(a=.35,d=.25)),(t+.01,'splash',dict(a=.30,d=.18,pan=p))]
E+=[(2.75,'creak',dict(dur=.8,a=.7,f=62)),(2.85,'splash',dict(a=.7,d=.55)),(2.9,'growl',dict(dur=1.1,a=.28,f=44)),(3.0,'chime',dict(a=.09)),(3.85,'creak',dict(dur=.6,a=.6,f=70)),(3.95,'splash',dict(a=.8,d=.6)),(4.0,'chime',dict(a=.12,n=11,dur=.9)),(4.88,'growl',dict(dur=2.0,a=.60,f=49,up=.25)),(4.92,'boom',dict(a=1.0,d=.8,f0=70,f1=26)),(5.6,'bow',dict(dur=6,f=92.5,a=.10)),(6.4,'chime',dict(a=.04,n=4)),(8.8,'growl',dict(dur=1.5,a=.14,f=40)),(9.7,'chime',dict(a=.04,n=5))]
for k in range(6): E+=[(12.35+.6*k,'knock',dict(f=78,d=.07,a=.5)),(12.36+.6*k,'splash',dict(a=.14,d=.12)),(12.45+.6*k,'chime',dict(a=.05,n=5,dur=.35)),(12.2+.6*k,'creak',dict(dur=.35,a=.22,f=84))]
E+=[(16.6,'swoosh',dict(dur=.3,a=.25)),(16.95,'knock',dict(f=205,d=.05,a=.6)),(17.9,'creak',dict(dur=.75,a=.8,f=70)),(18.05,'growl',dict(dur=.8,a=.35,f=46,up=.3)),(18.62,'swoosh',dict(dur=.28,a=1.0,lo=140,hi=1700)),(18.80,'boom',dict(a=1.7,d=.8)),(18.80,'knock',dict(f=118,d=.12,a=1.5)),(18.82,'splash',dict(a=.7,d=.3)),(18.80,'growl',dict(dur=1.4,a=.85,f=58,up=-.2)),(18.86,'chime',dict(a=.16,n=14,dur=.7)),(21.6,'swoosh',dict(dur=.3,a=.7)),(21.95,'knock',dict(f=330,d=.09,a=1.3)),(21.95,'shards',dict(a=.35,n=26)),(21.97,'growl',dict(dur=.7,a=.55,f=66,up=-.3)),(22.0,'chime',dict(a=.14,n=10)),(23.6,'swoosh',dict(dur=.3,a=.7)),(23.98,'boom',dict(a=1.2,d=.5)),(23.98,'knock',dict(f=300,d=.1,a=1.3)),(24.0,'shards',dict(a=.5,n=50,dur=1.2)),(24.05,'growl',dict(dur=2.6,a=.8,f=60,up=-.55)),(25.35,'boom',dict(a=1.2,d=.6)),(25.35,'knock',dict(f=84,d=.12,a=1.1)),(25.38,'chime',dict(a=.16,n=12)),(25.7,'creak',dict(dur=1.0,a=.7,f=60)),(26.6,'splash',dict(a=.4,d=.6,f=1200)),(27.0,'splash',dict(a=.6,d=.7)),(27.7,'splash',dict(a=.35,d=.8,f=900)),(27.4,'bell',dict(f=49,a=.5,d=4)),(29.2,'bow',dict(dur=7,f=73.4,a=.10)),(29.4,'bell',dict(f=98,a=.18,d=3))]
sound.mux('out/rg_silent.mp4',E,out)
