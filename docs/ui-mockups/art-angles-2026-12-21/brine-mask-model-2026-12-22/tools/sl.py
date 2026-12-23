import sys; sys.path[:0]=['bm','tools']; from cam import *; from PIL import Image,ImageDraw
from scipy.spatial import cKDTree
d=np.load('work/warp.npz'); X,f,u=d['v'].astype(float),d['f'],d['u'].astype(float); mm=np.load('work/maskmap.npz'); ys,xs=np.where(mm['full']); s=slice(None,None,7); M=unproj(np.stack([xs,ys],1)[s]+.5,mm['z'][ys,xs][s]); dd,_=cKDTree(M).query(X)
S=900; o=Image.new('RGB',(4*560,2*620),(10,10,14))
c=u[f].mean(1)
for k,y in enumerate([.42,.35,.27,.2,.13,.07,.0,-.1]):
    im=Image.new('RGB',(556,616),(24,24,30)); D=ImageDraw.Draw(im); t=f[(u[f][:,:,1].min(1)<y)&(u[f][:,:,1].max(1)>y)]
    for a,b,c_ in t:
        p=[]
        for i,j in ((a,b),(b,c_),(c_,a)):
            if (u[i,1]-y)*(u[j,1]-y)<0: w=(y-u[i,1])/(u[j,1]-u[i,1]); q=u[i]+(u[j]-u[i])*w; p.append((278+q[0]*560,300+q[2]*900,dd[i]))
        if len(p)==2: D.line([p[0][:2],p[1][:2]],fill=(90,220,110) if p[0][2]<.02 else (230,200,90) if p[0][2]<.04 else (220,220,230),width=2)
    for g in (-.2,-.1,0,.1,.2,.3): D.text((2,300+g*900-5),'%.1f'%g,fill=(120,120,160)); D.text((278+g*560,2),'%.1f'%g,fill=(120,120,160))
    D.text((8,590),'y=%.2f'%y,fill=(255,255,255)); o.paste(im,((k%4)*560,(k//4)*620))
o.save('shot/sl.png')
