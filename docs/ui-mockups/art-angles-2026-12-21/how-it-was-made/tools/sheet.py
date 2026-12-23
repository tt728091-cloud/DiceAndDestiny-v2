"""Quick review sheets. sheet.py out.jpg cols height files..."""
import sys
from PIL import Image, ImageDraw
out,cols,h=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); ims=[]
for f in sys.argv[4:]:
    im=Image.open(f).convert('RGB'); im=im.resize((round(im.width*h/im.height),h),Image.LANCZOS); ImageDraw.Draw(im).text((6,4),f.split('/')[-2][:2]+' '+f.split('/')[-1][:-4],fill=(255,60,200),font_size=18); ims.append(im)
rows=[ims[i:i+cols] for i in range(0,len(ims),cols)]; W=max(sum(i.width+6 for i in r) for r in rows)
S=Image.new('RGB',(W,(h+6)*len(rows)),'#222'); y=0
for r in rows:
    x=0
    for i in r: S.paste(i,(x,y)); x+=i.width+6
    y+=h+6
S.save(out,quality=88)
