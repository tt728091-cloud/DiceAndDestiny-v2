p='tools/mineplate.py'; s=open(p).read()
a=s.index("        for j,p in enumerate((r0"); b=s.index("        d.rectangle([x,y,x+cw-1")
s=s[:a]+'''        for j,p in enumerate((r0,f'cand/mine/{k}.png')):
            a=Image.open(p).convert('RGB'); bb=box(a,j,k); pad=.07*max(bb[2]-bb[0],bb[3]-bb[1]); bw,bh=bb[2]-bb[0]+2*pad,bb[3]-bb[1]+2*pad; s=min(w2/bw,h/bh); cx=(bb[0]+bb[2])/2; X0=cx-w2/2/s; Y1=bb[3]+pad*1.2; Y0=Y1-h/s
            bg=(74,68,62) if j==0 else a.getpixel((8,8)); src=a.crop((round(X0),round(Y0),round(X0+w2/s),round(Y1)))
            if X0<0 or Y0<0 or X0+w2/s>a.width or Y1>a.height:
                import numpy as np; q=np.asarray(a); ix=np.clip(np.arange(round(X0),round(X0)+round(w2/s)),0,a.width-1); iy=np.clip(np.arange(round(Y0),round(Y0)+round(h/s)),0,a.height-1); src=Image.fromarray(q[iy][:,ix])
            im.paste(src.resize((w2,h),Image.LANCZOS),(x+j*w2,y))
'''+s[b:]
s=s.replace("def pairs(","""def box(a,j,k):
    import numpy as np
    if j==1 and os.path.exists(f'fig/m-{k}.png'): return Image.open(f'fig/m-{k}.png').getchannel('A').point(lambda v:255 if v>90 else 0).getbbox()
    if j==1: return (0,0,a.width,a.height)
    q=np.abs(np.asarray(a).astype(int)-np.array([74,68,62])).sum(2)>30; ys=np.where(q.any(1))[0]; xs=np.where(q.any(0))[0]; return (xs[0],ys[0],xs[-1],ys[-1])
def pairs(""")
open(p,'w').write(s)
