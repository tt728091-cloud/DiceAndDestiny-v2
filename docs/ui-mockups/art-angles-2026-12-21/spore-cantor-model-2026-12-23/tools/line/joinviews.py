"""four finer pieces of every side -> one picture. A piece that does not show what belongs there (the picture maker drew something of its own) is left out: the whole view stays there instead"""
from k import *; from views import VW; B=2048; t=1184
for n in VW:
    p=f'work/pen/{n}.png'
    if not os.path.exists(p): continue
    base=np.asarray(Image.open(p).convert('L').resize((B,B),Image.LANCZOS)).astype(np.float32); o=np.zeros((B,B),np.float32); W=np.zeros((B,B),np.float32)+.04; o+=base*.04; w1=np.clip(np.minimum(np.arange(t),np.arange(t)[::-1])/110,0,1)+1e-3
    for k,(x,y) in enumerate(((0,0),(B-t,0),(0,B-t),(B-t,B-t))):
        f=f'work/pen2/{n}_{k}.png'
        if not os.path.exists(f): continue
        q=np.asarray(Image.open(f).convert('L').resize((t,t),Image.LANCZOS)).astype(np.float32); c=base[y:y+t,x:x+t]; h=lambda a:cv2.GaussianBlur(a,(0,0),7); a_,b_=h(c),h(q); m1,m2=a_>22,b_>22; mm=m1|m2; ov=(m1&m2).sum()/max(1,mm.sum()); cr=np.corrcoef(a_[mm],b_[mm])[0,1]
        e=60; _,_,_,l_=cv2.minMaxLoc(cv2.matchTemplate(cv2.copyMakeBorder(a_,e,e,e,e,cv2.BORDER_REPLICATE),b_,cv2.TM_CCOEFF_NORMED)); sx,sy=l_[0]-e,l_[1]-e  # a piece drawn a little to one side is slid into place, if that makes it fit better
        if 1<=max(abs(sx),abs(sy))<e:
            q2=cv2.warpAffine(q,np.float32([[1,0,sx],[0,1,sy]]),(t,t),borderMode=cv2.BORDER_REPLICATE); b2=h(q2); n1=a_>22; n2=b2>22; m2_=n1|n2; o2=(n1&n2).sum()/max(1,m2_.sum()); c2=np.corrcoef(a_[m2_],b2[m2_])[0,1]
            if c2>cr+.01 and o2>ov-.005: print('  %s_%d slid by %.1f, %.1f: shading %.2f -> %.2f'%(n,k,sx,sy,cr,c2)); q,ov,cr=q2,o2,c2
        try:  # and a slight stretch is taken out the same way
            _,Mx=cv2.findTransformECC(cv2.resize(a_,(592,592))/255.,cv2.resize(h(q),(592,592))/255.,np.eye(2,3,dtype=np.float32),cv2.MOTION_AFFINE,(3,80,1e-5),None,5); Mx[:,2]*=t/592.; far=np.abs(Mx@np.float32([[0,t,0,t],[0,0,t,t],[1,1,1,1]])-np.float32([[0,t,0,t],[0,0,t,t]])).max()
            if far<60:
                q2=cv2.warpAffine(q,Mx,(t,t),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE); b2=h(q2); n1=a_>22; n2=b2>22; m2_=n1|n2; o2=(n1&n2).sum()/max(1,m2_.sum()); c2=np.corrcoef(a_[m2_],b2[m2_])[0,1]
                if c2>cr+.002 and o2>ov-.005: print('  %s_%d stretched by up to %.1f: shading %.3f -> %.3f'%(n,k,far,cr,c2)); q,ov,cr=np.clip(q2,0,255),o2,c2
        except cv2.error: pass
        good=(ov>.8 and cr>.8) or (ov>.7 and cr>.95); print('  %s_%d outline %.2f shading %.2f %s'%(n,k,ov,cr,'' if good else 'WRONG, not used')); 
        if not good: continue
        g=lambda a:cv2.GaussianBlur(a,(0,0),30); q=q*np.clip((g(c)+6)/(g(q)+6),.6,1.6); w=np.ones((t,t),np.float32)
        if x==0: w*=np.where(np.arange(t)>t//2,w1,1)[None]
        else: w*=np.where(np.arange(t)<t//2,w1,1)[None]
        if y==0: w*=np.where(np.arange(t)>t//2,w1,1)[:,None]
        else: w*=np.where(np.arange(t)<t//2,w1,1)[:,None]
        o[y:y+t,x:x+t]+=q*w; W[y:y+t,x:x+t]+=w
    Image.fromarray((o/W).clip(0,255).astype(np.uint8)).save(f'work/pen2/{n}.png')
print('joined')
