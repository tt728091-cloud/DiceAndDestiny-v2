"""drawing, outline and colour picture on one square sheet -> art/"""
from k import *
I=Image.open(cfg.DRAW).convert('RGB'); w,h=I.size; S=max(w,h); S+=S%2; ox,oy=(S-w)//2,(S-h)//2; bg=np.median(np.asarray(I)[:20,:20].reshape(-1,3),0); a=np.full((S,S,3),bg,np.uint8); a[oy:oy+h,ox:ox+w]=np.asarray(I); Image.fromarray(a).save('art/full.png'); Image.fromarray(a).resize((Q,Q),Image.LANCZOS).save('art/drawing.png'); g=a.max(2).astype(np.float32); print('drawing',w,h,'sheet',S,'paper',bg)
def find(c,s):
    """where the colour picture lies under the drawing, by its outline"""
    al=np.asarray(c)[...,3].astype(np.float32)/255; r=8; al=cv2.resize(al,None,fx=s/r,fy=s/r,interpolation=cv2.INTER_AREA); L=cv2.resize(nd.binary_fill_holes(ink)[oy:oy+h,ox:ox+w].astype(np.float32),(w//r,h//r),interpolation=cv2.INTER_AREA); B=cv2.GaussianBlur; p=160; q=cv2.matchTemplate(cv2.copyMakeBorder(B(al,(0,0),1.5),p,p,p,p,cv2.BORDER_CONSTANT),B(L,(0,0),1.5)[4:-4,4:-4],cv2.TM_CCORR_NORMED); _,mx,_,(px,py)=cv2.minMaxLoc(q); o=(s,(p+4-px)*r,(p+4-py)*r); 
    G=cv2.GaussianBlur(g[oy:oy+h,ox:ox+w],(0,0),6); G=np.hypot(cv2.Sobel(G,5,1,0),cv2.Sobel(G,5,0,1))[::2,::2]; q=np.asarray(c).astype(np.float32); q=q[...,:3].max(2)*q[...,3]/255; q=cv2.warpAffine(q,np.float32([[s,0,o[1]+40],[0,s,o[2]+40]]),(w+80,h+80),flags=cv2.INTER_CUBIC); q=cv2.GaussianBlur(q,(0,0),6); q=np.hypot(cv2.Sobel(q,5,1,0),cv2.Sobel(q,5,0,1))[::2,::2]; r2=cv2.matchTemplate(q,G,cv2.TM_CCOEFF_NORMED); _,m2,_,(px,py)=cv2.minMaxLoc(r2); o=(s,o[1]+40-2*px,o[2]+40-2*py); print('colour picture at',o,'outline fit',round(mx,3),'line fit',round(m2,3)); return o

M=np.zeros((S,S),np.float32)
if getattr(cfg,'MASK',None) not in (None,'colour'):
    m=np.load(cfg.MASK).astype(np.float32); m=m/max(m.max(),1e-6)
    if m.shape!=(h,w):
        L=cv2.GaussianBlur((g[oy:oy+h,ox:ox+w]>40).astype(np.float32),(0,0),8)[::8,::8]; b=cv2.copyMakeBorder(cv2.GaussianBlur(m,(0,0),8)[::8,::8],20,20,20,20,cv2.BORDER_CONSTANT); r=cv2.matchTemplate(cv2.copyMakeBorder(L,60,60,60,60,cv2.BORDER_CONSTANT),b[20:-20,20:-20] if min(b.shape)>60 else b,cv2.TM_CCORR_NORMED); _,mx,_,(px,py)=cv2.minMaxLoc(r); dx,dy=(px-60)*8,(py-60)*8; print('outline moved',dx,dy,'fit',round(mx,3)); t=np.zeros((h,w),np.float32); y0,x0=max(dy,0),max(dx,0); q=m[max(-dy,0):,max(-dx,0):][:h-y0,:w-x0]; t[y0:y0+q.shape[0],x0:x0+q.shape[1]]=q; m=t
    M[oy:oy+h,ox:ox+w]=m
ink=nd.binary_opening(cv2.GaussianBlur(g,(0,0),1.2)>bg.max()+16,iterations=1); l,n=nd.label(cv2.dilate(ink.astype(np.uint8),np.ones((9,9)))); c=np.bincount((l*ink).ravel(),minlength=n+1); keep=c>2500; keep[0]=False; ink&=keep[l]
if M.max()==0: M=nd.binary_fill_holes(cv2.morphologyEx(ink.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((15,15)))).astype(np.float32)
if getattr(cfg,'TIGHT',0): r=cfg.TIGHT; e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2); t=nd.binary_fill_holes(cv2.morphologyEx(ink.astype(np.uint8),cv2.MORPH_CLOSE,e)); M=(t&(M>.5)).astype(np.float32)
if getattr(cfg,'MASK',0)=='colour':
    M=ink.astype(np.float32); c=Image.open(cfg.COL).convert('RGBA'); s_,dx,dy=find(c,3.) if not isinstance(cfg.COLAT,tuple) else cfg.COLAT; al=cv2.warpAffine(np.asarray(c)[...,3].astype(np.float32),np.float32([[s_,0,dx+ox],[0,s_,dy+oy]]),(S,S),flags=cv2.INTER_CUBIC); M=(al>110).astype(np.float32); ink&=cv2.dilate(M,np.ones((25,25)))>0
print('ink outside the outline',round(float((ink&(M<.5)).sum()/ink.sum()),4)); M=np.maximum((M>.5),ink).astype(np.uint8)
for x0,y0,x1,y1 in getattr(cfg,'WIPE',[]): s=S/Q; M[int(y0*s):int(y1*s),int(x0*s):int(x1*s)]=0
np.save('art/fullmask.npy',M.astype(bool)); m=cv2.resize(M.astype(np.float32),(Q,Q),interpolation=cv2.INTER_AREA); np.save('art/m.npy',m); ys,xs=np.where(m>.5); print('figure x',xs.min(),xs.max(),'y',ys.min(),ys.max(),'covers',round((m>.5).mean(),3))
if getattr(cfg,'COL',None):
    c=Image.open(cfg.COL).convert('RGBA'); s,dx,dy=cfg.COLAT if isinstance(cfg.COLAT,tuple) else find(c,cfg.COLAT); W=np.float32([[s,0,dx+ox],[0,s,dy+oy]]); p=np.asarray(c).astype(np.float32); al=p[...,3:]/255; p=np.dstack([p[...,:3]*al,p[...,3]]); o=cv2.warpAffine(p,W,(S,S),flags=cv2.INTER_CUBIC); o=np.clip(o,0,255); al=np.maximum(o[...,3:]/255,1e-3); rgb=np.where(o[...,3:]>8,o[...,:3]/al,0).clip(0,255); Image.fromarray(np.dstack([rgb,o[...,3]]).astype(np.uint8)).resize((Q,Q),Image.LANCZOS).save('art/colour.png')
    cm=np.asarray(Image.open('art/colour.png'))[...,3]>128; print('colour picture on the outline: overlap',round((cm&(m>.5)).sum()/(cm|(m>.5)).sum(),3))
tick('done')
