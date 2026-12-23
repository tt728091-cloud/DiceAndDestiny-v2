"""the drawing with a numbered grid, for picking joints"""
from k import *; from PIL import ImageDraw; a=[int(x) for x in sys.argv[1:5]] if len(sys.argv)>4 else [0,0,Q,Q]; st=int(sys.argv[5]) if len(sys.argv)>5 else 100; I=Image.open('art/drawing.png').convert('RGB').crop((a[0],a[1],a[2],a[3])); s=1500/max(I.size); I=I.resize((int(I.width*s),int(I.height*s)),1); d=ImageDraw.Draw(I)
for x in range(-(-a[0]//st)*st,a[2],st): X=(x-a[0])*s; d.line([(X,0),(X,I.height)],fill=(200,60,40) if x%500 else (60,220,90)); d.text((X+2,2),str(x),fill=(255,220,60),font_size=15)
for y in range(-(-a[1]//st)*st,a[3],st): Y=(y-a[1])*s; d.line([(0,Y),(I.width,Y)],fill=(200,60,40) if y%500 else (60,220,90)); d.text((2,Y+1),str(y),fill=(255,220,60),font_size=15)
I.save('shot/grid.png')
