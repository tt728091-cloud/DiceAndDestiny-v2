"""near.py x y half-size [yaws..] : clay close-ups of one part of the body -> shot/near.png"""
from k import *
b=np.load('work/body.npz'); v,f=b['v'],b['f']; x,y,h=[float(q) for q in sys.argv[1:4]]; Y=[float(q) for q in sys.argv[4:]] or [0,45,90,135,180,270]; uv,_=proj(v); m=(abs(uv[:,0]-x)<h)&(abs(uv[:,1]-y)<h); c=v[m].mean(0); keep=m[f].any(1); I=[]
for q in Y: a,fi,_,_=clay(v,f[keep],Cam(q,8,520,c=c,span=2.4*h/K)); I.append((a*235+8).clip(0,255).astype(np.uint8))
while len(I)%3: I.append(I[0]*0)
Image.fromarray(np.vstack([np.hstack(I[i:i+3]) for i in range(0,len(I),3)])).save('shot/near.png')
