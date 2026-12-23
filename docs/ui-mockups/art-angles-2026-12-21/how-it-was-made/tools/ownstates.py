"""ownstates.py : the game's own bosses alive / lost / his. plate, board scenes, cut-outs"""
import sys,os,subprocess; sys.path.insert(0,'tools')
from plate import plate
N=[('wax_revenant','Wax Revenant'),('thorn_seamstress','Thorn Seamstress'),('drowned_oracle','Drowned Oracle'),('root_widow','Root Widow'),('carrion_harp','Carrion Harp'),('spore_cantor','Spore Cantor')]
N=[n for n in N if os.path.exists(f'cand/states/f-{n[0]}-over.png') and os.path.exists(f'cand/states/f-{n[0]}-hollow.png')]
print(len(N),'done')
if not N: sys.exit()
plate('out/final/your-bosses-alive-lost-his.jpg','Your bosses: alive, lost, his',[(p.format(k),n+s,sub) for p,s,sub in (('cand/mine/f-{}.png',', alive','Their own colours.'),('cand/states/f-{}-hollow.png',', lost','No paint left.'),('cand/states/f-{}-over.png',', his','Repainted by the necromancer.')) for k,n in N],len(N),.9,W=2400,sub='The same three states as every other piece in the world.')
todo=[f's-{k}-{s}=cand/states/f-{k}-{s}.png' for k,_ in N for s in ('hollow','over') if not os.path.exists(f'fig/s-{k}-{s}.png')]
if todo: subprocess.run(['venv/bin/python','tools/prep.py',*todo],check=True,stdout=subprocess.DEVNULL)
from eye import *
H=lambda k,x,y,h: f(f's-{k}-over',x,y,h); W0=lambda k,x,y,h: f(f's-{k}-hollow',x,y,h,**HK)
ks=[k for k,_ in N]
if len(ks)>=4 and 'his' in sys.argv:
    hs={'wax_revenant':4.2,'thorn_seamstress':4.3,'drowned_oracle':3.9,'root_widow':3.0,'carrion_harp':3.6,'spore_cantor':4.4}
    from battle import *
    figs=[H(ks[0],6.0,1.1,4.3),H(ks[1],2.9,1.9,3.7),H(ks[2],9.2,1.0,3.5),H(ks[3],10.7,3.5,2.0),*([H(ks[4],.6,3.7,2.3)] if len(ks)>4 else []),b('wanderer',5.0,5.9),b('smith',7.6,5.7)]
    render('own_his',**sc({**BKK(),'bd_h':15,'bd_w':34},figs,[-6,8.5,13.6,[0,.35,1.75]],34,12,7))
    render('own_his_top',**sc({**BKK(),'bd_w':30,'bd_h':12},figs,[-9,31,17.4,[0,.0,1.0]],34,12,7))
if len(ks)>=4 and 'lost' in sys.argv:
    hs={'wax_revenant':6.4,'thorn_seamstress':6.6,'drowned_oracle':6,'root_widow':4.8,'carrion_harp':5.6,'spore_cantor':6.8}
    S=lambda k,x,y,h,z: f(f's-{k}-hollow',x,y,h,sink=z,**HK)
    figs=[S(ks[0],6.4,-.6,7.4,1.5),S(ks[1],-1.4,-3.2,7.2,1.2),S(ks[3],14.4,-2.4,5.0,.9),b('wanderer',4.4,7.5,1.5),b('ashwidow',6.6,7.9,1.45)]
    render('own_lost',**sc({**HC,'fill':90},figs,[-7,8,16.2,[.2,-.2,2.6]]))
