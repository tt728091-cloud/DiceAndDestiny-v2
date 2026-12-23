"""body + hair body together, eight sides"""
from bk import *
t=np.load('work/b2.npz')['tex'].astype(np.float32)[::2,::2]; h=np.load('work/sh2.npz'); s=np.load('work/shell.npz'); T=np.concatenate([t,h['tex'].astype(np.float32)],1)  # side by side
vv=np.concatenate([V,s['v'].astype(float)]); ff=np.concatenate([F,s['f'].astype(np.int64)+len(V)]); uu=np.concatenate([UV*[.5,1],s['uv']*[.5,1]+[.5,0]]); o=Image.new('RGB',(2400,1500))
for i,(y,p) in enumerate([(0,2.5),(45,4),(90,4),(135,4),(180,4),(225,4),(270,4),(315,4)]):
    cam=Cam(y,p,T=(CC*[.4,.9,1]) if y else (0,.9565,0),fx=3950. if y else 4050.); u,z=cam.proj(vv); zb,fi,bc=ras(u*2,z,ff,2560,2048); m=fi>=0; q=lerp(uu,ff,fi,bc)*[4096,2048]; c=np.where(m[...,None],samp(T,q),0); zz=np.where(m,zb,1e9); c[(zz-nd.minimum_filter(zz,5)>.05)&m]=4; c=cv2.resize(c,(600,750),interpolation=cv2.INTER_AREA); o.paste(Image.fromarray(np.clip(c,0,255).astype(np.uint8)),((i%4)*600,i//4*750))
o.save(sys.argv[1])
