import os,json,numpy as np,cv2; from PIL import Image; D=os.environ['O']+'/rot/'
a=np.asarray(Image.open(D+'base3.png').convert('L')).astype(np.float32); H,W=a.shape
def poly(p,s=0): m=np.zeros((H,W),np.float32); cv2.fillPoly(m,[np.array(p,np.int32)],1.,cv2.LINE_AA); return cv2.GaussianBlur(m,(0,0),s) if s else m
def fill(p,v=2,s=1.5): global a; m=poly(p,s); a=a*(1-m)+v*m
# strays: end of the old thread, scraps by the elbow, old thread loops on the ground
fill([(110,1180),(250,1180),(335,1150),(345,1215),(300,1262),(300,1300),(200,1310),(110,1230)]); fill([(236,852),(268,858),(268,882),(240,905)],2,2)
fill([(590,1322),(596,1305),(668,1308),(690,1335),(800,1345),(810,1392),(596,1392),(560,1330)]); fill([(585,1285),(640,1325),(628,1352),(588,1335)],2,1)
# lizard scales on the far thigh, right of a seam
sc=np.zeros((H,W),np.float32); r=13
for j,y in enumerate(range(900,1240,9)):
    for x in range(330+(j%2)*r,520,2*r): cv2.ellipse(sc,(x,y),(r-1,12),-12,0,180,1.,2,cv2.LINE_AA)
m=poly([(392,928),(430,948),(456,1000),(470,1080),(462,1160),(440,1195),(400,1150),(420,1080),(414,1000)],3); lum=cv2.GaussianBlur(a,(0,0),5); a=a*(1-m)+m*np.clip(lum*1.25*(1-sc*.85)+8,0,255)
# crude hand-sewn seams: a dark split, white thread ticks across it
rng=np.random.default_rng(5)
def seam(pts,gap=15,L=11,w=2):
    global a; p=np.array(pts,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; t=np.arange(0,d[-1],1.5); q=np.c_[np.interp(t,d,p[:,0]),np.interp(t,d,p[:,1])]; k=np.ones(21)/21; q=np.c_[np.convolve(np.pad(q[:,0],10,'edge'),k,'valid'),np.convolve(np.pad(q[:,1],10,'edge'),k,'valid')]
    cv2.polylines(a,[q.astype(np.int32)],False,4.,5,cv2.LINE_AA)
    for i in range(6,len(q)-6,int(gap/1.5)):
        u=q[i+5]-q[i-5]; u/=np.hypot(*u); n=np.array([-u[1],u[0]])+u*rng.uniform(-.45,.45); l=L*rng.uniform(.5,.95); A,B=q[i]-n*l,q[i]+n*l; cv2.line(a,tuple(A.astype(int)),tuple(B.astype(int)),4.,w+4,cv2.LINE_AA); cv2.line(a,tuple(A.astype(int)),tuple(B.astype(int)),205.,w,cv2.LINE_AA)
seam([(372,920),(408,965),(418,1030),(414,1090),(398,1150)]); seam([(322,1062),(345,1115),(385,1178)],14,9); seam([(905,775),(922,700),(952,620),(964,560)],15,9); seam([(776,628),(800,612),(840,626),(868,660)],13,8); seam([(730,1130),(690,1165),(640,1180)],14,9)
seam([(236,672),(262,690),(292,694)],12,9); seam([(842,1040),(880,1050),(910,1060)],13,9)
# the spool wound on a bone, its thread runs up behind the thigh to the hand
s=np.asarray(Image.open(D+'g/s1.png').convert('L')).astype(np.float32); k=768/600; x0,y0,x1,y1=[int(v*k) for v in (110,110,475,370)]; s=s[y0:y1,x0:x1].copy(); h,w=s.shape
cv2.fillPoly(s,[(np.array([(232,300),(255,322),(300,345),(420,400),(560,300),(480,250),(425,270),(428,212),(440,170),(475,250),(420,250),(330,300),(238,332)])*k-[x0,y0]).astype(np.int32)] if 0 else [(np.array([(237,305),(330,262),(414,236),(420,262),(475,262),(475,372),(235,372)])*k-[x0,y0]).astype(np.int32)],0)
w2=176; h2=int(h*w2/w); s=cv2.resize(s,(w2,h2),interpolation=cv2.INTER_AREA); X,Y=560,1272; mm=(cv2.GaussianBlur(cv2.morphologyEx((s>25).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)).astype(np.float32),(0,0),1)); a[Y:Y+h2,X:X+w2]=a[Y:Y+h2,X:X+w2]*(1-mm)+s*.86*mm
q=np.array([(660,1180),(657,1230),(662,1275),(668,1300)]); cv2.polylines(a,[q],False,235.,2,cv2.LINE_AA)
Image.fromarray(a.clip(0,255).astype(np.uint8)).save(D+'base4.png')
