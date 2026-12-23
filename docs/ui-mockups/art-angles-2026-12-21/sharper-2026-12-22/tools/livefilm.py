"""livefilm.py out.mp4 : the three live scenes with sound"""
import sys,subprocess,os; sys.path.insert(0,'tools')
from sound import *
segs=[('salt',14.0),('cairn',13.5),('hollow',8.0)]; segs=[s for s in segs if os.path.exists(f'gd3/film/{s[0]}_0000.jpg')]
inp=[]; f=[]
for i,(n,d) in enumerate(segs): inp+=['-framerate','30','-i',f'gd3/film/{n}_%04d.jpg']; f.append(f'[{i}:v]scale=1920:1080:flags=lanczos,setsar=1,format=yuv420p,fade=t=in:d=0.5,fade=t=out:st={d-.5}:d=0.5[v{i}]')
f.append(''.join(f'[v{i}]' for i in range(len(segs)))+f'concat=n={len(segs)}:v=1[v]')
subprocess.run(['ffmpeg','-y','-loglevel','error',*inp,'-filter_complex',';'.join(f),'-map','[v]','-c:v','libx264','-crf','19','-preset','slow','out/live_silent.mp4'],check=True)
T=sum(d for _,d in segs); hop=lambda t,k=1:[(t,'swoosh',dict(dur=.25,a=.12)),(t+.6,'knock',dict(f=205,d=.05,a=.8*k)),(t+.604,'knock',dict(f=95,d=.09,a=.7*k))]
E=[(0,'drone',dict(dur=T,a=.14)),(0,'wind',dict(dur=T,a=.13)),(.3,'bow',dict(dur=5,f=73.4,a=.12)),(.6,'bell',dict(f=98,a=.35,d=3)),(5.4,'boom',dict(a=.6,d=1.0,f0=60,f1=27))]+hop(8.2)+hop(9.2)+[(10.4,'creak',dict(dur=1.3,a=.9,f=74)),(10.5,'bow',dict(dur=2.6,f=110,a=.12))]+hop(11.7,1.3)+[(12.7,'creak',dict(dur=.5,a=.3,f=150))]
E+=[(14.1,'boom',dict(a=1.2,d=1.0,f0=62,f1=28)),(14.3,'bow',dict(dur=5,f=87.3,a=.13)),(16.6,'creak',dict(dur=1.4,a=.7,f=66)),(21.6,'creak',dict(dur=.9,a=1.0,f=58)),(23.55,'boom',dict(a=1.3,d=.8)),(23.55,'knock',dict(f=120,d=.13,a=1.3)),(24.15,'creak',dict(dur=.7,a=.9,f=90)),(24.9,'swoosh',dict(dur=.25,a=.7,lo=150,hi=1800)),(25.02,'boom',dict(a=1.7,d=1.0)),(25.02,'knock',dict(f=140,d=.12,a=1.5)),(25.04,'shards',dict(a=.6,n=50,dur=1.2)),(25.5,'knock',dict(f=205,d=.05,a=.8))]
E+=[(27.6,'drone',dict(dur=8,a=.2,root=27.5)),(27.7,'wind',dict(dur=8,a=.2)),(27.9,'bow',dict(dur=5,f=82.4,a=.13)),(30.9,'bell',dict(f=55,a=.5,d=4))]+[e for k in (0,.7,1.4) for e in ((32.95+k,'creak',dict(dur=.4,a=.5,f=130)),(33.2+k,'knock',dict(f=300,d=.03,a=.4)),(33.25+k,'knock',dict(f=330,d=.03,a=.3)))]
mux('out/live_silent.mp4',[e for e in E if e[0]<T],sys.argv[1])
