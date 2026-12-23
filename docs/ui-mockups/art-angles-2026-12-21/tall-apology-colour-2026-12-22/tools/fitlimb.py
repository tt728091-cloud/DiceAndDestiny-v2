import sys,time; sys.path.insert(0,'tools'); from cam import *; from ras import *; import limbs as LB,cv2; from PIL import Image,ImageDraw; from scipy.spatial import cKDTree; from scipy import ndimage as nd
T0=time.time(); d=np.load('work/body2.npz'); V,F,W=d['v'].astype(float),d['f'].astype(np.int64),d['W'].astype(float); nm=list(d['names']); wo=np.asarray(Image.open('work/nohead_o.png')).astype(np.float32)
G=dict(arm=[5,6,7,8],armf=[9,10,11,12],legn=[13,14,15],legf=[16,17,18]); G['trunk']=[0,1,2,3,4]; g={k:W[:,i].sum(1) for k,i in G.items()}; lab=np.argmax(np.stack([g[k] for k in G],1),1); K=list(G)
bm=nd.binary_closing(cv2.GaussianBlur(wo,(0,0),1.1)>30,iterations=2); l,_=nd.label(~bm); sz=np.bincount(l.ravel()); bm=bm|((sz[l]<260)&~bm); l,_=nd.label(bm); bm=l==np.argmax(np.bincount(l.ravel())[1:])+1
low=np.zeros_like(bm); low[985:]=1; low[:,:742]&=np.arange(1280)[:,None]>1000; bm&=~low; bm|=LB.fill(LB.LEGN)|LB.fill(LB.LEGF); Image.fromarray((bm*255).astype(np.uint8)).save('work/body_mask.png')
def contour(m): c,_=cv2.findContours(m.astype(np.uint8),cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); return [x[:,0].astype(float) for x in c if len(x)>12]
def cn(m):  # contour points and outward normals
    s=cv2.GaussianBlur(m.astype(np.float32),(0,0),3); gx,gy=cv2.Sobel(s,cv2.CV_32F,1,0),cv2.Sobel(s,cv2.CV_32F,0,1); P=np.concatenate(contour(m)); i=P.astype(int); n=-np.stack([gx[i[:,1],i[:,0]],gy[i[:,1],i[:,0]]],1); return P,n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)
OUT={'arm':LB.ARM,'legn':LB.LEGN,'legf':LB.LEGF,'armf':LB.ARMF}
body_e,body_n=cn(bm)
def target(k):
    if k=='trunk':
        d_=np.full(bm.shape,1e9); oth=np.zeros_like(bm); [oth.__ior__(LB.fill(OUT[q])) for q in ('arm','legn','legf')]; oth=nd.binary_dilation(oth,iterations=9); i=body_e.astype(int); ok=~oth[i[:,1],i[:,0]]&~((i[:,1]>420)&(i[:,0]<700)&(i[:,0]>400)); return body_e[ok],body_n[ok]
    s=LB.samples(OUT[k]); m=LB.fill(OUT[k]); s_=cv2.GaussianBlur(m.astype(np.float32),(0,0),3); gx,gy=cv2.Sobel(s_,cv2.CV_32F,1,0),cv2.Sobel(s_,cv2.CV_32F,0,1); i=np.clip(s[:,:2].round().astype(int),0,[1023,1279]); n=-np.stack([gx[i[:,1],i[:,0]],gy[i[:,1],i[:,0]]],1); return s[:,:2],n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)
TG={k:target(k) for k in K}
for it in range(14):
    p,z=proj(V); D=np.zeros_like(p); sig=.09 if it<4 else (.05 if it<9 else .03)
    for ki,k in enumerate(K):
        fm=(lab[F]==ki).sum(1)>=2; zb,fi,bc=ras(p,z,F[fm],1280,1024); m=fi>=0; P,n=cn(m); f_=F[fm][fi[P[:,1].astype(int),P[:,0].astype(int)]]; pt=p[f_].mean(1); vi=f_[:,0]
        q,qn=TG[k]; t=cKDTree(np.c_[P,n*14]); dd,j=t.query(np.c_[q,qn*14]); ok=(dd<(34 if it<4 else 20))&((n[j]*qn).sum(1)>.6); dv=q[ok]-P[j[ok]]; dv=((dv*qn[ok]).sum(1)[:,None]*qn[ok])*.8+dv*.2; X=V[vi[j[ok]]]; 
        # smooth spread of the pulls over this limb
        tr=cKDTree(X); vv=np.where(g[k]>.02)[0]; dist,jj=tr.query(V[vv],k=min(60,len(X)),workers=8); w=np.exp(-dist**2/(2*sig**2))+1e-9*0; den=w.sum(1)+.6; D[vv]+=(g[k][vv]/1)[:,None]*((w[...,None]*dv[jj]).sum(1)/den[:,None])
        if it in (0,13): print(it,k,len(q),'edges used %.2f'%ok.mean(),'gap median %.1f p90 %.1f'%(np.median(np.linalg.norm(dv,axis=1)),np.percentile(np.linalg.norm(dv,axis=1),90)))
    # smooth on the skin and move in the picture plane, depth kept
    V=unproj(p+D*.85,z)
np.savez('work/body3.npz',v=V.astype(np.float32),f=F.astype(np.int32),W=W.astype(np.float32),names=d['names'],J=d['J'],Jn=d['Jn'],lab=lab)
p,z=proj(V); zb,fi,_=ras(p,z,F,1280,1024); n=fnorm(V,F); a=np.where(fi>=0,30+215*np.clip(abs(n[fi]@np.array([-.45,.55,.7])),0,1),0).clip(0,255).astype(np.uint8); o=np.asarray(Image.open('../art/01-hollow-dark-1-new.png').convert('L')); s=fi>=0; print('overlap',round((s&bm).sum()/(s|bm).sum(),4),round(time.time()-T0,1),'s')
Image.fromarray(np.hstack([np.dstack([a,o,o]),np.dstack([s*255,bm*255,0*bm]).astype(np.uint8),np.repeat(a[...,None],3,2)])[120:1120].copy()).save('shot/p3.png')
