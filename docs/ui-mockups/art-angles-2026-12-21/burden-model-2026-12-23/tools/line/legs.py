"""legs.py ymax [ymax2..] : the body cut at a height and seen from straight above, with x and z written on (z down = towards the viewer) -> shot/legs.png"""
from k import *; from PIL import ImageDraw
b=np.load('work/body.npz'); v,f=b['v'],b['f']; I=[]
for ym in [float(q) for q in sys.argv[1:]]:
    k=(v[f][:,:,1]<ym).all(1); S=420; W=int(2.4*S); p=np.stack([(v[:,0]+1.2)*S,(v[:,2]+1.2)*S],1); zb,fi,_=ras(p,10-v[:,1],f[k],W,W); n=np.abs(fnorm(v,f[k])[:,1]); h=v[f[k]][:,:,1].mean(1)/ym; a=np.where(fi>=0,(60+150*h[fi])*(.4+.6*n[fi])+20,0); o=Image.fromarray(np.dstack([a]*3).clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(o)
    for q in np.arange(-1.2,1.21,.2): c=(q+1.2)*S; d.line([(c,0),(c,W)],fill=(110,40,40)); d.line([(0,c),(W,c)],fill=(110,40,40)); d.text((c+2,2),'x%d'%round(q*K+CX),fill=(255,170,90),font_size=17); d.text((2,c+2),'z%.1f'%q,fill=(255,170,90),font_size=17)
    d.text((W//2-60,W-30),'below %.2f'%ym,fill=(255,255,255),font_size=22); I.append(np.asarray(o))
Image.fromarray(np.hstack(I)).save('shot/legs.png')
