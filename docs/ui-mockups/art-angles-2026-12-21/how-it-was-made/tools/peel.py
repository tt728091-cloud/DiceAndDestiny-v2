"""peel(name, frac) : painted figure with a share of its paint gone. Uses only two pictures: painted + bare, lined up."""
import numpy as np,cv2,os
from PIL import Image
from scipy import ndimage as nd
_c={}
def align(A,B):
    ga=cv2.cvtColor(A,cv2.COLOR_RGB2GRAY); gb=cv2.cvtColor(B,cv2.COLOR_RGB2GRAY); ga=cv2.Laplacian(cv2.GaussianBlur(ga,(0,0),2),cv2.CV_32F); gb=cv2.Laplacian(cv2.GaussianBlur(gb,(0,0),2),cv2.CV_32F); M=np.eye(2,3,dtype=np.float32)
    try: cc,M=cv2.findTransformECC(np.abs(ga),np.abs(gb),M,cv2.MOTION_AFFINE,(3,80,1e-5),None,5)
    except cv2.error: cc=0
    return cc,M
def pair(p,h):
    k=(p,h)
    if k not in _c:
        A=np.asarray(Image.open(p).convert('RGB')); B=np.asarray(Image.open(h).convert('RGB').resize((A.shape[1],A.shape[0]))); cc,M=align(A,B); B=cv2.warpAffine(B,M,(A.shape[1],A.shape[0]),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE); _c[k]=(A.astype(np.float32),B.astype(np.float32),cc,M)
    return _c[k]
def noise(h,w,seed=5):
    r=np.random.default_rng(seed); n=sum(nd.zoom(r.random((h//s+3,w//s+3)),s,order=1)[:h,:w]*g for s,g in ((150,1.1),(60,.9),(24,.55),(9,.25)))
    # angular chips: snap to cells
    ch=np.stack([r.random(h*w//420)*h,r.random(h*w//420)*w],1); from_=nd.distance_transform_edt; pt=np.ones((h,w),bool); pt[ch[:,0].astype(int),ch[:,1].astype(int)]=False; idx=nd.distance_transform_edt(pt,return_distances=False,return_indices=True); return .3*n+.7*n[tuple(idx)]
def peel(p,h,frac,seed=5,mask=None):
    A,B,cc,M=pair(p,h); H,W=A.shape[:2]; n=noise(H,W,seed); m=mask if mask is not None else np.ones((H,W),bool); th=np.quantile(n[m],frac) if frac>0 else -9
    k=np.clip((th-n)*170+.5,0,1); k=1. if frac>=1 else k
    if frac>=1: return B.copy()
    if frac<=0: return A.copy()
    e=np.clip(cv2.GaussianBlur(k.astype(np.float32),(0,0),.8),0,1); sh=np.clip(cv2.GaussianBlur((1-k).astype(np.float32),(0,0),3)-(1-k),0,1)
    lip=(np.roll(e,-2,0)-np.roll(e,2,0)); out=A*(1-e[...,None])+B*e[...,None]*(1-.55*sh[...,None]); return np.clip(out+lip[...,None]*26*(1-e[...,None]),0,255)
def bare_fig(name,p,h):
    """fig/<name>_bare.png : the bare picture lined up with the painted cut-out"""
    B=pair(p,h)[1]; f=Image.open(f'fig/{name}.png').convert('RGBA'); b=Image.fromarray(np.clip(B,0,255).astype(np.uint8)).resize(f.size,Image.LANCZOS); b=b.convert('RGBA'); b.putalpha(f.getchannel('A')); b.save(f'fig/{name}_bare.png')
def noise_tex(n=1024):
    """chips whose share is the same everywhere: ranked inside a sliding window"""
    z=noise(n,n,9); z=z-nd.gaussian_filter(z,60); sd=np.sqrt(nd.gaussian_filter(z*z,60)); z=z/sd; r=np.argsort(np.argsort(z.ravel())).reshape(n,n)/(n*n)
    Image.fromarray((r*255).astype(np.uint8)).save('fig/_noise.png')
    for t in (.25,.5,.75): b=nd.uniform_filter((r<t).astype(np.float32),340)[200:-200:40,200:-200:40]; print('share at',t,round(b.min(),2),'-',round(b.max(),2))
if __name__=='__main__':
    rows=[]
    for hero in ('wanderer','smith','reader'):
        p,h=f'cand/facings/{hero}-back.png',f'cand/under/{hero}-back-hollow.png'; a=np.asarray(Image.open(f'fig/{hero}-back.png'))[...,3]>128; print(hero,'match',round(pair(p,h)[2],3),np.round(pair(p,h)[3],3).tolist()); al=np.asarray(Image.open(f'fig/{hero}-back.png').resize((1024,1280)))[...,3]>128
        rows.append(np.hstack([peel(p,h,f,mask=al)[100:1240,110:914] for f in (0,.15,.35,.55,.75,.9,1)]))
    Image.fromarray(np.vstack(rows).astype(np.uint8)).resize((7*804//3,3*1140//3)).save('out/review/peel.jpg',quality=92); noise_tex(); [bare_fig(k+'-back',f'cand/facings/{k}-back.png',f'cand/under/{k}-back-hollow.png') for k in ('wanderer','smith','reader')]
