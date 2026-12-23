"""One presentation board per angle: flat + grid on top, three creatures below."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
S=Path(__file__).resolve().parent.parent; sys.path.insert(0,str(S/'tools'))
from angles import A
F='/System/Library/Fonts/HelveticaNeue.ttc'; FB='/System/Library/Fonts/Supplemental/Baskerville.ttc'
W=1800; G=16; BG='#0b0a0b'; INK='#ece5d6'; DIM='#a69c89'
def fit(p,w,h): return ImageOps.fit(Image.open(p).convert('RGB'),(w,h),Image.LANCZOS,centering=(.5,.45))
def board(x,art,out):
    i=f"{x['n']:02d}-{x['slug']}"; w2=(W-3*G)//2; h2=round(w2*9/16); w3=(W-4*G)//3; h3=round(w3*1.25)
    cap=62; top=110; im=Image.new('RGB',(W,top+h2+cap+h3+cap+G),BG); d=ImageDraw.Draw(im)
    d.text((G+4,54),f"{x['n']}. {x['name']}",font=ImageFont.truetype(FB,60),fill=INK,anchor='lm')
    d.text((W-G-4,58),x['family'],font=ImageFont.truetype(F,28),fill=DIM,anchor='rm')
    cf=ImageFont.truetype(FB,36); y=top
    for k,(s,l) in enumerate((('4-flat','Flat battle'),('5-grid','2.5D grid battle'))):
        xx=G+k*(w2+G); im.paste(fit(art/f'{i}-{s}.png',w2,h2),(xx,y)); d.text((xx+4,y+h2+cap/2-2),l,font=cf,fill=DIM,anchor='lm')
    y+=h2+cap
    for k,(s,l) in enumerate((('1-new',x['a'][0]),('2-new',x['b'][0]),('3-redo',x['redo'][1]+' (yours, redone)'))):
        xx=G+k*(w3+G); im.paste(fit(art/f'{i}-{s}.png',w3,h3),(xx,y)); d.text((xx+4,y+h3+cap/2-2),l,font=cf,fill=INK,anchor='lm')
    im.save(out/f'{i}.jpg',quality=88,optimize=True,progressive=True)
if __name__=='__main__':
    art=S/'art'; out=S/'out/boards'; out.mkdir(parents=True,exist_ok=True)
    for x in A:
        i=f"{x['n']:02d}-{x['slug']}"
        if all((art/f'{i}-{k}.png').exists() for k in ('1-new','2-new','3-redo','4-flat','5-grid')): board(x,art,out); print(i)
