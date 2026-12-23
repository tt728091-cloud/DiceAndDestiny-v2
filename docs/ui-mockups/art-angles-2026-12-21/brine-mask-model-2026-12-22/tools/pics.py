"""atlas -> pictures for the viewer"""
import numpy as np,os,sys; from PIL import Image
t=np.load('work/tex.npz'); W=4096; h,w=t['ink'].shape; H=int(np.ceil(h/4)*4); M=np.load('work/tint.npy') if os.path.exists('work/tint.npy') else None
g=t['ink']; rgb=np.dstack([g]*3) if M is None else M[g]; Image.fromarray(np.dstack([rgb,t['al']]).astype(np.uint8)).save('../gd6/m/skin.png',compress_level=1); z=(w//2//4*4,h//2//4*4); Image.merge('RGBA',[*Image.fromarray(t['col']).resize(z,Image.BOX).split(),Image.fromarray(t['glow']).resize(z,Image.BOX)]).save('../gd6/m/skin_c.png',compress_level=1); print(w,h)
