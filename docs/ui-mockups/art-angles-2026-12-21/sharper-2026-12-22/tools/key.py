# cut out a piece drawn on plain light grey: AI mask for the outline + colour key for the small gaps
import sys,os,numpy as np,cv2
from PIL import Image
from scipy import ndimage as nd
for a in sys.argv[1:]:
    n,p,*ig=a.split('='); im=np.asarray(Image.open(p).convert('RGB')).astype(np.float32); m=np.asarray(Image.open(f'cut/{n}.png').convert('RGBA'))[...,3]/255.
    if m.shape!=im.shape[:2]: m=cv2.resize(m.astype(np.float32),im.shape[1::-1])
    H,W=m.shape; bgm=nd.binary_erosion((m<.02)&(im.min(2)>125),iterations=6); w=bgm.astype(np.float32); s=W/18
    bg=np.dstack([cv2.GaussianBlur(im[...,i]*w,(0,0),s) for i in range(3)])/(cv2.GaussianBlur(w,(0,0),s)[...,None]+1e-4)
    L=cv2.cvtColor(im/255,cv2.COLOR_RGB2LAB); B=cv2.cvtColor((bg/255).astype(np.float32),cv2.COLOR_RGB2LAB); d=L-B; chroma=np.hypot(d[...,1],d[...,2]); dl=-d[...,0]
    dist=np.sqrt(np.maximum(dl,0)**2+(2.2*chroma)**2+(np.minimum(dl,0)*.8)**2)
    lab,c=nd.label((m>.5)|(dl>42)); tch=np.unique(lab[m>.5]); m=np.maximum(m,(np.isin(lab,tch[tch>0])&(dl>42)).astype(np.float32))   # dark parts the AI mask missed
    k=np.clip((dist-9)/16,0,1)                      # 0 = background colour
    # only believe the key near the outline or in gaps: solid pale areas (porcelain) stay
    solid=nd.binary_opening(k>.5,iterations=1); pale=(k<.5)&(m>.6); lab,c=nd.label(pale); 
    if c:
        ar=nd.sum(pale,lab,range(1,c+1)); flat=nd.standard_deviation(im.mean(2),lab,range(1,c+1)); ch=nd.mean(chroma,lab,range(1,c+1)); bad=[i+1 for i in range(c) if ch[i]<3.2 and ar[i]>6 and flat[i]<6.5 and ar[i]>W*W*4e-5]; gap=np.isin(lab,bad)
    else: gap=np.zeros_like(pale)
    for q in ig: x0,y0,x1,y1=map(int,q.split(',')); gap[y0:y1,x0:x1]=False; k[y0:y1,x0:x1]=1
    gap=nd.binary_dilation(gap,iterations=2); al=np.where(gap,np.minimum(m,k),m); edge=nd.binary_dilation(m<.97,iterations=3); al=np.where(edge,np.minimum(al,np.clip(k*1.15,0,1)),al)
    lab,c=nd.label(al>.4); sz=nd.sum(al>.4,lab,range(1,c+1)); keep=nd.binary_dilation(np.isin(lab,[i+1 for i in range(c) if sz[i]>max(120,sz.max()*.0008)]),iterations=3); al=al*keep
    # glossy reflections on the black base are not holes
    ho=al<.5; lab,c=nd.label(ho); lum=im.mean(2)
    if c>1:
        sz=nd.sum(ho,lab,range(1,c+1)); cy=[q[0] for q in nd.center_of_mass(ho,lab,range(1,c+1))]
        for i in range(c):
            if sz[i]<W*H*.01 and cy[i]>H*.52:
                h=lab==i+1; rg=nd.binary_dilation(h,iterations=5)&~h
                if np.median(lum[rg&(al>.5)])<62 if (rg&(al>.5)).any() else False: al=np.where(nd.binary_dilation(h,iterations=3),1,al)
    # take the grey out of half-covered edge pixels
    A=al[...,None]; rgb=np.where((A>.05)&(A<.98),(im-bg*(1-A))/np.maximum(A,.05),im); rgb=np.clip(rgb,0,255); ins=al>.9; idx=nd.distance_transform_edt(~ins,return_distances=False,return_indices=True); near=im[tuple(idx)]; rgb=np.where(A<.9,near,rgb)
    Image.fromarray(np.dstack([rgb,al*255]).astype(np.uint8)).save(f'fig/{n}.png'); print(n,round(float((m>.5).mean()),3),round(float((al>.5).mean()),3))
