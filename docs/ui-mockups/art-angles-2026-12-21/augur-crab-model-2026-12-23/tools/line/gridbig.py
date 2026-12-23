"""gridbig.py x0 y0 x1 y1 [step] : the drawing with numbered lines -> shot/grid.png"""
from k import *; from PIL import ImageDraw
x0,y0,x1,y1=[int(q) for q in sys.argv[1:5]]; st=int(sys.argv[5]) if len(sys.argv)>5 else 100; i=Image.open('art/drawing.png').convert('RGB'); d=ImageDraw.Draw(i)
for q in range(0,2048,st): d.line([(q,0),(q,2048)],fill=(120,40,40)); d.line([(0,q),(2048,q)],fill=(120,40,40)); d.text((q+3,y0+3),str(q),fill=(255,150,90),font_size=24); d.text((x0+3,q+3),str(q),fill=(255,150,90),font_size=24)
i=i.crop((x0,y0,x1,y1)); i.save('shot/grid.png'); print(i.size)
