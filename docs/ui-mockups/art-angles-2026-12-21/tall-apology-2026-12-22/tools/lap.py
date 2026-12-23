"""cover the undrawn skin with pieces of the drawing's own strokes, laid along the skin -> work/b2.npz"""
import time; T0=time.time(); from bk import *; from scipy.spatial import cKDTree; rng=np.random.default_rng(3)
N=4096; d=np.load('work/b1.npz'); face=d['face'].astype(np.float32); has=d['vis']|d['thru']; tex=d['tex'].astype(np.float32); m=d['m']; fl=np.load('work/flow.npz'); art=np.load('work/art3.npy').astype(np.float32); src=np.load('work/src3.npy').astype(np.float32); G=src.mean(2)
sst=lambda x,a,b:(lambda s:s*s*(3-2*s))(np.clip((x-a)/(b-a),0,1)); okw=np.where(d['vis'],sst(face,.16,.42),sst(-face,.30,.55)*d['thru']).astype(np.float32); hs=nd.uniform_filter(has.astype(np.float32),25); okw*=np.where(has,sst(hs/np.maximum(nd.uniform_filter(m.astype(np.float32),25),.05),.55,.98),0)
_,afi,P,Nn=atlas(N); todo=m&(okw<.995); iy,ix=np.where(todo); X=P[iy,ix]; Xn=Nn[iy,ix]; print('texels to draw',len(X),round(time.time()-T0,1))
# source pieces
zb,fi=dmap(V0,1280,1024,3); g=np.where(fi>=0,GF[fi],-1); fn=fnorm(V,F); fc=-(fn*(V[F].mean(1)-C)/np.linalg.norm(V[F].mean(1)-C,axis=1,keepdims=True)).sum(1); fcs=np.where(fi>=0,fc[fi],0); diff=np.abs(src-art).max(2)<14; good=(fi>=0)&(fcs>.42)&diff&(g!=5); edge=np.zeros_like(good); 
for a in (0,1): e=np.abs(np.diff(zb,axis=a))>.03; e=np.pad(e,[(0,1),(0,0)] if a==0 else [(0,0),(0,1)]); edge|=e
good&=~nd.binary_dilation(edge,iterations=5); good[:int(330*3)]&=(np.arange(3072)>560*3)[None,:]   # no long hair from the shoulders in the skin
b=cv2.GaussianBlur(G,(0,0),1.5); gx,gy=cv2.Sobel(b,cv2.CV_32F,1,0),cv2.Sobel(b,cv2.CV_32F,0,1); bl=lambda a:cv2.GaussianBlur(a,(0,0),22); xx,yy,xy=bl(gx*gx),bl(gy*gy),bl(gx*gy); th=.5*np.arctan2(2*xy,xx-yy)+np.pi/2; coh=np.hypot(xx-yy,2*xy)/(xx+yy+1e-3)
PX=1350.; A,Bb=.058,.135; hw,hl=int(A*PX/2),int(Bb*PX/2); U,Vv=np.meshgrid(np.arange(-hw,hw+1)*2.,np.arange(-hl,hl+1)*2.); el=((U/(A*PX))**2+(Vv/(Bb*PX))**2)<1
yy_,xx_=np.where(good[::6,::6]); pk=rng.permutation(len(yy_))[:14000]; cy,cx=yy_[pk]*6.,xx_[pk]*6.; bank=[];meta=[]; gdf=good.astype(np.float32)
def pick(im,u,v): u=np.clip(u,0,im.shape[1]-1.01); v=np.clip(v,0,im.shape[0]-1.01); a=u.astype(int); b_=v.astype(int); f=(u-a)[:,None]; h=(v-b_)[:,None]; return (im[b_,a]*(1-f)+im[b_,a+1]*f)*(1-h)+(im[b_+1,a]*(1-f)+im[b_+1,a+1]*f)*h
for y,x in zip(cy,cx):
    t=th[int(y),int(x)]
    if coh[int(y),int(x)]<.25: continue
    a=np.array([np.cos(t),np.sin(t)]); c_=np.array([a[1],-a[0]]); mx=(x+U*c_[0]+Vv*a[0]).astype(np.float32); my=(y+U*c_[1]+Vv*a[1]).astype(np.float32); q=cv2.remap(gdf,mx,my,1)
    if q[el].mean()<.93: continue
    bank.append(cv2.remap(b,mx,my,1)); meta.append((x,y,*a,*c_))
