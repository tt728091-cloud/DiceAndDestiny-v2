"""slide a redrawn view onto the model it was drawn from: first a slight stretch, then a slow, smooth shift that differs from place to place"""
import numpy as np,cv2
def fitness(a,b): m=(a>22)|(b>22); return float(np.corrcoef(a[m],b[m])[0,1])
def register(i,v,sm=26,most=16,N=1024,say=''):
    """i: redrawn picture, v: guide of the same view (any size). Returns i moved, same size as i"""
    H=i.shape[0]; r=lambda x:cv2.resize(x,(N,N),interpolation=cv2.INTER_AREA).astype(np.float32); h=lambda a,s=4:cv2.GaussianBlur(a,(0,0),s); a0,b0=r(v),r(i); a,b=h(a0),h(b0); r0=fitness(a,b); e=40; _,_,_,l=cv2.minMaxLoc(cv2.matchTemplate(cv2.copyMakeBorder(a,e,e,e,e,cv2.BORDER_REPLICATE),b,cv2.TM_CCOEFF_NORMED)); M=np.float32([[1,0,-(l[0]-e)],[0,1,-(l[1]-e)]])
    try: _,M2=cv2.findTransformECC(a/255.,b/255.,M.copy(),cv2.MOTION_AFFINE,(3,80,1e-5),None,5)
    except cv2.error: M2=M
    y,x=np.mgrid[0:N,0:N].astype(np.float32); at=lambda M:(M[0,0]*x+M[0,1]*y+M[0,2],M[1,0]*x+M[1,1]*y+M[1,2]); best=None
    for m in (np.float32([[1,0,0],[0,1,0]]),M,M2):
        mx,my=at(m); q=cv2.remap(b,mx,my,cv2.INTER_LINEAR); c=fitness(a,q)
        if np.hypot(mx-x,my-y).max()<45 and (best is None or c>best[0]): best=(c,mx,my)
    c1,mx,my=best
    # local shift: compare light evened out, so grey clay against finished ink does not matter
    ev=lambda x:(lambda m,s:np.clip(128+45*(h(x,2.2)-m)/(s+6),0,255).astype(np.uint8))(h(x,22),np.sqrt(np.maximum(h(x*x,22)-h(x,22)**2,0)))
    D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); D.setFinestScale(1); w=h(((h(a0,3)>14)).astype(np.float32),sm)+.03; gx,gy=mx,my; best=(c1,mx,my)
    for k in range(4):
        q=cv2.remap(b0,gx,gy,cv2.INTER_LINEAR); fl=D.calc(ev(a0),ev(q),None); m=(h(a0,3)>14); fl=np.clip(fl,-12,12); fx,fy=[h(np.where(m,fl[...,j],0).astype(np.float32),sm)/w for j in (0,1)]; gx,gy=gx+fx,gy+fy; d=np.hypot(gx-mx,gy-my); f=np.minimum(1,most/np.maximum(d,1e-3)); gx,gy=mx+(gx-mx)*f,my+(gy-my)*f; c=fitness(a,cv2.remap(b,gx,gy,cv2.INTER_LINEAR))
        if c>best[0]: best=(c,gx,gy)
    c2,mx,my=best; print('  %-6s lined up with the model: %.3f -> %.3f -> %.3f, up to %.1f of %d'%(say,r0,c1,c2,np.hypot(mx-x,my-y)[h(a0,3)>14].max(),N)); k=H/N; up=lambda q:cv2.resize(q,(H,H),interpolation=cv2.INTER_CUBIC); X,Y=np.meshgrid(np.arange(H,dtype=np.float32),np.arange(H,dtype=np.float32)); dx,dy=up(mx-x)*k,up(my-y)*k
    return np.clip(cv2.remap(i.astype(np.float32),X+dx,Y+dy,cv2.INTER_CUBIC),0,255)
