"""True-perspective tactics board guide. project(x,y,z)->pixel; draws board, cover blocks, footprints."""
import math, sys
from PIL import Image, ImageDraw
W,H=1536,864; COLS,ROWS=10,7
def cam(pitch=43,dist=25,fov=20.5,yaw=0,look=(5,2.75,0)):
    p,y=math.radians(pitch),math.radians(yaw); f=(H/2)/math.tan(math.radians(fov/2))
    def project(X,Y,Z=0):
        dx,dy,dz=X-look[0],Y-look[1],Z-look[2]
        rx=dx*math.cos(y)-dy*math.sin(y); ry=dx*math.sin(y)+dy*math.cos(y)
        # camera behind (+y toward viewer), looking down
        depth=dist-(ry*math.cos(p)+dz*math.sin(p)); up=dz*math.cos(p)-ry*math.sin(p)
        return (W/2+f*rx/depth, H/2-f*up/depth)
    return project
def guide(hero=(2,4),mon=(6,2,2),cover=((4,1),(1,1),(8,5),(5,5)),yaw=0,base='#b9b0a0',line='#6b6458',bg='#0b0a0a',markers=True,pawns=False,ss=2):
    P=cam(yaw=yaw); im=Image.new('RGB',(W*ss,H*ss),bg); d=ImageDraw.Draw(im)
    q=lambda pts,**k: d.polygon([(a*ss,b*ss) for a,b in pts],**k)
    # slab
    q([P(0,ROWS),P(COLS,ROWS),P(COLS,ROWS,-.45),P(0,ROWS,-.45)],fill='#4a443c')
    for r in range(ROWS):
        for c in range(COLS):
            q([P(c,r),P(c+1,r),P(c+1,r+1),P(c,r+1)],fill=base)
    if markers:
        x,y=hero; q([P(x,y),P(x+1,y),P(x+1,y+1),P(x,y+1)],fill='#5f86ad')
        x,y,s=mon; q([P(x,y),P(x+s,y),P(x+s,y+s),P(x,y+s)],fill='#a8463c')
    for c in range(COLS+1): d.line([tuple(v*ss for v in P(c,0)),tuple(v*ss for v in P(c,ROWS))],fill=line,width=3*ss)
    for r in range(ROWS+1): d.line([tuple(v*ss for v in P(0,r)),tuple(v*ss for v in P(COLS,r))],fill=line,width=3*ss)
    for (c,r) in sorted(cover,key=lambda t:t[1]):
        a,b,h=.14,.86,.95
        q([P(c+a,r+a,h),P(c+b,r+a,h),P(c+b,r+b,h),P(c+a,r+b,h)],fill='#8f877a',outline=line)
        q([P(c+a,r+b,h),P(c+b,r+b,h),P(c+b,r+b),P(c+a,r+b)],fill='#6a6358',outline=line)
        side=c+a if c+.5>COLS/2 else c+b
        q([P(side,r+a,h),P(side,r+b,h),P(side,r+b),P(side,r+a)],fill='#57514a',outline=line)
    if pawns:
        def ell(cx,cy,rx,h,fill,z0=0):
            bx,by=P(cx,cy,z0); tx,ty=P(cx,cy,z0+h); r=abs(P(cx+rx,cy,z0)[0]-bx)
            d.ellipse([(bx-r)*ss,ty*ss,(bx+r)*ss,(by+r*.45)*ss],fill=fill)
        x,y=hero; ell(x+.5,y+.55,.25,1.05,'#e8e4da'); hx,hy=P(x+.5,y+.55,1.3); r=13; d.ellipse([(hx-r)*ss,(hy-r)*ss,(hx+r)*ss,(hy+r)*ss],fill='#e8e4da')
        x,y,s=mon; ell(x+s/2,y+s*.62,.95,2.75,'#3a2f35')
    return im.resize((W,H),Image.LANCZOS)
if __name__=='__main__':
    guide(markers=False,pawns=True,hero=(2,3),mon=(6,2,2),cover=((4,1),(0,1),(8,5),(4,5))).save(sys.argv[1].replace('.png','_pawns.png')); guide().save(sys.argv[1]); guide(markers=False).save(sys.argv[1].replace('.png','_plain.png'))
