"""your drawings -> pieces. mineplate.py"""
import sys,os,glob; sys.path.insert(0,'tools')
from PIL import Image,ImageDraw
from plate import F,G,fit,plate
from packlist import Z2
O='out/final/'
NM=lambda k: ' '.join(w.capitalize() for w in k.replace('f-','').replace('_','-').split('-'))
def box(a,j,k):
    import numpy as np
    if j==1 and os.path.exists(f'fig/m-{k}.png'): return Image.open(f'fig/m-{k}.png').getchannel('A').point(lambda v:255 if v>90 else 0).getbbox()
    if j==1: return (0,0,a.width,a.height)
    q=np.abs(np.asarray(a).astype(int)-np.array([74,68,62])).sum(2)>30; ys=np.where(q.any(1))[0]; xs=np.where(q.any(0))[0]; return (xs[0],ys[0],xs[-1],ys[-1])
def pairs(out,title,sub,keys,cols=4,W=2400,ar=1.0,cap=34):
    keys=[k for k in keys if os.path.exists(f'cand/mine/{k}.png')]; g=22; m=36; cw=(W-2*m-(cols-1)*g)//cols; h=round(cw/2/ar*1.12); rows=-(-len(keys)//cols); top=134; H=top+rows*(h+cap+26)+m; im=Image.new('RGB',(W,H),(11,10,11)); d=ImageDraw.Draw(im); d.text((m,24),title,font=F(58),fill=(236,228,210)); d.text((m,92),sub,font=G(24),fill=(164,155,142))
    for n,k in enumerate(keys):
        r,c=divmod(n,cols); x=m+c*(cw+g); y=top+r*(h+cap+26); r0=f'refs/mine/{k[2:] if k.startswith("f-") else k}.png'; w2=cw//2
        for j,p in enumerate((r0,f'cand/mine/{k}.png')):
            a=Image.open(p).convert('RGB'); bb=box(a,j,k); pad=.07*max(bb[2]-bb[0],bb[3]-bb[1]); bw,bh=bb[2]-bb[0]+2*pad,bb[3]-bb[1]+2*pad; s=min(w2/bw,h/bh); cx=(bb[0]+bb[2])/2; X0=cx-w2/2/s; Y1=bb[3]+pad*1.2; Y0=Y1-h/s
            bg=(74,68,62) if j==0 else a.getpixel((8,8)); src=a.crop((round(X0),round(Y0),round(X0+w2/s),round(Y1)))
            if X0<0 or Y0<0 or X0+w2/s>a.width or Y1>a.height:
                import numpy as np; q=np.asarray(a); ix=np.clip(np.arange(round(X0),round(X0)+round(w2/s)),0,a.width-1); iy=np.clip(np.arange(round(Y0),round(Y0)+round(h/s)),0,a.height-1); src=Image.fromarray(q[iy][:,ix])
            im.paste(src.resize((w2,h),Image.LANCZOS),(x+j*w2,y))
        d.rectangle([x,y,x+cw-1,y+h-1],outline=(46,40,36)); d.text((x+2,y+h+6),NM(k),font=F(cap),fill=(232,222,202))
    im.save(O+out,quality=88); print(out,im.size,len(keys))
def main():
    al=sorted(os.path.basename(p)[:-4] for p in glob.glob('cand/mine/*.png') if '.tmp' not in p); fs=[k for k in al if k.startswith('f-')]; ms=[k for k in al if not k.startswith('f-')]
    if fs: pairs('your-fighters-carved.jpg','Your 23 fighters, carved','Left: the drawing in the game today. Right: the same drawing turned into a piece, in one step.',fs)
    for i in range(0,len(ms),24): pairs(f'your-minions-carved-{i//24+1}.jpg','Your minions, carved','Left: the drawing in the game today. Right: the same drawing turned into a piece, in one step.',ms[i:i+24])
    pk=[k for k in Z2 if os.path.exists(f'bl/pk_{k}_eye.png')]
    for k in pk:
        for v in ('eye','top'):
            o=f'out/scenes/pack-{k}-{v}.jpg'; i=f'bl/pk_{k}_{v}.png'
            if not os.path.exists(o) or os.path.getmtime(o)<os.path.getmtime(i): Image.open(i).convert('RGB').save(o,quality=90)
    for v,t in (('eye','Your fighters and their minions, face to face'),('top','Your fighters and their minions, on the grid')):
        for i in range(0,len(pk),12): plate(O+f'packs-{v}-{i//12+1}.jpg',t,[(f'bl/pk_{k}_{v}.png',Z2[k][0]) for k in pk[i:i+12]],3,16/9,2400,cap=36)
if __name__=='__main__': main()
