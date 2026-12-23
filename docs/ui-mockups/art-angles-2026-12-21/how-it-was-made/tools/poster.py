"""the whole idea in one picture, from the real pieces: painted fight above, bare giants below"""
import sys,os; sys.path.insert(0,'tools')
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance,ImageChops
from plate import F,G
W,H=1500,2200
def top():
    from twoways import way,FIGHTS
    c=way('flatH',**{**FIGHTS['cairn'],'props':[('p26-standing-stones',9.6,1.0,1.8),('p24-gate',.2,1.0,1.9)]}); cam=[0,3.2,19.5,[0,-.2,1.25]]
    c.update(res=[1500,1000],camera=[[1,*cam],[90,*cam]],bd_h=15,bd_w=34); from battle import render; render('poster_top',**c)
def giant(n,h,x,yb,k,flip=False,blur=0):
    im=Image.open(f'fig/{n}.png').convert('RGBA'); im=im.crop(im.getbbox()); im=im.resize((round(im.width*h/im.height),h),Image.LANCZOS)
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    a=np.asarray(im).astype(np.float32); g=a[...,:3].mean(-1,keepdims=True); rgb=g*np.array([.98,.99,1.03])*.9+a[...,:3]*.1; rgb=(rgb/255)**1.15*255; yy=np.linspace(1,0,h)[:,None,None]; rgb*=k*(.12+.95*yy**1.6); a[...,:3]=rgb.clip(0,255); al=a[...,3:]*np.clip((np.linspace(1,0,h)[:,None,None])*3.2,0,1); a[...,3:]=al; im=Image.fromarray(a.astype(np.uint8))
    return (im.filter(ImageFilter.GaussianBlur(blur)) if blur else im),(round(x-im.width/2),yb-h)
def make(out='out/final/above-and-below.jpg',title=True):
    im=Image.new('RGB',(W,H),(3,3,4)); t=Image.open('bl/poster_top.png').convert('RGB').resize((W,1000),Image.LANCZOS); im.paste(t,(0,0))
    # fade the lower part of the table into black
    m=Image.new('L',(W,H),0); a=np.zeros((H,W),np.float32); yy=np.arange(H)[:,None]; a[:]=np.clip((yy-818)/26,0,1); im=Image.composite(Image.new('RGB',(W,H),(3,3,4)),im,Image.fromarray((a*255).astype(np.uint8)))
    L=[('chapelb',760,1310,2020,.34,False,3),('ladder',800,130,2010,.36,False,3),('ashwing',620,560,1880,.26,False,4),('harp',560,985,1850,.26,False,4),('veil',900,1180,2200,.62,False,1),('weight',900,300,2230,.72,True,1),('apology',1120,760,2330,1.0,False,0)]
    for n,h,x,yb,k,fl,b in L:
        if os.path.exists(f'fig/{n}.png'): g,p=giant(n,h,x,yb,k,fl,b); im.paste(g,p,g)
    # one falling hero, paint coming off
    f=Image.open('fig/wanderer-back.png').convert('RGBA'); B=Image.open('fig/wanderer-back_bare.png').convert('RGBA').resize(f.size,Image.LANCZOS); al=f.getchannel('A'); nz=np.asarray(Image.open('fig/_noise.png').convert('L').resize((max(f.size),)*2)).astype(np.float32)[:f.height,:f.width]; mk=Image.fromarray(((nz<np.percentile(nz,48))*255).astype(np.uint8)); f.paste(B,(0,0),mk); f.putalpha(al); f=f.crop(f.getbbox()); f=f.resize((round(f.width*250/f.height),250),Image.LANCZOS).rotate(128,expand=True,resample=Image.BICUBIC); px,py=1030,1010; im.paste(f,(px,py),f)
    r=np.random.default_rng(4); d=ImageDraw.Draw(im)
    for i in range(150):
        u=r.random()**.8; x=px+f.width/2+r.normal(0,34+u*60); y=py+90-u*330+r.normal(0,20); s=r.uniform(1.5,6); th=r.random()*6.28; pts=[(x+s*np.cos(th+q)*r.uniform(.6,1.3),y+s*np.sin(th+q)*r.uniform(.5,1.2)) for q in (0,1.7,3.1,4.6)]; c=[(150,24,38),(92,14,26),(196,186,170)][r.integers(3)]; d.polygon(pts,fill=c)
    if title:
        f1=F(150); s='Dice and Destiny'; d.text((W/2,H-150),s,font=f1,fill=(238,230,212),anchor='mm',stroke_width=0)
    v=np.ones((H,W),np.float32); xx=(np.arange(W)/W-.5)[None]; v*=1-np.abs(xx)**2.6*1.5; im=Image.fromarray((np.asarray(im).astype(np.float32)*v[...,None]).clip(0,255).astype(np.uint8)); im.save(out,quality=92); print(out,im.size)
if __name__=='__main__':
    if 'top' in sys.argv: top()
    make(); make('out/final/above-and-below-no-title.jpg',False)
