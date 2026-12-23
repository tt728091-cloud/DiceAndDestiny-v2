import os,json,numpy as np,cv2; from PIL import Image; D=os.environ['O']+'/rot/'
a=np.asarray(Image.open(D+'base2.png').convert('L')).astype(np.float32); C=json.load(open(D+'crops2.json')); H,W=a.shape
def poly(p,s): m=np.zeros((H,W),np.float32); cv2.fillPoly(m,[np.array(p,np.int32)],1.,cv2.LINE_AA); return cv2.GaussianBlur(m,(0,0),s)
def paste(f,b,p,s=4,dark=None):
    global a; x0,y0,x1,y1=b; t=np.zeros((H,W),np.float32); t[y0:y1,x0:x1]=cv2.resize(np.asarray(Image.open(D+f).convert('L')).astype(np.float32),(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
    if dark: q,v,ds=dark; k=poly(q,ds); t=t*(1-k*(1-v))
    m=poly(p,s); a=a*(1-m)+t*m
paste('f/jaw-3.png',C['jaw'],[(600,400),(660,400),(700,380),(760,390),(800,440),(826,560),(800,640),(620,640),(590,560),(585,450)],5)
paste('f/sleeve-1.png',C['sleeve'],[(100,770),(300,790),(262,860),(262,893),(238,905),(238,985),(262,1040),(300,1062),(330,1140),(340,1190),(110,1200)],3,dark=([(120,850),(240,850),(240,1200),(120,1200)],.5,12))
paste('f/kneer-1.png',C['kneer'],[(740,1080),(900,1040),(945,1100),(945,1290),(780,1290),(740,1230)],4)
Image.fromarray(a.clip(0,255).astype(np.uint8)).save(D+'base3.png')
