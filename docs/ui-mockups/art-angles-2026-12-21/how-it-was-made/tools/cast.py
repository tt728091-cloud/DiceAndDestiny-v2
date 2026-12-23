"""cast.py : all of the game's own fighters on one table -> bl/cast_eye.png, bl/cast_top.png"""
import sys,glob,os; sys.path.insert(0,'tools')
from PIL import Image
from battle import *
from eye import *
N=sorted(os.path.basename(p)[2:-4] for p in glob.glob('fig/m-f-*.png') if not p.endswith(('_d.png','_w.png','_n.png','_e.png')))
A={n:(lambda i:i.width/i.height)(Image.open(f'fig/m-{n}.png')) for n in N}
print(len(N),{k:round(v,2) for k,v in A.items()})
if len(sys.argv)<2: sys.exit()
# back row = the four biggest, then smaller rows; widths decide spacing
order=[l.split() for l in """spore_cantor thorn_seamstress wax_revenant cinder_colossus drowned_oracle carrion_harp
root_widow prism_devourer silk_regent ashwing_matriarch rime_burrower ember_gullet
reef_breaker sluice_horror flint_tusk glass_centipede mire_crown dune_sieve
venom blade_warden curse reliquary_crab bellback_pilgrim""".split('\n')]
left=[n[2:] for n in N if n[2:] not in sum(order,[])]; miss=[q for r in order for q in r if 'f-'+q not in N]
print('unplaced',left,'missing',miss)
order=[[q for q in r if 'f-'+q in N] for r in order]; order[-1]+=left
C=18; R=9
def lay(hs,ys):
    out=[]
    for r,h,y in zip(order,hs,ys):
        w=[min(max(A['f-'+q],.5),1.35)*h for q in r]; gap=(C-.6-sum(w))/max(1,len(w)-1) if len(w)>3 else .6
        gap=min(gap,.7); tot=sum(w)+gap*(len(w)-1); x=(C-tot)/2-.5
        for q,ww in zip(r,w): out.append(f('m-f-'+q,x+ww/2,y,h)); x+=ww+gap
    return out
L={'glow':1.0,'floor_rough':.8,'ambient':(.012,.012,.015),'key':8200,'fill':420,'rimlight':1300,'rim_col':(.55,.6,.85),'res':[2400,1350]}
bg={**BD('t3-peatwood','b20-moor'),'bd_h':22,'bd_w':50,'bd_z':-9,'bd_emit':.27}
if 'eye' in sys.argv: render('cast_eye',**{**sc(bg,lay((4.6,3.4,2.6,2.1),(-.4,2.4,5.0,7.0)),[-5,13,20.6,[.05,.3,1.8]],36,C,R),**L,'fstop':2.8})
if 'top' in sys.argv: render('cast_top',**{**sc(bg,lay((3.0,2.5,2.1,1.8),(.4,2.7,5.0,7.1)),[-7,38,21.5,[0,.2,.7]],36,C,R),**L,'fstop':3.5})
def film():
    c={**sc(bg,lay((4.6,3.4,2.6,2.1),(-.4,2.4,5.0,7.0)),[-5,13,20.6,[.05,.3,1.8]],36,C,R),**L}
    c.update(camera=[[1,-30,8,8.4,[-5.2,-1.2,1.5]],[70,-14,8.5,8.8,[2.2,-.8,1.6]],[104,-8,10.5,14,[1.6,-.2,1.75]],[150,-5,13,20.6,[.05,.3,1.8]],[168,-5,13.2,21,[.05,.3,1.8]]],res=[1280,720],samples=32,video=True,hl=[]); c['fstop']=2.2; return c
if 'probe' in sys.argv: [render(f'cv_p{n}',**{**film(),'video':False,'frame_no':n}) for n in (1,40,70,110)]
if 'film' in sys.argv:
    from concurrent.futures import ThreadPoolExecutor as T
    n=4; Ln=168; cuts=[1+Ln*i//n for i in range(n+1)]; list(T(n).map(lambda i: render(f'cv_v{i}',**{**film(),'range':[cuts[i],cuts[i+1]-1]}),range(n)))
def lose():
    F=lay((4.6,3.4,2.6,2.1),(-.4,2.4,5.0,7.0)); F=[{**g,'bare':g['cut'].replace('.png','_w.png'),'peel':[[1,0],[22+int(g['pos'][0]*3.1),0],[52+int(g['pos'][0]*3.1),.62],[74+int(g['pos'][0]*3.1),1.02]]} for g in F]
    c={**sc(bg,F,[-5,13,20.6,[.05,.3,1.8]],36,C,R),**L}
    c.update(camera=[[1,-9,12,16.5,[-1.2,.1,1.75]],[132,6,10,15.2,[1.4,.1,1.8]],[150,6,10,15.2,[1.4,.1,1.8]]],res=[1280,720],samples=32,video=True,hl=[]); c['fstop']=2.4; return c
if 'loseprobe' in sys.argv: [render(f'cl_p{n}',**{**lose(),'video':False,'frame_no':n}) for n in (50,75,100,144)]
if 'lose' in sys.argv:
    from concurrent.futures import ThreadPoolExecutor as T
    n=4; Ln=150; cuts=[1+Ln*i//n for i in range(n+1)]; list(T(n).map(lambda i: render(f'cl_v{i}',**{**lose(),'range':[cuts[i],cuts[i+1]-1]}),range(n)))
if 'losestill' in sys.argv: render('cast_lost',**{**lose(),'key':5200,'fill':300,'video':False,'frame_no':150,'res':[2400,1350],'samples':64,'camera':[[1,-5,13,20.6,[.05,.3,1.8]],[150,-5,13,20.6,[.05,.3,1.8]]]})
