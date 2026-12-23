"""tone like the approved drawing, old-bone tint, picture beside its source. fin.py <folder>"""
import os,sys,numpy as np,cv2; from PIL import Image; O=os.environ['O']; D=sys.argv[1].rstrip('/')+'/'; w=''; R=np.load(D+'big.npy'); H,W=R.shape
A=np.asarray(Image.open(O+'/art/01-hollow-dark-1-new.png').convert('RGB')).astype(np.float32); la=A.mean(2); ma=cv2.GaussianBlur(la,(0,0),2)>24
q=np.linspace(0,1,65); k=1280/ (H/1.0) ; s=cv2.resize(R,(int(W*1100/H),1100),interpolation=cv2.INTER_AREA); m=cv2.GaussianBlur(s,(0,0),2)>14; print(w,'mean light',s[m].mean().round(1),'approved',la[ma].mean().round(1))
g=1.0
for _ in range(30):   # one smooth curve, so whites stay white and the greys sink
    t=255*(s/255)**g; g*=1+.25*(t[m].mean()-100)/100
g=float(np.clip(g,.6,1.6)); R=255*(np.clip(R,0,255)/255)**g; print('curve',round(g,2)); lut=np.array([[A[...,c][(abs(la-l)<5)].mean() if (abs(la-l)<5).sum()>50 else l for c in range(3)] for l in range(0,256,8)]); lut=lut/np.maximum(lut.mean(1,keepdims=True),1); lut=1+(lut-1)*.8; lut[:3]=1
C=np.stack([R*np.interp(R,np.arange(0,256,8),lut[:,c]) for c in range(3)],2).clip(0,255); C=np.maximum(C,np.array([7,7,8])); I=Image.fromarray(C.astype(np.uint8)); I.save(D+'final.png'); print(I.size)
I.resize((1400,int(1400*H/W)),Image.LANCZOS).save(D+'n.png')
