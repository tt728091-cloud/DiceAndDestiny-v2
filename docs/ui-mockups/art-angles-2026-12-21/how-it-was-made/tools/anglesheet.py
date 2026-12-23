import sys; sys.path.insert(0,'tools')
from PIL import Image,ImageDraw
from plate import F,G,fit
from angles import A
W=2600; m=36; g=22; cw=(W-2*m-4*g)//5; h=round(cw*9/16); cap=44; H=110+5*(2*h+6+cap+18)+m
im=Image.new('RGB',(W,H),(11,10,11)); d=ImageDraw.Draw(im); d.text((m,26),'The 25 angles: flat above, grid below',font=F(54),fill=(236,228,210))
for n,x in enumerate(A):
    i=f"{x['n']:02d}-{x['slug']}"; r,c=divmod(n,5); X=m+c*(cw+g); Y=110+r*(2*h+6+cap+18)
    for k,s in enumerate(('4-flat','5-grid')): im.paste(fit(Image.open(f'art/{i}-{s}.png').convert('RGB'),cw,h,.5),(X,Y+k*(h+6)))
    d.text((X+2,Y+2*h+12),f"{x['n']}. {x['name']}",font=F(30),fill=(232,222,202))
im.save('out/final/25-angles.jpg',quality=88); print(im.size)
