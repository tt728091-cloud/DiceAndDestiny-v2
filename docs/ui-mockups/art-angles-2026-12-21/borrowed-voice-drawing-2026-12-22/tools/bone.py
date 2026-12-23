import numpy as np,cv2,os
O=os.environ['O']+'/bv/'; W,H=1536,1216; C=cv2.imread(O+'f/c1.png').astype(np.float32); U=cv2.imread(O+'f/u1.png').astype(np.float32)
# clear the faded bone, then lay the good one upright from the elbow to the joint
w=np.zeros((H,W),np.float32); cv2.fillPoly(w,[np.array([(252,742),(284,742),(312,960),(300,1118),(262,1118),(262,960)],np.int32)],1); C*=(1-cv2.GaussianBlur(w,(0,0),2)[...,None])
a=np.array((318,1121.)); b=np.array((628,892.)); p=np.array((288,1128.)); q=np.array((267,738.))
u=(b-a)/np.linalg.norm(b-a); v=(q-p)/np.linalg.norm(q-p); s=np.linalg.norm(q-p)/np.linalg.norm(b-a); n1=np.array([-u[1],u[0]]); n2=np.array([-v[1],v[0]]); A=np.outer(v,u)*s+np.outer(n2,n1)*.92; A=np.c_[A,p-A@a].astype(np.float32)
m=np.zeros((H,W),np.float32); e=18; cv2.fillPoly(m,[np.array([a+n1*e,b+n1*e,b-n1*e,a-n1*e]).astype(np.int32)],1); m=cv2.GaussianBlur(m,(0,0),1.5)*np.clip(cv2.GaussianBlur(U.mean(2),(0,0),2.5)/18,0,1)
w_=cv2.warpAffine(U,A,(W,H),flags=cv2.INTER_CUBIC); al=cv2.warpAffine(m,A,(W,H))[...,None]; coat=np.zeros((H,W),np.float32); K=C*(1-al)+w_*al
# joints drawn over the ends
for (cx,cy,r) in ((290,1142,30),(266,732,16)):
    g=np.zeros((H,W),np.float32); cv2.circle(g,(cx,cy),r,1,-1); g=cv2.GaussianBlur(g,(0,0),3)[...,None]*np.clip(U.mean(2,keepdims=True)/60,0,1); K=K*(1-g)+U*g
cv2.imwrite(O+'f/c2.png',np.clip(K,0,255).astype(np.uint8)); cv2.imwrite(O+'_b.png',np.clip(K[660:1216,100:760],0,255).astype(np.uint8))
