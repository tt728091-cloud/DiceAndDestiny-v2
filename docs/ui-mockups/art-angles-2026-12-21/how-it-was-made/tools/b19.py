import sys; sys.path.insert(0,'tools')
from q import add,S
from PIL import Image
import os
FX="Edit the reference photograph of a painted miniature. Keep the same figure, the same pose, the same size and the same camera. "
CH=FX+"Now about half of its paint has chipped and flaked away in large ragged patches, and under the paint it is raw chalk white bone with fine black hairline cracks. The rest keeps its original dark colours."
HO=FX+"Now all of its paint is gone: the whole figure is raw chalk white bone with deep black cracks and charcoal shadows, small pieces have crumbled away so that you can see it is hollow and pitch black inside."
H=['wanderer','smith','reader','ashwidow','venom','curse']; J=[]; r=lambda p:[str(S/p)]
for n,h in enumerate(H):
    J.append(dict(id=f'{h}-strike-chipped',w=1024,h=1280,seed=900+n,refs=r(f'cand/facings/{h}-strike.png'),prompt=CH))
for n,h in enumerate(H[3:]): J.append(dict(id=f'{h}-back-hollow',w=1024,h=1280,seed=910+n,refs=r(f'cand/facings/{h}-back.png'),prompt=HO))
# monsters: the cut-out figures on black
def flat(n):
    o=S/f'cand/refs/{n}.png'; os.makedirs(S/'cand/refs',exist_ok=True)
    im=Image.open(S/f'fig/{n}.png').convert('RGBA'); bg=Image.new('RGBA',im.size,(12,12,13,255)); bg.alpha_composite(im); bg.convert('RGB').save(o); return o,im.size
for n,m in enumerate(['reef','coffin','bishop','stairs','rook','heap','oven','heron','stag','bridge']):
    o,(w,h)=flat(m); k=(1310720/(w*h))**.5; w,h=round(w*k/16)*16,round(h*k/16)*16
    J.append(dict(id=f'{m}-chipped',w=w,h=h,seed=930+n,refs=[str(o)],prompt=CH)); 
    if n<5: J.append(dict(id=f'{m}-hollow',w=w,h=h,seed=950+n,refs=[str(o)],prompt=HO))
add(8,'klein','qa-c-0-paint','cand/paint',J)
