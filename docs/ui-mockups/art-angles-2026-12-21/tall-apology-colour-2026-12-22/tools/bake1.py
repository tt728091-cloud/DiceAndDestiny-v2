"""first pass: the drawing itself on the front, the same pen lines seen through on the back -> work/b1.npz"""
import time; T0=time.time(); from bk import *
N=4096; art=np.load('work/art3.npy').astype(np.float32); bald=np.load('work/bald3.npy').astype(np.float32); H3,W3=art.shape[:2]
occ=Image.new('L',(1024,1280)); d=ImageDraw.Draw(occ); d.polygon([(225,420),(285,300),(330,290),(400,330),(452,330),(462,420),(475,560),(440,575),(425,600),(425,665),(470,700),(485,1000),(540,1060),(540,1110),(60,1110),(60,1000),(200,950)],fill=255); d.rectangle((503,580,539,1112),fill=255); d.rectangle((412,1040,448,1110),fill=255); occ=np.asarray(occ)>0
# the hand holding the cane and the near hand stay the drawing's own
zb,fi=dmap(V0,1280,1024,3); g=np.where(fi>=0,GF[fi],-1); occ3=cv2.resize(occ.astype(np.uint8),(W3,H3),interpolation=0)>0; cane=np.zeros_like(occ3); cane[580*3:1112*3,503*3:539*3]=1; occ3&=~(cane&(g==1)); hand=np.zeros_like(occ3); hand[735*3:785*3,470*3:539*3]=1; occ3&=~(hand&(g==2)); occ3&=~((g==3))
# bald drawing darkened to the original's tones, measured where both show skin
both=(fi>=0)&~occ3; both=nd.binary_erosion(both,iterations=6); L=lambda a:a.mean(2); qa=np.quantile(L(art)[both],np.linspace(0,1,101)); qb=np.quantile(L(bald)[both],np.linspace(0,1,101)); qb=np.maximum.accumulate(qb+np.arange(101)*1e-3); lb=np.interp(L(bald),qb,qa)
lum=L(art); tint=np.stack([np.interp(np.arange(256),*(lambda c:(np.arange(0,256,8)+4,c))([art[...,k][both&(abs(lum-(i+4))<4)].mean() if (both&(abs(lum-(i+4))<4)).sum()>50 else i+4 for i in range(0,256,8)])) for k in range(3)],1); np.save('work/tint.npy',tint); bt=tint[np.clip(lb,0,255).astype(int)].astype(np.float32)
bo=cv2.GaussianBlur(occ3.astype(np.float32),(0,0),6)[...,None]; src=art*(1-bo)+bt*bo; np.save('work/src3.npy',src.astype(np.uint8)); Image.fromarray(src.astype(np.uint8)[::3,::3]).save('shot/src.png'); print('front picture',round(time.time()-T0,1))
m,afi,P,Nn=atlas(N); uv,z=proj(P); face=-(Nn*(P-C)/np.linalg.norm(P-C,axis=2,keepdims=True)).sum(2)
col=samp(src,uv*3); zi=cv2.remap(np.where(fi>=0,zb,0).astype(np.float32),(uv[...,0]*3-.5).astype(np.float32),(uv[...,1]*3-.5).astype(np.float32),0); gi=cv2.remap(g.astype(np.float32),(uv[...,0]*3-.5).astype(np.float32),(uv[...,1]*3-.5).astype(np.float32),0).astype(int); ga=np.where(m,GF[afi],-1)
vis=m&(face>0)&(abs(z-zi)<.02+.02*(1-face)); same=(gi==ga)|((np.minimum(gi,ga)==0)&(gi>=0)&(abs(z-zi)<.35)); thru=m&~vis&same&(face<.25)
print('texels',m.mean().round(3),'front',(vis.sum()/m.sum()).round(3),'through',(thru.sum()/m.sum()).round(3),round(time.time()-T0,1))
tex=np.where((vis|thru)[...,None],col,0).astype(np.uint8); np.savez('work/b1.npz',tex=tex,vis=vis,thru=thru,face=face.astype(np.float16),m=m)
