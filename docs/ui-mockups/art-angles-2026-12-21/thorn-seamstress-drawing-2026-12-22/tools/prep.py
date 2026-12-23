import os,json,numpy as np,cv2; from PIL import Image,ImageDraw; D=os.environ['O']+'/ts/'
a=np.asarray(Image.open(D+'source.png').convert('RGBA')).astype(np.float32); P=20; a=cv2.copyMakeBorder(a,P,P,P,P,cv2.BORDER_CONSTANT,value=(0,0,0,0)); al=a[...,3]/255; rgb=a[...,:3]*al[...,None]
g=.8*rgb.max(2)+.2*(rgb@np.array([.3,.59,.11],np.float32)); K=3; W,H=a.shape[1]*K,a.shape[0]*K
G=cv2.resize(g,(W,H),interpolation=cv2.INTER_LANCZOS4).clip(0,255)/255; M=cv2.resize(al,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1)
G=np.clip(G/.85,0,1)**.75; np.save(D+'M.npy',M.astype(np.float16)); Image.fromarray((G*255).astype(np.uint8)).save(D+'grey.png')
T=dict(a1=(480,0,1880,1400),a2=(1420,60,2820,1460),a3=(2300,560,3700,1960),b1=(480,860,1880,2260),b2=(1400,1120,2800,2520),b3=(2660,1560,4060,2960),c1=(1040,1990,2440,3390),c2=(2020,1990,3420,3390),d3=(2740,1990,4140,3390),head=(1560,260,2560,1260),belt=(1840,1000,2840,2000))
json.dump(T,open(D+'tiles.json','w'))
for k,(x0,y0,x1,y1) in T.items(): Image.fromarray(cv2.resize((G[y0:y1,x0:x1]*255).astype(np.uint8),(1024,1024),interpolation=cv2.INTER_AREA)).convert('RGB').save(D+f'in/{k}.png')
I=Image.fromarray((G*255).astype(np.uint8)).convert('RGB'); d=ImageDraw.Draw(I)
for (k,b),c in zip(T.items(),['red','lime','cyan','yellow','magenta','orange','white','blue','pink','green','purple']): d.rectangle(b,outline=c,width=10); d.text((b[0]+20,b[1]+20),k,fill=c,font_size=70)
o=Image.new('RGB',(1500,2360)); o.paste(I.resize((1500,int(1500*H/W)),1),(0,0)); o.paste(Image.fromarray((M*255).astype(np.uint8)).resize((1500,int(1500*H/W)),1),(0,1180)); o.save(D+'n.png'); print(W,H,np.histogram(al,bins=[0,.01,.1,.3,.5,.7,.9,1.01])[0])
