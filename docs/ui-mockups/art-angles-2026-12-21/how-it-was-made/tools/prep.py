"""prep.py name=path ... : cut-out + depth + clean edges -> fig/name.png, fig/name_d.png"""
import sys,subprocess,os,numpy as np
from PIL import Image
from scipy import ndimage as nd
S=os.getcwd(); items=[a.split('=') for a in sys.argv[1:]]; ab=lambda p:os.path.join(S,p)
subprocess.run(['venv/bin/python','tools/cutout.py']+[x for n,p in items for x in (ab(p),ab(f'cut/{n}.png'))],check=True,stdout=subprocess.DEVNULL)
subprocess.run(['venv/bin/python','tools/depth.py']+[x for n,p in items for x in (ab(p),ab(f'depth/{n}.png'))],check=True,stdout=subprocess.DEVNULL)
for n,p in items:
    if not os.path.exists(f'cut/{n}.png'): print('no cut',n); continue
    c=np.asarray(Image.open(f'cut/{n}.png').convert('RGBA')).astype(np.float32); d=np.asarray(Image.open(f'depth/{n}.png')).astype(np.float32)/65535; a=c[...,3]/255
    lab,k=nd.label(a>.4); 
    if k>1: sz=nd.sum(a>.4,lab,range(1,k+1)); keep=np.isin(lab,[i+1 for i in range(k) if sz[i]>sz.max()*.004]); a=a*nd.binary_dilation(keep,iterations=3)
    # colour: un-premultiply bleed: fill outside colours from the inside
    ins=nd.binary_erosion(a>.9,iterations=2); idx=nd.distance_transform_edt(~ins,return_distances=False,return_indices=True); rgb=c[...,:3][tuple(idx)]; al=a[...,None]; rgb=np.where(a[...,None]>.97,c[...,:3],rgb)
    core=nd.binary_erosion(a>.6,iterations=9); core=core if core.sum()>500 else ins; j=nd.distance_transform_edt(~core,return_distances=False,return_indices=True); dd=d[tuple(j)]; dd=nd.gaussian_filter(dd,2.2)
    m=a>.5; lo,hi=np.percentile(dd[m],[2,98]); dd=np.clip((dd-lo)/(hi-lo+1e-6),0,1); e=np.clip(nd.distance_transform_edt(a>.5)/16,0,1); e=e*e*(3-2*e); dd=nd.gaussian_filter(dd*(.8+.2*e),1.6)
    Image.fromarray(np.dstack([rgb,np.clip(a*255,0,255)]).astype(np.uint8)).save(f'fig/{n}.png'); Image.fromarray((dd*65535).astype(np.uint16)).save(f'fig/{n}_d.png'); print('fig',n)
