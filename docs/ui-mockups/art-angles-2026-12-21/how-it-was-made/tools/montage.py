"""montage.py out.mp4 [short] : every boss with its own minions; slow push-in, name, hard cuts with a knock"""
import sys,os,subprocess,numpy as np,cv2; sys.path.insert(0,'tools')
from packlist import Z2
from sound import mux
from trailer import caption,W,H
out=sys.argv[1]; short='short' in sys.argv
ks=[k for k in Z2 if os.path.exists(f'bl/pk_{k}_eye.png') and os.path.exists(f'bl/pk_{k}_top.png')]
n1,n2=(26,0) if short else (38,34)
tmp='out/_mt.mp4'; ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-crf','19','-preset','slow','-pix_fmt','yuv420p',tmp],stdin=subprocess.PIPE)
N=0; EV=[]; prev=None
def cam(im,z,dx,dy):
    h,w=im.shape[:2]; s=W/w*z; M=np.array([[s,0,W/2-(w/2+dx*w)*s],[0,s,H/2-(h/2+dy*h)*s]],np.float32); return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
for i,k in enumerate(ks):
    d=1 if i%2 else -1
    for v,n in (('eye',n1),('top',n2)):
        if not n: continue
        im=cv2.imread(f'bl/pk_{k}_{v}.png'); EV.append((N/24,'boom' if v=='eye' else 'knock',dict(a=.6,d=.7,f0=62,f1=30) if v=='eye' else dict(f=70,d=.14,a=.5)))
        for j in range(n):
            t=j/n; f=cam(im,1.04+.09*t if v=='eye' else 1.12-.07*t,d*.012*(t-.5),-.01*t if v=='eye' else 0)
            if v=='eye' and not short: caption(f,Z2[k][0],min(1,max(0,(j-4)/8)))
            ff.stdin.write(np.clip(f,0,255).astype(np.uint8).tobytes())
        N+=n
ff.stdin.close(); ff.wait(); D=N/24
r=np.random.default_rng(4); t=.6; EV+=[(0,'drone',dict(dur=D,a=.13)),(0,'wind',dict(dur=D,a=.12))]
while t<D-5: EV.append((t,'bow',dict(dur=5.2,f=float(r.choice([73.4,87.3,98,110])),a=.07))); t+=3.7
if short: os.replace(tmp,out)
else: mux(tmp,EV,out,D)
print(out,len(ks),'bosses',round(D,1),'s')
