import sys; sys.path.insert(0,'tools')
from peel import *
for a in sys.argv[1:]:
    n,h=a.split('='); f=Image.open(f'fig/{n}.png').convert('RGBA'); g=Image.new('RGBA',f.size,(44,44,46,255)); g.alpha_composite(f); p=f'hud/flat-{n}.png'; g.convert('RGB').save(p); print(n,f.size,Image.open(h).size,round(pair(p,h)[2],3),np.round(pair(p,h)[3],2).tolist()); bare_fig(n,p,h)
