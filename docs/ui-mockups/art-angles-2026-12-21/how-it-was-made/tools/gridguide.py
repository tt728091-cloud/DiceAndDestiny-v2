"""gridguide.py : pastes each angle's own creature on the plain board -> refs/grid/<id>.png"""
import sys,os,subprocess,json,glob; sys.path.insert(0,'tools')
from PIL import Image,ImageDraw
from angles import A
S=os.getcwd(); ab=lambda p:os.path.join(S,p)
ids=[f"{x['n']:02d}-{x['slug']}" for x in A if x['n']!=13]
todo=[i for i in ids if not os.path.exists(f'cut/ang-{i}.png')]
if todo: subprocess.run(['venv/bin/python','tools/cutout.py']+[q for i in todo for q in (ab(f'art/{i}-1-new.png'),ab(f'cut/ang-{i}.png'))],check=True,stdout=subprocess.DEVNULL)
b0=Image.open('refs/_board_plain.png').convert('RGB'); W,H=b0.size
for i in ids:
    if not os.path.exists(f'cut/ang-{i}.png'): print('no cut',i); continue
    c=Image.open(f'cut/ang-{i}.png').convert('RGBA'); bb=c.getchannel('A').point(lambda v:255 if v>100 else 0).getbbox(); c=c.crop(bb); s=min(.60*H/c.height,.36*W/c.width); c=c.resize((round(c.width*s),round(c.height*s)),Image.LANCZOS)
    b=b0.copy(); d=ImageDraw.Draw(b); cx,by=round(W*479/764),round(H*262/430); d.ellipse([cx-c.width*.42,by-H*.035,cx+c.width*.42,by+H*.03],fill=(70,62,54)); b.paste(c,(cx-c.width//2,by-c.height+4),c)
    px,py=round(W*260/764),round(H*225/430); d.ellipse([px-W*.016,py-H*.05,px+W*.016,py+H*.05],fill=(230,226,216)); d.ellipse([px-W*.012,py-H*.095,px+W*.004,py-H*.06],fill=(230,226,216)); b.save(f'refs/grid/{i}.png')
print(W,H,len(ids))
