# texture -> texture + normal map for the live test: nrm.py in out [strength]
import sys,cv2,numpy as np
a=cv2.imread(sys.argv[1]); k=float(sys.argv[3]) if len(sys.argv)>3 else 2.2
g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype(np.float32)/255; h=g-cv2.GaussianBlur(g,(0,0),24); h=cv2.GaussianBlur(h,(0,0),.7); dx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)*k; dy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)*k; n=np.dstack([np.ones_like(h),dy,-dx]); n/=np.linalg.norm(n,axis=2,keepdims=True)
cv2.imwrite(sys.argv[2]+'.png',a); cv2.imwrite(sys.argv[2]+'_n.png',np.clip((n*.5+.5)*255,0,255).astype(np.uint8))
