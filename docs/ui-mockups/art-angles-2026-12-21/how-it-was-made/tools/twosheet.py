"""plate: the same fights, two ways to play"""
import sys; sys.path.insert(0,'tools')
from PIL import Image,ImageDraw
from plate import F,G
R=[('cairn','Cairnknuckle'),('reef','Reef Breaker'),('collector','The Collector'),('hollow','The Hollow Dark')]
W=2400; m=36; g=18; w=(W-2*m-g)//2; h=w*9//16; H=250+len(R)*(h+g)+60; im=Image.new('RGB',(W,H),(11,10,11)); d=ImageDraw.Draw(im)
d.text((m,30),'Two ways to play, one set of pieces',font=F(68),fill=(236,228,210)); d.text((m,112),'Left: side-on, like Slay the Spire. Right: from above, with the movement grid. The pieces, the floors, the cards and the health bars are the same files; only the camera moves.',font=G(28),fill=(164,155,142))
d.text((m,182),'Side-on',font=F(44),fill=(214,120,110)); d.text((m+w+g,182),'Overview with movement grid',font=F(44),fill=(214,120,110))
for i,(k,n) in enumerate(R):
    for j,v in enumerate(('flat','over')): im.paste(Image.open(f'out/final/screen-{k}-{v}.jpg').resize((w,h),Image.LANCZOS),(m+j*(w+g),250+i*(h+g)))
im.crop((0,0,W,250+len(R)*(h+g)+m-g)).save('out/final/two-ways-to-play.jpg',quality=90); print(im.size)
