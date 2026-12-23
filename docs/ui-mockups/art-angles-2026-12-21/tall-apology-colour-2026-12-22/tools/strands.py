"""Follow the bright hair lines of the drawing -> work/strands.npz (pts list in drawing pixels, brightness, width)"""
import numpy as np,cv2,time,sys; from numba import njit; from PIL import Image,ImageDraw
T0=time.time(); im=np.asarray(Image.open('../art/01-hollow-dark-1-new.png').convert('L')).astype(np.float32); H,W=im.shape; Q=2
g=cv2.resize(im,(W*Q,H*Q),interpolation=cv2.INTER_CUBIC)
hair=Image.new('L',(W*Q,H*Q),0); d=ImageDraw.Draw(hair); P=lambda *p:d.polygon([(x*Q,y*Q) for x,y in p],fill=255)
P((285,300),(395,165),(520,125),(610,140),(700,195),(745,290),(790,410),(778,410),(735,330),(660,222),(585,172),(545,215),(480,240),(452,300),(455,420),(470,560),(440,570),(425,640),(470,720),(480,1000),(530,1040),(480,1075),(420,1045),(330,1108),(200,1108),(60,1072),(75,1040),(180,1000),(195,900),(210,700),(225,560),(228,420),(245,350))
hm=np.asarray(hair)>0
def hess(s):
    b=cv2.GaussianBlur(g,(0,0),s); xx=cv2.Sobel(b,cv2.CV_32F,2,0,ksize=3); yy=cv2.Sobel(b,cv2.CV_32F,0,2,ksize=3); xy=cv2.Sobel(b,cv2.CV_32F,1,1,ksize=3); t=np.sqrt((xx-yy)**2/4+xy**2); l=(xx+yy)/2-t; a=.5*np.arctan2(2*xy,xx-yy)+0*t
    return -l*s*s, a   # ridge strength; a = direction of largest eigen (yy..) fixed below
R=np.zeros_like(g); 
for s in (1.3,2.0,3.0):
    r,_=hess(s); R=np.maximum(R,r)
R=np.maximum(R,0)
# direction from the structure tensor
b=cv2.GaussianBlur(g,(0,0),1.); gx=cv2.Sobel(b,cv2.CV_32F,1,0); gy=cv2.Sobel(b,cv2.CV_32F,0,1); B=lambda a:cv2.GaussianBlur(a,(0,0),3.2); A=.5*np.arctan2(2*B(gx*gy),B(gx*gx)-B(gy*gy))+np.pi/2; DX,DY=np.cos(A),np.sin(A)
sat=np.percentile(R[hm],97); R=np.minimum(R/sat,1)
@njit(cache=True)
def trace(R,DX,DY,HM,seeds,thr,step,maxn,sep):
    h,w=R.shape; occ=np.zeros((h,w),np.uint8); out=np.zeros((len(seeds)*0+400000,2),np.float32); st=[0]; n=0
    def_=0
    for si in range(len(seeds)):
        y0,x0=seeds[si]
        if occ[y0,x0]: continue
        tmp=np.zeros((2,maxn,2),np.float32); cnt=[0,0]
        for sd in range(2):
            x,y=float(x0),float(y0); px,py=DX[y0,x0]*(1 if sd==0 else -1),DY[y0,x0]*(1 if sd==0 else -1); weak=0
            for k in range(maxn):
                ix,iy=int(x+.5),int(y+.5)
                if ix<3 or iy<3 or ix>=w-3 or iy>=h-3 or not HM[iy,ix]: break
                if occ[iy,ix] and k>4: break
                dx,dy=DX[iy,ix],DY[iy,ix]
                if dx*px+dy*py<0: dx,dy=-dx,-dy
                if dx*px+dy*py<.55: dx,dy=px,py
                dx,dy=.45*dx+.55*px,.45*dy+.55*py; q=(dx*dx+dy*dy)**.5; dx/=q; dy/=q
                # slide onto the ridge
                best=-1.; bo=0.
                for o in range(-2,3):
                    a,b_=int(x-dy*o*.7+.5),int(y+dx*o*.7+.5); v=R[b_,a]-.03*abs(o)
                    if v>best: best=v; bo=o*.7
                x+=-dy*bo*.35; y+=dx*bo*.35
                if best<thr: weak+=1
                else: weak=0
                if weak>7: break
                tmp[sd,k,0]=x; tmp[sd,k,1]=y; cnt[sd]=k+1; x+=dx*step; y+=dy*step; px,py=dx,dy
            cnt[sd]=max(0,cnt[sd]-weak)
        m=cnt[0]+cnt[1]
        if m*step<34: continue
        if n+m>=len(out): break
        for k in range(cnt[1]-1,-1,-1): out[n]=tmp[1,k]; n+=1
        for k in range(cnt[0]): out[n]=tmp[0,k]; n+=1
        st.append(n)
        for k in range(st[-2],n):
            ix,iy=int(out[k,0]+.5),int(out[k,1]+.5)
            for a in range(-sep,sep+1):
                for b_ in range(-sep,sep+1): occ[iy+b_,ix+a]=1
    return out[:n],np.array(st)
ys,xs=np.where(hm&(R>.22)); o=np.argsort(-R[ys,xs]); seeds=np.stack([ys,xs],1)[o]
p,st=trace(R.astype(np.float32),DX.astype(np.float32),DY.astype(np.float32),hm,seeds,.10,1.5,1400,2)
L=np.diff(st)*1.5/Q; print('strands',len(L),'length px',np.percentile(L,[10,50,90,99]).round(),round(time.time()-T0,1),'s')
np.savez('work/strands.npz',p=p/Q,st=st)
ov=np.zeros((H*Q,W*Q,3),np.uint8); ov[...]=(g[...,None]*.25).clip(0,255); rng=np.random.default_rng(0)
for i in range(len(L)): c=rng.integers(90,255,3).tolist(); cv2.polylines(ov,[p[st[i]:st[i+1]].round().astype(np.int32)],False,c,1,cv2.LINE_AA)
Image.fromarray(ov[230:2230,120:1620]).save('shot/st.png')
