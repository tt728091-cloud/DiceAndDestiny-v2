import sys; sys.path[:0]=['bm','tools']; from traced import *; from PIL import Image,ImageDraw; import numpy as np
I=Image.open('../art/ink.png').convert('RGB').resize((1941,1941),1); I=Image.fromarray((np.asarray(I)*.6).astype(np.uint8)); d=ImageDraw.Draw(I); cs=['red','lime','cyan','yellow','magenta','orange','#66f','#f88','#8f8','#fff','#0ff']
for i,(k,p) in enumerate(list(R.items())+[('tail1',TAIL['r1'])]):
    c=cs[i%len(cs)]; d.line([q[:2] for q in p],fill=c,width=2); d.line([q[2:] for q in p],fill=c,width=2); [d.line(q,fill=c,width=1) for q in p]; d.text(p[0][:2],k,fill=c,font_size=26)
for k,b in B.items():
    for x,y,w,h,a in b: t=np.linspace(0,6.3,40); r=np.radians(a); X=np.stack([w*np.cos(t),h*np.sin(t)],1)@np.array([[np.cos(r),np.sin(r)],[-np.sin(r),np.cos(r)]]); d.line([tuple(q) for q in X+[x,y]],fill='white',width=2)
o=Image.new('RGB',(1900,1900)); o.paste(I.crop((290,650,1240,1600)).resize((950,950)),(0,0)); o=I.crop((290,650,1790,1900)).resize((1800,1500),1); o.save('shot/trace.png')
