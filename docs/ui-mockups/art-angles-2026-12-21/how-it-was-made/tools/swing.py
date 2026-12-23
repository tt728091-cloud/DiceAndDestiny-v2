import sys; sys.path.insert(0,'tools')
from stage import *
import st3
from bl import render
def swing(d,name,n=2,**x):
    c=cfg(dict(d,cam='tac')); c.pop('ortho',None); side=[0,8,13.2,[0,0,1.45]]; tac=[-10,34,18,[0,-.1,.75]]; top=[-3,66,20,[0,0,0]]; iso=[42,33,21,[0,0,.5]]
    K=[[1,*side],[44,*side],[104,*tac],[140,*tac],[190,*top],[214,*top],[262,*iso],[292,*iso],[348,*side],[360,*side]]
    c.update(camera=K,follow=.8,engine='EEVEE',samples=32,res=[1280,720],video=True,**x)
    if n=='probe': render(name+'_p',**{**c,'step':30,'res':[640,360],'samples':12}); return
    cuts=[1+360*i//n for i in range(n+1)]; list(T(n).map(lambda i: render(f'{name}_{i}',**{**c,'range':[cuts[i],cuts[i+1]-1]}),range(n)))
if __name__=='__main__':
    n=sys.argv[1]; swing(dict(st3.M,bd='b4-shorec'),'sw_shore',n if n=='probe' else int(n),rim_col=(.2,.7,.6),rimlight=600,bd_h=12.5,bd_w=28,ambient=(.004,.012,.012))
