import sys,glob; sys.path.insert(0,'tools')
from q import add
from pathlib import Path
from PIL import Image
S=Path('.').resolve()
HO="Edit the reference photograph of a painted miniature. Keep the same figure, the same pose, the same size and the same camera. Now all of its paint is gone: the whole figure is raw chalk white bone with deep black cracks and charcoal shadows, small pieces have crumbled away so that you can see it is hollow and pitch black inside."
M={'collector':'f14','scraper':'f05b','gilder':'f09','palette':'f03','easel':'f17','loadedman':'d30b','heap':'d31','cup':'d32','loom':'d01','heron':'d02','oven':'d04','longcase':'d05','door':'d18','bear':'d24','belltree':'c29','stag':'c01','sump':'c24','varnish':'f02'}
J=[]
for n,(k,c) in enumerate(M.items()):
    p=glob.glob(f'cand/carved/{c}-*.png')[0]; w,h=Image.open(p).size; J.append(dict(id=f'{k}-hollow',w=w,h=h,seed=1300+n,refs=[str(S/p)],prompt=HO))
print(J[0]['w'],J[0]['h']); add(8,'klein','qa-ia-bare','cand/paint',J)
