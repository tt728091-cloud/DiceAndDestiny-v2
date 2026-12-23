import sys; sys.path.insert(0,'tools')
from q import add,S
ST="Edit the reference picture. Keep the same figure, the same pose, the same size, the same ground and the same camera. "
G=[('apology','cand/fav/'),('weight',''),('veil','')]
import glob,os
def src(n):
    from PIL import Image
    o=S/f'cand/refs/{n}.png'
    if not o.exists():
        im=Image.open(S/f'fig/{n}.png').convert('RGBA'); bg=Image.new('RGBA',im.size,(3,3,4,255)); bg.alpha_composite(im); bg.convert('RGB').save(o)
    w,h=Image.open(o).size; k=(1310720/(w*h))**.5; return [str(o)],round(w*k/16)*16,round(h*k/16)*16
J=[]
for i,(n,t) in enumerate([('apology',"Now thick wet dark crimson paint has been splashed over its hair, its back and its hands and runs down in long drips, covering about half of the white figure. The rest stays chalk white. The paint pools on the pale stone below."),
 ('weight',"Now thick wet dark crimson and verdigris green paint has been splashed over its shoulders, antlers and arms and runs down in long drips, covering about half of the pale figure. The rest stays chalk white."),
 ('veil',"Now thick wet dark crimson paint is soaking up from the hem of the long white veil and running down from the top in long drips, covering about half of it. The rest stays chalk white."),
 ('ladder',"Now thick wet dark crimson paint has been splashed over it and runs down in long drips, covering about half of the pale figure. The rest stays chalk white.")]):
    r,w,h=src(n); J.append(dict(id=f'g{i+1}-{n}-stained',w=w,h=h,seed=1700+i,refs=r,prompt=ST+t))
C="Breathtaking cinematic photograph of a handmade dark fantasy tabletop world. Painted things are exquisitely carved and engraved miniatures in soot black, oily umber, dried crimson and tarnished verdigris bronze. Colourless things are chalk white carved bone with black cracks and charcoal shadows. Deep black background, one dim cold light from above. "
W=[('g5-paint-war',C+"On a broken shelf of cracked white stone floating in endless black, four tiny painted heroes fight a colossal hunched white long-haired giant. Wherever they have struck it, dark crimson paint is splashed across its white skin and hair and drips onto the stone. The heroes themselves are half bare white where their own paint is gone."),
('g6-last-colour',C+"Close view at the floor of an endless black void: a single small spot of dried crimson paint on cracked white stone, and a huge crowd of small faceless bare chalk white carved pieces leaning in around it, all reaching out to touch the colour."),
('g7-painted-giant',C+"A colossal long-haired giant lies fallen across a broken white stone shelf in the dark, now completely covered in patches of dried crimson, verdigris and umber paint, tiny half bare white heroes stand on its back looking up."),
('g8-the-brush',C+"A tiny painted hooded hero drags an enormous paint brush as long as a tree behind them across endless cracked white stone, leaving one long wet stroke of dark crimson, colossal white giants stand far away in the darkness."),
('g9-boss-removed',C+"A mountain sized crawling beast built entirely from hundreds of small bare chalk white carved hooded heroes, knights and chess pieces all clinging to each other, long arms made of linked pieces, no skulls, standing over three tiny painted heroes on a cracked white board.")]
J+=[dict(id=i,w=1536,h=864,seed=1750+n,prompt=p) for n,(i,p) in enumerate(W)]
add(8,'klein','qa-e-stained','cand/under',J)
