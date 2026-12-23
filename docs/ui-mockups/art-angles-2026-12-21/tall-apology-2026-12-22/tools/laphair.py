"""the dark body of hair: the drawing on its front, the drawing's own locks laid round the rest -> work/sh2.npz"""
import time; T0=time.time(); from bk import *; from scipy.spatial import cKDTree; rng=np.random.default_rng(4)
N=2048; sh=np.load('work/shell.npz'); SV,SF,SU,SN=sh['v'].astype(float),sh['f'].astype(np.int64),sh['uv'],sh['n'].astype(float); art=np.load('work/art3.npy').astype(np.float32); G=art.mean(2); hr=np.load('work/hair.npz'); st=hr['st']; hp=hr['p'].astype(float)
m,afi,P,Nn=atlas(N,SV,SF,SU,SN); allv=np.concatenate([V,SV]); allf=np.concatenate([F,SF+len(V)]); u,z=proj(allv); zb,fi,_=ras(u*3,z,allf,3840,3072); shp=(fi>=len(F))
uv,zz=proj(P); face=-(Nn*(P-C)/np.linalg.norm(P-C,axis=2,keepdims=True)).sum(2); zi=cv2.remap(np.where(fi>=0,zb,0).astype(np.float32),(uv[...,0]*3-.5).astype(np.float32),(uv[...,1]*3-.5).astype(np.float32),0); vis=m&(face>0)&(abs(zz-zi)<.03)
inside=cv2.remap(nd.binary_erosion(shp,iterations=4).astype(np.float32),(uv[...,0]*3-.5).astype(np.float32),(uv[...,1]*3-.5).astype(np.float32),1); sst=lambda x,a,b:(lambda s:s*s*(3-2*s))(np.clip((x-a)/(b-a),0,1)); okw=(vis*sst(face,.12,.4)*np.clip(inside,0,1)).astype(np.float32); tex=samp(art,uv*3); print('front',(okw>.5).sum()/m.sum())
okw*=1-sst(uv[...,0],392,408)*sst(uv[...,1],1016,1030); okw*=1-sst(uv[...,1],1058,1070); okw*=np.where((uv[...,0]<262)|(uv[...,0]>425),sst(face,.35,.6),1); tex*=1.
# nothing of the stone, man, hand or cane in the hair
# direction of the locks
tg=np.zeros_like(hp)
for a,b in zip(st[:-1],st[1:]): t=np.gradient(hp[a:b],axis=0); tg[a:b]=t/(np.linalg.norm(t,axis=1,keepdims=True)+1e-9)
tg*=np.where(tg[:,1:2]>0,-1,1); tr=cKDTree(hp)
b=cv2.GaussianBlur(G,(0,0),1.5); gx,gy=cv2.Sobel(b,cv2.CV_32F,1,0),cv2.Sobel(b,cv2.CV_32F,0,1); bl=lambda a:cv2.GaussianBlur(a,(0,0),22); xx,yy,xy=bl(gx*gx),bl(gy*gy),bl(gx*gy); th=.5*np.arctan2(2*xy,xx-yy)+np.pi/2; coh=np.hypot(xx-yy,2*xy)/(xx+yy+1e-3); tone=cv2.GaussianBlur(G,(0,0),20)
pm=Image.new('L',(1024,1280)); d=ImageDraw.Draw(pm); d.polygon([(246,400),(290,325),(360,345),(415,400),(436,520),(432,700),(438,960),(240,980),(240,600)],fill=255); good=(cv2.resize(np.asarray(pm),(3072,3840))>128); good&=tone>66; gdf=good.astype(np.float32)
PX=1350.; A,Bb=.055,.17; hw,hl=int(A*PX/2),int(Bb*PX/2); U,Vv=np.meshgrid(np.arange(-hw,hw+1)*2.,np.arange(-hl,hl+1)*2.); el=((U/(A*PX))**2+(Vv/(Bb*PX))**2)<1; yy_,xx_=np.where(good[::6,::6]); pk=rng.permutation(len(yy_))[:6000]; bank=[];meta=[]
def pick(im,u,v): u=np.clip(u,0,im.shape[1]-1.01); v=np.clip(v,0,im.shape[0]-1.01); a=u.astype(int); b_=v.astype(int); f=(u-a)[:,None]; h=(v-b_)[:,None]; return (im[b_,a]*(1-f)+im[b_,a+1]*f)*(1-h)+(im[b_+1,a]*(1-f)+im[b_+1,a+1]*f)*h
for y,x in zip(yy_[pk]*6.,xx_[pk]*6.):
    t=th[int(y),int(x)]; a=np.array([np.cos(t),np.sin(t)]); a=a if a[1]>0 else -a; c_=np.array([a[1],-a[0]]); mx=(x+U*c_[0]+Vv*a[0]).astype(np.float32); my=(y+U*c_[1]+Vv*a[1]).astype(np.float32)
    if cv2.remap(gdf,mx,my,1)[el].mean()<.93: continue
    bank.append(cv2.remap(b,mx,my,1)); meta.append((x,y,*a,*c_))
