import sys,os,numpy as np,cv2; from PIL import Image,ImageDraw,ImageFont; D=os.environ['O']+'/bw/'; N=sys.argv[1]; s=4728/1400
I=np.asarray(Image.open(D+'final.png').convert('RGB')).astype(np.float32); H,W=I.shape[:2]
w=np.zeros((H,W),np.float32); cv2.fillPoly(w,[(np.array([(880,120),(884,200),(880,250),(896,300),(890,420),(892,492),(960,540),(1002,590),(1004,760),(1046,880),(1000,905),(1000,940),(1400,960),(1400,100)])*s).astype(np.int32)],1); w=cv2.GaussianBlur(w,(0,0),22); xs=np.arange(W)[None]/s; g=np.interp(xs,[880,1000,1150,1330],[.92,.80,.66,.55]); f=1-w*(1-g); L=I.mean(2,keepdims=True)
o=np.maximum(I*f[...,None],[7,7,8]); o=np.where(L<9,I,o)
# room round the figures, more black above
P=np.array([7,7,8],np.float32); pad=lambda t,b,l,r,im:cv2.copyMakeBorder(im,t,b,l,r,cv2.BORDER_CONSTANT,value=P.tolist()); o=pad(260,150,120,120,o); Image.fromarray(o.clip(0,255).astype(np.uint8)).save(N+'/01-the-borrowed-voice.png'); print(o.shape)
S=lambda x,y,n:o[int(y*s)+260:int(y*s)+260+int(n*s),int(x*s)+120:int(x*s)+120+int(n*s)]; C=[S(640,130,330),S(70,60,330),S(170,680,330),S(870,130,330),S(940,560,330),S(600,560,330)]; n=1100; k=[cv2.resize(c,(n,n),interpolation=cv2.INTER_AREA) for c in C]; Image.fromarray(np.vstack([np.hstack(k[:3]),np.hstack(k[3:])]).clip(0,255).astype(np.uint8)).save(D+'chk.png'); Image.fromarray(np.vstack([np.hstack(k[:2]),np.hstack([k[2],k[5]])]).clip(0,255).astype(np.uint8)).save(N+'/02-close-ups.png')
Image.fromarray(o.clip(0,255).astype(np.uint8)).resize((1500,int(1500*o.shape[0]/o.shape[1])),Image.LANCZOS).save(D+'n2.png')
