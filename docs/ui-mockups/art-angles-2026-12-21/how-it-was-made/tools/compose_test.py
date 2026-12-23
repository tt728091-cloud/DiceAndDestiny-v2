import sys; sys.path.insert(0,'tools')
from compose import hud
from PIL import Image
for src,name,out in [('cand/stage/a02-bishop-party.png','The Hollow Bishop','hud-bishop'),('cand/stage/a01-understairs-iso.png','The Understairs','hud-understairs'),('cand/stage/b17-hollow-apology.png','The Tall Apology','hud-apology')]:
    hud(Image.open(src),foe=name).save(f'out/{out}.png')
