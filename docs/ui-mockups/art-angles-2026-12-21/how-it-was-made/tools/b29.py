import sys,glob; sys.path.insert(0,'tools')
from q import add
from pathlib import Path
from PIL import Image
S=Path('.').resolve()
HO="Edit the reference photograph of a painted miniature. Keep the same figure, the same pose, the same size and the same camera. Now all of its paint is gone: the whole figure is raw chalk white bone with deep black cracks and charcoal shadows, small pieces have crumbled away so that you can see it is hollow and pitch black inside."
M={'cairn':'fav/k1','warden':'fav/k6','tusk':'fav/k7','bellback':'fav/k8','toad':'fav/k10','king':'carved/f07'}
J=[]
for n,(k,c) in enumerate(M.items()):
    p=glob.glob(f'cand/{c}-*.png')[0]; w,h=Image.open(p).size; J.append(dict(id=f'{k}-hollow',w=w,h=h,seed=1340+n,refs=[str(S/p)],prompt=HO))
add(8,'klein','qa-i2-bare','cand/paint',J)
