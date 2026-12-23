import numpy as np,cv2,os
O=os.environ['O']+'/bv/'; W,H=1536,1216; ox,oy=226,112
rd=lambda n:cv2.imread(O+n).astype(np.float32)
m=rd('e/m2-2.png'); a=rd('g/a2.png'); A=np.zeros_like(m); A[100:1088,500:1280]=cv2.resize(a,(780,988),interpolation=cv2.INTER_AREA); m=np.clip((m-10)*1.04,0,255); A=np.clip((A-14)*1.02,0,255)
def poly(P,soft=1.6):
    w=np.zeros(m.shape[:2],np.float32); cv2.fillPoly(w,[np.array(P,np.int32)],1,cv2.LINE_AA); return cv2.GaussianBlur(w,(0,0),soft)
# the stray hand among the coats: cloth from beside it
h=poly([(886,716),(962,722),(966,800),(958,868),(890,866)],5.); src=np.roll(A,-104,1)*.86; A=A*(1-h[...,None])+src*h[...,None]
w=poly([(700,196),(716,240),(722,300),(738,352),(746,420),(752,470),(746,520),(742,574),(770,590),(796,618),(806,676),(850,690),(884,700),(876,760),(872,860),(884,930),(902,972),(930,1012),(920,1050),(1280,1070),(1280,150),(800,150)])
sh=cv2.GaussianBlur(np.roll(w,(14,-10),(0,1)),(0,0),16); M=m*(1-.8*np.clip(sh*1.2,0,1)[...,None]*(1-w[...,None])); M=M*(1-w[...,None])+A*w[...,None]
C=rd('f/u1.png'); c0=rd('f/c0.png'); xs=np.arange(W)[None,:,None]; k=np.clip((xs-560)/12.,0,1); hh=min(1088,H-oy); L=np.zeros_like(C); L[oy:oy+hh,ox:ox+1280]=M[:hh]
# left of the figure's own sleeve: the hollow man and the bones; from the sleeve on: the figure
s=np.zeros((H,W),np.float32); cv2.fillPoly(s,[np.array([(690,0),(690,560),(640,760),(628,800),(640,920),(700,1216),(1536,1216),(1536,0)],np.int32)],1); s=cv2.GaussianBlur(s,(0,0),4)[...,None]; out=C*(1-s)+L*s
np.save(O+'f/L.npy',L); cv2.imwrite(O+'f/c1.png',np.clip(out,0,255).astype(np.uint8)); cv2.imwrite(O+'_c1.png',np.clip(out,0,255).astype(np.uint8))
z=np.hstack([c0[560:1216,150:700],C[560:1216,150:700],out[560:1216,150:700]]); cv2.imwrite(O+'_b.png',z)
