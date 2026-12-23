"""health plate: one row per figure, paint share = cards left"""
import sys,os; sys.path.insert(0,'tools')
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from plate import F,G
from hexmap import white,bareof
from fight import stain
NZ=np.asarray(Image.open('fig/_noise.png')).astype(np.float32)/255
def fig(n,bare,frac):
    A=Image.open(f'fig/{n}.png').convert('RGBA'); B=Image.open(bare).convert('RGBA').resize(A.size,Image.LANCZOS); W,H=A.size; a=np.asarray(A).astype(np.float32); b=np.asarray(B).astype(np.float32); nz=np.asarray(Image.fromarray((NZ*65535).astype(np.uint16).astype(np.int32),'I').convert('F').resize((round(W*1.6),round(H*1.6)),Image.BILINEAR))[:H,:W]/65535
    m=a[...,3]>128; th=-1 if frac<=0 else 2 if frac>=1 else np.quantile(nz[m],frac); k=np.clip((th-nz)*110+.5,0,1); sh=np.asarray(Image.fromarray(((1-k)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))).astype(np.float32)/255; lit=1-.5*np.clip(sh-(1-k),0,1)
    out=a.copy(); out[...,:3]=a[...,:3]*(1-k[...,None])+b[...,:3]*(k*lit)[...,None]; im=Image.fromarray(out.clip(0,255).astype(np.uint8)); return im.crop(im.getchannel('A').point(lambda v:255 if v>90 else 0).getbbox())
def plate(out,rows,title,sub,fr=(0,.15,.35,.6,.85,1),W=1900):
    m=34; cw=(W-2*m)//len(fr); y=128; H=y+sum(r[4]+74 for r in rows)+10; im=Image.new('RGB',(W,H),(11,10,11)); d=ImageDraw.Draw(im); d.text((m,26),title,font=F(50),fill=(236,228,210)); d.text((m,86),sub,font=G(22),fill=(164,155,142))
    for n,bare,cards,unit,h in rows:
        for i,q in enumerate(fr):
            s=fig(n,bare,q); k=min((h-20)/s.height,(cw-24)/s.width); s=s.resize((round(s.width*k),round(s.height*k)),Image.LANCZOS); x=m+cw*i+(cw-s.width)//2; yb=y+h; l=Image.new('L',im.size,0); ImageDraw.Draw(l).ellipse([x-6,yb-16,x+s.width+6,yb+12],fill=210); im.paste((0,0,0),(0,0),l.filter(ImageFilter.GaussianBlur(9)))
            g=Image.new('L',im.size,0); ImageDraw.Draw(g).ellipse([m+cw*i+20,y+20,m+cw*(i+1)-20,yb+10],fill=26); im.paste((92,78,64),(0,0),g.filter(ImageFilter.GaussianBlur(45))); im.paste(s,(x,yb-s.height),s); c=round(cards*(1-q)); t=f'{c} {unit}'; f=F(30); ImageDraw.Draw(im).text((m+cw*i+cw/2,yb+36),t,font=f,fill=(232,222,202),anchor='mm')
        y+=h+74
    im.save(out,quality=90); print(out,im.size)
if __name__=='__main__':
    b=lambda n: f'fig/{n}_bare.png' if os.path.exists(f'fig/{n}_bare.png') else f'fig/{white(n)}.png'
    plate('out/final/health-is-paint.jpg',[('wanderer-back',b('wanderer-back'),40,'cards',430),('smith-back',b('smith-back'),40,'cards',430),('bishop',b('bishop'),60,'cards',480),('reef',b('reef'),60,'cards',250)],'Your health is your paint','Every card you lose takes a flake with it. Only two pictures are needed: painted and bare. The game blends them.')
    plate('out/final/giants-take-paint.jpg',[('apology',f"fig/{stain('apology')}.png",60,'cards',400)],'In The Hollow Dark it runs backwards','The giants are already bare. Every wound you give leaves your own colour on them.')
