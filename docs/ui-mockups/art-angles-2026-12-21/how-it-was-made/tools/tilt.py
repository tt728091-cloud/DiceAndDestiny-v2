"""film: tilt down from the painted fight, past the edge of the board, to the giants; a hero falls. 1280x720 24fps"""
import sys,os,subprocess; sys.path.insert(0,'tools')
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from plate import F
from poster import giant,W,H
VW,VH=1500,844; N=264; END=1110
smooth=lambda t: (lambda t: t*t*t*(t*(6*t-15)+10))(min(1,max(0,t)))
top=Image.new('RGB',(W,860),(3,3,4)); t=Image.open('bl/poster_top.png').convert('RGB').resize((W,1000),Image.LANCZOS); top.paste(t,(0,0)); a=np.asarray(top).astype(np.float32); k=np.clip((np.arange(860)-818)/26,0,1)[:,None,None]; top=Image.fromarray((a*(1-k)+np.array([3,3,4])*k).astype(np.uint8))
LY=[('chapelb',760,1310,2020,.34,False,3,.62),('ladder',800,130,2010,.36,False,3,.62),('ashwing',620,560,1880,.26,False,4,.55),('harp',560,985,1850,.26,False,4,.55),('veil',900,1180,2200,.62,False,1,.82),('weight',900,300,2230,.72,True,1,.86),('apology',1120,760,2330,1.0,False,0,1.)]
G_=[(*giant(n,h,x,yb,kk,fl,b),p) for n,h,x,yb,kk,fl,b,p in LY]
def hero(fr):
    f=Image.open('fig/wanderer-back.png').convert('RGBA'); B=Image.open('fig/wanderer-back_bare.png').convert('RGBA').resize(f.size,Image.LANCZOS); nz=np.asarray(Image.open('fig/_noise.png').convert('L').resize((max(f.size),)*2)).astype(np.float32)[:f.height,:f.width]; f0=f; al=f.getchannel('A'); q=100*fr; o=f.copy(); o.paste(B,(0,0),Image.fromarray(((nz<np.percentile(nz,q))*255).astype(np.uint8))); o.putalpha(al); o=o.crop(f0.getbbox()); return o.resize((round(o.width*300/o.height),300),Image.LANCZOS)
HS=[hero(x) for x in np.linspace(.08,1,24)]; rng=np.random.default_rng(5); FL=[(rng.normal(0,50),rng.random(),rng.uniform(1.6,5.5),rng.random()*6.28,rng.uniform(20,80),rng.integers(3)) for _ in range(260)]
xx=(np.arange(1280)/1280-.5)[None]; VG=(1-np.abs(xx)**2.6*1.5)[...,None]
FT=F(150); T_=Image.new('L',(W,VH),0); ImageDraw.Draw(T_).text((W/2,VH-150),'Dice and Destiny',font=FT,fill=255,anchor='mm')
TA=Image.new('L',(W,860),255); TA.putdata([round(255*(1-min(1,max(0,(y-826)/20)))) for y in range(860) for _ in range(W)])
S0=2.25; WY=lambda s: 700+212*max(0,s-S0)**1.27; WX=lambda s: 1010-30*(s-S0)
def frame(i):
    s=i/24; cy=END*smooth((s-1.6)/5.6); im=Image.new('RGB',(VW,VH),(3,3,4))
    for g,(x,y),p in G_: im.paste(g,(x,round(y-cy+(cy-END)*(1-p))),g)
    d=ImageDraw.Draw(im); th=s-S0
    if th>0:
        for dx,b,sz,ph,v,c in FL:
            tb=S0+b*4.4
            if s>tb and s-tb<2.4:
                u=s-tb; y=WY(tb)+v*u*1.5-cy; x=WX(tb)+dx*.55+dx*.5*u+9*np.sin(u*3+ph); a_=ph+u*4; col=[(160,26,40),(98,14,28),(205,195,180)][c]; f_=max(0,1-u/2.4)**.7; col=tuple(round(q*f_+4*(1-f_)) for q in col); z=sz*1.25; pts=[(x+z*np.cos(a_+q)*(.5+.5*abs(np.cos(u*5+ph))),y+z*np.sin(a_+q)) for q in (0,1.7,3.1,4.6)]; d.polygon(pts,fill=col)
        fr=min(23,int(th*5.6)); h=HS[fr].rotate(15+62*th,expand=True,resample=Image.BICUBIC); sc=max(.5,1-.1*th); h=h.resize((max(1,round(h.width*sc)),max(1,round(h.height*sc))),Image.LANCZOS); al=h.getchannel('A').point([round(q*min(1,max(0,(5.0-th)/1.0))) for q in range(256)]); im.paste(h,(round(WX(s)-h.width/2),round(WY(s)-cy-h.height/2)),al)
    im.paste(top,(0,round(-cy)),TA)
    tt=smooth((s-7.6)/1.6)
    if tt>0: im.paste((238,230,212),(0,0),T_.point([round(q*tt) for q in range(256)]))
    a=np.asarray(im.resize((1280,720),Image.LANCZOS)).astype(np.float32)*VG; f_=min(1,s/.6); f_*=min(1,max(0,(N-i)/16)); a+=np.random.default_rng(i).normal(0,1.6,a.shape[:2])[...,None]; return (a*f_).clip(0,255).astype(np.uint8).tobytes()
if __name__=='__main__':
    if len(sys.argv)>1:
        for i in map(int,sys.argv[1:]): Image.frombytes('RGB',(1280,720),frame(i)).save(f'out/review/tilt_{i}.png')
    else:
        from concurrent.futures import ProcessPoolExecutor
        p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','-','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart','out/video/above-and-below.mp4'],stdin=subprocess.PIPE)
        import multiprocessing as mp
        with mp.get_context('fork').Pool(8) as P:
            for b in P.imap(frame,range(N),4): p.stdin.write(b)
        p.stdin.close(); p.wait(); print('ok')
