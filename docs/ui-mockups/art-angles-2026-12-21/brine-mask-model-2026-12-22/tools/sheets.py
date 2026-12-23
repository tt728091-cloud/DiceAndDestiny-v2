"""the four hand-over pictures"""
import sys; from PIL import Image,ImageDraw,ImageFont; O=sys.argv[1]; F=lambda s:ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia.ttf',s); BG=(7,7,8); IN=(232,226,208)
op=lambda n:Image.open('../gd6/shot/%s.png'%n).convert('RGB')
def lab(im,x,y,s,z=40): ImageDraw.Draw(im).text((x,y),s,font=F(z),fill=IN,anchor='mm')
Q=1500; dr=Image.open('../gd6/m/drawing.png').convert('RGB'); co=Image.open('shot/col.png').convert('RGB'); P=[(dr,'Your drawing'),(op('front'),'The 3D model, colour off'),(co,'Your colour picture'),(op('c1'),'The 3D model, colour on')]
im=Image.new('RGB',(Q*2,(Q+70)*2),BG)
for i,(p,t) in enumerate(P): x,y=i%2*Q,i//2*(Q+70); im.paste(p.resize((Q,Q),Image.LANCZOS),(x,y)); lab(im,x+Q//2,y+Q+30,t)
im.save(O+'/01-side-by-side.png')
a,b=op('r0'),op('r1'); z=.75; a,b=[q.resize((int(q.width*z),int(q.height*z)),Image.LANCZOS) for q in (a,b)]; im=Image.new('RGB',(a.width,a.height*2+140),BG); lab(im,a.width//2,34,'All the way round, colour off'); im.paste(a,(0,70)); lab(im,a.width//2,a.height+104,'All the way round, colour on'); im.paste(b,(0,a.height+140)); im.save(O+'/02-all-the-way-round.png')
a,b=op('cu0'),op('cu'); z=.8; a,b=[q.resize((int(q.width*z),int(q.height*z)),Image.LANCZOS) for q in (a,b)]; im=Image.new('RGB',(a.width,a.height*2),BG); im.paste(a,(0,0)); im.paste(b,(0,a.height)); im.save(O+'/03-close-up.png')
W=600; R=[('mw','Walk'),('ma','Attack: the green heart glows, washes out, then the beam leaves the eye'),('mh','Taking damage'),('md','Death')]; im=Image.new('RGB',(W*5,(W+70)*4),BG)
for k,(n,t) in enumerate(R): q=op(n).resize((W*5,W),Image.LANCZOS); lab(im,W*5//2,k*(W+70)+36,t); im.paste(q,(0,k*(W+70)+70))
im.save(O+'/04-moves.png')
