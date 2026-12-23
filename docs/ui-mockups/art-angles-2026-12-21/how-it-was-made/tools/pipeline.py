"""plate: from one painting to a piece on the board"""
import sys,os; sys.path.insert(0,'tools')
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from plate import F,G,fit
from hexmap import bareof
def on(im,w,h,bg=(38,36,38)):
    o=Image.new('RGB',(w,h),bg); bb=im.getbbox(); im=im.crop(bb); k=min(w*.86/im.width,h*.88/im.height); im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS); x,y=(w-im.width)//2,round(h*.95-im.height); o.paste(im,(x,y),im); return o
def go(n,src,out,flat,over,name):
    A=Image.open(f'fig/{n}.png').convert('RGBA'); B=Image.open(f'fig/{bareof(n)}.png').convert('RGBA').resize(A.size,Image.LANCZOS); q=np.asarray(Image.open(f'fig/{n}_d.png').resize(A.size,Image.BILINEAR)).astype(np.float32); q=q if q.ndim==2 else q[...,0]; al=A.getchannel('A'); u=q[np.asarray(al)>200]; lo,hi=np.percentile(u,1),np.percentile(u,99); Dp=Image.fromarray(((q-lo)/(hi-lo)*235+20).clip(0,255).astype(np.uint8))
    d3=Image.merge('RGBA',(*[Dp.point([round(i*c) for i in range(256)]) for c in (1,.93,.84)],al))
    nz=Image.open('fig/_noise.png').convert('L').resize((1024,1024)).crop((0,0,*[min(1024,round(1024*s/max(A.size))) for s in A.size])).resize(A.size,Image.LANCZOS); a=np.asarray(nz).astype(np.float32); t=np.percentile(a[np.asarray(al)>200],45); m=Image.fromarray(((a<t)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)); H=A.copy(); H.paste(B,(0,0),m); H.putalpha(al)
    W=2200; g=16; mg=36; c=5; w=(W-2*mg-(c-1)*g)//c; h=round(w*1.25); w2=(W-2*mg-g)//2; h2=w2*9//16; T=140; im=Image.new('RGB',(W,T+h+92+h2+92),(11,10,11)); d=ImageDraw.Draw(im); d.text((mg,26),'One painting in, one game piece out',font=F(60),fill=(236,228,210)); d.text((mg,98),f'{name}. No 3D modelling anywhere. The times are what it took on this Mac tonight.',font=G(25),fill=(164,155,142))
    S=[(fit(Image.open(src).convert('RGB'),w,h,.35),'1. The painting','about 30 seconds each'),(on(A,w,h),'2. Cut out','about 1 second'),(on(d3,w,h),'3. Depth, guessed from the picture','lets real light fall on it'),(on(B,w,h),'4. The same piece with no paint','about 30 seconds'),(on(H,w,h),'5. Any amount of damage','the two pictures, mixed by the game')]
    for i,(p,a,b) in enumerate(S): x=mg+i*(w+g); im.paste(p,(x,T)); d.text((x+2,T+h+8),a,font=F(30 if len(a)<30 else 25),fill=(232,222,202)); d.text((x+2,T+h+46),b,font=G(20),fill=(150,140,126))
    for i,(p,a,b) in enumerate([(flat,'6. Standing in a side-on fight','about 10 seconds to render here; live in the game it is instant'),(over,'7. The same piece from above','same files, camera moved')]): x=mg+i*(w2+g); y=T+h+92; im.paste(fit(Image.open(p).convert('RGB'),w2,h2),(x,y)); d.text((x+2,y+h2+8),a,font=F(32),fill=(232,222,202)); d.text((x+2,y+h2+48),b,font=G(20),fill=(150,140,126))
    im.save(out,quality=91); print(out,im.size)
go('collector','cand/carved/f14-the-collector.png','out/final/how-a-piece-is-made.jpg','bl/tw_collector_flatH.png','bl/tw_collector_overH.png','The Collector')
