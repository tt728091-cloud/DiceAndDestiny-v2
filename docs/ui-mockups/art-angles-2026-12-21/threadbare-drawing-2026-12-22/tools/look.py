import sys,os; from PIL import Image,ImageDraw; D=os.environ['O']+'/rt/'; I=Image.open(D+sys.argv[1]).convert('RGB'); k=I.width/1400
B=eval(sys.argv[2]); n=int(sys.argv[3]); s=620; S=Image.new('RGB',(n*s,-(-len(B)//n)*s))
for i,(x,y,w) in enumerate(B):
    c=I.crop([int(v*k) for v in (x,y,x+w,y+w)]).resize((s-6,s-6),Image.LANCZOS); g=ImageDraw.Draw(c); st=20 if w<=200 else 50
    for t in range(-(-x//st)*st,x+w,st): g.text(((t-x)*(s-6)/w,1),str(t),fill=(255,90,90),font_size=15); g.line([((t-x)*(s-6)/w,0),((t-x)*(s-6)/w,8)],fill=(255,90,90))
    for t in range(-(-y//st)*st,y+w,st): g.text((1,(t-y)*(s-6)/w),str(t),fill=(255,90,90),font_size=15)
    S.paste(c,(i%n*s,i//n*s))
S.save(D+'look.png'); print(S.size)
