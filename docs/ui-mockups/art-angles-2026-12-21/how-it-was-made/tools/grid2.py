"""Flexible 2.5D board guides. make(out, cam=..., cols, rows, hero, mons=[(x,y,size,height)], cover, blue, red, edge)"""
import math
from PIL import Image, ImageDraw
W,H=1536,864
CAMS=dict(tactical=dict(pitch=43,dist=25,fov=20.5,yaw=0),low=dict(pitch=27,dist=20,fov=22,yaw=0),iso=dict(pitch=38,dist=60,fov=9.6,yaw=45),angled=dict(pitch=36,dist=26,fov=21,yaw=22),close=dict(pitch=34,dist=15,fov=24,yaw=-12))
def cam(cols,rows,pitch,dist,fov,yaw,lift=0.0):
    p,y=math.radians(pitch),math.radians(yaw); f=(H/2)/math.tan(math.radians(fov/2)); cx,cy=cols/2,rows/2
    def P(X,Y,Z=0):
        dx,dy,dz=X-cx,Y-cy,Z-lift; rx=dx*math.cos(y)-dy*math.sin(y); ry=dx*math.sin(y)+dy*math.cos(y)
        depth=dist-(ry*math.cos(p)+dz*math.sin(p)); up=dz*math.cos(p)-ry*math.sin(p); return (W/2+f*rx/depth,H/2-f*up/depth,depth)
    return P
def make(out,cam_='tactical',cols=10,rows=7,hero=(2,3),mons=((6,2,2,2.8),),cover=((4,1),(0,1),(8,5),(4,5)),blue=(),red=(),lift=.6,base='#b9b0a0',line='#6b6458',bg='#0b0a0a',ss=2,**kw):
    c=dict(CAMS[cam_]); c.update(kw); P=cam(cols,rows,lift=lift,**c); im=Image.new('RGB',(W*ss,H*ss),bg); d=ImageDraw.Draw(im)
    s2=lambda pts:[(a[0]*ss,a[1]*ss) for a in pts]; q=lambda pts,**k: d.polygon(s2(pts),**k)
    t=.45; yaw=c['yaw']
    for a,b,col in (((0,rows),(cols,rows),'#4a443c'),((cols,0),(cols,rows),'#3c3731') if yaw>0 else ((0,0),(0,rows),'#3c3731')):
        q([P(*a),P(*b),P(*b,-t),P(*a,-t)],fill=col)
    for r in range(rows):
        for x in range(cols): q([P(x,r),P(x+1,r),P(x+1,r+1),P(x,r+1)],fill='#5f86ad' if (x,r) in blue else '#a8463c' if (x,r) in red else base)
    for x in range(cols+1): d.line(s2([P(x,0),P(x,rows)]),fill=line,width=3*ss)
    for r in range(rows+1): d.line(s2([P(0,r),P(cols,r)]),fill=line,width=3*ss)
    items=[]
    for (x,r) in cover: items.append((P(x+.5,r+.5)[2],'c',x,r,0,0))
    items.append((P(hero[0]+.5,hero[1]+.5)[2],'h',hero[0],hero[1],0,0))
    for (x,r,s,h) in mons: items.append((P(x+s/2,r+s/2)[2],'m',x,r,s,h))
    def ell(cx,cy,rx,h,fill):
        b=P(cx,cy); u=P(cx,cy,h); r=abs(P(cx+rx*math.cos(math.radians(yaw)),cy-rx*math.sin(math.radians(yaw)))[0]-b[0]); d.ellipse([(b[0]-r)*ss,u[1]*ss,(b[0]+r)*ss,(b[1]+r*.45)*ss],fill=fill)
    for _,k,x,r,s,h in sorted(items,reverse=True):
        if k=='c':
            a,b,z=.14,.86,.95; T=[(x+a,r+a),(x+b,r+a),(x+b,r+b),(x+a,r+b)]
            for i,col in ((2,'#6a6358'),(1,'#57514a') if yaw>0 else (3,'#57514a')):
                u,v=T[i],T[(i+1)%4]; q([P(*u,z),P(*v,z),P(*v),P(*u)],fill=col,outline=line)
            q([P(*u,z) for u in T],fill='#8f877a',outline=line)
        elif k=='h':
            ell(x+.5,r+.55,.25,1.05,'#e8e4da'); c0=P(x+.5,r+.55,1.3); R=abs(P(x+.5,r+.55,1.5)[1]-c0[1])*1.0; d.ellipse([(c0[0]-R)*ss,(c0[1]-R)*ss,(c0[0]+R)*ss,(c0[1]+R)*ss],fill='#e8e4da')
        else: ell(x+s/2,r+s*.62,s*.47,h,'#3a2f35')
    im.resize((W,H),Image.LANCZOS).save(out)
if __name__=='__main__':
    B=tuple((x,y) for x in range(1,5) for y in range(1,6) if abs(x-2)+abs(y-3)<=2); R=((5,2),(5,3),(4,2),(4,3),(5,4))
    for n in CAMS: make(f'refs/g_{n}.png',n)
    make('refs/g_tactical_ui.png','tactical',blue=B,red=R); make('refs/g_low_ui.png','low',blue=B,red=R); make('refs/g_iso_ui.png','iso',blue=B,red=R)
    make('refs/g_pack.png','tactical',mons=((6,1,1,1.5),(7,3,1,1.5),(5,5,1,1.5)),cover=((3,1),(8,2),(0,5),(9,5)))
    make('refs/g_duo.png','tactical',mons=((6,1,2,2.8),(7,5,1,1.6)),cover=((4,2),(0,1),(4,5)))
    make('refs/g_boss.png','tactical',cols=12,rows=8,hero=(2,5),mons=((6,2,3,4.4),),cover=((4,1),(1,2),(10,6),(5,6)),dist=29)
