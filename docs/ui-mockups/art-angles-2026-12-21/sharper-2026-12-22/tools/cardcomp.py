"""paint the camera-matched pictures over a rendered board, pixel for pixel (what a 2D engine would do)"""
import json,math,sys,numpy as np,cv2
from PIL import Image,ImageFilter
def project(cfg,p):
    _,yaw,pit,dist,look=cfg['camera'][0]; y,a=math.radians(yaw),math.radians(pit); L=np.array(look,float); cam=L+dist*np.array([math.sin(y)*math.cos(a),-math.cos(y)*math.cos(a),math.sin(a)]); f=L-cam; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); d=np.array(p,float)-cam; W,H=cfg['res']; k=cfg.get('lens',60)/36*W; z=d@f; return W/2+k*(d@r)/z,H/2-k*(d@u)/z,k/z
def comp(name,cards,out,grade=None):
    cfg=json.load(open(f'b3/{name}.json')); im=Image.open(f'b3/{name}.png').convert('RGBA'); C,R=cfg.get('cols',10),cfg.get('rows',7)
    for c in sorted(cards,key=lambda c:c['pos'][1]):
        px,py,k=project(cfg,(c['pos'][0]-C/2,R/2-c['pos'][1],0)); a=np.asarray(Image.open(f"fig/{c['cut']}.png").convert('RGBA')).astype(np.float32); al=a[...,3]; ys,xs=np.where(al>128)
        # the base: widest dark run near the bottom gives its centre and width
        y1=ys.max(); rows=[(xs[ys==yy].max()-xs[ys==yy].min(),yy) for yy in range(int(y1-(y1-ys.min())*.45),y1,4)]; wb=c.get('basew') or max(rows)[0]; bx,by=c.get('base',((xs.min()+xs.max())/2,y1-wb*.38)); s=2*c['r']*k/wb
        g=c.get('gain',(1,1,1)); rgb=np.clip(((a[...,:3]/255)**c.get('gamma',1.25))*np.array(g)*255,0,255); b=Image.fromarray(np.dstack([rgb,al]).astype(np.uint8)); w,h=int(b.width*s),int(b.height*s); b=b.resize((w,h),Image.LANCZOS)
        if s<1: q=b.filter(ImageFilter.UnsharpMask(.9,55,0)); q.putalpha(b.getchannel('A')); b=q
        im.alpha_composite(b,(int(px-bx*s),int(py-by*s))) if px-bx*s>=0 and py-by*s>=0 else im.paste(b,(int(px-bx*s),int(py-by*s)),b)
    im.convert('RGB').save(out); print(out)
