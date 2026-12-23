"""lay the redrawn spots back, darker towards the rotten feet, room round the figure, final pictures. fix2.py <folder> <picks json>"""
import os,sys,json,numpy as np,cv2; from PIL import Image; O=os.environ['O']; D=O+'/rt/'; N=sys.argv[1]; PK=json.loads(sys.argv[2])
a=np.asarray(Image.open(D+'fix1.png').convert('L')).astype(np.float32); H,W=a.shape; k=W/1400; C=json.load(open(D+'pboxes.json')); BK=7.
R=dict(arm=[(790,625),(850,600),(905,640),(960,590),(1000,600),(1000,800),(930,810),(850,780),(790,720)],scale=[(235,590),(330,580),(350,640),(345,730),(300,755),(225,745),(222,650)],toe=[(560,1300),(640,1310),(655,1345),(640,1420),(585,1435),(560,1400)],foot=[(930,1310),(1060,1320),(1130,1370),(1130,1420),(1020,1415),(930,1385)])
for n,f in PK.items():
    x0,y0,x1,y1=C[n]; t=np.asarray(Image.open(D+f'p/{f}.png').convert('L')).astype(np.float32); t=cv2.resize(t,(x1-x0,y1-y0),interpolation=cv2.INTER_LANCZOS4).clip(0,255); s=a[y0:y1,x0:x1]
    g,q=[cv2.resize(cv2.GaussianBlur(v/255,(0,0),4),None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA) for v in (s,t)]; G=np.eye(2,3,dtype=np.float32)
    try: _,G=cv2.findTransformECC(g,q,G,cv2.MOTION_AFFINE,(3,80,1e-6),None,5); G[:,2]*=4; mv=float(abs(G[:,2]).max()); t=cv2.warpAffine(t,G,(x1-x0,y1-y0),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE).clip(0,255)
    except cv2.error: mv=-1
    b=np.percentile(t,8); t=np.clip((t-b-3)*255/(252-b-3),BK,255); m=np.zeros((H,W),np.float32); cv2.fillPoly(m,[(np.array(R[n])*k).astype(np.int32)],1.); m=cv2.GaussianBlur(m,(0,0),7)[y0:y1,x0:x1]
    lo=s[(m>.5)&(s>20)].mean()/max(1,t[(m>.5)&(t>20)].mean()); t=np.where(t>20,20+(t-20)*np.clip(lo,.7,1.15),t); a[y0:y1,x0:x1]=s*(1-m)+t*m; print(n,f,'moved',round(mv,1),'light x',round(float(lo),2))
# fresh above, rotten below: light sinks towards the ground
y=np.arange(H)[:,None]/k; a=np.where(a>BK+2,np.maximum(BK,a*np.interp(y,[820,1080,1420],[1,.88,.74]).astype(np.float32)),a)
A=np.asarray(Image.open(O+'/art/01-hollow-dark-1-new.png').convert('RGB')).astype(np.float32); la=A.mean(2); lut=np.array([[A[...,c][(abs(la-l)<5)].mean() if (abs(la-l)<5).sum()>50 else l for c in range(3)] for l in range(0,256,8)]); lut=lut/np.maximum(lut.mean(1,keepdims=True),1); lut=1+(lut-1)*.8; lut[:3]=1
o=np.stack([a*np.interp(a,np.arange(0,256,8),lut[:,c]) for c in range(3)],2).clip(0,255); o=np.maximum(o,[7,7,8]); t0=int(20*k); o=o[t0:]; o=cv2.copyMakeBorder(o,0,60,60,60,cv2.BORDER_CONSTANT,value=(7,7,8)).astype(np.uint8)
I=Image.fromarray(o); I.save(N+'/01-the-threadbare.png'); print(I.size); I.resize((1400,int(1400*I.height/I.width)),Image.LANCZOS).save(D+'n2.png')
S=lambda x,y,n:cv2.resize(o[int(y*k)-t0:int((y+n)*k)-t0,int(x*k)+60:int((x+n)*k)+60],(1100,1100),interpolation=cv2.INTER_AREA)
c=[S(*v) for v in ((560,240,350),(440,580,350),(955,300,250),(560,850,400),(150,820,360),(700,980,360))]; Image.fromarray(np.vstack([np.hstack(c[:3]),np.hstack(c[3:])])).save(N+'/02-close-ups.png')
