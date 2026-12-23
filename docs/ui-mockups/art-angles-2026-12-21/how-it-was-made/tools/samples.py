import sys
from PIL import Image, ImageDraw, ImageFont
O=sys.argv[1]; K='cand/klein/'
F=lambda s,b=False: ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia'+(' Bold' if b else '')+'.ttf',s)
def sheet(name,items,w,h,cols=3,gap=18,cap=78):
    rows=-(-len(items)//cols); W=cols*w+(cols+1)*gap; S=Image.new('RGB',(W,rows*(h+cap)+gap),'#121110'); d=ImageDraw.Draw(S)
    for i,(f,t,s) in enumerate(items):
        im=Image.open(f).convert('RGB'); r=(min(w/im.width,h/im.height) if f.startswith('refs/') else max(w/im.width,h/im.height)); bg=im.getpixel((3,3)); im=im.resize((round(im.width*r),round(im.height*r)),Image.LANCZOS); l=(im.width-w)//2; u=(im.height-h)//2; c=Image.new('RGB',(w,h),bg); c.paste(im,(-l,-u)); im=c
        x=gap+(i%cols)*(w+gap); y=gap+(i//cols)*(h+cap); S.paste(im,(x,y)); d.text((x+2,y+h+8),t,font=F(27,True),fill='#efe7d8'); d.text((x+2,y+h+41),s,font=F(20),fill='#a89f90')
    S.save(f'{O}/{name}.jpg',quality=93); print(name,S.size)
sheet('new-creatures-1',[('cand/qwen/01-hollow-dark-1-new.png','The Tall Apology','1. The Hollow Dark'),(K+'02-naturalists-error-1-new.png','Gallowstork',"2. The Naturalist's Error"),(K+'03-blackwood-1-new.png','Door-Wolf','3. Blackwood'),
 (K+'06-wrong-saints-1-new.png','The Nested Saint','6. The Wrong Saints'),(K+'09-reliquary-1-new.png','Ossuary Peacock','9. Reliquary'),(K+'11-grim-diorama-1-new.png','House on Hounds','11. Grim Diorama')],620,775)
sheet('new-creatures-2',[(K+'12-bog-clay-1-new.png','Gobbet','12. Bog Clay'),(K+'13-knucklebone-2-new.png','The Croupier','13. Knucklebone'),(K+'14-paper-night-1-new.png','Crowd in a Coat','14. Paper Night'),
 (K+'16-pale-noon-1-new.png','Noonwife','16. Pale Noon'),(K+'17-drained-sea-1-new.png','Veilmouth','17. The Drained Sea'),(K+'18-kindly-garden-1-new.png','Bloomhound','18. The Kindly Garden')],620,775)
R=['ashwing_matriarch','dune_sieve','reef_breaker','silk_regent']
P=[('02-naturalists-error','Ashwing Matriarch'),('16-pale-noon','Dune Sieve'),('24-night-parade','Reef Breaker'),('25-house-of-ruff','Silk Regent')]
it=[(f'refs/{r}.png',p[1],'In the game today') for r,p in zip(R,P)]+[(K+p[0]+'-3-redo.png',p[1],{'02':"2. The Naturalist's Error",'16':'16. Pale Noon','24':'24. Night Parade','25':'25. The Court of Ruin'}[p[0][:2]]) for p in P]
sheet('redos-before-after',it,460,575,cols=4)
sheet('grid-board-tests',[('test/klein/g1_void.png','The Hollow Dark','2.5D board test'),('test/klein/g2_clay.png','Bog Clay','2.5D board test'),('test/klein/g3_wood.png','Blackwood','2.5D board test'),('test/klein/b_paleno_battle.png','Pale Noon','Flat side-view test')],940,537,cols=2)
