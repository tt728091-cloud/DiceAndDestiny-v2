"""delivery pictures and outline numbers. give.py <folder> <outdir> <nr-name> <caption of the source>"""
import os,sys,numpy as np,cv2; from PIL import Image,ImageDraw,ImageFont; D,N,n,cap=sys.argv[1].rstrip('/')+'/',sys.argv[2].rstrip('/')+'/',sys.argv[3],sys.argv[4]; os.makedirs(N,exist_ok=True)
F=ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia.ttf',44); I=Image.open(D+'final.png'); M=np.load(D+'M.npy').astype(np.float32); I.save(N+n+'.png')
s=Image.open(D+'source.png').convert('RGBA'); k=Image.new('RGBA',(s.width+40,s.height+40),(58,60,58,255)); k.alpha_composite(s,(20,20)); h=1500; w=int(h*I.width/I.height); o=Image.new('RGB',(w*2+60,h+90),(7,7,8)); o.paste(k.convert('RGB').resize((w,h),1),(0,0)); o.paste(I.resize((w,h),1),(w+60,0)); d=ImageDraw.Draw(o)
for x,t in((w//2,cap),(w+60+w//2,'the drawing')): d.text((x,h+45),t,font=F,fill=(225,218,200),anchor='mm')
o.save(N+n+'-beside-the-original.png'); x=np.asarray(I.convert('L')).astype(np.float32); A=cv2.GaussianBlur(x,(0,0),8)>18; B=M>.5; far=~(cv2.dilate(B.astype(np.uint8),np.ones((25,25)))>0)
print(I.size,'left black',round(float((B&~A).sum()/B.sum()),3),'drawn outside the original',round(float((A&far).sum()/B.sum()),4))
