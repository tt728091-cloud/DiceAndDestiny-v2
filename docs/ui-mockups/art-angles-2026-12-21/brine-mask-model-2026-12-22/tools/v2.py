import sys; sys.path[:0]=['bm','tools']; import numpy as np; from cam import *; from ras import ras; from PIL import Image,ImageDraw
d=np.load('work/fit_bm-col.npz'); V=d['v'].astype(float); f=d['f'].astype(np.int64); I=Image.open('../art/ink.png').convert('RGB')
uv,z=proj(V); k=2; H=2000; _,fi,_=ras(uv*k-np.array([480*k,30*k]),z,f,1800,2000); n=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; g=np.where(fi>=0,40+210*np.abs(n[fi]@np.array([-.4,.5,.77])),8).astype(np.uint8)
a=Image.fromarray(np.dstack([g]*3)); b=I.crop((960,60,2960,1860))
for im in (a,b):
    q=ImageDraw.Draw(im)
    for x in range(500,1480,50): q.line([((x-480)*2,0),((x-480)*2,1800)],fill=(150,40,40) if x%100==0 else (80,30,30)); x%100==0 and q.text(((x-480)*2+3,2),str(x),fill='yellow',font_size=26)
    for y in range(50,930,50): q.line([(0,(y-30)*2),(2000,(y-30)*2)],fill=(60,60,200) if y%100==0 else (30,30,90)); y%100==0 and q.text((2,(y-30)*2+2),str(y),fill='yellow',font_size=26)
o=Image.new('RGB',(2000,1800*1)); a.save('shot/v2a.png'); b.save('shot/v2b.png')
