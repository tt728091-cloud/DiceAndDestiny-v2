import sys; sys.path.insert(0,'tools')
from stage import *
hill=[[x,y,h] for h,q in ((.25,[(3,1),(4,1),(5,1),(6,1),(7,1),(3,2),(7,2),(3,3),(4,3),(5,3),(6,3),(7,3)]),(.5,[(4,2),(5,2),(6,2)])) for x,y in q]
dais=[[x,y,.35] for x in range(3,8) for y in range(0,3)]+[[x,0,.7] for x in range(3,8)]
A={
'a01-understairs-iso':dict(mon=('stairs',6.5,2.5,3.2),heroes=[('smith',3.5,4.5),('ashwidow',2.5,5.5)],props=[('stump',8.5,1.5,1.2)],cam='iso',floor='t3-peatwood',heights=[[x,y,.3*(3-y)] for x in range(0,4) for y in range(0,3)]+[[9,y,.6] for y in range(0,3)],env='the gutted rooms of an old manor house with torn dark red wallpaper, broken banisters and doors hanging open, seen from above like a doll house'),
'a02-bishop-party':dict(mon=('bishop',5.5,2.2,3.4),heroes=[('smith',3.5,4.5),('ashwidow',5.5,5.5),('reader',7.5,4.5),('venom',2.5,5.5)],cam='tac',floor='t2-marble',floor2='t5-oxblood',env='towering broken black chess pieces the size of houses, fallen and leaning, in a dark misty hall'),
'a03-belltree-hill':dict(mon=('belltree',5.5,2.5,3.6),heroes=[('wanderer',2.5,4.5),('reader',8.5,4.5)],props=[('milestone',1.0,1.5,1.3),('stump',9.2,1.4,1.2)],cam='low',floor='t6-ash',heights=hill,env='a bare windswept hill of black roots and dead grass, other leafless trees far away in mist, a heavy dark red dusk sky'),
'a04-choir-dais':dict(mon=('choir',5.5,1.5,3.1),heroes=[('curse',4.5,5.5),('wanderer',6.5,4.5)],props=[('pillar',1.0,1.0,2.4),('pillar',9.0,1.0,2.4)],cam='right',floor='t2-marble',heights=dais,env='a ruined cathedral choir with huge verdigris organ pipes rising into darkness, broken stone arches, one shaft of pale light'),
'a05-hollow-apology':dict(mon=('apology',6.6,3.4,4.3),grid=(12,9),heroes=[('wanderer',3.5,5.5,1.5),('ashwidow',5.5,6.5,1.45)],hollow=True,cam='tac'),
'a06-hollow-veil-harp':dict(mon=[('veil',7.5,3.0,3.6),('harp',3.6,2.6,2.6)],grid=(12,9),heroes=[('smith',5.5,6.5,1.5),('venom',8.5,6.5,1.45),('reader',3.5,5.5,1.45)],hollow=True,cam='right'),
}
if __name__=='__main__': run(A,7,'t-stages-1',seed=5000)
