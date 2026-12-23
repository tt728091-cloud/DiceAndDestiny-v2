"""the sharp drawing with the original's own tones -> work/art3.npy (3840x3072x3, 0..1) ; the bald one laid over it -> work/bald3.npy ; mask of things in front of the body"""
import cv2,numpy as np; from PIL import Image,ImageDraw
o=np.asarray(Image.open('../art/01-hollow-dark-1-new.png').convert('RGB')).astype(np.float32); a=np.asarray(Image.open('cand/orig3.png').convert('RGB')).astype(np.float32); K=3; H,W=a.shape[:2]
# same light as the original: match blurred brightness
B=lambda x,s:cv2.GaussianBlur(x,(0,0),s); os=cv2.resize(o,(W,H),interpolation=cv2.INTER_CUBIC); g=(B(os.mean(2),15)+3)/(B(a.mean(2),15)+3); a2=a*np.clip(g,.5,1.6)[...,None]; c=(B(os,18)+2)/(B(a2,18)+2); a2=np.clip(a2*np.clip(c,.7,1.4),0,255)
print('mean',o.mean((0,1)).round(1),a.mean((0,1)).round(1),a2.mean((0,1)).round(1)); d=cv2.resize(a2,(1024,1280),interpolation=cv2.INTER_AREA); print('similarity to the original (1 = same)',np.corrcoef(B(d.mean(2),.8).ravel(),B(o.mean(2),.8).ravel())[0,1].round(4)); np.save('work/art3.npy',a2.astype(np.uint8))
f=np.load('work/w_nohead.npz')['f']; n=np.asarray(Image.open('cand/nohead3.png').convert('RGB')).astype(np.float32); f3=cv2.resize(f,(W,H),interpolation=cv2.INTER_CUBIC)*K; xx,yy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); n=cv2.remap(n,xx+f3[...,0],yy+f3[...,1],cv2.INTER_CUBIC); n=np.clip(n,0,255)
# tone of the bald one: like the original where both show skin
np.save('work/bald3.npy',n.astype(np.uint8))
