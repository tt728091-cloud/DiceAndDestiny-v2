"""feet: shift small blocks onto the original, then blend"""
import cv2,numpy as np; from PIL import Image; from scipy import ndimage as nd
o=np.asarray(Image.open('../art/01-hollow-dark-1-new.png').convert('L')); n=np.asarray(Image.open('cand/nohead-a.png').convert('L')); f=np.load('work/w_nohead.npz')['f']; H,W=o.shape; xx,yy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
w=cv2.remap(n,xx+f[...,0],yy+f[...,1],1); hp=lambda a:cv2.GaussianBlur(a.astype(np.float32),(0,0),1.)-cv2.GaussianBlur(a.astype(np.float32),(0,0),9); A,B=hp(o),hp(w); pts=[]
for (x,y) in [(600,1048),(630,1035),(660,1020),(690,1005),(715,1015),(700,980),(765,1078),(785,1080),(805,1075),(825,1070),(800,1040),(825,1030),(830,990),(845,965),(815,960),(690,960),(790,900),(650,900)]:
    r=17; R=16; T=A[y-r:y+r,x-r:x+r]; Q=B[y-r-R:y+r+R,x-r-R:x+r+R]; c=cv2.matchTemplate(Q,T,cv2.TM_CCOEFF_NORMED); _,mx,_,p=cv2.minMaxLoc(c); pts.append((x,y,p[0]-R,p[1]-R,mx)); print(x,y,p[0]-R,p[1]-R,round(mx,2))
P=np.array([p for p in pts if p[4]>.45]); num=np.zeros((H,W,2),np.float32); den=np.zeros((H,W),np.float32)
for x,y,dx,dy,c in P: g=np.exp(-((xx-x)**2+(yy-y)**2)/(2*16**2))*c; num+=g[...,None]*np.array([dx,dy],np.float32); den+=g
f2=f+(num/(den+.04)[...,None]).astype(np.float32); w=cv2.remap(n,xx+f2[...,0],yy+f2[...,1],2); np.savez('work/w_nohead.npz',f=f2,f0=f); Image.fromarray(w).save('work/nohead_o.png')
m=nd.binary_fill_holes(nd.binary_closing(cv2.GaussianBlur(w.astype(np.float32),(0,0),1.3)>24,iterations=4)); l,k=nd.label(m); m=l==np.argmax(np.bincount(l.ravel())[1:])+1; Image.fromarray((m*255).astype(np.uint8)).save('work/body_mask.png')
Image.fromarray(np.dstack([w,o,o])[930:1110,540:880]).resize((1360,720)).save('shot/warp2.png')
