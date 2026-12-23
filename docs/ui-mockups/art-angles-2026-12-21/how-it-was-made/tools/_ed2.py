import cv2,numpy as np
im=cv2.imread('out/fields/repainter.jpg'); im=cv2.resize(im,(240,135),interpolation=cv2.INTER_AREA); lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).reshape(-1,3).astype(np.float32)
cv2.setRNGSeed(1); _,l,c=cv2.kmeans(lab,5,None,(3,40,.5),4,cv2.KMEANS_PP_CENTERS); c=c[np.argsort(c[:,0])]
b=cv2.cvtColor(c[None].round().astype(np.uint8),cv2.COLOR_LAB2BGR)[0]; h=['#%02x%02x%02x'%(x[2],x[1],x[0]) for x in b]; print(h)
p='tools/rules.py'; s=open(p).read(); s=s.replace("'Lacquer black under a sick yellow sky',None)","'Lacquer black under a sick yellow sky',%r)"%h)
if 'His country' not in s: s=s.replace("('The Hollow Dark','burden'","('His country','repainter','Lacquer black under a sick yellow sky',%r),('The Hollow Dark','burden'"%h)
open(p,'w').write(s)
