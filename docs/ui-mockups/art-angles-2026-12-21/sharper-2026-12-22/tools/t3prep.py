# cut-outs -> square pictures on black, cropped the way the 3D tool wants
import sys,os
from PIL import Image
import numpy as np
os.makedirs('t3d/in',exist_ok=True)
for a in sys.argv[1:]:
    n,p=a.split('=') if '=' in a else (a,f'fig/{a}.png')
    im=Image.open(p).convert('RGBA'); al=np.array(im)[...,3]
    ys,xs=np.where(al>200); x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
    s=int(max(x1-x0,y1-y0)*1.06); cx,cy=(x0+x1)//2,(y0+y1)//2
    c=im.crop((cx-s//2,cy-s//2,cx-s//2+s,cy-s//2+s)); bg=Image.new('RGBA',c.size,(0,0,0,255)); bg.alpha_composite(c)
    bg=bg.convert('RGB'); 
    if s<1024: bg=bg.resize((1024,1024),Image.LANCZOS)
    bg.save(f't3d/in/{n}.png'); print(n,im.size,s)
