"""look.py [out] pic[:scale] ... : put pictures from gd/shot under each other, small enough to look at"""
import sys; from PIL import Image; I=[]
for a in sys.argv[2:]: p,_,c=a.partition('@'); i=Image.open(p if '/' in p else f'gd/shot/{p}.png').convert('RGB'); i=i.crop([int(x) for x in c.split(',')]) if c else i; I.append(i)
W=min(2000,max(i.width for i in I)); I=[i.resize((W,round(i.height*W/i.width)),Image.LANCZOS) for i in I]; o=Image.new('RGB',(W,sum(i.height for i in I))); y=0
for i in I: o.paste(i,(0,y)); y+=i.height
o.save(f'shot/{sys.argv[1]}.png'); print(o.size)
