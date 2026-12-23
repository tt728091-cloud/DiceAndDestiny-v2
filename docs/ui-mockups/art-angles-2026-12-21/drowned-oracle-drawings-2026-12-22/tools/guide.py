import os,json,numpy as np,cv2; from PIL import Image; O=os.environ['O']; i=O+'/dr/in/'
# chest: flat bony ribcage painted into the guide, only on skin
t=np.asarray(Image.open(i+'t-torso.png').convert('L')).astype(np.float32)/255; H,W=t.shape; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); cx=512+(yy-140)*.03
poly=np.array([(395,95),(560,60),(700,95),(735,200),(728,380),(705,455),(660,500),(420,500),(372,455),(345,380),(338,240)],np.int32); sk=np.zeros((H,W),np.uint8); cv2.fillPoly(sk,[poly],255); sk=cv2.GaussianBlur(sk.astype(np.float32)/255,(0,0),7); smooth=cv2.GaussianBlur(t,(0,0),30)
u=(xx-cx)/190; rib=np.zeros_like(t)
for k in range(8):
    y0=165+k*39; yc=y0+46*np.abs(u)**1.5+(-14)*np.exp(-(np.abs(u)-.15)**2/.02)*0; d=(yy-yc)/(8.5); rib=np.maximum(rib,np.exp(-d*d)*(np.abs(u)>.10)*(np.abs(u)<1.02))
g=.34+.24*(1-np.abs(u)**2.2).clip(0,1); g=g*(1-.88*rib); st=np.exp(-((xx-cx)/9)**2)*(yy>130)*(yy<430); g=g*(1-.45*st)
g=g*(.86+.28*np.random.default_rng(2).random((H,W)).astype(np.float32)); g=cv2.GaussianBlur(g,(0,0),1.3)
belly=1-1/(1+np.exp(-(yy-455-30*(1-np.abs(u)))/8)); g=g*(.25+.75*belly)
# leave the hair, net and the torn holes as they are
dark=cv2.GaussianBlur((t<smooth*.62).astype(np.float32),(0,0),1.2); hole=np.maximum(np.exp(-(((xx-470)/52)**2+((yy-190)/58)**2)**2),np.exp(-(((xx-652)/62)**2+((yy-285)/92)**2)**2)); a=sk*(1-dark*.9)*(1-hole*.85)
n=t*(1-a)+g*a; Image.fromarray((np.dstack([n]*3).clip(0,1)*255).astype(np.uint8)).save(i+'t-torso2.png')
h=np.asarray(Image.open(i+'t-head.png').convert('L')).astype(np.float32)/255; Hh=h.shape[0]; yy,xx=np.mgrid[0:Hh,0:Hh].astype(np.float32); np.save(O+'/dr/h.npy',h)
def hole(h,x,y,rx,ry): q=((xx-x)/(rx*(.55+.45*np.clip((yy-y+ry)/(2*ry),0,1))))**2+((yy-y)/ry)**2; return h*(1-np.exp(-q**3)*.97)
h=hole(h,496,728,30,36); Image.fromarray((np.dstack([h]*3).clip(0,1)*255).astype(np.uint8)).save(i+'t-head2.png')
o=np.hstack([n,h]); Image.fromarray((o.clip(0,1)*255).astype(np.uint8)).save(O+'/dr/n.png')
