"""adds sound to every finished clip: out/video/*.mp4 -> out/sound/*.mp4"""
import sys,os,glob; sys.path.insert(0,'tools')
from sound import *
os.makedirs('out/sound',exist_ok=True)
TAKEN=[(0,'drone',dict(dur=14,a=.13)),(0,'wind',dict(dur=14,a=.14)),(fr(30),'swoosh',dict(dur=.35,a=.5,lo=120,hi=1200)),(fr(41),'boom',dict(a=1.3,d=.8)),(fr(41),'knock',dict(f=140,d=.12,a=1.2)),(fr(42),'shards',dict(a=.6,n=70,dur=1.5)),(fr(70),'bow',dict(dur=4.2,f=98,a=.13)),(fr(78),'bow',dict(dur=3.8,f=146.8,a=.09)),(fr(88),'creak',dict(dur=2.0,a=.5,f=70)),(fr(154),'knock',dict(f=260,d=.05,a=.7)),(fr(156),'creak',dict(dur=.8,a=.6,f=150)),(fr(166),'knock',dict(f=180,d=.05,a=.5)),(fr(168),'shards',dict(a=.2,n=12)),(fr(170),'bow',dict(dur=4.5,f=73.4,a=.15)),(fr(175),'swoosh',dict(dur=2.2,a=.25,lo=80,hi=500)),(fr(255),'bell',dict(f=73.4,a=.45,d=3.4))]
INTO=[(0,'drone',dict(dur=14,a=.17,root=27.5)),(0,'wind',dict(dur=14,a=.22)),(.2,'swoosh',dict(dur=2.6,a=.2,lo=80,hi=500)),(fr(88),'knock',dict(f=170,d=.09,a=1.0)),(fr(88),'boom',dict(a=.5,d=.5)),(fr(89),'shards',dict(a=.25,n=16)),(fr(98),'creak',dict(dur=.6,a=.45,f=150)),(fr(120),'bow',dict(dur=5,f=82.4,a=.12)),(fr(170),'bow',dict(dur=6,f=61.7,a=.16)),(fr(185),'creak',dict(dur=2.6,a=.8,f=48)),(fr(205),'boom',dict(a=.7,d=1.4,f0=60,f1=24)),(fr(230),'bow',dict(dur=4,f=123.5,a=.08)),(fr(262),'boom',dict(a=.5,d=1.4,f0=60,f1=24)),(fr(270),'bell',dict(f=55,a=.5,d=4))]
def BATTLE(dur=24):
    e=[(0,'drone',dict(dur=dur,a=.14)),(0,'wind',dict(dur=dur,a=.13)),(.3,'bow',dict(dur=4.5,f=73.4,a=.12))]
    for f in (28,44): e+=[(fr(f-8),'swoosh',dict(dur=.25,a=.12)),(fr(f),'knock',dict(f=205,d=.05,a=.8)),(fr(f)+.004,'knock',dict(f=95,d=.09,a=.7))]
    for i,f in enumerate((112,262,336)): e+=[(fr(f-10),'swoosh',dict(dur=.4,a=.45)),(fr(f),'boom',dict(a=.85+.3*i,d=.4+.2*i)),(fr(f),'knock',dict(f=310-60*i,d=.1,a=1.2)),(fr(f)+.03,'shards',dict(a=.4+.12*i,n=34+22*i,dur=1.0+.3*i)),(fr(f+15),'knock',dict(f=200,d=.05,a=.45))]
    e+=[(fr(152),'creak',dict(dur=1.5,a=1.0,f=78)),(fr(154),'bow',dict(dur=1.6,f=207.7,a=.12)),(fr(186),'swoosh',dict(dur=.3,a=.5,lo=120,hi=1200)),(fr(190),'boom',dict(a=1.6,d=1.0)),(fr(190),'knock',dict(f=130,d=.13,a=1.3)),(fr(191),'shards',dict(a=.6,n=60,dur=1.3)),
        (fr(372),'bow',dict(dur=4.6,f=98,a=.14)),(fr(384),'bow',dict(dur=4,f=146.8,a=.09)),(fr(396),'creak',dict(dur=1.8,a=.5,f=66)),(fr(444),'knock',dict(f=250,d=.06,a=.8)),(fr(446),'creak',dict(dur=.9,a=.7,f=140)),(fr(456),'shards',dict(a=.2,n=14)),(fr(458),'bow',dict(dur=5,f=73.4,a=.16)),(fr(462),'swoosh',dict(dur=2.4,a=.25,lo=80,hi=500)),(fr(540),'bell',dict(f=73.4,a=.5,d=3.4))]
    return e