bank=np.array(bank,np.float32)[:1300]; meta=np.array(meta)[:1300]; bt=np.array([q[el].mean() for q in bank]); print('locks',len(bank),np.percentile(bt,[5,50,95]).round(),round(time.time()-T0,1))
todo=m&(okw<.995); iy,ix=np.where(todo); X=P[iy,ix]; Xn=Nn[iy,ix]; sub=rng.permutation(len(X))[:120000]; S0=X[sub]; t0=cKDTree(S0); kt=np.zeros(len(S0),bool); keep=[]; dk,_=cKDTree(P[m&(okw>.9)][::50]).query(S0)
for i in np.argsort(dk+rng.uniform(0,.01,len(S0))):
    if not kt[i]: keep.append(i); kt[t0.query_ball_point(S0[i],.06)]=True
pts=S0[keep]; pn=Xn[sub][keep]; tree=cKDTree(X); cur=np.zeros((len(X),3),np.float32); cw=np.zeros(len(X),np.float32); kw=okw[iy,ix]; kc=tex[iy,ix]; print('places',len(pts))
for p,n0 in zip(pts,pn):
    dd,jj=tr.query(p,k=24); t=(tg[jj]/(dd[:,None]+.01)).sum(0); t/=np.linalg.norm(t)+1e-9; kd=np.clip((p[1]-1.3)/.2,0,1); t=t*(1-.75*kd)+np.array([-.35,-1.,.1])*.75*kd; t=t-n0*(t@n0); t/=np.linalg.norm(t)+1e-9; c_=np.cross(t,n0); idx=np.array(tree.query_ball_point(p,Bb*1.02)); cs=Xn[idx]@n0; idx=idx[cs>.1]; cs=np.clip(cs[cs>.1],-1,1); ang=np.arccos(cs); k=np.where(ang>1e-3,ang/np.maximum(np.sin(ang),1e-3),1.); q=X[idx]-p; x=(q@c_)*k; y=q@t; r=(x/A)**2+(y/Bb)**2; s=(r<1)&(abs(q@n0)<.1); idx,x,y,r=idx[s],x[s]*PX,y[s]*PX,r[s]
    if len(idx)<30: continue
    o=slice(None,None,max(1,len(idx)//900)); ss=idx[o]; w0=cw[ss]+kw[ss]*3; cc=np.where(kw[ss][:,None]>.35,kc[ss],cur[ss]/np.maximum(cw[ss],1e-6)[:,None]).mean(1); on=w0>.02; aa=np.arctan2(p[2]-.33,p[0]+.38); tn=np.clip(84+26*np.sin(7*aa+1.5*np.sin(p[1]*3))+14*np.sin(13*aa+p[1]*4)+26*np.clip((p[1]-1.35)/.2,0,1),46,142); best=None
    for fx in (1,-1):
        gx_=np.clip((x[o]*fx/2+hw).round().astype(int),0,2*hw); gy_=np.clip((y[o]/2+hl).round().astype(int),0,2*hl); q=bank[:,gy_,gx_]; mn=q.mean(1); ga=np.clip(tn/mn,.72,1.25); e=((mn*ga-tn)/45)**2+rng.uniform(0,.15,len(bank))
        if on.sum()>40: df=q[:,on]*ga[:,None]-cc[on]; e+=(df**2).mean(1)/45**2*1.6
        j=e.argmin()
        if best is None or e[j]<best[0]: best=(e[j],j,fx,ga[j])
    _,j,fx,ga=best; X0,Y0,ax,ay,bx,by=meta[j]; c=pick(art,X0+x*fx*bx+y*ax,Y0+x*fx*by+y*ay)*ga; w=(((1-r)**2+1e-3)**12).astype(np.float32); cur[idx]+=c*w[:,None]; cw[idx]+=w
lay=np.zeros_like(tex); lay[iy,ix]=np.where(cw[:,None]>0,cur/np.maximum(cw,1e-20)[:,None],20); a=okw; h=np.clip((a-.5)*2.2+.5+(tex.mean(2)-lay.mean(2))/255*.9*(1-np.abs(2*a-1)),0,1); h=np.where(a>.995,1,np.where(a<.005,0,h)); out=tex*h[...,None]+lay*(1-h[...,None]); iv=nd.distance_transform_edt(~m,return_distances=False,return_indices=True); out=out[iv[0],iv[1]]; hy=P[...,1]; rad=np.hypot((P[...,0]+.39)/.27,(P[...,2]-.24)/.24); lm=cv2.GaussianBlur(np.where(m[...,None],out,0).mean(2).astype(np.float32),(0,0),1.); al=np.where(hy<.09,np.clip((lm-(30+150*sst(rad,.75,1.35)))/22+.5,0,1),1); al=np.where(m,al,1); al=al[iv[0],iv[1]]; np.savez('work/sh2.npz',al=(al*255).astype(np.uint8),tex=np.clip(out,0,255).astype(np.uint8),m=m,okw=okw); print(round(time.time()-T0,1))
