"""bring back the pen shading on a pale part (here the mask) that the overall tone matching washed out. face.py <folder> <strength>"""
import sys,numpy as np,cv2; from PIL import Image; D=sys.argv[1].rstrip('/')+'/'; k=float(sys.argv[2]); R=np.load(D+'big.npy'); H,W=R.shape
a=np.asarray(Image.open(D+'source.png').convert('RGBA')).astype(np.float32); a=cv2.copyMakeBorder(a,20,20,20,20,cv2.BORDER_CONSTANT,value=(0,0,0,0)); c=a[...,:3]*a[...,3:]/255; b=cv2.GaussianBlur(c,(0,0),3)
warm=((b[...,0]>95)&(b[...,0]>=b[...,1]*.98)).astype(np.uint8); warm=cv2.morphologyEx(warm,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8)); n,l,s,_=cv2.connectedComponentsWithStats(warm); m=(l==1+np.argmax(s[1:,4])).astype(np.uint8)
f,_h=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE); cv2.drawContours(m,f,-1,1,-1); w=cv2.GaussianBlur(cv2.resize(m.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR),(0,0),8)
Image.fromarray((cv2.resize(w,(700,700))*255).astype(np.uint8)).save(D+'facemask.png'); np.save(D+'big.npy',(255*(np.clip(R,0,255)/255)**(1+k*w)).astype(np.float32)); print('face area',round(float(m.mean()),3))
