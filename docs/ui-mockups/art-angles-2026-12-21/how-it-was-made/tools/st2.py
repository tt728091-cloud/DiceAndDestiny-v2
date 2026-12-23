import sys; sys.path.insert(0,'tools')
from stage import *
step=lambda *r: [[x,y,h] for x0,x1,y0,y1,h in r for x in range(x0,x1+1) for y in range(y0,y1+1)]
A={
'b01-cairn-toll':dict(mon=('cairn',5.8,2.6,3.3),heroes=[('wanderer',2.5,4.5),('reader',4.5,5.5)],props=[('milestone',.9,1.2,1.4),('dice-stack',9.0,1.6,1.5)],cam='tac',floor='t19-greystone',env='a high mountain toll road between black cliffs, tall cairns of stacked stones and old carved dice, broken toll gate, blowing ash, dull red sunset'),
'b02-warden-chapel':dict(mon=('warden',5.5,2.4,2.9),heroes=[('smith',4.5,5.5),('ashwidow',7.5,5.5)],props=[('pillar',1.2,1.2,2.4),('pillar',9.0,1.4,2.4),('p24-gate',5.5,.6,0.01)],cam='low',floor='t14-blackwater',env='a flooded ruined chapel, black still water between broken arches, rows of rusted swords standing in the water'),
'b03-croupier-hall':dict(mon=('croupier',5.5,2.4,3.0),heroes=[('reader',3.5,4.5),('venom',7.5,5.5)],props=[('dice-stack',1.0,1.6,1.7),('dice-stack',9.2,2.6,1.4)],cam='right',floor='t11-quilt',env='a gigantic gambling hall, mountains of old dice and bronze coins, heavy black and crimson curtains, a giant tilted dice cup'),
'b04-tusk-orchard':dict(mon=('tusk',5.8,2.6,2.8),heroes=[('smith',2.5,4.5),('venom',5.5,6.5)],props=[('p25-thorns',1.2,1.4,1.5),('p20-ribs',9.0,2.2,1.6),('stump',8.5,5.5,1.0)],cam='left',floor='t18-roots',env='a dead orchard of black twisted trees and giant thorn briars, bones of old beasts in the roots, umber fog'),
'b05-bellback-bog':dict(mon=('bellback',5.6,2.6,3.2),heroes=[('ashwidow',3.5,4.5),('wanderer',6.5,5.5)],props=[('bell',1.4,1.4,1.3),('p26-standing-stones',9.0,1.4,1.7)],cam='tac',floor='t3-peatwood',env='a rotten plank causeway through a black peat bog, drowned bells half sunk in the mud, reeds, thin green mist'),
'b06-toad-pair':dict(mon=[('toad',3.6,2.4,2.2),('toad',7.4,2.8,2.5)],heroes=[('wanderer',5.5,4.5),('smith',4.5,5.5)],props=[('p16-mushrooms',1.2,3.4,1.4),('p16-mushrooms',9.2,1.4,1.7)],cam='high',floor='t14-blackwater',env='a swamp of black water, giant dark mushrooms and roots, spores drifting in a pale shaft of light'),
'b07-pipjaw-pack':dict(mon=[('pipjaw',3.5,2.4,1.7),('pipjaw',6.5,1.5,1.9),('pipjaw',8.2,4.5,1.7)],heroes=[('smith',4.5,4.5),('reader',5.5,5.5),('ashwidow',3.5,5.5)],props=[('dice-stack',1.0,1.4,1.6),('p23-barrels',9.0,1.4,1.2)],cam='iso',floor='t15-ironplate',heights=step((5,8,0,1,.4),(0,1,0,3,.25)),env='a dead iron foundry seen from above, cold bellows, hanging chains, slag heaps with a faint dull red glow'),
'b08-hourglass-dunes':dict(mon=('hourglass',5.6,2.6,3.2),heroes=[('venom',3.5,4.5),('wanderer',7.5,5.5)],props=[('p19-hourglass',1.4,1.6,1.7),('p20-ribs',9.0,1.6,1.5)],cam='tac',floor='t12-redsand',env='an endless desert of dark red dunes, giant half-buried broken bronze clock wheels, heavy umber sky with falling sand'),
'b09-moth-wardrobe':dict(mon=('moth',5.6,2.4,3.0),heroes=[('curse',3.5,4.5),('ashwidow',6.5,5.5)],props=[('p13-spool',1.4,1.6,1.4),('p13-spool',9.0,2.4,1.2)],cam='right',floor='t11-quilt',env='the inside of a colossal old wardrobe, enormous hanging black and crimson coats like cliffs, dust falling through one shaft of light'),
'b10-well-village':dict(mon=('well',5.6,2.6,2.8),heroes=[('wanderer',2.5,4.5),('reader',7.5,5.5),('smith',4.5,5.5)],props=[('p18-cart',1.4,1.6,1.2),('p23-barrels',9.0,1.6,1.1)],cam='low',floor='t19-greystone',env='an abandoned rainy village square at night, crooked timber houses with dark empty windows, wet cobbles'),
'b11-stag-ram-moor':dict(mon=[('stag',3.8,2.2,2.6),('ram',7.2,2.6,2.5)],heroes=[('venom',4.5,4.5),('smith',6.5,5.5)],props=[('p26-standing-stones',1.2,1.4,1.8),('p17-fence',9.2,4.4,1.0)],cam='tac',floor='t18-roots',env='a bleak black moor with a great circle of leaning standing stones, crimson cords tied between them, low bruised red dawn'),
'b12-bailiff-archive':dict(mon=('bailiff',5.5,2.4,3.1),heroes=[('reader',3.5,5.5),('curse',6.5,4.5)],props=[('p12-books',1.2,1.4,1.7),('p12-books',9.0,2.0,1.4)],cam='left',floor='t13-parchment',env='a vast dark archive, towering walls of thousands of small drawers, drifting old papers and crimson ribbons, a rolling ladder'),
'b13-hollow-weight':dict(mon=('weight',6.6,3.2,3.6),grid=(12,9),heroes=[('smith',3.5,5.5,1.5),('reader',5.5,6.5,1.45)],hollow=True,cam='low'),
'b14-hollow-chapel':dict(mon=('chapelb',6.5,3.0,4.6),grid=(12,9),heroes=[('wanderer',4.5,5.5,1.5),('curse',7.5,6.5,1.45),('ashwidow',2.5,5.5,1.45)],hollow=True,cam='tac'),
'b15-hollow-ladder':dict(mon=('ladder',6.8,3.0,5.4),grid=(12,9),heroes=[('smith',4.5,5.5,1.5),('venom',7.5,6.5,1.45)],hollow=True,cam='right'),
'b16-hollow-ashwing':dict(mon=('ashwing',6.2,3.0,3.8),grid=(12,9),heroes=[('reader',3.5,5.5,1.45),('wanderer',6.5,6.5,1.5)],hollow=True,cam='tac'),
}
FAR='pure black emptiness, and very far away, barely visible, the faint pale outline of another colossal bent giant watching'
for k in A:
    if 'hollow' in k: A[k]['env']=FAR if k in('b13-hollow-weight','b15-hollow-ladder') else ''
import st1
A['b17-hollow-apology']=dict(st1.A['a05-hollow-apology'],env=FAR)
A['b18-hollow-veil-harp']=st1.A['a06-hollow-veil-harp']
A['b02-warden-chapel']['props'].pop()
if __name__=='__main__': run(A,8,'r-stages-2'+(sys.argv[1][0:3] if sys.argv[1:] else ''),seed=5100,only=set(sys.argv[1:]) or None)
