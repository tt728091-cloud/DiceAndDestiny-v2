"""pictures cut from the drawing (ink, see-through, colour) and a quilt of its own strokes for the sides nobody drew. S=2: two picture dots per drawing dot"""
import sys; sys.path[:0]=['bm','tools']; from cam import *; from mesh2 import *; from traced import *; from PIL import Image; import cv2
S=2; INK=np.asarray(Image.open('../art/ink.png').convert('RGB')).astype(np.float32); MA=np.load('../art/M.npy').astype(np.float32); G=INK.mean(2)
_c=np.asarray(Image.open('../art/colour.png').convert('RGBA')).astype(np.float32); _a=_c[...,3:]/255; _w=cv2.GaussianBlur(_a,(0,0),2.5)[...,None]+1e-3; _f=cv2.GaussianBlur(_c[...,:3]*_a,(0,0),2.5)/_w; _c=_c[...,:3]*_a+_f*(1-_a); _c=cv2.copyMakeBorder(_c,20,20,20,20,cv2.BORDER_REPLICATE); COL=cv2.resize(_c,(3882,3882),interpolation=cv2.INTER_CUBIC).clip(0,255)
from numba import njit,prange
@njit(parallel=True,cache=True)
def _bil(im,x,y,o):
    H,W,Cc=im.shape
    for i in prange(len(x)):
        a=min(max(x[i],0.),W-1.001); b=min(max(y[i],0.),H-1.001); p=int(a); q=int(b); u=a-p; v=b-q
        for c in range(Cc): o[i,c]=(im[q,p,c]*(1-u)+im[q,p+1,c]*u)*(1-v)+(im[q+1,p,c]*(1-u)+im[q+1,p+1,c]*u)*v
def samp(im,x,y):
    im=np.asarray(im,np.float32); x,y=np.broadcast_arrays(np.asarray(x,np.float64),np.asarray(y,np.float64)); k=im.ndim==2; o=np.zeros((x.size,1 if k else im.shape[2]),np.float32); _bil(np.ascontiguousarray(im[...,None] if k else im),(x*S-.5).ravel(),(y*S-.5).ravel(),o); return o.reshape(x.shape) if k else o.reshape(x.shape+(im.shape[2],))
_mm=np.load('work/maskmap.npz'); FULL=_mm['full']; 
def strip_poly(p,g=0.):
    p=np.array(p,float); a,b=p[:,:2],p[:,2:]; d=b-a; d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; return np.r_[a-d*g,(b+d*g)[::-1]]
def refine():
    """every ribbon with more points, its edges pushed out to where the drawn cloth really ends"""
    al=cv2.resize(MA,(1941,1941),interpolation=cv2.INTER_AREA)>.35; own=np.zeros((1941,1941),np.int16); own[FULL]=99; al2=al.copy(); out={}
    for v in B.values():
        for x,y,w,h,a in v: cv2.ellipse(own,(int(x),int(y)),(int(w+2),int(h+2)),a,0,360,99,-1)
    for i,(k,p) in enumerate(R.items()): cv2.fillPoly(own,[np.round(strip_poly(p,2.)).astype(np.int32)],i+1)
    for i,(k,p) in enumerate(R.items()):
        p=np.array(p,float); fr=np.linspace(0,1,len(p)); q=[];g=[]
        for a,b,fa,fb in zip(p[:-1],p[1:],fr[:-1],fr[1:]):
            n=max(1,int(round(np.linalg.norm((b-a)[:2]+(b-a)[2:])/2/14)))
            for j in range(n): q.append(a+(b-a)*j/n); g.append(fa+(fb-fa)*j/n)
        q.append(p[-1]); g.append(1.); q=np.array(q); d=q[:,2:]-q[:,:2]; d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; e=np.zeros((len(q),2))
        for j in range(len(q)):
            for sd,(c,dr) in enumerate(((q[j,:2],-d[j]),(q[j,2:],d[j]))):
                for r in range(0,17):
                    x,y=(c+dr*r).astype(int); x,y=np.clip([x,y],0,1940)
                    if not al[y,x]: e[j,sd]=r; break
                    if own[y,x] not in (0,i+1): break
        e=nd.gaussian_filter1d(nd.maximum_filter1d(e,3,axis=0),.8,axis=0); q[:,:2]-=d*e[:,:1]; q[:,2:]+=d*e[:,1:]; out[k]=(q,np.array(g))
    return out
REF=refine(); R={k:v[0] for k,v in REF.items()}
ORDER=['c1','c2','h1','h2','tc','r4','r5b','r7','t3','r6b','r1','r2','r3','tl','r5','cr','cl','r6','s1']   # back to front
OWN=np.full((1941,1941),-1,np.int16); OWN[cv2.resize(MA,(1941,1941),interpolation=cv2.INTER_AREA)>.3]=0; NAMES=['body']
def _pp(m,p): cv2.fillPoly(m,[np.round(np.asarray(p)*16).astype(np.int32)],1,shift=4); return m>0
for k in ORDER: NAMES.append(k); OWN[_pp(np.zeros((1941,1941),np.uint8),strip_poly(R[k],3.))]=len(NAMES)-1
NAMES.append('tail1'); OWN[_pp(np.zeros((1941,1941),np.uint8),strip_poly(TAIL['r1'],2.))]=len(NAMES)-1
NAMES.append('mask'); OWN[FULL]=len(NAMES)-1; NAMES.append('bead'); BE=np.zeros((1941,1941),np.uint8)
for v in B.values():
    for x,y,w,h,a in v: cv2.ellipse(BE,(int(x*16),int(y*16)),(int((w+1.)*16),int((h+1.)*16)),a,0,360,1,-1,cv2.LINE_8,4)
