"""screens.py [names] : game screens in the carved style; the same fight side-on and from above"""
import sys,os; sys.path.insert(0,'tools')
from hud2 import *
from concurrent.futures import ThreadPoolExecutor
SC={
'cairn-flat':('bl/tw_cairn_flatH.png','Cairnknuckle',(52,70,20),'The Knuckle-Smith',(31,40,25),'k02 k01 k03 k04 k07','Round 2 &middot; Offense','sword sword sword shield star',(935,250,11,'Bone Cleaver'),1,0,False),
'cairn-over':('bl/tw_cairn_overH.png','Cairnknuckle',(52,70,20),'The Knuckle-Smith',(31,40,25),'k02 k01 k03 k04 k07','Round 2 &middot; Offense','sword sword sword shield star',(1190,215,11,'Bone Cleaver'),1,0,True),
'reef-flat':('bl/tw_reef_flatH.png','Reef Breaker',(38,60,15),'The Ash Widow',(22,40,20),'k06 k05 k07 k03 k01','Round 5 &middot; Offense','shield shield shield sword sword',(1230,210,14,'Tide Crush'),2,1,False),
'reef-over':('bl/tw_reef_overH.png','Reef Breaker',(38,60,15),'The Ash Widow',(22,40,20),'k06 k05 k07 k03 k01','Round 5 &middot; Offense','shield shield shield sword sword',(1290,190,14,'Tide Crush'),2,1,True),
'collector-flat':('bl/tw_collector_flatH.png','The Collector',(60,60,10),'The Bone-Reader',(40,40,15),'k02 k09 k10 k01 k11','Round 1 &middot; Offense','star star star star sword',(1560,470,8,'For the Shelf'),2,5,False),
'collector-over':('bl/tw_collector_overH.png','The Collector',(60,60,10),'The Bone-Reader',(40,40,15),'k02 k09 k10 k01 k11','Round 1 &middot; Offense','star star star star sword',(1240,230,8,'For the Shelf'),2,5,True),
'hollow-flat':('bl/tw_hd_flat.png','The Tall Apology',(33,70,0,'Paint all of it and the Hand will lift it out'),'The Wanderer',(14,40,20),'k13 k05 k15 k12 k02','The Hollow Dark &middot; Round 3','sword sword sword sword star',(1000,300,12,'Bow Lower'),2,0,False),
'hollow-over':('bl/tw_hd_over.png','The Tall Apology',(33,70,0,'Paint all of it and the Hand will lift it out'),'The Wanderer',(14,40,20),'k13 k05 k15 k12 k02','The Hollow Dark &middot; Round 3','sword sword sword sword star',(1190,230,12,'Bow Lower'),2,0,True),
'the-sum':('bl/tw_sumH.png','The Sum',(925,925,60),'The Wanderer',(36,40,45),'k09 k16 k10 k13 k11','Everything you ever lost','sword sword sword sword sword',(330,330,25,'Add You'),2,0,True),
}
def grids(k):
    from healthgrid import piece
    if k!='health-grid': return None
    return [piece('reef',5,[(4,0),(4,1),(3,1),(5,1)],[(2,3),(3,3)],[(0,3,3),(1,3,1),(6,3,2)],285)[0],piece('ashwidow-back',7,[(2,2),(2,3),(3,3)],[(2,4),(2,5)],[(1,4,2),(3,4,1)],285)[0]]
SC['health-grid']=('bl/tw_reef_overH.png','Reef Breaker',(16,20,15),'The Ash Widow',(14,16,20),'k06 k05 k07 k03 k01','Round 5 &middot; Offense','sword sword sword sword shield',(1290,190,14,'Tide Crush'),2,0,True)
if __name__=='__main__':
    n=sys.argv[1:] or list(SC); need=sorted({c for k in n for c in SC[k][5].split()}); cp=dict(zip(need,cardpng(need)))
    def go(k):
        bg,foe,fh,he,hh,cs,ph,di,it,gl,li,co=SC[k]
        if os.path.exists(bg): shot(page(bg,foe,fh,he,hh,[cp[c] for c in cs.split()],ph,di,it,gl,li,co,grids(k)),f'out/final/screen-{k}.jpg')
    list(ThreadPoolExecutor(3).map(go,n))
