"""half-finished pictures from the unseen sides: the real drawing where it fits, plain clay where it does not. guide.py tex.npz key=name ..."""
from bk import *; import json; S=os.environ['S']
d=np.load(sys.argv[1]); t=d['tex'].astype(np.float32); ok=d['ok'].astype(np.float32); T4=np.dstack([t,ok*255]); J=[]
P=open('tools/prompt.txt').read().strip()
for a in sys.argv[3:]:
    k,seed=(a.split(':')+['81'])[:2]; q=vcam(k); c,m=shade(q,T4,hull=False); al=c[...,3:]/255; u,z=q.proj(HV); zb,fi,bc=ras(u,z,HF,1280,1024); n=lerp(HN,HF,fi,bc); L=q.F*-.55+q.U*.6-q.R*.35; L/=np.linalg.norm(L); s=(.08+.55*np.clip(n@L,0,1)**1.3)*200*(fi>=0); al=cv2.GaussianBlur(al,(0,0),1.2)[...,None]; o=c[...,:3]*al+(s[...,None]*np.array([1,.98,.93]))*(1-al); Image.fromarray(np.clip(o,0,255).astype(np.uint8)).save(f'in/{sys.argv[2]}-{k}.png'); J.append(dict(id=f'{sys.argv[2]}-{k}',w=1024,h=1280,seed=int(seed),refs=[f'{S}/tw/in/{sys.argv[2]}-{k}.png',f'{S}/tw/in/style2.png'],prompt=P))
json.dump(J,open(f'jobs-{sys.argv[2]}.json','w'))