bank=np.array(bank,np.float32); meta=np.array(meta); print('pieces',len(bank),round(time.time()-T0,1))
if len(bank)>1600: k=rng.permutation(len(bank))[:1600]; bank,meta=bank[k],meta[k]
bt=np.array([q[el].mean() for q in bank]); print('piece tone',np.percentile(bt,[5,50,95]).round())
# where to lay them
vt=cKDTree(HV); sub=rng.permutation(len(X))[:200000]; S0=X[sub]; keep=[]; kt=np.zeros(len(S0),bool); tr0=cKDTree(S0); 
kx=P[m&(okw>.9)][::200]; dk,_=cKDTree(kx).query(S0); order=np.argsort(dk+rng.uniform(0,.01,len(S0)))
for i in order:
    if kt[i]: continue
    keep.append(i); kt[tr0.query_ball_point(S0[i],.056)]=True
pts=S0[keep]; pn=Xn[sub][keep]; print('places',len(pts),round(time.time()-T0,1))
tree=cKDTree(X); cur=np.zeros((len(X),3),np.float32); cw=np.zeros(len(X),np.float32); kw=okw[iy,ix]; kc=tex[iy,ix]; tg=fl['tone']; dr=fl['dr']
_,vi=vt.query(pts); _,vx=vt.query(X[::1],workers=-1); TX=tg[vx]
for i,(p,n0) in enumerate(zip(pts,pn)):
    t=dr[vi[i]].astype(float); t=t-n0*(t@n0); t/=np.linalg.norm(t)+1e-9; c_=np.cross(t,n0); idx=np.array(tree.query_ball_point(p,Bb*1.02)); cs=Xn[idx]@n0; idx=idx[cs>.2]; cs=np.clip(cs[cs>.2],-1,1); ang=np.arccos(cs); k=np.where(ang>1e-3,ang/np.maximum(np.sin(ang),1e-3),1.); q=X[idx]-p
    if len(idx)==0: continue
    bad=np.abs(q@n0)>.09; x=(q@c_)*k; y=(q@t)*(1+.3*(k-1)); r=(x/A)**2+(y/Bb)**2; s=(r<1)&~bad; idx,x,y,r=idx[s],x[s]*PX,y[s]*PX,r[s]
    if len(idx)<30: continue
    ss=idx[:: max(1,len(idx)//900)]; o=slice(None,None,max(1,len(idx)//900)); w0=cw[ss]+kw[ss]*3; cc=np.where(kw[ss][:,None]>.35,kc[ss],cur[ss]/np.maximum(cw[ss],1e-6)[:,None]).mean(1); on=w0>.02; tone=TX[ss].mean(); best=None
    for fx in (1,-1):
        for fy in (1,-1):
            gx_=np.clip((x[o]*fx/2+hw).round().astype(int),0,2*hw); gy_=np.clip((y[o]*fy/2+hl).round().astype(int),0,2*hl); q=bank[:,gy_,gx_]; mn=q.mean(1); ga=np.clip(tone/mn,.7,1.4); e=((mn*ga-tone)/30)**2+(np.log(ga)*1.6)**2+rng.uniform(0,.12,len(bank))
            if on.sum()>40: df=q[:,on]*ga[:,None]-cc[on]; e+=(df**2).mean(1)/45**2*1.4
            j=e.argmin()
            if best is None or e[j]<best[0]: best=(e[j],j,fx,fy,ga[j])
    _,j,fx,fy,ga=best; X0,Y0,ax,ay,bx,by=meta[j]; u=X0+x*fx*bx+y*fy*ax; v=Y0+x*fx*by+y*fy*ay; c=pick(src,u,v)*ga; w=((1-r)**2+3e-3).astype(np.float32); w=w**14; cur[idx]+=c*w[:,None]; cw[idx]+=w
print('laid',round(time.time()-T0,1)); pat=np.where(cw[:,None]>0,cur/np.maximum(cw,1e-20)[:,None],20)
# gentle form: pull the broad tone to the target
o=tex.copy(); lay=np.zeros_like(tex); lay[iy,ix]=pat
# join: strokes of both show through each other instead of a grey blend
a=okw; lk,lp=tex.mean(2),lay.mean(2); h=np.clip((a-.5)*2.2+.5+(lk-lp)/255*.9*(1-np.abs(2*a-1)),0,1); h=np.where(a>.995,1,np.where(a<.005,0,h)); out=tex*h[...,None]+lay*(1-h[...,None]); out=np.where(m[...,None],out,0)
# fill round the islands
iv=nd.distance_transform_edt(~m,return_distances=False,return_indices=True); out=out[iv[0],iv[1]]
np.savez('work/b2.npz',tex=np.clip(out,0,255).astype(np.uint8),m=m,okw=okw.astype(np.float16)); print(round(time.time()-T0,1))
