"""bare versions of converted creatures: b40.py batch name…"""
import sys; sys.path.insert(0,'tools')
from q import add
from pathlib import Path
from PIL import Image
S=Path('.').resolve()
HO="Edit the reference photograph of a painted miniature. Keep the same figure, the same pose, the same size and the same camera. Now all of its paint is gone: the whole figure is raw chalk white bone with deep black cracks and charcoal shadows, small pieces have crumbled away so that you can see it is hollow and pitch black inside."
J=[]
for n,k in enumerate(sys.argv[2:]):
    f=S/f'cand/mine/{k}.png'; w,h=Image.open(f).size; J.append(dict(id=f'm-{k}-hollow',w=w,h=h,seed=1780+n,refs=[str(f)],prompt=HO))
add(8,'klein',sys.argv[1],'cand/paint',J)
