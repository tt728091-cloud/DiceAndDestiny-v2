"""lay the bald drawing exactly over the original -> work/nohead_o.png + body mask; work/w_nohead.npz (map original px -> bald px)"""
import cv2,numpy as np; from PIL import Image; from scipy import ndimage as nd
o=np.asarray(Image.open('../art/01-hollow-dark-1-new.png').convert('L')); n=np.asarray(Image.open('cand/nohead-a.png').convert('L')); G=np.load('work/m_nohead.npz')['G']; H,W=o.shape
xx,yy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); 
# places in the original where the body itself is drawn (no hair, stick, ground)
b=cv2.fillPoly(np.zeros((H,W),np.uint8),[np.array(p,np.int32) for p in ([(470,250),(560,180),(700,240),(800,430),(840,560),(790,650),(730,720),(800,800),(870,960),(850,1090),(745,1095),(790,980),(690,850),(620,740),(600,800),(745,1020),(740,1045),(570,1062),(690,960),(530,770),(560,600),(640,500),(560,560),(520,560),(490,665),(425,665),(425,580),(560,470),(460,340)],)],1).astype(np.float32); b=cv2.GaussianBlur(b,(0,0),4)
cl=cv2.createCLAHE(3,(8,8)); f=-G; 
for sig,scale in ((9,.35),(6,.5),(4,1.),(3,1.)):
    w=cv2.remap(n,xx+f[...,0],yy+f[...,1],1); A=cv2.resize(cv2.GaussianBlur(o.astype(np.float32)*b,(0,0),1.2/scale**.5),None,fx=scale,fy=scale,interpolation=3).clip(0,255).astype(np.uint8); B=cv2.resize(cv2.GaussianBlur(w.astype(np.float32)*b,(0,0),1.2/scale**.5),None,fx=scale,fy=scale,interpolation=3).clip(0,255).astype(np.uint8)
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); u=d.calc(cl.apply(A),cl.apply(B),None); u=cv2.resize(u,(W,H))/scale; m=b*(np.hypot(*u.transpose(2,0,1))<22/ (scale*2)); s=sig*3
    u=np.dstack([cv2.GaussianBlur(u[...,i]*m,(0,0),s)/(cv2.GaussianBlur(m,(0,0),s)+.02) for i in (0,1)]); f=f+u; print(scale,'move',np.median(np.hypot(*u.transpose(2,0,1))[b>.5]).round(2))
w=cv2.remap(n,xx+f[...,0],yy+f[...,1],2); np.savez('work/w_nohead.npz',f=f); Image.fromarray(w).save('work/nohead_o.png')
m=nd.binary_fill_holes(nd.binary_closing(cv2.GaussianBlur(w.astype(np.float32),(0,0),1.3)>24,iterations=4)); l,k=nd.label(m); m=l==np.argmax(np.bincount(l.ravel())[1:])+1; Image.fromarray((m*255).astype(np.uint8)).save('work/body_mask.png')
a=np.dstack([w,o,o]); Image.fromarray(np.hstack([a[130:1130,200:900],np.dstack([m*200,o,o]).astype(np.uint8)[130:1130,200:900]])).save('shot/warp.png')
