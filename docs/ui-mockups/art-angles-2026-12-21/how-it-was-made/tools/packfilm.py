"""packfilm.py k [procs|probe] : one camera move from side-on to overview over a boss and its minions"""
import sys; sys.path.insert(0,'tools')
import packs; from packs import *
from packlist import Z2
packs.Z.update(Z2)
def film(k):
    c=scene(k); az=Z[k][7]
    blue=[[x,y] for x in range(10) for y in range(7) if 0<abs(x-3)+abs(y-5)<=2 and (x,y)!=(6,5)]; red=[[4,3],[5,3],[6,3],[5,4]]
    side=[az,8.5,12.2,[0,.35,1.7]]; s2=[az+2.5,8.8,11.8,[0,.35,1.7]]; top=[az*1.4,35,15.2,[0,.1,.95]]; t2=[az*1.4+5,36,14.7,[0,.1,.95]]
    c.update(camera=[[1,*side],[46,*s2],[112,*top],[168,*t2]],res=[1280,720],samples=32,video=True,hl=[dict(tiles=blue,color='blue',**{'from':112,'to':168}),dict(tiles=red,color='red',**{'from':122,'to':168})]); c.pop('fstop',None); return c
if __name__=='__main__':
    k,a=sys.argv[1:3]; c=film(k); L=168
    if a=='probe': [render(f'pf_{k}_{n}',**{**c,'video':False,'frame_no':n}) for n in (46,80,150)]
    else: n=int(a); cuts=[1+L*i//n for i in range(n+1)]; list(T(n).map(lambda i: render(f'pf_{k}_v{i}',**{**c,'range':[cuts[i],cuts[i+1]-1]}),range(n)))
