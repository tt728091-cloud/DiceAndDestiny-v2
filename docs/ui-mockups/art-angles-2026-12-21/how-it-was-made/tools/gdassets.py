import sys,os; sys.path.insert(0,'tools')
import numpy as np
from PIL import Image
from hexmap import bareof
from concurrent.futures import ThreadPoolExecutor
F=sys.argv[1:]
def one(n):
    c=Image.open(f'fig/{n}.png').convert('RGBA'); d=np.asarray(Image.open(f'fig/{n}_d.png')).astype(np.float32)/65535; d=Image.fromarray((np.clip(d,0,1)*255).astype(np.uint8)).resize(c.size,Image.LANCZOS)
    b=bareof(n); b=Image.open(f'fig/{b}.png').convert('RGB').resize(c.size,Image.LANCZOS) if os.path.exists(f'fig/{b}.png') else None
    from scipy import ndimage as nd
    c0=c.size; A=np.asarray(c).copy(); al=A[...,3]; ins=nd.binary_erosion(al>215,iterations=1); ix=nd.distance_transform_edt(~ins,return_distances=False,return_indices=True); rgb=A[...,:3][ix[0],ix[1]]; A[...,:3]=np.where((al<200)[...,None],rgb,A[...,:3]); da=np.asarray(d)[ix[0],ix[1]]; d=Image.fromarray(np.where(al<200,da,np.asarray(d)).astype(np.uint8))
    if b: B=np.asarray(b); b=Image.fromarray(np.where((al<200)[...,None],B[ix[0],ix[1]],B).astype(np.uint8))
    a0=Image.fromarray(al); c=Image.fromarray(A[...,:3])
    bb=a0.point(lambda v:255 if v>60 else 0).getbbox(); bb=(max(0,bb[0]-6),max(0,bb[1]-6),min(c.width,bb[2]+6),min(c.height,bb[3]+6)); k=min(1,(820 if n.startswith('m-') and not n.startswith('m-f-') else 1300)/max(bb[2]-bb[0],bb[3]-bb[1])); sz=(round((bb[2]-bb[0])*k),round((bb[3]-bb[1])*k))
    # bleed colour into the transparent edge so mipmaps do not halo
    c=c.crop(bb).resize(sz,Image.LANCZOS); c.putalpha(a0.crop(bb).resize(sz,Image.LANCZOS)); c.save(f'gd/a/{n}.png'); d.crop(bb).resize((sz[0]//2,sz[1]//2),Image.LANCZOS).save(f'gd/a/{n}_d.png'); 
    if b: b.crop(bb).resize(sz,Image.LANCZOS).save(f'gd/a/{n}_b.png')
    ov=f'cand/necro/v-{n}-over.png'
    if os.path.exists(ov):
        O=Image.open(ov).convert('RGB'); O=O if O.size==c0 else O.resize(c0,Image.LANCZOS); B=np.asarray(O); Image.fromarray(np.where((al<200)[...,None],B[ix[0],ix[1]],B).astype(np.uint8)).crop(bb).resize(sz,Image.LANCZOS).save(f'gd/a/{n}_o.png')
    print(n,sz,bool(b),os.path.exists(ov))
list(ThreadPoolExecutor(6).map(one,F))
P='cand/parts/'
for t,w,h in (('t19-greystone',1024,1024),('t3-peatwood',1024,1024),('t7d-hollow',1024,1024),('t8b-rim',1024,1024)): Image.open(P+t+'.png').convert('RGB').resize((w,h),Image.LANCZOS).save(f'gd/a/{t}.png')
for t in ('b20-moor','b4-shore','b4-shorec','b12-archive'):
    from PIL import ImageFilter
    im=Image.open(P+t+'.png').convert('RGB'); print(t,im.size); im.filter(ImageFilter.GaussianBlur(4)).save(f'gd/a/{t}.png')
Image.open('fig/_noise.png').convert('L').resize((1024,1024)).save('gd/a/noise.png')
