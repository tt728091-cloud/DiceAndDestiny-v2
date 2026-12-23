import cv2,numpy as np,glob
B={'d01':(.385,.815,.445,.885,70),'d02':(.465,.765,.525,.84,75),'d03':(.378,.785,.438,.868,78),'d04':(.48,.82,.54,.886,72),'d07':(.385,.808,.44,.882,-72),'d09':(.475,.70,.53,.80,74),'d10':(.395,.80,.445,.872,-66),'d11':(.392,.805,.44,.875,-68)}
for f in sorted(glob.glob('cand/hollow/d*.png')):
    k=f.split('/')[-1][:3]
    if k in('d05','d08'): continue
    im=cv2.imread(f); h,w=im.shape[:2]
    if k in B:
        x0,y0,x1,y1=[int(v*s) for v,s in zip(B[k],(w,h,w,h))]; dx=B[k][4]; m=np.zeros((h,w),np.float32); m[y0:y1,x0:x1]=1; m=cv2.GaussianBlur(m,(0,0),5)[...,None]; im=(im*(1-m)+np.roll(im,-dx,1)*m).clip(0,255).astype(np.uint8); cv2.imwrite(f'out/review/nm_{k}.jpg',im[max(0,y0-90):y1+60,max(0,x0-120):x1+120])
    cv2.imwrite('cand/hollow/clean/'+f.split('/')[-1],im)
