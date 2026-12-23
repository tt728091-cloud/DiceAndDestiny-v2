"""gdpacks.py : every finished boss pack -> gd/packs.json + small pictures in gd/a"""
import sys,os,json,subprocess; sys.path.insert(0,'tools')
from PIL import Image,ImageFilter
from packlist import Z2
from packs import rim
PH={'p26-standing-stones':1.9,'p24-gate':2.2,'p12-books':1.15,'p13-spool':1.4,'p14-pawn':1.7,'p15-well':1.4,'p16-mushrooms':1.4,'p17-fence':1.2,'p19-hourglass':1.6,'p20-ribs':1.8,'p21-organ':2.2,'p22-statue':2.2,'p23-barrels':1.2,'p25-thorns':1.4,'dead-tree':3.0,'pillar':2.6,'gallows':3.0}
o=[]; need=set(); P='cand/parts/'
for k,(t,fl,bd,b,M,pr,hs,az) in Z2.items():
    fs=[b[0]]+[m[0] for m in M]
    if not all(os.path.exists(f'fig/{f}.png') for f in fs): continue
    o.append(dict(name=t,floor=fl,back=bd,rim=list(rim(bd)),boss=list(b),minions=[list(m) for m in M],props=[[p,PH.get(p,1.5)] for p in pr],heroes=list(hs))); need|=set(fs)|set(pr)|{h+s for h in hs for s in ('-back','-strike')}
    for n in (fl,bd):
        if not os.path.exists(f'gd/a/{n}.png'):
            im=Image.open(P+n+'.png').convert('RGB'); (im.resize((1024,1024),Image.LANCZOS) if n[0]=='t' else im.filter(ImageFilter.GaussianBlur(4))).save(f'gd/a/{n}.png')
json.dump(o,open('gd/packs.json','w')); todo=[n for n in sorted(need) if not os.path.exists(f'gd/a/{n}.png') or (n.startswith('m') and os.path.getmtime(f'gd/a/{n}.png')<os.path.getmtime(f'fig/{n}.png'))]
if todo: subprocess.run(['venv/bin/python','tools/gdassets.py']+todo,check=True,stdout=subprocess.DEVNULL)
print(len(o),'bosses',len(todo),'new pictures')