def quiet(n): return [(0,'drone',dict(dur=n,a=.14)),(0,'wind',dict(dur=n,a=.16)),(.5,'bow',dict(dur=n-1,f=98,a=.08))]
def go(f):
    n=os.path.basename(f)[:-4]; o=f'out/sound/{n}.mp4'
    if os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(f): return
    if n.startswith('turn-'): ev=turn(hollow=('hollow' in n or 'weight' in n))
    elif n.startswith('battle-'): ev=BATTLE()
    elif n=='taken-off-the-board': ev=TAKEN
    elif n=='into-the-hollow-dark': ev=INTO
    elif n=='back-on-the-board': ev=BACK
    elif n=='the-sum': ev=SUM
    elif n=='above-and-below': ev=UNDER
    elif n=='live-in-godot': ev=GODOT
    elif n=='map-in-godot': ev=GMAP
    elif n=='face-to-face': ev=FACE
    elif n=='black-tide-in-godot': ev=GTIDE
    elif n=='salt-marches-in-godot': ev=GSALT
    elif n=='the-repainter': ev=REP
    elif n=='your-bosses-in-godot': ev=GBOSS(float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout))
    elif n=='wax-fight-in-godot': ev=GWAX
    elif n=='your-cast-loses-its-paint': ev=LOSE
    elif n=='your-whole-cast': ev=CAST
    elif n=='hollow-dark-in-godot': ev=GDEEP
    elif n=='gameplay-in-godot': ev=PLAY
    else: d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout); ev=quiet(d)+(EXPL if n=='explore-paints-the-map' else [])
    mux(f,ev,o)