RODS=dict(near=[(923,352),(923,448),5.],chin=[(747,659),(745,738),5.],far1=[(592,586),(594,612),5.5],far2=[(594,653),(596,686),5.],pin=[(883,352),(949,324),10.],neck2=[(335,1546),(341,1562),7.])
for a,b,w in RODS.values(): cv2.line(BE,tuple(int(q*16) for q in a),tuple(int(q*16) for q in b),1,int(w*2+1),cv2.LINE_8,4)
LOOP=(910,316,941,364); BE[318:364,911:940]=1; OWN[BE>0]=len(NAMES)-1
# black gaps that are drawn but not cut out: only in ribbons and the loose hem
_b=cv2.GaussianBlur(G,(0,0),4.5)[::2,::2]; _d=(_b<13)&(OWN>0)&(OWN<len(NAMES)-2); _l,_n=nd.label(nd.binary_opening(_d,iterations=2)); _s=np.bincount(_l.ravel()); GAP=(_s[_l]>110)&(_l>0); GAP=nd.binary_dilation(GAP,iterations=2)&(cv2.GaussianBlur(G,(0,0),2.)[::2,::2]<26)
_t=cv2.GaussianBlur(G,(0,0),2.); ALPHA=np.clip((MA-.35)/.4,0,1)*(1-cv2.resize(GAP.astype(np.float32),(3882,3882),interpolation=cv2.INTER_LINEAR)); 
# the thin empty rim round the figure: keep only where there is ink close by
_ink=cv2.GaussianBlur((G>42).astype(np.float32),(0,0),2.2); ALPHA=np.where(MA<.995,ALPHA*np.clip(_ink*9-.35,0,1),ALPHA).astype(np.float32)
def quilt(boxes,H,W,seed=0,bl=110,ov=34,turn=None,flip=True,tone=None,clean=0.):
    """a new sheet H x W (picture dots) stitched from pieces of the drawing inside boxes (drawing dots), each join hidden along the least visible path"""
    r=np.random.default_rng(seed); src=[]
    for x0,y0,x1,y1 in boxes:
        a=np.dstack([INK[y0*S:y1*S,x0*S:x1*S].mean(2),COL[y0*S:y1*S,x0*S:x1*S]]); src.append(a if turn is None else np.rot90(a,turn).copy())
        if flip: src.append(src[-1][:,::-1].copy())
    src=[q for q in src if min(q.shape[:2])>bl]; st=bl-ov; ny,nx=int(np.ceil((H-ov)/st)),int(np.ceil((W-ov)/st)); O=np.zeros((ny*st+ov,nx*st+ov,4),np.float32)
    def cut(e):
        c=e.copy(); 
        for i in range(1,len(c)): p=np.pad(c[i-1],1,constant_values=1e9); c[i]+=np.minimum(np.minimum(p[:-2],p[1:-1]),p[2:])
        j=int(c[-1].argmin()); o=np.zeros(len(c),int); o[-1]=j
        for i in range(len(c)-2,-1,-1): a=max(0,j-1); j=a+int(c[i,a:j+2].argmin()); o[i]=j
        return o
    for i in range(ny):
        for j in range(nx):
            y,x=i*st,j*st; best=None; old=O[y:y+bl,x:x+bl,0]
            for _ in range(140):
                q=src[r.integers(len(src))]; a=r.integers(q.shape[0]-bl+1); b=r.integers(q.shape[1]-bl+1); p=q[a:a+bl,b:b+bl]; e=clean*1e4*max(0.,(cv2.blur(p[...,0],(9,9))<13).mean()-.02)
                if i: e+=((p[:ov,:,0]-old[:ov])**2).mean()
                if j: e+=((p[:,:ov,0]-old[:,:ov])**2).mean()
                if best is None or e<best[0]: best=(e,p)
            p=best[1]; m=np.ones((bl,bl),np.float32)
            if j: c=cut((p[:,:ov,0]-old[:,:ov])**2); m*=(np.arange(bl)[None,:]>=c[:,None])
            if i: c=cut(((p[:ov,:,0]-old[:ov])**2).T); m*=(np.arange(bl)[:,None]>=c[None,:])
            m=cv2.GaussianBlur(m,(0,0),.8)[...,None]; O[y:y+bl,x:x+bl]=O[y:y+bl,x:x+bl]*(1-m)+p*m
    O=O[:H,:W]
    if tone is not None: O[...,0]*=tone/max(1.,O[...,0].mean())
    return np.repeat(O[...,:1],3,2),O[...,1:]
if __name__=='__main__':
    c=np.random.default_rng(3).integers(60,255,(len(NAMES)+1,3)); c[-1]=0; c[0]=90; o=(c[OWN]*.6+INK[::2,::2]*.4); al=ALPHA[::2,::2]; o[(al<.5)]=np.array([0,0,60])
    Image.fromarray(o.clip(0,255).astype(np.uint8)).save('shot/own.png'); print(len(NAMES),NAMES)
    q=[quilt(b,500,560,1)[0] for b in ([(1010,430,1110,640),(1090,430,1190,600)],[(840,460,905,560),(950,450,1000,560)],[(660,90,760,180),(640,280,700,350),(760,240,840,300)],[(780,480,850,560),(500,420,560,520),(800,250,890,330)],[(960,110,1080,190),(1040,230,1180,310)],[(1160,640,1330,740)])]; Image.fromarray(np.vstack([np.hstack(q[:3]),np.hstack(q[3:])]).clip(0,255).astype(np.uint8)).save('shot/quilt.png')
