import glob,os,sys
from PIL import Image,ImageDraw,ImageFont
R='/Users/daddymere/games/Dice-and-Destiny-v2/dice-and-destiny-client/assets/battle/minions'
F=sorted(glob.glob(R+'/*/*.png')); print(len(F)); C=12; w,h=210,210
im=Image.new('RGB',(C*w,-(-len(F)//C)*(h+20)),(92,88,84)); d=ImageDraw.Draw(im)
for i,f in enumerate(F):
    a=Image.open(f).convert('RGBA'); a.thumbnail((w-8,h-8)); x,y=i%C*w,i//C*(h+20); im.paste(a,(x+(w-a.width)//2,y+(h-a.height)),a); d.text((x+4,y+h+3),os.path.basename(f)[:-4]+' / '+f.split('/')[-2][:12],fill=(255,255,255))
im.save('shots/minions.jpg',quality=88); print(im.size)