HIT=lambda t: [(t-.06,'swoosh',dict(dur=.3,a=.45)),(t,'knock',dict(f=90,d=.12,a=1.2)),(t,'boom',dict(a=1.0,d=.7)),(t+.05,'shards',dict(a=.45,n=60,dur=1.6))]
FACE=[(0,'drone',dict(dur=55,a=.12)),(0,'wind',dict(dur=55,a=.12)),*[(i*2.5,'boom',dict(a=.75,d=.9,f0=62,f1=30)) for i in range(17)],*[(i*2.5,'boom',dict(a=1.0,d=1.4,f0=50,f1=22)) for i in range(17,22)],*[(i*5+.2,'bow',dict(dur=4.6,f=[73.4,65.4,55,82.4][i%4],a=.17)) for i in range(11)],*[(i*2.5+1.1,'creak',dict(dur=1.0,a=.35,f=50+7*(i%5))) for i in range(1,22,3)],(40.2,'bell',dict(f=147,a=.4)),(42.6,'bell',dict(f=110,a=.4))]
GSALT=[(0,'drone',dict(dur=21,a=.16,root=28)),(0,'wind',dict(dur=21,a=.2)),(.5,'bow',dict(dur=5,f=73.4,a=.18)),(6.5,'dice',dict(a=.7,dur=1.8)),*HIT(8.64),*HIT(10.04),(12.0,'creak',dict(dur=.6,a=.7,f=48)),(12.7,'boom',dict(a=1.6,d=1.2,f0=60,f1=24)),(12.75,'shards',dict(a=.6,n=80,dur=2.0)),*HIT(14.74),*HIT(15.94),(16.6,'bow',dict(dur=4.4,f=65.4,a=.2))]
GTIDE=[(0,'drone',dict(dur=21.5,a=.16,root=26)),(0,'wind',dict(dur=21.5,a=.2)),*[(w+.6,'boom',dict(a=1.1,d=1.0,f0=58,f1=26)) for w in (1.6,4.4,7.0,9.4,11.8,14.2,17.2)],*[(w+.8,'swoosh',dict(dur=1.9,a=.32,lo=80,hi=900)) for w in (1.6,4.4,7.0,9.4,11.8,14.2)],*[(w+1.0,'creak',dict(dur=1.4,a=.5,f=44+4*i)) for i,w in enumerate((4.4,9.4,14.2))],(3.0,'bow',dict(dur=6,f=55,a=.2)),(9.0,'bow',dict(dur=7,f=58.3,a=.2)),(16.0,'bow',dict(dur=5.2,f=51.9,a=.24)),(19.4,'bell',dict(f=110,a=.4,d=2))]
REP=[(0,'drone',dict(dur=13.8,a=.18,root=25)),(0,'wind',dict(dur=13.8,a=.14)),(fr(26),'knock',dict(f=110,d=.08,a=.7)),(fr(44),'knock',dict(f=105,d=.08,a=.8)),(fr(66),'swoosh',dict(dur=.6,a=.45,lo=200,hi=2600)),(fr(74),'boom',dict(a=.9,d=1.0,f0=60,f1=28)),(fr(76),'swoosh',dict(dur=2.8,a=.35,lo=70,hi=800)),(fr(90),'bow',dict(dur=4.5,f=55,a=.22)),(fr(147),'creak',dict(dur=.8,a=.9,f=48)),(fr(166),'creak',dict(dur=.7,a=1.0,f=60)),(fr(181),'boom',dict(a=1.7,d=1.3,f0=60,f1=22)),*[(fr(t),'swoosh',dict(dur=1.2,a=.26,lo=80,hi=900)) for t in (176,184,192,198,204,210,216,222)],*[(fr(t),'boom',dict(a=1.0,d=.8,f0=62,f1=28)) for t in (243,251,259,265,271,277,283,289)],(fr(200),'bow',dict(dur=5.5,f=58.3,a=.2)),(fr(230),'bow',dict(dur=4.4,f=82.4,a=.18))]
GDEEP=[(0,'drone',dict(dur=24,a=.18,root=26)),(0,'wind',dict(dur=24,a=.16)),(.6,'bow',dict(dur=5,f=55,a=.2)),(2.0,'creak',dict(dur=2.4,a=.7,f=38)),(7.7,'dice',dict(a=.7,dur=2.0)),*HIT(9.94),(12.1,'creak',dict(dur=.6,a=.7,f=46)),(12.77,'boom',dict(a=1.8,d=1.3,f0=60,f1=22)),(12.8,'shards',dict(a=.6,n=90,dur=2.0)),*HIT(14.64),*HIT(15.94),*HIT(17.24),(18.9,'swoosh',dict(dur=1.6,a=.4,lo=60,hi=500)),(19.0,'bow',dict(dur=5,f=110,a=.16)),(19.1,'bow',dict(dur=5,f=164.8,a=.1)),(20.7,'knock',dict(f=90,d=.12,a=1.0)),(21.1,'creak',dict(dur=2.6,a=.9,f=40)),(22.6,'bell',dict(f=110,a=.5,d=3))]
GMAP=[(0,'drone',dict(dur=20,a=.12)),(0,'wind',dict(dur=20,a=.2)),*[(w+.46,'knock',dict(f=190,d=.05,a=.8)) for w in (3.6,6.3,9.0,13.2,15.6)],*[(w+.5+i*.13,'knock',dict(f=90+i%3*14,d=.12,a=.22)) for w in (.9,4.06,6.76,9.46,13.66,16.06) for i in range(6)],(2.2,'bow',dict(dur=4,f=98,a=.12)),(6.9,'bow',dict(dur=4,f=110,a=.12)),(11.3,'bow',dict(dur=6,f=55,a=.24)),(12.4,'bell',dict(f=220,a=.35)),(16.6,'bow',dict(dur=4,f=65.4,a=.26)),(17.2,'bell',dict(f=147,a=.4))]
GODOT=[(0,'drone',dict(dur=17,a=.13)),(0,'wind',dict(dur=17,a=.15)),(1.0,'dice',dict(a=.7,dur=2.0)),*HIT(3.24),*HIT(11.34),*HIT(13.56),(4.6,'knock',dict(f=190,d=.05,a=.7)),(10.34,'knock',dict(f=190,d=.05,a=.7)),(10.75,'knock',dict(f=200,d=.05,a=.7)),(5.8,'bow',dict(dur=4,f=73.4,a=.16)),(8.7,'bell',dict(f=220,a=.2,d=2)),(13.0,'bow',dict(dur=3.8,f=65.4,a=.16))]
CARD=lambda t: [(t,'swoosh',dict(dur=.3,a=.35,lo=900,hi=5000)),(t+.5,'knock',dict(f=240,d=.05,a=.5)),(t+1.22,'shards',dict(a=.3,n=50,dur=.8))]
PLAY=[(0,'drone',dict(dur=22,a=.13)),(0,'wind',dict(dur=22,a=.14)),(1.3,'dice',dict(a=.7,dur=1.9)),(3.2,'knock',dict(f=260,d=.04,a=.5)),*CARD(3.9),(5.9,'dice',dict(a=.45,dur=.8)),(7.4,'bell',dict(f=220,a=.22,d=2)),*HIT(8.24),*CARD(9.3),*HIT(11.09),(9.4,'knock',dict(f=190,d=.05,a=.6)),(12.1,'knock',dict(f=90,d=.08,a=.7)),(11.6,'bow',dict(dur=4,f=73.4,a=.16)),(13.8,'bell',dict(f=220,a=.18,d=2)),(15.04,'knock',dict(f=190,d=.05,a=.7)),(15.44,'knock',dict(f=200,d=.05,a=.7)),(16.1,'dice',dict(a=.7,dur=1.7)),(17.9,'knock',dict(f=260,d=.04,a=.5)),*HIT(18.94)]
UNDER=[(0,'drone',dict(dur=11,a=.16,root=28)),(0,'wind',dict(dur=11,a=.16)),(.3,'bow',dict(dur=2.6,f=110,a=.1)),(2.25,'swoosh',dict(dur=1.6,a=.3,lo=300,hi=2600)),(2.4,'shards',dict(a=.22,n=70,dur=4.2)),(3.4,'bow',dict(dur=4.6,f=55,a=.2)),(4.2,'creak',dict(dur=2.4,a=.7,f=38)),(5.0,'bow',dict(dur=4.6,f=65.4,a=.14)),(7.7,'boom',dict(a=1.3,d=1.6,f0=66,f1=24)),(7.9,'bell',dict(f=73.4,a=.6,d=3))]
SUM=[(0,'drone',dict(dur=14,a=.2,root=24)),(0,'wind',dict(dur=14,a=.22)),(.3,'creak',dict(dur=2.2,a=.7,f=40)),(fr(60),'swoosh',dict(dur=.4,a=.5,lo=60,hi=700)),(fr(62),'boom',dict(a=1.8,d=1.3,f0=60,f1=22)),(fr(63),'shards',dict(a=.5,n=70,dur=1.8)),(fr(96),'swoosh',dict(dur=.4,a=.5,lo=60,hi=700)),(fr(98),'boom',dict(a=1.9,d=1.4,f0=58,f1=21)),(fr(99),'shards',dict(a=.5,n=80,dur=2.0)),(fr(108),'creak',dict(dur=2.6,a=1.0,f=34)),(fr(112),'bow',dict(dur=5.5,f=55,a=.22)),(fr(114),'bow',dict(dur=5.4,f=58.3,a=.2)),(fr(120),'shards',dict(a=.35,n=160,dur=3.2)),(fr(206),'swoosh',dict(dur=1.6,a=.5,lo=50,hi=420)),(fr(210),'bow',dict(dur=4.8,f=82.4,a=.2)),(fr(212),'bow',dict(dur=4.7,f=87.3,a=.2)),(fr(214),'boom',dict(a=1.3,d=2.0,f0=48,f1=20))]
BACK=[(0,'drone',dict(dur=12.5,a=.12)),(0,'wind',dict(dur=12.5,a=.13)),(fr(10),'creak',dict(dur=1.8,a=.6,f=52)),(fr(60),'bow',dict(dur=3.2,f=73.4,a=.14)),(fr(114),'knock',dict(f=150,d=.1,a=1.2)),(fr(114),'boom',dict(a=.7,d=.6)),(fr(128),'creak',dict(dur=.5,a=.5,f=80)),(fr(136),'swoosh',dict(dur=2.6,a=.3,lo=500,hi=4200)),(fr(150),'bow',dict(dur=4.5,f=110,a=.16)),(fr(152),'bow',dict(dur=4.4,f=164.8,a=.11)),(fr(204),'bell',dict(f=220,a=.35,d=3)),(fr(214),'swoosh',dict(dur=.4,a=.4)),(fr(230),'knock',dict(f=190,d=.07,a=.9))]
EXPL=[(fr(44),'swoosh',dict(dur=.3,a=.15)),(fr(54),'knock',dict(f=200,d=.05,a=.8)),(fr(92),'swoosh',dict(dur=1.1,a=.3,lo=900,hi=5000)),(fr(104),'swoosh',dict(dur=1.0,a=.25,lo=700,hi=4000)),(fr(148),'swoosh',dict(dur=.3,a=.15)),(fr(158),'knock',dict(f=190,d=.05,a=.8)),(fr(190),'swoosh',dict(dur=1.3,a=.35,lo=600,hi=4500)),(fr(198),'boom',dict(a=.8,d=1.0)),(fr(200),'bow',dict(dur=4,f=73.4,a=.16)),(fr(206),'creak',dict(dur=1.4,a=.6,f=60)),(fr(212),'swoosh',dict(dur=1.0,a=.25,lo=900,hi=5000))]
GBOSS=lambda d: [(0,'drone',dict(dur=d,a=.16,root=27)),(0,'wind',dict(dur=d,a=.16)),*[(i*3.5,'boom',dict(a=.8,d=.9,f0=62,f1=30)) for i in range(int(d/3.5))],*[(i*7+.3,'bow',dict(dur=6,f=[73.4,65.4,55,82.4][i%4],a=.14)) for i in range(int(d/7))]]
GWAX=[(0,'drone',dict(dur=12.5,a=.14)),(0,'wind',dict(dur=12.5,a=.15)),*HIT(1.55),*HIT(4.95),*HIT(9.55)]
LOSE=[(0,'drone',dict(dur=6.2,a=.18,root=26)),(0,'wind',dict(dur=6.2,a=.18)),(.9,'swoosh',dict(dur=3.6,a=.35,lo=300,hi=3200)),*[(1.0+i*.42,'shards',dict(a=.32,n=60,dur=1.8)) for i in range(8)],(.3,'bow',dict(dur=5.6,f=55,a=.2)),(4.9,'boom',dict(a=1.1,d=1.3,f0=55,f1=24))]
CAST=[(0,'drone',dict(dur=7,a=.16,root=28)),(0,'wind',dict(dur=7,a=.18)),(0,'boom',dict(a=.9,d=1.2,f0=58,f1=26)),(.3,'bow',dict(dur=6.2,f=65.4,a=.2)),(4.3,'boom',dict(a=.7,d=1.2,f0=58,f1=26))]
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor as T
    list(T(4).map(go,sorted(glob.glob('out/video/*.mp4'))))
