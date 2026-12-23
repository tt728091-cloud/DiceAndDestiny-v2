"""card mock-ups in the carved style, real names/costs/text"""
import sys,os,glob; sys.path.insert(0,'tools')
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance,ImageChops
from plate import F,G,fit
P='cand/parts/'; W,H=600,840
CARDS=[('k01','Nudge',8,'Change 1 die by ±1','after your first roll'),('k02','Try Again',2,'Reroll 1 die','after your first roll'),('k03','Take Stock',3,'Draw 2 cards','any time'),('k04','Steady Guard',3,'Prevent 1','before your defense roll'),('k05','Revive',7,'Revive 1 removed card','before your first roll'),('k06','Salve',5,'Remove 1 debuff stack','before your first roll'),('k07','Peel Away',7,'Remove 2 enemy buff stacks','any time'),('k08','Strip',7,'Remove 2 enemy buff stacks','after your defense roll'),
('k09','Mimic',8,'Set 1 die to match another','after your first roll'),('k10','Destiny',16,'Set up to 2 dice to any face','after your first roll'),('k11','Unmake',11,'Clear up to 2 enemy buffs','any time'),('k12','Second Wind',10,'Gain 15 energy','any time'),('k13','Reclaim',5,'Return 1 card from discard to hand','before your first roll'),('k14','Hide',0,'Hide 1','on the map'),('k15','Blood Price',0,'Sacrifice 1 card: draw 4 or gain 20 energy','before your first roll'),('k16','Shield Wall',7,'Prevent 3','before your defense roll')]
def rr(sz,box,r): m=Image.new('L',(sz[0]*2,sz[1]*2),0); ImageDraw.Draw(m).rounded_rectangle([v*2 for v in box],r*2,fill=255); return m.resize(sz,Image.LANCZOS)
def bevel(im,m,w=5,hi=70,lo=90):
    b=np.asarray(m.filter(ImageFilter.GaussianBlur(w))).astype(np.float32); gy=b-np.roll(b,-3,0); gx=b-np.roll(b,-3,1); s=(gx+gy)/60; a=np.asarray(im).astype(np.float32); k=(np.asarray(m)/255.)[...,None]; a=a+(-np.clip(-s,-1,1)[...,None]*hi*k*(s[...,None]<0)-np.clip(s,-1,1)[...,None]*lo*k*(s[...,None]>0))*-1*np.where(s[...,None]<0,-1,1)*-1; return Image.fromarray(a.clip(0,255).astype(np.uint8))
def card(art,name,cost,text,when):
    wood=ImageEnhance.Brightness(fit(Image.open(P+'t8b-rim.png').convert('RGB'),W,H)).enhance(.62); im=Image.new('RGB',(W,H),(0,0,0)); full=rr((W,H),(2,2,W-3,H-3),34); im.paste(wood,(0,0),full)
    d=ImageDraw.Draw(im); BR=(150,112,62); BD=(66,46,26)
    for i,(c,w) in enumerate(((BD,5),(BR,2))): d.rounded_rectangle([12+i,12+i,W-13-i,H-13-i],26,outline=c,width=w)
    ax=(38,104,W-38,528); a=fit(Image.open(art).convert('RGB'),ax[2]-ax[0],ax[3]-ax[1]); m=Image.new('L',a.size,0); md=ImageDraw.Draw(m); md.rounded_rectangle([0,0,a.width-1,a.height-1],14,fill=255); im.paste(a,ax[:2],m); d.rounded_rectangle([ax[0]-4,ax[1]-4,ax[2]+3,ax[3]+3],17,outline=BD,width=5); d.rounded_rectangle([ax[0]-2,ax[1]-2,ax[2]+1,ax[3]+1],15,outline=BR,width=2)
    f=F(54); 
    while f.getlength(name)>W-190: f=F(f.size-2)
    d.text((122,60),name,font=f,fill=(240,230,208),anchor='lm')
    # energy: a pot of paint seen from above
    cx,cy,r=68,62,38; d.ellipse([cx-r-6,cy-r-6,cx+r+6,cy+r+6],fill=(20,14,11)); d.ellipse([cx-r-4,cy-r-4,cx+r+4,cy+r+4],outline=BR,width=5); d.ellipse([cx-r+3,cy-r+3,cx+r-3,cy+r-3],fill=(112,14,24)); g=Image.new('L',(W,H),0); ImageDraw.Draw(g).ellipse([cx-24,cy-28,cx+10,cy-10],fill=110); im.paste((236,170,165),(0,0),g.filter(ImageFilter.GaussianBlur(6))); d=ImageDraw.Draw(im); d.text((cx,cy+1),str(cost),font=F(42),fill=(250,240,222),anchor='mm')
    # text plate: bare bone
    bx=(38,552,W-38,H-40); bone=ImageEnhance.Brightness(fit(Image.open(P+'t20-bonewhite.png').convert('RGB'),bx[2]-bx[0],bx[3]-bx[1])).enhance(.93); m=Image.new('L',bone.size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,bone.width-1,bone.height-1],14,fill=255); soft=Image.new('RGB',bone.size,(226,219,203)); im.paste(Image.blend(bone,soft,.62),bx[:2],m); d.rounded_rectangle([bx[0]-3,bx[1]-3,bx[2]+2,bx[3]+2],16,outline=BD,width=4)
    fs=56; 
    while True:
        f=F(fs); L=[]; cur=''
        for w in text.split():
            t=(cur+' '+w).strip()
            if f.getlength(t)>bx[2]-bx[0]-36: L.append(cur); cur=w
            else: cur=t
        L.append(cur)
        if len(L)*fs*1.1<168: break
        fs-=2
    y=(bx[1]+bx[3])/2-20-(len(L)-1)*fs*.54
    for l in L: d.text((W/2,y),l,font=f,fill=(38,26,22),anchor='mm'); y+=fs*1.08
    d.text((W/2,bx[3]-30),'Play '+when,font=G(29),fill=(84,62,50),anchor='mm'); return im,full
def sheet(out,ids=None,cols=8,W_=1900,title='Your cards, in the same hands',sub='Real names, costs and rules from the game. Only the pictures and the frame are new.'):
    S_=[(glob.glob(f'cand/cards/{c[0]}-*.png'),c) for c in CARDS if not ids or c[0] in ids]; S_=[(g[0],c) for g,c in S_ if g]; g=16; m=34; cw=(W_-2*m-(cols-1)*g)//cols; ch=round(cw*H/W); rows=-(-len(S_)//cols); im=Image.new('RGB',(W_,128+rows*(ch+g)+20),(11,10,11)); d=ImageDraw.Draw(im); d.text((m,26),title,font=F(50),fill=(236,228,210)); d.text((m,86),sub,font=G(22),fill=(164,155,142))
    for n,(p,c) in enumerate(S_): k,ms=card(p,*c[1:]); r,q=divmod(n,cols); im.paste(k.resize((cw,ch),Image.LANCZOS),(m+q*(cw+g),128+r*(ch+g)),ms.resize((cw,ch),Image.LANCZOS))
    im.save(out,quality=91); print(out,im.size,len(S_))
if __name__=='__main__':
    if len(sys.argv)>1: card(sys.argv[1],*CARDS[0][1:])[0].save('out/review/card.png')
    else: sheet('out/final/cards.jpg')
