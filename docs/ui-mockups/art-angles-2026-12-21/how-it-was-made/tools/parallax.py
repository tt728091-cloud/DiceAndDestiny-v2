"""parallax.py out.mp4 image secs mode [amt] : slow camera move through a painting, using its depth. mode: in|out|left|right|up|down"""
import sys,os,subprocess,numpy as np,cv2
from scipy import ndimage as nd
S=os.getcwd(); out,im,secs,mode=sys.argv[1:5]; amt=float(sys.argv[5]) if len(sys.argv)>5 else 1.; W,H=1280,720; n=int(float(secs)*24); key=os.path.basename(im).rsplit('.',1)[0]; dp=f'depth/pl-{key}.png'
if not os.path.exists(dp): subprocess.run(['venv/bin/python','tools/depth.py',os.path.join(S,im),os.path.join(S,dp)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
I=cv2.imread(im); D=cv2.imread(dp,-1).astype(np.float32); D=D if D.ndim==2 else D[...,0]
r=W/H; h,w=I.shape[:2]
if w/h>r: x=int((w-h*r)/2); I=I[:,x:w-x]; D=D[:,x:D.shape[1]-x]
else: y=int((h-w/r)/2); I=I[y:h-y]; D=D[y:D.shape[0]-y]
K=1.5; Wb,Hb=int(W*K),int(H*K); I=cv2.resize(I,(Wb,Hb),interpolation=cv2.INTER_LANCZOS4).astype(np.float32); D=cv2.resize(D,(Wb,Hb)); lo,hi=np.percentile(D,[1,99]); D=np.clip((D-lo)/(hi-lo),0,1); D=cv2.dilate(D,np.ones((7,7))); D=cv2.GaussianBlur(D,(0,0),3.5)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); cx,cy=Wb/2,Hb/2; u=(xx-W/2)*K; v=(yy-H/2)*K
rng=np.random.default_rng(4); P=rng.random((70,3)); ph=rng.random(70)*6.28
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-crf','16','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
vig=1-.35*np.clip((((xx/W-.5)*1.15)**2+((yy/H-.5)*1.1)**2)*2.2,0,1)[...,None]
for i in range(n):
    t=i/max(1,n-1); e=t*t*(3-2*t)*.35+t*.65; zoom=1.06; dx=dy=0; dz=0
    if mode=='in': dz=.13*amt*e
    if mode=='out': dz=.13*amt*(1-e)
    s=(e-.5)*2
    if mode=='left': dx=-34*amt*s; dz=.03*e
    if mode=='right': dx=34*amt*s; dz=.03*e
    if mode=='up': dy=-26*amt*s; dz=.03*e
    if mode=='down': dy=26*amt*s; dz=.03*e
    d=np.full((H,W),.4,np.float32)
    for _ in range(7):
        sc=zoom*(1+dz*(d*1.6+.25)); mx=cx+u/sc+dx*(d-.35); my=cy+v/sc+dy*(d-.35); d=.5*d+.5*cv2.remap(D,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    f=cv2.remap(I,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    fl=1+.03*np.sin(i*.37)+.02*np.sin(i*.91+1); f=np.clip(f,0,255)*vig*fl
    L=np.zeros((H,W),np.float32)
    for k in range(70):
        z=.4+P[k,2]*1.6; x=((P[k,0]+i*.0004*z+.004*np.sin(i*.03+ph[k])+dx*.0004*z)%1)*W; y=((P[k,1]-i*.0005*z)%1)*H; cv2.circle(L,(int(x*8),int(y*8)),int((.5+z*.9)*8),.10+.12*np.sin(i*.05+ph[k])**2,-1,cv2.LINE_AA,3)
    L=cv2.GaussianBlur(L,(0,0),1.1)[...,None]; f=f+L*np.array([150,185,215],np.float32)
    fade=min(1,(i+1)/10,(n-i)/10) if '--fade' in sys.argv else 1
    ff.stdin.write(np.clip(f*fade,0,255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait(); print(out,n,'frames')
