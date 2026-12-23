"""how each drawing lies over the original: matching pen strokes -> smooth shift. match.py other.png out.npz"""
import sys,cv2,numpy as np; from PIL import Image; from scipy.interpolate import RBFInterpolator; from scipy.spatial import cKDTree
o=np.asarray(Image.open('../art/01-hollow-dark-1-new.png').convert('L')); n=np.asarray(Image.open(sys.argv[1]).convert('L').resize((1024,1280),3))
cl=cv2.createCLAHE(3,(8,8)); s=cv2.SIFT_create(12000,contrastThreshold=.01); K=2; up=lambda a:cv2.resize(cl.apply(a),None,fx=K,fy=K,interpolation=3)
ka,da=s.detectAndCompute(up(n),None); kb,db=s.detectAndCompute(up(o),None); A=np.array([k.pt for k in ka])/K; B=np.array([k.pt for k in kb])/K; sa=np.array([k.size for k in ka]); 
# only look close by
tb=cKDTree(B); P=[];Q=[]
for i,js in enumerate(tb.query_ball_point(A,55)):
    if len(js)<3: continue
    d=np.linalg.norm(db[js]-da[i],axis=1); k=np.argsort(d)[:2]; b=[j for j in js]
    if d[k[0]]<.78*d[k[1]] and d[k[0]]<260: P.append(A[i]); Q.append(B[b[k[0]]])
P,Q=np.array(P),np.array(Q); D=Q-P; print('matches',len(P))
for _ in range(4):
    t=cKDTree(P); _,j=t.query(P,k=13); m=np.median(D[j[:,1:]],axis=1); e=np.linalg.norm(D-m,axis=1); k=e<5; P,Q,D=P[k],Q[k],D[k]
print('kept',len(P),'shift x,y pct',np.percentile(D,[5,50,95],axis=0).round(1).tolist())
f=RBFInterpolator(P,D,neighbors=40,smoothing=30,kernel='thin_plate_spline'); yy,xx=np.mgrid[0:1280:16,0:1024:16]; g=f(np.c_[xx.ravel(),yy.ravel()]).reshape(80,64,2).astype(np.float32); d,_=cKDTree(P).query(np.c_[xx.ravel(),yy.ravel()]); g=np.clip(g,-60,60)
F=cv2.resize(g,(1024,1280),interpolation=cv2.INTER_CUBIC); np.savez(sys.argv[2],P=P,Q=Q,F=F)
# check: bring the other drawing onto the original (approximate inverse)
xx,yy=np.meshgrid(np.arange(1024,dtype=np.float32),np.arange(1280,dtype=np.float32)); G=np.zeros_like(F)
for _ in range(6): G=cv2.remap(F,xx-G[...,0],yy-G[...,1],1)
w=cv2.remap(n,xx-G[...,0],yy-G[...,1],2); np.savez(sys.argv[2],P=P,Q=Q,F=F,G=G); im=np.dstack([w,o,o]); [cv2.circle(im,tuple(int(v) for v in q),1,(255,255,0),-1) for q in Q]; Image.fromarray(im).save('shot/match.png')
