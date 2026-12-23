"""the shaped health grid cut into the painted piece"""
import sys,os; sys.path.insert(0,'tools')
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from plate import F,G
from hexmap import bareof
def piece(n,cells,lost,aim,plates,h=760):
    A=Image.open(f'fig/{n}.png').convert('RGBA'); bb=A.getbbox(); B=Image.open(f'fig/{bareof(n)}.png').convert('RGBA').resize(A.size,Image.LANCZOS); A=A.crop(bb); B=B.crop(bb); k=h/A.height; sz=(round(A.width*k),h); A=A.resize(sz,Image.LANCZOS); B=B.resize(sz,Image.LANCZOS); c=h/cells; W=int(np.ceil(sz[0]/c)); ox=(sz[0]-W*c)/2; pad=30
    al=np.asarray(A.getchannel('A')).astype(np.float32)/255; ok={}
    for r in range(cells):
        for q in range(W):
            x0,y0=ox+q*c,r*c; s=al[int(max(0,y0)):int(y0+c),int(max(0,x0)):int(max(0,x0+c))]; ok[q,r]=s.size and s.mean()>.42
    im=Image.new('RGBA',(sz[0]+2*pad,h+2*pad)); im.alpha_composite(A,(pad,pad)); d=lambda: ImageDraw.Draw(im,'RGBA'); R=lambda q,r,i=0:(pad+ox+q*c+i,pad+r*c+i,pad+ox+(q+1)*c-i,pad+(r+1)*c-i)
    m=Image.new('L',im.size,0); md=ImageDraw.Draw(m); [md.rectangle(R(q,r),fill=255) for q,r in lost if ok.get((q,r))]; b=Image.new('RGBA',im.size); b.alpha_composite(B,(pad,pad)); im=Image.composite(b,im,m)
    L=Image.new('RGBA',im.size); ld=ImageDraw.Draw(L)
    for (q,r),v in ok.items():
        if v: x0,y0,x1,y1=R(q,r); ld.rectangle((x0,y0,x1,y1),outline=(8,5,4,235),width=4); ld.line((x0+4,y1-4,x0+4,y0+4,x1-4,y0+4),fill=(255,235,205,46),width=2)
    im.alpha_composite(L)
    for q,r in aim:
        if ok.get((q,r)): g=Image.new('RGBA',im.size); ImageDraw.Draw(g).rectangle(R(q,r,3),fill=(255,60,30,105),outline=(255,104,66,255),width=5); im.alpha_composite(g)
    for q,r,v in plates:
        if ok.get((q,r)):
            x0,y0,x1,y1=R(q,r,5); g=Image.new('RGBA',im.size); gd=ImageDraw.Draw(g); gd.rounded_rectangle((x0,y0,x1,y1),8,fill=(74,92,80,238),outline=(168,142,92,255),width=4); gd.line((x0+7,y1-8,x0+7,y0+7,x1-8,y0+7),fill=(190,214,190,120),width=2); gd.text(((x0+x1)/2,(y0+y1)/2),str(v),font=F(round(c*.62)),fill=(248,238,214),anchor='mm'); im.alpha_composite(g)
    return im,sum(map(bool,ok.values())),ok
if __name__=='__main__':
    P=[('bishop',8,[(2,2),(3,2),(3,3),(2,3),(2,4)],[(2,5),(3,5)],[(1,6,2),(2,6,2),(3,6,2),(4,6,2)],'The Hollow Bishop'),
       ('reef',5,[(4,0),(4,1),(3,1),(5,1)],[(2,3),(3,3)],[(0,3,3),(1,3,1),(6,3,2)],'Reef Breaker'),
       ('wanderer-back',8,[(2,3),(3,3),(3,4),(2,4)],[(2,5),(3,5)],[(1,4,2),(4,4,1)],'The Wanderer')]
    W,H=1900,1130; im=Image.new('RGB',(W,H),(11,10,11)); d=ImageDraw.Draw(im); d.text((34,26),'If you keep the health grid',font=F(50),fill=(236,228,210)); d.text((34,86),'The squares are cut into the piece itself. A lost square is bare, the squares being aimed at glow red, and a guard is a bronze plate with its number.',font=G(22),fill=(164,155,142)); x=40
    hs=(780,560,780); ws=[]
    out=[piece(p[0],p[1],p[2],p[3],p[4],h) for p,h in zip(P,hs)]; tot=sum(o[0].width for o in out); gap=(W-tot-60)//2; x=30
    for (o,n,ok),p in zip(out,P):
        y=1000-o.height+30; g=Image.new('L',im.size,0); ImageDraw.Draw(g).ellipse([x+20,y+20,x+o.width-20,1010],fill=34); im.paste((92,78,64),(0,0),g.filter(ImageFilter.GaussianBlur(60))); im.paste(o,(x,y),o); lost=sum(1 for q in p[2] if ok.get(q)); dd=ImageDraw.Draw(im); dd.text((x+o.width/2,1032),p[5],font=F(34),fill=(236,228,210),anchor='mm'); dd.text((x+o.width/2,1072),f'{n-lost} of {n} squares left',font=G(22),fill=(164,155,142),anchor='mm'); x+=o.width+gap
    im.save('out/final/health-grid.jpg',quality=91); print(im.size)
