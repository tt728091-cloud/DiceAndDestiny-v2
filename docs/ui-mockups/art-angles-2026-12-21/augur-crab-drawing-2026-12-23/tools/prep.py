"""grey working copy, outline and close-ups. prep.py <folder>; boxes come from boxes.json"""
import sys,json,numpy as np,cv2; from PIL import Image,ImageDraw; D=sys.argv[1].rstrip('/')+'/'
T=json.load(open(D+'boxes.json'))   # {name:[x0,y0,x1,y1]} in the 3x enlarged picture with its 60 px border
a=np.asarray(Image.open(D+'source.png').convert('RGBA')).astype(np.float32); P=20; a=cv2.copyMakeBorder(a,P,P,P,P,cv2.BORDER_CONSTANT,value=(0,0,0,0)); al=a[...,3]/255; rgb=a[...,:3]*al[...,None]
g=(.8*rgb.max(2)+.2*(rgb@np.array([.3,.59,.11],np.float32)))/255; print('light on the figure',np.percentile(g[al>.9],[5,25,50,75,95]).round(2))
g=np.clip(g+.7*(g-cv2.GaussianBlur(g,(0,0),9)),0,1); g=np.where(g>.62,.62+(g-.62)*.8,g)/.92; g=np.clip(g,0,1)**.62; K=3;
if 'ink' in sys.argv: g=rgb.max(2)/255 # the source is a pen drawing already
W,H=a.shape[1]*K,a.shape[0]*K
G=cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1); M=cv2.resize(al,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1); G*=np.clip(M*1.2,0,1); np.save(D+'M.npy',M.astype(np.float16)); Image.fromarray((G*255).astype(np.uint8)).save(D+'grey.png'); json.dump(T,open(D+'tiles.json','w'))
for k,(x0,y0,x1,y1) in T.items(): Image.fromarray(cv2.resize((G[y0:y1,x0:x1]*255).astype(np.uint8),(1024,1024),interpolation=cv2.INTER_AREA)).convert('RGB').save(D+f'in/{k}.png')
c=np.zeros((H,W),np.uint8)
for x0,y0,x1,y1 in T.values(): c[y0+60:y1-60,x0+60:x1-60]=1
print(W,H,'figure not well covered',int(((M>.3)&(c==0)).sum()))
I=Image.fromarray((G*255).astype(np.uint8)).convert('RGB'); d=ImageDraw.Draw(I)
for (k,b),q in zip(T.items(),['red','lime','cyan','yellow','magenta','orange','white','blue']*3): d.rectangle(b,outline=q,width=8); d.text((b[0]+20,b[1]+20),k,fill=q,font_size=70)
h=1600; w=int(h*W/H); o=Image.new('RGB',(w*2,h)); o.paste(I.resize((w,h),1),(0,0)); o.paste(Image.fromarray((M*255).astype(np.uint8)).resize((w,h),1),(w,0)); o.save(D+'n.png')
