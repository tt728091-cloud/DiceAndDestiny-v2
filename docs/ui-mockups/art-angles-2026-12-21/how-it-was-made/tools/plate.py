"""plate(out,title,items,cols,ar,W): clean named contact sheet. item=(path,caption[,sub])"""
import sys,os
from PIL import Image,ImageDraw,ImageFont
F=lambda s,i=0: ImageFont.truetype('/System/Library/Fonts/Supplemental/Baskerville.ttc',s,index=i)
G=lambda s: ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc',s)
def fit(im,w,h,cy=.45):
    k=max(w/im.width,h/im.height); im=im.resize((max(w,round(im.width*k)),max(h,round(im.height*k))),Image.LANCZOS); x=(im.width-w)//2; y=round((im.height-h)*cy); return im.crop((x,y,x+w,y+h))
def plate(out,title,items,cols=5,ar=4/5,W=1900,sub=None,q=88,cap=30,cy=.45):
    items=[i for i in items if os.path.exists(i[0])]; g=16; m=34; cw=(W-2*m-(cols-1)*g)//cols; ch=round(cw/ar); rows=-(-len(items)//cols); ct=cap+(26 if any(len(i)>2 for i in items) else 0)+18; top=(118 if sub else 92) if title else m
    H=top+rows*(ch+ct)+(rows-1)*6+m-10; im=Image.new('RGB',(W,H),(11,10,11)); d=ImageDraw.Draw(im)
    if title: d.text((m,26),title,font=F(50),fill=(236,228,210)); 
    if title and sub: d.text((m,84),sub,font=G(22),fill=(164,155,142))
    for n,it in enumerate(items):
        r,c=divmod(n,cols); last=len(items)-r*cols; off=(cols-last)*(cw+g)//2 if last<cols and rows>1 else 0; x=m+c*(cw+g)+off; y=top+r*(ch+ct+6); im.paste(fit(Image.open(it[0]).convert('RGB'),cw,ch,it[3] if len(it)>3 else cy),(x,y)); d.rectangle([x,y,x+cw-1,y+ch-1],outline=(46,40,36))
        t=it[1]; f=F(cap); 
        while f.getlength(t)>cw and f.size>14: f=F(f.size-1)
        d.text((x+2,y+ch+8),t,font=f,fill=(232,222,202))
        if len(it)>2 and it[2]: 
            s=it[2]; fs=G(19)
            while fs.getlength(s)>cw and fs.size>12: fs=G(fs.size-1)
            d.text((x+2,y+ch+12+cap),s,font=fs,fill=(158,148,136))
    os.makedirs(os.path.dirname(out) or '.',exist_ok=True); im.save(out,quality=q); print(out,im.size,len(items))
