# Last hand corrections, in units of a 1500-px-wide picture. Run after last.py.
import sys,os,numpy as np,cv2; from PIL import Image
D=os.environ['O']+'/bw/'; N=sys.argv[1]; o=np.asarray(Image.open(N+'/01-the-borrowed-voice.png').convert('RGB')).astype(np.float32); H,W=o.shape[:2]; k=W/1500; P=np.array([7,7,8],np.float32)
def mask(pts,soft):
    m=np.zeros((H,W),np.float32); cv2.fillPoly(m,[(np.array(pts)*k).astype(np.int32)],1); return cv2.GaussianBlur(m,(0,0),soft)[...,None]
def black(pts,soft=1.2):
    global o; m=mask(pts,soft); o=o*(1-m)+P*m
h=lambda x,y:(270+x/6.667,300+y/6.667)
# 1 the sixth digit of the bony hand
black([h(*p) for p in [(645,468),(600,462),(553,530),(497,638),(476,650),(464,680),(456,706),(432,748),(396,804),(356,874),(326,928),(345,970),(385,950),(535,745),(545,690),(612,590),(640,500)]])
# 2 the needle under the knee: hatching from right beside it is laid over it, no black bar
def copy(pts,dx,dy,soft):
    global o; m=mask(pts,soft); o=o*(1-m)+np.roll(o,(int(dy*k),int(dx*k)),(0,1))*m
copy([(929.2,846),(934.6,846),(934.8,884),(928.6,884)],-7.5,3,1)
copy([(928.2,882),(934.6,882),(934.8,903),(928.2,903)],7.2,-2.5,1)
copy([(928.2,902),(934.6,902),(934.8,925),(928.2,925)],7.2,-2.5,1)
# 3 the torn seam that looked like a face: buttonhole covered with sleeve from just above it, edge sunk into shadow
src=np.roll(o,(int(12.5*k),int(9.5*k)),(0,1)); m=mask([(1027.5,381),(1028,391),(1034,393.5),(1045,391),(1047,384),(1043,381),(1035,379.5)],2.2); o=o*(1-m)+src*m
m=mask([(1052,399.5),(1055,397),(1066,412),(1067,432),(1072,470),(1068,480),(1055,477),(1055,466),(1058,452),(1055,436),(1053,427),(1057,420),(1050,418)],2.5)*.93; o=o*(1-m)+P*m
# 4 the loose scrap by the hem
black([(1050,972),(1100,968),(1107,975),(1110,990),(1118,998),(1090,1012),(1050,1012)],2.5)
q=o.clip(0,255).astype(np.uint8); Image.fromarray(q).save(N+'/01-the-borrowed-voice.png')
s=4728/1400; S=lambda x,y,n:o[int(y*s)+260:int(y*s)+260+int(n*s),int(x*s)+120:int(x*s)+120+int(n*s)]
c=[cv2.resize(S(*a),(1100,1100),interpolation=cv2.INTER_AREA) for a in [(640,130,330),(70,60,330),(170,680,330),(870,130,330)]]
Image.fromarray(np.vstack([np.hstack(c[:2]),np.hstack(c[2:])]).clip(0,255).astype(np.uint8)).save(N+'/02-close-ups.png')
Image.fromarray(q).resize((1500,int(1500*H/W)),Image.LANCZOS).save(D+'n2.png')
