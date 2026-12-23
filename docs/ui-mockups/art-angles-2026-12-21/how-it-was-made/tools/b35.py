import sys; sys.path.insert(0,'tools')
from q import add
from pathlib import Path
from PIL import Image
S=Path('.').resolve()
HO="Edit the reference photograph of a painted miniature. Keep the same figure, the same pose, the same size and the same camera. Now all of its paint is gone: the whole figure is raw chalk white bone with deep black cracks and charcoal shadows, small pieces have crumbled away so that you can see it is hollow and pitch black inside."
M={'warlordhollow':'necro/b07-the-warlord-hollow','repainterking':'necro/b02-the-repainter-throne','warlordrider':'necro/b06-the-warlord-rider','repainter':'necro/b01c-the-repainter','blackhounds':'necro/b12-black-hounds','dicemites':'carved/m02-dice-mites','glovespiders':'carved/m09-glove-spiders','ribbonsnakes':'carved/m07-ribbon-snakes','bellticks':'carved/m06-bell-ticks','buttonlice':'carved/m12-button-lice'}
J=[]
for n,(k,p) in enumerate(M.items()):
    f=S/f'cand/{p}.png'; w,h=Image.open(f).size; J.append(dict(id=f'{k}-hollow',w=w,h=h,seed=1480+n,refs=[str(f)],prompt=HO))
add(8,'klein','qa-m7-bare','cand/paint',J)
