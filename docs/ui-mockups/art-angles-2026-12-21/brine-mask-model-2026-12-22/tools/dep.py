import sys; sys.path[:0]=['bm','tools']; from cam import *; from traced import *; from ras import ras; import cv2; from PIL import Image
d=np.load('work/warp.npz'); X,f=d['v'].astype(float),d['f'].astype(np.int64); uv,z=proj(X); zb,fi,_=ras(uv,z,f,1941,1941); Z=np.where(fi>=0,C[2]-zb,np.nan).astype(np.float32); np.save('work/zfull.npy',Z)
v=np.nan_to_num((Z+.5)/1.3).clip(0,1); im=cv2.applyColorMap((v*255).astype(np.uint8),cv2.COLORMAP_TURBO)[:,:,::-1].copy(); im[np.isnan(Z)]=10
for k,p in R.items():
    p=np.array(p,float); q=np.r_[p[:,:2],p[::-1,2:]]; cv2.polylines(im,[np.round(q).astype(np.int32)],True,(255,255,255),2)
Image.fromarray(im[560:]).save('shot/dep.png')
for k,p in R.items():
    p=np.array(p,float); o=[]
    for a in p:
        c=(a[:2]+a[2:])/2; y0,y1,x0,x1=int(c[1]-25),int(c[1]+25),int(c[0]-25),int(c[0]+25); w=Z[y0:y1,x0:x1]; w=w[~np.isnan(w)]; o.append(np.round(np.median(w),2) if len(w)>60 else None)
    print(k,o)
