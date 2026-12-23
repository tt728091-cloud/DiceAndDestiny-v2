"""Baseline: today's sprites, flat and on a true-perspective board, plus the real HUD cut from a playtest screenshot."""
import sys, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
S=Path(__file__).resolve().parent.parent; sys.path.insert(0,str(S/'tools'))
import grid
R=Path('/Users/daddymere/games/Dice-and-Destiny-v2'); AS=R/'dice-and-destiny-client/assets/battle'
W,H=1536,864
def sprite(p,h,flip=False):
    im=Image.open(p).convert('RGBA'); im=im.crop(im.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox())
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    return im.resize((max(1,round(im.width*h/im.height)),round(h)),Image.LANCZOS)
def shadow(im,cx,cy,w,h,a=150):
    l=Image.new('L',im.size,0); ImageDraw.Draw(l).ellipse([cx-w/2,cy-h/2,cx+w/2,cy+h/2],fill=a); l=l.filter(ImageFilter.GaussianBlur(9)); im.paste((0,0,0),(0,0),l)
def put(im,sp,x,y): shadow(im,x,y-4,sp.width*.8,sp.height*.13); im.paste(sp,(round(x-sp.width/2),round(y-sp.height)),sp)
def flat():
    im=Image.open(AS/'wasteland/arena.png').convert('RGB').resize((W,H),Image.LANCZOS)
    put(im,sprite(AS/'fighters/venom.png',255),470,560); put(im,sprite(AS/'fighters/blade_warden.png',400),1035,500); return im
def coeffs(dst,src):
    A=[];b=[]
    for (x,y),(u,v) in zip(dst,src): A+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]; b+=[u,v]
    return np.linalg.solve(np.array(A,float),np.array(b,float))
def board():
    P=grid.cam(); C,Rr=grid.COLS,grid.ROWS
    bg=Image.open(AS/'wasteland/arena.png').convert('RGB').resize((W,H)).filter(ImageFilter.GaussianBlur(5)); im=ImageEnhance.Brightness(bg).enhance(.32)
    t=Image.open(AS/'wasteland/arena.png').convert('RGB').crop((330,420,1290,860)).resize((1500,1050),Image.LANCZOS)
    q=[P(0,0),P(C,0),P(C,Rr),P(0,Rr)]; tex=t.transform((W,H),Image.PERSPECTIVE,coeffs(q,[(0,0),(1500,0),(1500,1050),(0,1050)]),Image.BICUBIC)
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon(q,fill=255); im.paste(tex,(0,0),m)
    d=ImageDraw.Draw(im,'RGBA'); d.polygon([P(0,Rr),P(C,Rr),P(C,Rr,-.45),P(0,Rr,-.45)],fill=(28,25,22,255))
    def tile(c,r,col): d.polygon([P(c,r),P(c+1,r),P(c+1,r+1),P(c,r+1)],fill=col)
    hx,hy=2,3
    for c in range(C):
        for r in range(Rr):
            if 0<abs(c-hx)+abs(r-hy)<=2: tile(c,r,(90,140,190,70))
    for c in range(3,6): tile(c,3,(170,50,40,95))
    for c in range(C+1): d.line([P(c,0),P(c,Rr)],fill=(15,13,12,190),width=2)
    for r in range(Rr+1): d.line([P(0,r),P(C,r)],fill=(15,13,12,190),width=2)
    F=AS/'fighters'; M=AS/'minions'
    u=lambda c,r: P(c+1,r)[0]-P(c,r)[0]
    items=[(hx+.5,hy+.72,F/'venom.png',1.75,False),(7,3.7,F/'blade_warden.png',3.1,False),(8.5,5.7,M/'silk_regent/webshoe_toad.png',1.0,False),(5.5,1.7,M/'silk_regent/shroud_grub.png',.95,False)]
    for c,r,p,hh,fl in sorted(items,key=lambda i:i[1]): x,y=P(c,r); put(im,sprite(p,hh*u(c,r),fl),x,y)
    return im
HS=Image.open(R/'docs/game-design/tactics-sandbox-playtest/14-battle-screen-four-enemies.jpg').convert('RGB')
def hud(im,foe=None):
    im=im.convert('RGB').resize((1920,1080),Image.LANCZOS); k=1.5
    def cut(b,at=None,poly=None):
        c=HS.crop(b).resize((round((b[2]-b[0])*k),round((b[3]-b[1])*k)),Image.LANCZOS); m=None
        if poly:
            m=Image.new('L',c.size,0); ImageDraw.Draw(m).polygon([((x-b[0])*k,(y-b[1])*k) for x,y in poly],fill=255)
        x,y=at or (b[0],b[1]); im.paste(c,(round(x*k),round(y*k)),m)
    cut((20,472,291,706)); cut((1013,611,1252,703)); cut((1044,61,1264,150)); cut((563,12,717,46))
    for b in ((1012,14,1058,42),(1066,14,1101,42),(1112,14,1158,42),(1169,14,1208,42),(1219,14,1252,42)): cut(b)
    cut((355,670,940,720),poly=[(356,688),(471,677),(474,677),(586,671),(588,674),(699,674),(702,673),(815,677),(818,676),(937,690),(931,720),(362,720)])
    if foe:
        from PIL import ImageFont
        d=ImageDraw.Draw(im); d.rectangle([1046*k,64*k,1231*k,84*k],fill=(12,11,11)); f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia Bold.ttf',round(14*k))
        d.text((1138*k,75*k),foe,font=f,fill=(240,216,160),anchor='mm')
    return im
if __name__=='__main__':
    a,b=flat(),board(); a.save(S/'out/today_flat.png'); b.save(S/'out/today_grid.png')
    hud(a,'Blade Warden').save(S/'out/today_flat_hud.jpg',quality=92); hud(b,'Blade Warden').save(S/'out/today_grid_hud.jpg',quality=92)
